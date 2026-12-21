# Langlobal Agent 安装与更新

[English](README_EN.md) | 中文

[工作版试点 2026.12.22.1](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.22.1) · Hermes Agent 1.0.7 · [四部门构建记录](https://github.com/freanocank/langlobal-agents-workshop-update/actions/runs/50882654880) · [公开稳定版 .4](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.21.4)

**公司试点员工**请用下表的 2026.12.22.1 完整包。先确认部门和系统。旧电脑请先看[原地更新与迁移](#已经能打开-agent想升级)。本页下方保留公开稳定版 .4 的说明。

**首次登录**　请使用独立工作目录。填写工作邮箱，点「打开对话」，等管理员核实本人、部门和设备号后，重开原启动器。工作版需要审批，员工无需接入码。

**同步范围**　获批后，本安装最近 30 天和新增的用户提问、助手可见回复及使用统计会自动同步到公司服务器。授权管理员可逐条查看，滚动保留 30 天。个人偏好和工作记忆按员工账号与部门加密同步。聊天框内请勿输入密码、私人信息或无权共享的客户资料。

下载或更新前先连接 VPN。等新版对话页打开后再断开，重启时可能还要从 GitHub 下载运行时和网页文件。

## 第一次安装，或原来的程序打不开

| 部门 | Windows x64 | Apple 芯片 Mac |
| --- | --- | --- |
| 项目管理（PM） | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-pm-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-pm-darwin-arm64-full.zip) |
| 美术 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-art-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-art-darwin-arm64-full.zip) |
| 资源 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-resource-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-resource-darwin-arm64-full.zip) |
| 销售 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-sales-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-sales-darwin-arm64-full.zip) |

1. 把完整包解压到独立目录。如果电脑上有旧版，保留旧目录。单独解压新包不会自动带入旧数据。
2. Windows 双击 **Start Agent.exe**，Mac 双击 **setup.command**。旧版 Windows 只有 **start_hermes.bat** 时，先用它打开 Agent 并升级。
3. 浏览器会打开模型确认页。默认地址为 `https://api.deepseek.com`，模型为 DeepSeek Flash（`deepseek-flash`）。首次使用请在启动页填写 API Key。以后保留密钥栏为空即可沿用已保存的密钥。
4. 工作版请填写本人工作邮箱，点「打开对话」。管理员核实后，在原目录重新启动。待审时请核对邮箱与设备号，不要发送访问凭据。若系统拦截启动器，请让公司 IT 核验，保留系统安全设置。

**推理强度默认选「高」（high）。** 升级会保留原有档位、关闭思考和分模型设置。若仍显示「最高」，点输入框中模型旁的档位即可切换。可选档位取决于模型。

完整包和增量更新均附带新版手册。安装或更新完成后，打开安装目录中的 **使用说明.html**。

## 已经能打开 Agent，想升级

**从旧版升级到工作版 2026.12.22.1**　结束任务并完整备份旧目录，保留隐藏文件。请管理员在原安装目录使用自带更新器指定 `--release workshop-2026.12.22.1`。不要直接发送默认升级提示词。它跟随 GitHub Latest，本次发布时仍指向 .4。全新解压不会自动迁移原目录的对话和工作资料。

**后续技能更新**　四部门均按部门、系统和分组领取签名技能。工作时下载，完整重启时安装。程序、脚本和依赖仍随程序发布更新。

<details>
<summary>管理员在旧安装根目录升级到 2026.12.22.1 的命令</summary>

仅用于已有内置更新器的版本。退出程序并备份，再核查部门和目标版本。两套命令分别在本机对应的系统使用，第一行只检查，第二行执行。

**Apple silicon Mac**

```bash
./hermes-runtime/python/bin/python3.14 -B scripts/workshop_update.py --root . --release workshop-2026.12.22.1 --check
./hermes-runtime/python/bin/python3.14 -B scripts/workshop_update.py --root . --release workshop-2026.12.22.1
```

**Windows x64 · PowerShell**

```powershell
.\python\python.exe -B -X utf8 .\scripts\workshop_update.py --root . --release workshop-2026.12.22.1 --check
.\python\python.exe -B -X utf8 .\scripts\workshop_update.py --root . --release workshop-2026.12.22.1
```

</details>

<details>
<summary>公开稳定版 .4 的下载与旧版可选接入说明（仅供仍在使用该版本的同事）</summary>

以下入口只用于公开稳定版。请勿用它们把公司工作版降回 .4。

