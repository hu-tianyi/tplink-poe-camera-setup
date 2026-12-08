#!/usr/bin/env python3
"""Local RTSP preview. Credentials are entered locally and never printed."""

import argparse
import copy
import getpass
import os
from pathlib import Path
import re
import sys
import threading
import time
from urllib.parse import quote


def positive_float(value):
    number = float(value)
    if not 0 < number <= 3600:
        raise argparse.ArgumentTypeError("Enter a number of seconds greater than 0 and at most 3600.")
    return number


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Preview a live camera stream over RTSP.")
    parser.add_argument("host", help="Camera IP address or hostname")
    parser.add_argument("--port", type=int, default=554, help="RTSP port (default 554)")
    parser.add_argument("--username", default="admin", help="Local camera username (default admin)")
    parser.add_argument("--path", default="/stream1", help="RTSP path (default /stream1)")
    parser.add_argument("--no-auth", action="store_true", help="Open a stream configured for anonymous access")
    parser.add_argument("--check", action="store_true", help="Decode one frame and exit")
    parser.add_argument("--snapshot", type=Path, help="Save the first frame to an image file (works with --check)")
    parser.add_argument("--timeout", type=positive_float, default=20, help="Maximum seconds to wait for the first frame (default 20)")
    parser.add_argument("--open-timeout", type=positive_float, default=5, help="Connection timeout in seconds per attempt (default 5)")
    parser.add_argument("--read-timeout", type=positive_float, default=5, help="Read timeout in seconds per frame (default 5)")
    parser.add_argument("--retries", type=int, default=3, help="Maximum consecutive connection or read failures (default 3)")
    parser.add_argument("--decode-threads", type=int, default=1,
                        help="Decoder threads (default 1 for lower buffering, 0 for automatic)")
    parser.add_argument("--compare", action="store_true",
                        help="Compare one stream with automatic and single-thread decoding side by side")
    args = parser.parse_args(argv)
    if not args.host or re.search(r"[\s/@?#]", args.host):
        parser.error("Enter just an IP address or hostname for host.")
    if not 1 <= args.port <= 65535:
        parser.error("Port must be in the range 1–65535.")
    if not args.path.startswith("/") or re.search(r"[\s#]", args.path):
        parser.error("Start the RTSP path with / and omit whitespace and #.")
    if args.retries < 1:
        parser.error("--retries must be at least 1.")
    if not 0 <= args.decode_threads <= 64:
        parser.error("--decode-threads must be in the range 0–64.")
    if args.compare and (args.check or args.snapshot):
        parser.error("Use --compare by itself for live comparisons.")
    if not args.no_auth and not args.username:
        parser.error("Supply a username for an authenticated stream.")
    if args.snapshot and args.snapshot.suffix.lower() not in (".png", ".jpg", ".jpeg", ".bmp"):
        parser.error("Use a .png, .jpg, .jpeg or .bmp extension for the snapshot.")
    return args


def make_url(args, password):
    host = args.host.strip("[]")
    if ":" in host:
        host = "[" + host + "]"
    credentials = ""
    if not args.no_auth:
        credentials = quote(args.username, safe="") + ":" + quote(password, safe="") + "@"
    return "rtsp://{}{}:{}{}".format(credentials, host, args.port, args.path)


