# Recover an address or troubleshoot a stream

## A powered camera has no DHCP lease

1. Inspect the camera port's PoE and link lights and the uplink between the switch and the router's LAN port. For one dark port, test that camera with a known-good short cable and a free PoE port. If all four leases are missing, check the common uplink, camera VLAN and its DHCP service.
2. Inspect the computer's camera-facing adapter. On macOS, open **System Settings → Network → the Ethernet service → Details → TCP/IP**. On Windows, run `ipconfig /all` and find the corresponding Ethernet adapter. If that adapter is set to DHCP and shows `169.254.x.x`, check its path to DHCP. Wi-Fi and Ethernet can have different gateways.
3. If you cannot view the router leases or suspect an old static address, connect the computer to the same Layer 2 network as the camera. Open the local discovery mode in the TP-Link camera client and refresh its pending-device list. Some versions label it **Settings → Device List → Devices to Add**. Match the wired MAC. If a network change is needed, select only the camera being commissioned and use its local device credentials. [TP-Link client network configuration](https://smb.tp-link.com.cn/service/detail_article_4042.html)
4. If the previous static address is known but unreachable, isolate the single camera and setup computer on a powered PoE link. Before other cameras are commissioned, the existing switch can serve as this bench network with its uplink disconnected. If other devices are already in service, use a separate powered link. Record the computer adapter's current settings, assign it a different unused address in the old subnet with the correct mask and leave its gateway blank. Open the verified camera address. Set DHCP or the site's assigned static IP, restore the computer's settings and reconnect to the new LAN. Find that MAC again. This also handles cameras that arrive with the same old address.

## Choose a stable address

- **DHCP with reservations.** Set the camera to automatic addressing. Bind its wired MAC to an address permitted by the DHCP server for that VLAN. Keeping the current lease is usually simplest. Confirm the resulting address in the lease table and by opening the camera.
- **Static addressing.** Obtain four distinct addresses, the mask, gateway and any required DNS from the site administrator. Manual addresses should be outside the dynamic pool or explicitly excluded from it. Check the allocation records for the gateway, reservations and existing devices. Configure one camera at a time in its network connection settings and reopen its management page at the new IP. [TP-Link single-camera address procedure](https://security.tp-link.com.cn/service/detail_article_4063.html)
- **Temporary dynamic lease.** Use the current IP to test a view and record `Dynamic — pending reservation` as the address method. Retest with the final address when one is assigned. Record the actual method even if a camera receives the same dynamic address after reconnecting.

## The camera has an IP but the page or video fails

| Symptom | Next check |
| --- | --- |
| A lease exists but the management page times out | Confirm the wired MAC, final IP and actual management port. HTTP 80 worked on the previously tested unit. Try a wired computer on the other uplink or on the same router LAN. Check guest isolation, switch port isolation and VLAN access rules. |
| The management page asks for a password, or RTSP returns 401 | Check the local device account against the password manager entry for that camera ID. If the credential is unavailable, ask the device owner to use TP-Link's account recovery procedure. |
| The management page opens but the player times out or stays black | Check RTSP service status, port, path and decoder support. Try RTSP over TCP or the lighter `/stream2`. One tested unit produced H.265 at 2560 × 1440 and 25 fps on `/stream1`. Record the stream you actually verify. |
| Each feed works alone but four views freeze or show the wrong camera | Compare the four IPs and move the numbered cards one at a time. Use a wired setup computer and try four substreams. Switch each back to its intended stream while checking decoder load, uplink and the affected camera. |

To isolate a connectivity problem, replace `CAMERA_IP` with the device address already identified by MAC. Adjust ports to match its configuration. A successful TCP connection is one diagnostic step. Use a moving image to verify playback.

**macOS**

```sh
nc -vz -G 3 CAMERA_IP 80
nc -vz -G 3 CAMERA_IP 554
```

**Windows PowerShell**

```powershell
Test-NetConnection -ComputerName CAMERA_IP -Port 80
Test-NetConnection -ComputerName CAMERA_IP -Port 554
```
