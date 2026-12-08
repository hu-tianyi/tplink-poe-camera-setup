# 四台 TP-Link PoE 相机接入新路由器

[下载技能 ZIP](https://raw.githubusercontent.com/hu-tianyi/tplink-poe-camera-setup/main/downloads/tplink-poe-camera-setup.zip) · [English guide](README.en.md) · [直接阅读现场指南](skills/tplink-poe-camera-setup/SKILL.md)

这份技能带你把四台 **TP-Link TL-IPC341P-W2.8** 接到同一台 **STEAMEMO PoE+ 交换机**，在新路由器下找出每台的 IP，并确认四路画面各自对应哪个机位。你可以在接线前先试用技能，到了现场再用真实租约和画面填写登记表。

| 你用的工具 | 拿到 ZIP 后怎么做 | 怎样开始 |
| --- | --- | --- |
| Claude 网页版或桌面版聊天 | 直接上传 ZIP 并启用 | 在聊天中用自然语言点名技能 |
| Codex | 将 ZIP 解压到项目的 `.agents/skills/` | 输入 `$tplink-poe-camera-setup` |
| Claude Code | 将 ZIP 解压到项目的 `.claude/skills/` | 输入 `/tplink-poe-camera-setup` |

## Claude 网页版或桌面版聊天

1. 用页首的**下载技能 ZIP**链接保存 `tplink-poe-camera-setup.zip`，保留压缩格式。GitHub 的 **Code → Download ZIP** 会下载整个源码仓库，Claude 上传框使用的是页首的技能包。
2. 打开 Claude 左侧的 **Customize → Skills**，选择 **+ → Create skill → Upload a skill**，选中下载的文件。[Claude 官方导入说明](https://support.claude.com/en/articles/12512180-use-skills-in-claude)
3. 在技能列表启用 **tplink-poe-camera-setup**，开一个新对话。用下面这句试一下。

   > 请用 tplink-poe-camera-setup 帮我准备四台相机的空白登记表，并告诉我 CAM-01 的网线接哪里。我还没有接相机。

   你应当看到四个机位编号和第一台的接线步骤。到现场后，在能访问相机局域网的电脑上打开路由器、VLC 或预览脚本，密码只在本地界面输入。

## Codex 与 Claude Code 本地安装

1. 打开准备调试相机的项目文件夹，按下表选择一个安装目录。目录不存在时先创建。跨项目使用时，可以选择个人目录。

   | 工具 | 当前项目 | 当前用户的所有项目 |
   | --- | --- | --- |
   | Codex | `.agents/skills/` | `~/.agents/skills/` |
   | Claude Code | `.claude/skills/` | `~/.claude/skills/` |

2. 解压页首的 ZIP，将整个 **tplink-poe-camera-setup** 文件夹放入所选目录。已经克隆仓库的用户可以直接复制仓库中的 `skills/tplink-poe-camera-setup/`。文件夹里的 `assets/`、`references/` 和 `scripts/` 要一起保留。
3. 核对项目里的入口文件应为 `.agents/skills/tplink-poe-camera-setup/SKILL.md`（Codex）或 `.claude/skills/tplink-poe-camera-setup/SKILL.md`（Claude Code）。在**同一项目**开一个新会话，分别尝试下面对应的一行。

   **Codex**

   ```text
   $tplink-poe-camera-setup 路由器换了。先带我确认新 LAN 的网段，再接 CAM-01。
   ```

   **Claude Code**

   ```text
   /tplink-poe-camera-setup 带我从 CAM-01 开始，告诉我去哪里找这台的有线 MAC 和 DHCP 租约。
   ```

   Codex 可以在输入框键入 `$` 查找技能，Claude Code 可以键入 `/` 查找命令。[Codex 技能目录](https://developers.openai.com/codex/skills/) · [Claude Code 技能目录](https://code.claude.com/docs/en/skills)

### 用终端解压

也可以在**目标项目根目录**运行以下命令。示例假定 ZIP 在 Downloads 中。第一行默认选 Codex，使用 Claude Code 时改为 `.claude/skills`。

**macOS 或 Linux**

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

最后一行在 macOS/Linux 显示入口文件，在 Windows 返回 `True`。更新已有版本时，先把旧技能文件夹移到技能目录之外备份，再解压新版。现场填写的登记表请单独保存。

## 到现场后

1. 交换机的一个 **Uplink** 接新路由器的 **LAN** 口，调试电脑接另一个 Uplink 或路由器空闲 LAN 口。先只把 **CAM-01** 接入 PoE 供电口，记录机身、网线和端口的对应关系。[完整接线与配置步骤](skills/tplink-poe-camera-setup/SKILL.md)
2. 复制四行空表到现场工作目录。按有线 MAC 确认租约，逐台登录或激活并登记地址。旧相机还在原静态网段时，按排查指南处理这一台。[四机登记表](skills/tplink-poe-camera-setup/assets/camera-inventory.csv) · [查找旧 IP 和处理地址冲突](skills/tplink-poe-camera-setup/references/troubleshooting.md)
3. 用 VLC 预览，或按说明使用随包的 Python 工具验证首帧。四路同时显示后，依次在镜头前移动写有机位编号的纸卡，确认每个动作都出现在对应窗口。[Python 预览工具说明](skills/tplink-poe-camera-setup/references/python-preview.md)

## 导入遇到问题

| 现象 | 检查方法 |
| --- | --- |
| Claude 提示 ZIP 结构错误 | 打开压缩包，第一层应只有 `tplink-poe-camera-setup/`，下一层即可看到 `SKILL.md`。重新下载页首的技能包即可。[Claude 打包格式](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills) |
| Claude 里找不到上传入口 | 查看设置中是否启用了代码执行与文件创建。团队或企业工作区还可能需要管理员开启自定义技能。[Claude 设置说明](https://support.claude.com/en/articles/12512180-use-skills-in-claude) |
| 本地找不到技能 | 核对上面的完整入口路径，尤其是解压后多出一层同名文件夹的情况。在安装技能的项目中重新打开会话。 |
| 已导入，现场还没有画面 | 导入后先核对相机供电、电脑所在网段、实际租约和设备账号，再用 VLC 或随包工具查看实时画面。[现场排查](skills/tplink-poe-camera-setup/references/troubleshooting.md) |