class LatestFrame:
    """Only the worker owns VideoCapture; the GUI never queues old frames."""

    def __init__(self, cv, url, args):
        self.cv = cv
        self.url = url
        self.args = args
        self.stop = threading.Event()
        self.lock = threading.Lock()
        self.frame = None
        self.sequence = 0
        self.received_at = 0.0
        self.state = "connecting"
        self.failure = None
        self.info = {}
        self.thread = threading.Thread(target=self._run, name="rtsp-reader", daemon=True)

    def start(self):
        self.thread.start()

    def snapshot(self):
        with self.lock:
            return self.frame, self.sequence, self.received_at, self.state, self.failure

    def set_state(self, state, failure=None):
        with self.lock:
            self.state = state
            self.failure = failure

    def stream_info(self):
        with self.lock:
            return dict(self.info)

    def _run(self):
        cv = self.cv
        attempts = 0
        params = [cv.CAP_PROP_OPEN_TIMEOUT_MSEC, max(1, int(self.args.open_timeout * 1000)),
                  cv.CAP_PROP_READ_TIMEOUT_MSEC, max(1, int(self.args.read_timeout * 1000)),
                  # Open-only property. Frame threading can queue N-1 video frames.
                  # The latest-frame slot below cannot remove that decoder delay.
                  cv.CAP_PROP_N_THREADS, self.args.decode_threads]
        try:
            while not self.stop.is_set() and attempts < self.args.retries:
                capture = None
                self.set_state("connecting" if self.sequence == 0 else "reconnecting")
                try:
                    capture = cv.VideoCapture(self.url, cv.CAP_FFMPEG, params)
                    if capture.isOpened():
                        fourcc = int(capture.get(cv.CAP_PROP_FOURCC))
                        codec = "".join(chr((fourcc >> (8 * n)) & 255) for n in range(4))
                        with self.lock:
                            self.info = {
                                "codec": codec if codec.isprintable() else "unknown",
                                "fps": capture.get(cv.CAP_PROP_FPS),
                                "threads": int(capture.get(cv.CAP_PROP_N_THREADS)),
                            }
                        while not self.stop.is_set():
                            ok, frame = capture.read()
                            if not ok or frame is None or frame.size == 0:
                                break
                            attempts = 0
                            with self.lock:
                                self.frame = frame
                                self.sequence += 1
                                self.received_at = time.monotonic()
                                self.state = "live"
                            if self.args.check:
                                return
                except Exception:
                    # Native exceptions may contain the URL, including credentials.
                    pass
                finally:
                    if capture is not None:
                        capture.release()
                if self.stop.is_set():
                    return
                attempts += 1
                if attempts < self.args.retries:
                    self.set_state("reconnecting")
                    self.stop.wait(1)
            if not self.stop.is_set():
                self.set_state("failed", "Could not obtain video. Check the camera IP, local credentials, RTSP service and stream path.")
        except Exception:
            self.set_state("failed", "Video read failed. Check OpenCV and the camera encoding settings.")

    def close(self):
        self.stop.set()
        self.thread.join(timeout=max(self.args.open_timeout, self.args.read_timeout) + 1)