[Workshop 2026.12.21.4](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.21.4) · Hermes 1.0.7 · [四部门安装与升级验收](https://github.com/freanocank/langlobal-agents-workshop-update/actions/runs/50763534979)

**接入公司工作区（可选）**　请使用工作专用安装。升级后完全退出并重新启动，在模型确认页展开「接入公司工作区」，输入一次性接入码并确认。接入后，所有新对话的用户发言和助手回复正文（包括普通问答）及使用统计都会自动同步到公司服务器，管理员可阅读，滚动保留 30 天。补录最近 30 天需另行勾选。留空可继续本机使用。安装目录中的「反馈与设置」可暂停或退出。请勿输入密码或无权分享的资料。

| 部门 | Windows x64 | Apple 芯片 Mac |
| --- | --- | --- |
| 项目管理（PM） | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-pm-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-pm-darwin-arm64-full.zip) |
| 美术 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-art-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-art-darwin-arm64-full.zip) |
| 资源 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-resource-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-resource-darwin-arm64-full.zip) |
| 销售 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-sales-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-sales-darwin-arm64-full.zip) |

等当前任务结束后，点击「新建对话」和「填入完整提示词」。也可以在侧栏点击「升级提示词」查看全文，再选「填入对话框」。检查内容后发送。

![聊天页的升级入口和模型旁的「高」档位](docs/chat.png)

**旧版看不到升级入口时**，将下面整段话发给正在使用的 Agent。更新器会从[最新正式版](https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest)选择部门和平台匹配的文件，下载后校验 SHA-256。

```text
请把当前的 Langlobal Agent 更新到公开更新仓的 Latest（最新发布版）。

先根据当前启动器和包内标识核对安装目录、部门和操作系统。请自动把 https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest/download/workshop_update.py 下载到临时目录，用当前包内的 Python 执行，参数为 --root "<当前安装目录>" --open。如果遇到较早的版本，让更新器下载对应的完整包并自动迁移，等它完成。

保留旧安装里的会话、知识库、自定义技能和配置。请告诉我更新结果、部门、版本和该打开的启动器位置。如果识别不到安装目录或部门，请先问我。兼容版本原地更新后，提醒我等当前任务结束再重开 Agent。迁移到新目录时，请使用新目录里的启动器。
```

</details>

## 更新完成后打开哪个目录

| 当前版本 | 启动位置 | 资料保留方式 |
| --- | --- | --- |
| 0.23.4、0.23.5、1.0.4、1.0.6、1.0.7 | 通常重开原目录的启动器。跨版本升级时等运行时下载完成。 | 继续使用原目录的 `data/`。 |
| 0.14.0、0.18.2 等早期版本 | 打开更新器返回的新目录。 | 保留旧目录，将兼容的会话、知识库和自定义技能复制到新目录。 |

建议至少预留 2 GB 可用空间。重启后检查部门和旧对话。右下角的「后端」显示 Hermes 版本。工作版发布号请核对安装目录 `.workshop-release.json` 内的 `release`，试点版本为 `workshop-2026.12.22.1`。同账号同部门的空白新安装经核实后可以恢复个人偏好与长期记忆，聊天列表仍在原电脑。

## 部门功能

- **项目管理（PM）** 提供项目协作、译文质量评估（LQE）、风格归纳、Buglist 校验和 LQA 日报同步。核对已有 Buglist 附件时，Agent 先检查能否读图、看视频、听音和对齐音画。证据不足的条目会标为待核。当前版本未集成独立的录屏跑测模块。
- **美术和销售** 可在「设置 → 工具与密钥 → Embedding」中修改知识库服务地址和密钥。原地更新及自动迁移会保留已保存的地址和密钥。换地址时请提供对应的密钥。
- **资源** 支持招聘筛选、开票、费率统计和谈价记录检索。
- **四个部门** 共用[微信数据导出](https://github.com/freanocank/wechat-data-export)和[企微助手](https://github.com/freanocank/wecom-agent)。

## 维护与验收

[更新器](workshop_update.py)默认跟随 Latest。测试指定版本时使用 `--release <标签>`。[四部门验收流程](.github/workflows/verify-installers.yml)覆盖 Windows x64 和 Apple 芯片 Mac 的新装、旧版升级、默认档位和已保存设置。测试使用模拟配置，不验证在线模型回复。[Windows PM 专项验收](.github/workflows/windows-upgrade.yml)另查附件自检素材和启动器。

感谢 [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) 修复 Windows 微信大库读取问题，感谢 [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) 改进企微合并转发图片导出。

上游 Webapp 由 Nous Research 开发，使用 [MIT 许可证](LICENSE.hermes)。
