# Verify RTSP with the included Python tool

For VLC setup, see the [field guide](../SKILL.md). Use the [Python preview tool](../scripts/camera_live.py) and its [dependency list](../scripts/requirements.txt) to decode the first frame, inspect the reported video format, or open independent live windows. The tool uses OpenCV and RTSP over TCP. Its original single-camera preview was tested on macOS.

Copy the bundled `scripts` directory to a site working folder. Open a terminal in the folder that contains `scripts`. Use Python 3.9–3.12 and install dependencies ahead of the visit if needed. Replace `CAMERA_IP` with the current camera's actual IPv4 address. Enter its device password at the local terminal prompt.

## macOS

```sh
python3 -m venv .camera-venv
.camera-venv/bin/python -m pip install -r scripts/requirements.txt
unset CAMERA_PASSWORD
.camera-venv/bin/python scripts/camera_live.py CAMERA_IP --check --retries 1
```

## Windows PowerShell

This example selects Python 3.11. Adjust the launcher version if you have another supported version installed.

```powershell
py -3.11 -m venv .camera-venv
.\.camera-venv\Scripts\python.exe -m pip install -r scripts\requirements.txt
Remove-Item Env:CAMERA_PASSWORD -ErrorAction SilentlyContinue
.\.camera-venv\Scripts\python.exe scripts\camera_live.py CAMERA_IP --check --retries 1
```

A successful `--check` prints the decoded frame size and video parameters, then exits with code 0. To view motion, remove `--check`. For four simultaneous feeds, open four terminals in the same working folder and launch one preview per camera IP. If you previously set `CAMERA_PASSWORD`, clear it in each terminal using the platform command above so it prompts for that camera's password. Press Q or Esc to close a preview.

Defaults are local user `admin`, port 554 and path `/stream1`. Use `--username` or `--port` when your device differs. To try the substream, add `--path /stream2`. Record the actual port and path you verified.