def run(args, cv, url):
    reader = LatestFrame(cv, url, args)
    window = "TP-Link {} | decoder threads={} | Q / Esc".format(args.path, args.decode_threads)
    window_created = False
    seen = 0
    first_frame = True
    deadline = time.monotonic() + args.timeout
    reader.start()
    print("Connecting to camera {}:{} ...".format(args.host, args.port), flush=True)
    print("Stream path {} | Decoder threads {}".format(args.path, args.decode_threads), flush=True)
    try:
        while True:
            frame, sequence, received_at, state, failure = reader.snapshot()
            if failure:
                print(failure, file=sys.stderr)
                return 1
            if frame is None:
                if time.monotonic() >= deadline:
                    print("Timed out waiting for the first frame. Check the network path from this computer to the camera.", file=sys.stderr)
                    return 1
                time.sleep(0.03)
                continue
            if first_frame:
                height, width = frame.shape[:2]
                print("Decoded frame {} × {}.".format(width, height), flush=True)
                print("Video parameters {}".format(reader.stream_info()), flush=True)
                if args.snapshot:
                    args.snapshot.parent.mkdir(parents=True, exist_ok=True)
                    if not cv.imwrite(str(args.snapshot), frame):
                        print("Could not save the snapshot.", file=sys.stderr)
                        return 1
                    print("Saved snapshot to {}".format(args.snapshot.resolve()), flush=True)
                if args.check:
                    return 0
                cv.namedWindow(window, cv.WINDOW_NORMAL)
                cv.resizeWindow(window, min(width, 1280), min(height, round(1280 * height / width)))
                window_created = True
                print("Live preview is open. Press Q or Esc, close the window, or use Ctrl-C to quit.", flush=True)
                first_frame = False
            age = time.monotonic() - received_at
            if sequence != seen or state != "live" or age > 2:
                displayed = frame
                if state != "live" or age > 2:
                    displayed = frame.copy()
                    cv.putText(displayed, "STALE / reconnecting ({:.1f}s)".format(age),
                               (20, 40), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
                cv.imshow(window, displayed)
                seen = sequence
            key = cv.waitKey(5) & 0xFF
            if key in (27, ord("q"), ord("Q")):
                return 0
            if cv.getWindowProperty(window, cv.WND_PROP_VISIBLE) < 1:
                return 0
    except KeyboardInterrupt:
        print("\nPreview stopped.")
        return 130
    except Exception:
        print("Could not display or save the frame. Run from a desktop terminal, or use --check for a first-frame test.", file=sys.stderr)
        return 1
    finally:
        reader.close()
        if window_created:
            cv.destroyAllWindows()


def run_comparison(args, cv, url):
    """Compare the same camera stream with only the decoder thread count changed."""
    import numpy as np

    readers = []
    for threads in (0, 1):
        settings = copy.copy(args)
        settings.decode_threads = threads
        readers.append(LatestFrame(cv, url, settings))
    window = "Same stream | LEFT: old auto threads | RIGHT: new 1 thread | Q / Esc"
    created = False
    announced = set()
    started = time.monotonic()
    seen = None
    panel_width, image_height, header_height = 640, 360, 72
    try:
        print("Comparing {}. Automatic decoding is on the left and one decoder thread is on the right.".format(args.path), flush=True)
        print("Both views use the same resolution, codec and TCP transport. Compare when the same motion appears in each.", flush=True)
        print("This comparison shows the relative timing of the two views.", flush=True)
        for reader in readers:
            reader.start()
        cv.namedWindow(window, cv.WINDOW_NORMAL)
        created = True
        cv.resizeWindow(window, panel_width * 2, image_height + header_height)
        while True:
            snapshots = [reader.snapshot() for reader in readers]
            versions = tuple((item[1], item[3]) for item in snapshots)
            if versions != seen or any(time.monotonic() - item[2] > 2 for item in snapshots):
                panels = []
                for index, (reader, snapshot) in enumerate(zip(readers, snapshots)):
                    frame, sequence, received_at, state, failure = snapshot
                    if failure:
                        print("{} view: {}".format("Left" if index == 0 else "Right", failure), file=sys.stderr)
                        return 1
                    if frame is None and time.monotonic() - started > args.timeout * 2:
                        print("Timed out waiting for both views. Close other previews and retry if the camera limits concurrent streams.", file=sys.stderr)
                        return 1
                    panel = np.zeros((image_height + header_height, panel_width, 3), dtype=np.uint8)
                    label = "OLD: auto decoder threads" if index == 0 else "NEW: 1 decoder thread"
                    cv.putText(panel, label, (12, 26), cv.FONT_HERSHEY_SIMPLEX, 0.65, (255, 255, 255), 1)
                    if frame is not None:
                        height, width = frame.shape[:2]
                        info = reader.stream_info()
                        detail = "{}  {}x{}  {:.1f}fps  threads={}".format(
                            info["codec"], width, height, info["fps"], info["threads"])
                        if index not in announced:
                            print("{} view decoded {}".format("Left" if index == 0 else "Right", detail), flush=True)
                            announced.add(index)
                        scale = min(panel_width / width, image_height / height)
                        resized = cv.resize(frame, (max(1, round(width * scale)), max(1, round(height * scale))))
                        rh, rw = resized.shape[:2]
                        x, y = (panel_width - rw) // 2, header_height + (image_height - rh) // 2
                        panel[y:y + rh, x:x + rw] = resized
                    else:
                        detail = "Connecting..."
                    cv.putText(panel, detail, (12, 54), cv.FONT_HERSHEY_SIMPLEX, 0.5, (180, 220, 180), 1)
                    if frame is not None and (state != "live" or time.monotonic() - received_at > 2):
                        cv.putText(panel, "STALE / reconnecting", (12, header_height + 30),
                                   cv.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    panels.append(panel)
                cv.imshow(window, np.hstack(panels))
                seen = versions
            key = cv.waitKey(5) & 0xFF
            if key in (27, ord("q"), ord("Q")) or cv.getWindowProperty(window, cv.WND_PROP_VISIBLE) < 1:
                return 0
    except KeyboardInterrupt:
        return 130
    except Exception:
        print("Comparison failed. Run it from a terminal in a graphical desktop session.", file=sys.stderr)
        return 1
    finally:
        for reader in readers:
            if reader.thread.ident is not None:
                reader.close()
        if created:
            cv.destroyAllWindows()


def main(argv=None):
    args = parse_args(argv)
    # Configure before importing cv2. Suppress native messages that can contain URLs.
    os.environ["OPENCV_LOG_LEVEL"] = "SILENT"
    os.environ["OPENCV_FFMPEG_LOGLEVEL"] = "-8"
    os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"
    try:
        import cv2
    except ImportError:
        print("Missing dependency. From the site working folder, run python -m pip install -r scripts/requirements.txt in the virtual environment.", file=sys.stderr)
        return 2
    cv2.setLogLevel(0)
    password = ""
    if not args.no_auth:
        password = os.environ.get("CAMERA_PASSWORD")
        if password is None:
            if not sys.stdin.isatty():
                print("Run in a local terminal to enter the device password, or supply CAMERA_PASSWORD for noninteractive use.", file=sys.stderr)
                return 2
            try:
                password = getpass.getpass("Local camera password (input hidden): ")
            except (EOFError, KeyboardInterrupt):
                print("\nCancelled.", file=sys.stderr)
                return 130
        if not password:
            print("Enter a device password, or use --no-auth for a stream configured for anonymous access.", file=sys.stderr)
            return 2
    url = make_url(args, password)
    return run_comparison(args, cv2, url) if args.compare else run(args, cv2, url)


if __name__ == "__main__":
    raise SystemExit(main())
