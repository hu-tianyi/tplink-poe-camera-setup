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
        raise argparse.ArgumentTypeError("请输入大于 0、至多 3600 的秒数")
    return number


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="在 Mac 上显示网络相机的 RTSP 实时画面")
    parser.add_argument("host", help="相机 IP 地址或主机名（不要包含 rtsp:// 或密码）")
    parser.add_argument("--port", type=int, default=554, help="RTSP 端口，默认 554")
    parser.add_argument("--username", default="admin", help="相机账号，默认 admin")
    parser.add_argument("--path", default="/stream1", help="RTSP 路径，默认 /stream1")
    parser.add_argument("--no-auth", action="store_true", help="尝试无需账号密码的取流")
    parser.add_argument("--check", action="store_true", help="解码第一帧后退出，不打开窗口")
    parser.add_argument("--snapshot", type=Path, help="将第一帧保存为指定图片（可与 --check 配合）")
    parser.add_argument("--timeout", type=positive_float, default=20, help="等待首帧的总时限，默认 20 秒")
    parser.add_argument("--open-timeout", type=positive_float, default=5, help="单次连接时限，默认 5 秒")
    parser.add_argument("--read-timeout", type=positive_float, default=5, help="单次读帧时限，默认 5 秒")
    parser.add_argument("--retries", type=int, default=3, help="连续连接/读帧失败的最大次数，默认 3")
    parser.add_argument("--decode-threads", type=int, default=1,
                        help="解码线程数，默认 1 以减少帧缓冲；0 恢复 OpenCV 自动选择")
    parser.add_argument("--compare", action="store_true",
                        help="同一码流并排比较：左侧旧版自动线程，右侧新版单线程；只需输入一次密码")
    args = parser.parse_args(argv)
    if not args.host or re.search(r"[\s/@?#]", args.host):
        parser.error("host 只接受 IP 地址或主机名")
    if not 1 <= args.port <= 65535:
        parser.error("端口应在 1–65535 之间")
    if not args.path.startswith("/") or re.search(r"[\s#]", args.path):
        parser.error("RTSP 路径须以 / 开头，不能有空白或 #")
    if args.retries < 1:
        parser.error("--retries 至少为 1")
    if not 0 <= args.decode_threads <= 64:
        parser.error("--decode-threads 应在 0–64 之间")
    if args.compare and (args.check or args.snapshot):
        parser.error("--compare 用于实时对照，不能与 --check 或 --snapshot 同时使用")
    if not args.no_auth and not args.username:
        parser.error("使用认证时账号不能为空")
    if args.snapshot and args.snapshot.suffix.lower() not in (".png", ".jpg", ".jpeg", ".bmp"):
        parser.error("截图文件扩展名使用 .png、.jpg、.jpeg 或 .bmp")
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
                self.set_state("failed", "无法取得画面：请检查相机 IP、账号密码、RTSP 是否开启及取流路径。")
        except Exception:
            self.set_state("failed", "视频读取失败。请检查 OpenCV 安装及相机编码配置。")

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
    print("正在连接相机 {}:{} …".format(args.host, args.port), flush=True)
    print("取流路径：{}；解码线程设置：{}。".format(args.path, args.decode_threads), flush=True)
    try:
        while True:
            frame, sequence, received_at, state, failure = reader.snapshot()
            if failure:
                print(failure, file=sys.stderr)
                return 1
            if frame is None:
                if time.monotonic() >= deadline:
                    print("等待首帧超时。请先确认相机与 Mac 处于可互通的网段。", file=sys.stderr)
                    return 1
                time.sleep(0.03)
                continue
            if first_frame:
                height, width = frame.shape[:2]
                print("已解码画面：{} × {}。".format(width, height), flush=True)
                print("视频参数：{}".format(reader.stream_info()), flush=True)
                if args.snapshot:
                    args.snapshot.parent.mkdir(parents=True, exist_ok=True)
                    if not cv.imwrite(str(args.snapshot), frame):
                        print("截图保存失败。", file=sys.stderr)
                        return 1
                    print("截图已保存：{}".format(args.snapshot.resolve()), flush=True)
                if args.check:
                    return 0
                cv.namedWindow(window, cv.WINDOW_NORMAL)
                cv.resizeWindow(window, min(width, 1280), min(height, round(1280 * height / width)))
                window_created = True
                print("实时窗口已打开，按 Q、Esc、关闭窗口或在终端按 Ctrl-C 退出。", flush=True)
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
        print("\n已停止预览。")
        return 130
    except Exception:
        print("显示或保存画面失败。请从 Mac 图形桌面的终端运行；只检查取流可加 --check。", file=sys.stderr)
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
        print("同一码流 {} 对照：左侧旧版自动线程，右侧新版单线程。".format(args.path), flush=True)
        print("两侧分辨率、编码、TCP 传输相同；观察同一个动作到达哪一侧更早。", flush=True)
        print("这里只比较画面先后，不把本地读帧耗时当作端到端延迟。", flush=True)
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
                        print("{}侧：{}".format("左" if index == 0 else "右", failure), file=sys.stderr)
                        return 1
                    if frame is None and time.monotonic() - started > args.timeout * 2:
                        print("对照等待首帧超时；可退出网页预览后再试，避免设备连接数限制。", file=sys.stderr)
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
                            print("{}侧已解码：{}".format("左" if index == 0 else "右", detail), flush=True)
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
        print("对照预览失败，请从 Mac 图形桌面的终端运行。", file=sys.stderr)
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
        print("缺少依赖。请用虚拟环境执行：python -m pip install -r requirements.txt", file=sys.stderr)
        return 2
    cv2.setLogLevel(0)
    password = ""
    if not args.no_auth:
        password = os.environ.get("CAMERA_PASSWORD")
        if password is None:
            if not sys.stdin.isatty():
                print("请在本地终端运行并输入相机密码；非交互调用可设置 CAMERA_PASSWORD。", file=sys.stderr)
                return 2
            try:
                password = getpass.getpass("相机登录密码（输入不会显示）：")
            except (EOFError, KeyboardInterrupt):
                print("\n已取消。", file=sys.stderr)
                return 130
        if not password:
            print("密码为空。无认证取流请显式使用 --no-auth。", file=sys.stderr)
            return 2
    url = make_url(args, password)
    return run_comparison(args, cv2, url) if args.compare else run(args, cv2, url)


if __name__ == "__main__":
    raise SystemExit(main())
