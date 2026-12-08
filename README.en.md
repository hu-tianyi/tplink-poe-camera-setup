# Set up four TP-Link PoE cameras on a new router

[Download the skill ZIP](https://raw.githubusercontent.com/hu-tianyi/tplink-poe-camera-setup/main/downloads/tplink-poe-camera-setup.zip) · [中文说明](README.md) · [Field guide](skills/tplink-poe-camera-setup/SKILL.md)

Use this skill when moving four **TP-Link TL-IPC341P-W2.8** cameras and a **STEAMEMO PoE+ switch** to a new LAN. It helps you match each wired MAC address to its IP, keep that address stable, and prove which physical camera produces each RTSP stream. Ask in English for English instructions. The printable field guide and inventory headers are in Chinese.

| Where you use the skill | How to install | How to invoke |
| --- | --- | --- |
| Claude on the web or in the desktop chat app | Upload the ZIP and enable the skill | Mention the skill by name in a chat |
| Codex | Extract the ZIP into `.agents/skills/` in your project | `$tplink-poe-camera-setup` |
| Claude Code | Extract the ZIP into `.claude/skills/` in your project | `/tplink-poe-camera-setup` |

## Claude web or desktop chat

1. Save **tplink-poe-camera-setup.zip** using the download link above. Keep it zipped for upload. GitHub’s **Code → Download ZIP** contains the entire source repository. Use the dedicated skill ZIP for this step.
2. In Claude, open **Customize → Skills → + → Create skill → Upload a skill** and choose the file. Enable **tplink-poe-camera-setup** in the list. [Claude’s import guide](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
3. Start a new chat and try this prompt.

   > Use tplink-poe-camera-setup to give me a blank four-camera inventory in English and tell me where to plug in CAM-01. The cameras are still unplugged.

   Expect four camera IDs and wiring instructions for the first camera. On site, use a computer on the camera LAN to inspect leases and view the streams. Enter camera passwords in the local player, browser, or terminal.

## Codex and Claude Code

1. Pick an installation directory. For a project installation, open the folder where you intend to run the assistant.

   | Tool | Current project | All projects for your user |
   | --- | --- | --- |
   | Codex | `.agents/skills/` | `~/.agents/skills/` |
   | Claude Code | `.claude/skills/` | `~/.claude/skills/` |

2. Create the directory if needed. Extract the ZIP into it, keeping the entire **tplink-poe-camera-setup** folder together. If you already cloned this repository, copy `skills/tplink-poe-camera-setup/` into the chosen directory. The CSV, troubleshooting notes, and preview tool are inside that folder.
3. Check the entry point. In a Codex project it is `.agents/skills/tplink-poe-camera-setup/SKILL.md`. In a Claude Code project it is `.claude/skills/tplink-poe-camera-setup/SKILL.md`. Start a new session in that project and use the prompt for your tool.

   **Codex**

   ```text
   $tplink-poe-camera-setup Walk me through finding the new LAN subnet and connecting CAM-01.
   ```

   **Claude Code**

   ```text
   /tplink-poe-camera-setup Start with CAM-01. How do I match the wired MAC label to a DHCP lease?
   ```

   Type `$` in Codex or `/` in Claude Code to find the installed skill. [Codex skills](https://developers.openai.com/codex/skills/) · [Claude Code skills](https://code.claude.com/docs/en/skills)

### Extract from a terminal

Run the commands in your target project's root. They assume the ZIP is in Downloads. The first line selects Codex. For Claude Code, set the directory to `.claude/skills`.

**macOS or Linux**

```sh
skills_dir=".agents/skills"
mkdir -p "$skills_dir"
unzip "$HOME/Downloads/tplink-poe-camera-setup.zip" -d "$skills_dir"
ls "$skills_dir/tplink-poe-camera-setup/SKILL.md"
```

**Windows PowerShell**

```powershell
$skillsDir = ".agents/skills"
New-Item -ItemType Directory -Force -Path $skillsDir | Out-Null
Expand-Archive -LiteralPath (Join-Path $HOME "Downloads/tplink-poe-camera-setup.zip") -DestinationPath $skillsDir
Test-Path (Join-Path $skillsDir "tplink-poe-camera-setup/SKILL.md")
```

The last line prints the file path on macOS/Linux or returns `True` on Windows. To update, move the old copy outside the skills directory before extracting the new one. Keep your completed site inventory separately.

## At the camera bench

1. Connect one switch **Uplink** to a **LAN** port on the router. Connect the setup computer to the other uplink or a spare router LAN port. Start with only **CAM-01** on a powered PoE port. [Wiring and setup guide](skills/tplink-poe-camera-setup/SKILL.md)
2. Make a local copy of the four-row inventory. Label both ends of the cable, match each camera’s wired MAC to a lease, and record the actual address. The recovery guide covers a camera that still has a static IP from the previous LAN. [Inventory template](skills/tplink-poe-camera-setup/assets/camera-inventory.csv) · [Address recovery](skills/tplink-poe-camera-setup/references/troubleshooting.md)
3. Open the feeds in VLC, or use the optional Python tool to check the first decoded frame. With four feeds playing simultaneously, move a numbered card in front of each lens and verify it moves in the expected window. [Preview tool instructions](skills/tplink-poe-camera-setup/references/python-preview.md)

## Import troubleshooting

| Symptom | What to check |
| --- | --- |
| Claude rejects the ZIP | The archive should open to one folder named `tplink-poe-camera-setup/`, with `SKILL.md` directly inside. Use the skill download at the top of this page. [Claude packaging format](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) |
| Claude has no upload option | Check that code execution and file creation are enabled. A team or enterprise administrator may also need to enable custom skills. [Claude settings](https://support.claude.com/en/articles/12512180-use-skills-in-claude) |
| The local skill is missing | Verify the full path above. Look for an extra folder introduced during extraction, then reopen the assistant in the project where you installed the skill. |
| The skill opens but a feed is offline | Check the PoE and link lights, computer subnet, camera lease, and local device account. Open the stream on a computer with access to the camera LAN. [Field troubleshooting](skills/tplink-poe-camera-setup/references/troubleshooting.md) |
