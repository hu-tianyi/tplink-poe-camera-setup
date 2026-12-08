---
name: tplink-poe-camera-setup
description: Set up or migrate four TP-Link TL-IPC341P-W2.8 PoE cameras on a new router or LAN. Match wired MAC addresses to DHCP leases, activate or sign in to each camera, reserve addresses, and verify all four physical views over RTSP.
---

# Set up four TP-Link PoE cameras on a new router

Bring cameras online one at a time, from `CAM-01` through `CAM-04`. Finish with four identifiable live views playing on one computer. Copy the [blank inventory](assets/camera-inventory.csv) into the site's working folder. Record addresses observed on the new LAN and leave untested checks marked `Pending`.

Guide the operator in their preferred language. In a cloud chat, have the operator inspect leases, enter passwords and open the video feeds on a computer connected to the camera LAN.

## Wire the switch

```text
Router LAN port      ───  One Uplink port on the STEAMEMO switch
Setup computer       ───  Other Uplink port or a spare router LAN port
CAM-01 to CAM-04     ───  Four powered PoE ports, one cable per camera
```

Power on the switch and connect one uplink cable to the router. The STEAMEMO unit used here has eight PoE+ ports, two gigabit uplinks and a 120 W PoE budget. Each TL-IPC341P-W2.8 supports 802.3af/at and draws up to 4 W, for up to 16 W across these four cameras. [Camera specifications](https://www.tp-link.com.cn/product_3296.html?v=specification) · [Switch listing](https://www.amazon.com/dp/B0899CMJ14)

Check the IPv4 address, subnet mask and gateway on the computer's **camera-facing network adapter**. If this adapter still has a manual address from a direct-camera setup and the new LAN uses DHCP, switch it to automatic addressing and check the lease. Locate the client list and address pool on the router or the DHCP server for the camera VLAN. For wireless setup, use a network that allows access to the wired cameras.

## Commission each camera

1. **Label before connecting.** Mark the housing and both cable ends with the same camera ID. Record the location, switch port and wired MAC from the camera label if available. Connect just this new camera. Wait for power and link lights and allow it to boot.
2. **Find the address by MAC.** Refresh DHCP Clients or Leases and match the wired MAC. If the label has no MAC, compare the online device list before and after connection, then verify the candidate's MAC in its device information. Confirm the physical view with a numbered card. For missing leases, old static addresses or a router you cannot administer, follow [address recovery](references/troubleshooting.md).
3. **Activate or sign in.** Open `http://CAMERA_IP/`, replacing `CAMERA_IP` with the actual address. Use the configured management protocol and port if they differ. On an activation page, set a unique device password and save it in the team's password manager under the camera ID. On a login page, use the camera's existing local account, commonly `admin`. Enter credentials locally. The inventory records device and network details.
4. **Give it a stable address.** For a DHCP reservation, set the camera to obtain its address automatically and find its current lease by MAC. On the DHCP server, use Address Reservation or Static Lease to bind that MAC to its current address or another address allocated by the administrator. If it changes, reconnect power to this camera during commissioning and verify the new lease before testing video. For a static-only LAN or a temporary dynamic lease, use the [site addressing procedure](references/troubleshooting.md).
5. **Prove the live view.** In VLC, use **Media → Open Network Stream** on Windows or **File → Open Network** on macOS. Enter `rtsp://CAMERA_IP:554/stream1` and supply the device credentials in the prompt. Have someone move a card marked with the camera ID in front of that lens. Record the observed result, actual RTSP port and stream path. Each camera can use port 554 on its own IP address. For a lighter preview, try `/stream2`. [TP-Link RTSP guide](https://media.tp-link.com.cn/document/html1715220083124.html)

Leave the verified camera online and move on to the next one. For a first-frame check or an independent preview window per camera, use the [included Python tool](references/python-preview.md).

## Accept all four together

- During commissioning, reconnect PoE to one camera at a time. Verify its wired MAC, final IP and live stream after it comes back, then move to the next. A successful reconnect already observed during reservation can serve as that camera's reconnect check.
- Open a 2 × 2 view in your monitoring client, four VLC instances, or four independent Python previews on the same computer. Use the four final addresses. Move the numbered cards in front of the lenses in order. Verify that each move appears in the matching window while the other three feeds stay live.
- Hand over four inventory rows. Check for four distinct wired MAC addresses and four distinct final IP addresses. Record the physical-view check, reconnect check and simultaneous playback for each. Leave unobserved checks pending and identify a failure by camera ID and symptom.

## Install in another assistant

- **Codex** Put the skill folder in the project's `.agents/skills/` and mention `$tplink-poe-camera-setup`.
- **Claude Code** Put the same folder in the project's `.claude/skills/` and invoke `/tplink-poe-camera-setup`.
- **Claude web or desktop chat** Upload the skill ZIP in Customize → Skills, enable it and ask Claude to use it. [Installation guide and download](https://github.com/hu-tianyi/tplink-poe-camera-setup#readme)
