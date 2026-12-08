---
name: tplink-poe-camera-setup
description: 在新路由器下部署四台 TP-Link TL-IPC341P-W2.8 PoE 相机。Set up or migrate four cameras on a new LAN, match wired MACs to DHCP leases, reserve addresses, and verify all four physical views over RTSP.
---

# 四台 TP-Link PoE 相机接入新路由器

现场按 `CAM-01` 到 `CAM-04` 逐台接入，最后在同一台电脑上同时看到四个机位。先把[四台相机登记表](assets/camera-inventory.csv)复制到现场工作目录。地址以新现场为准，只有实际看到的结果才填“通过”。

按操作者的语言给出当前机位的步骤。使用云端对话时，由现场人员在相机局域网内的电脑查看租约、输入设备密码和打开视频，再报告观察结果。

## 接线与网段

```text
新路由器的 LAN 口 ───── STEAMEMO 交换机的一个 Uplink 口
调试电脑的以太网口 ──── 另一个 Uplink 口（也可接路由器的空闲 LAN 口）
CAM-01 至 CAM-04 ────── 四个 PoE 供电口，每台一根网线，逐台插入
```

沿用的 STEAMEMO 有 8 个 PoE+ 口、2 个千兆上联口和 120 W 供电预算。TL-IPC341P-W2.8 支持 802.3af/at，单台最高 4 W，四台相机合计最高 16 W。先给交换机通电，路由器与交换机之间只接一根上联网线。[相机官方规格](https://www.tp-link.com.cn/product_3296.html?v=specification) · [交换机同款](https://www.amazon.com/dp/B0899CMJ14)

在调试电脑**连接相机网络的网卡**上查看 IPv4、掩码和网关。以前直连相机时手动设过 IP 的网卡，接入启用 DHCP 的新 LAN 后改回“自动获取”，确认拿到新网段的地址。在路由器管理页或现场 DHCP 服务器上找到租约列表和地址池。如果用 Wi-Fi 调试，选可访问相机的内部网络，访客网络常有客户端隔离。

## 从 CAM-01 开始，每台做一遍

1. **贴标签再通电。** 给机身和网线两端贴同一编号。登记安装位置、实际 PoE 口和机身标签上的有线 MAC。插上这台相机，等 PoE 和 Link 指示灯亮、设备启动后再刷新租约。
2. **按 MAC 找 IP。** 在 DHCP Clients / Leases（客户端或租约列表）中匹配有线 MAC。若标签上没有 MAC，比较插线前后的在线设备，在这台相机的设备信息页核实 MAC，再用镜头前的编号卡核对机位。没有租约、仍在旧网段或无法查看路由器时，按[找回相机地址](references/troubleshooting.md)操作。
3. **登录这台相机。** 浏览器打开 `http://相机实际IP/`（若现场改过管理协议或端口，用实际值）。出现激活页时，为这台设备设置独立密码，并在团队密码管理器里以机位编号保存。出现登录页时使用该台已有的本地设备账号，常见用户名为 `admin`。密码由操作者在本地界面输入，登记表只记录设备与网络信息。
4. **固定以后使用的地址。** 若现场支持 DHCP 地址保留，确认相机使用“自动获取 IP”，按 MAC 查到当前租约。在负责 DHCP 的设备上打开 Address Reservation / Static Lease（地址保留），将这台相机的 MAC 绑定到当前地址或管理员分配的可用地址。如果保留地址改变，先让当前这台重新接上 PoE，在租约表确认它已拿到保留地址。现场使用静态 IP，或暂时只有动态租约时，按[现场地址分配办法](references/troubleshooting.md)处理。
5. **验实时画面。** 用最终地址打开 VLC 的“打开网络串流”（Windows）或“打开网络”（macOS），输入 `rtsp://相机实际IP:554/stream1`，在弹窗里输入设备账号和密码。让同事在镜头前移动写有本机编号的纸卡，看到卡上的编号和动作后，登记实际端口、路径和机位核对结果。四台可以在各自 IP 上共用 554。轻量预览可用 `/stream2`，端口改过则填实际端口。[TP-Link 取流说明](https://media.tp-link.com.cn/document/html1715220083124.html)

完成一台后保持在线，继续下一台。希望用命令行验证首帧或开独立窗口时，使用[随包 Python 预览工具](references/python-preview.md)。

## 四路一起验收

- 在新装调试期间，逐台重新接上 PoE。每次确认该机位的 MAC、最终 IP 和 RTSP 画面都恢复，再动下一台。若某台已经完成上述重连和画面复测，可以直接登记结果。
- 在同一台验收电脑的监控客户端选 2 × 2 布局，按机位编号分别打开四个最终地址。使用 VLC 时每路开一个独立实例，随包工具则每路开一个终端窗口。保持四路同时播放，按 `CAM-01` 至 `CAM-04` 依次在镜头前移动编号卡，确认每个动作出现在对应窗口，其他三路仍在更新。
- 交付四行登记表，核对四个有线 MAC 与四个最终 IP 各自唯一。分别写明机位画面、重连复测和四路同播的结果。尚未实测的项保留“待验”，有异常的项写明机位和现象。

## 在另一台电脑上使用

- **Codex** 将整个技能文件夹放入项目的 `.agents/skills/`，在对话里输入 `$tplink-poe-camera-setup` 并描述现场任务。
- **Claude Code** 将同一文件夹放入项目的 `.claude/skills/`，在项目会话中输入 `/tplink-poe-camera-setup`。
- **Claude 网页版或桌面版聊天** 在 Customize → Skills 中上传包含此文件夹的技能 ZIP，启用后可说“请用 tplink-poe-camera-setup 带我从第一台相机开始”。[导入说明与下载](https://github.com/hu-tianyi/tplink-poe-camera-setup#readme)
