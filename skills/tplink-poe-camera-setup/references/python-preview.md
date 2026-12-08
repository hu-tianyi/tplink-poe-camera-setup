# 用随包脚本验证 RTSP

VLC 的操作见 [SKILL.md](../SKILL.md)。需要验证首帧、查看实际编码和分辨率，或分别打开四个窗口时，可用随包的 [camera_live.py](../scripts/camera_live.py) 和[依赖清单](../scripts/requirements.txt)。它沿用项目已在 Mac 上验证过的 OpenCV 取流程序，通过 RTSP over TCP 连接输入的设备地址。

把解压包中的 `scripts` 文件夹复制到现场工作目录，在能看到这个子目录的位置打开终端。使用 Python 3.9–3.12，安装依赖可在去现场前完成。命令中的 `CAMERA_IP` 换成登记表里**当前机位**的实际 IPv4。密码由现场操作者在终端提示时输入。

## macOS

```sh
python3 -m venv .camera-venv
.camera-venv/bin/python -m pip install -r scripts/requirements.txt
unset CAMERA_PASSWORD
.camera-venv/bin/python scripts/camera_live.py CAMERA_IP --check --retries 1
```

## Windows PowerShell

示例选择 Python 3.11。已安装其他受支持版本时，将第一行换成对应的 Python 启动命令。

```powershell
py -3.11 -m venv .camera-venv
.\.camera-venv\Scripts\python.exe -m pip install -r scripts\requirements.txt
Remove-Item Env:CAMERA_PASSWORD -ErrorAction SilentlyContinue
.\.camera-venv\Scripts\python.exe scripts\camera_live.py CAMERA_IP --check --retries 1
```

`--check` 成功解出第一帧后会显示分辨率和视频参数，退出码为 0。要观察实际动作，去掉 `--check`。要看四路，在同一工作目录打开四个终端。如果曾设置 `CAMERA_PASSWORD`，在每个终端先用上面对应平台的命令取消设置，再分别用四个不同的相机 IP 启动预览。按 Q 或 Esc 关闭窗口。

脚本默认账号 `admin`、端口 554、主码流 `/stream1`。其他设备账号用 `--username` 指定，其他端口用 `--port` 指定。试子码流时加 `--path /stream2`。登记表里写实际验证过的端口和路径。
