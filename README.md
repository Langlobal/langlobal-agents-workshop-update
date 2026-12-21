# Langlobal Agent 安装与更新

**下载或更新前请先连接 VPN。** 更新资源从 GitHub 下载，目前没有配置镜像站。重开启动器时可能还要下载后端和网页端，请等新版对话打开后再断开 VPN。

## 第一次安装，或原来的程序打不开

按部门和系统下载完整包。四个部门的 Windows 和 Mac 版本均已内置 Hermes 1.0.7。已有安装可直接按下方步骤升级，后续更新见 [Langlobal 最新发布版](https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest)。每次更新会按需下载 Hermes 框架、网页端、技能及离线使用说明。Hermes 官方新版本经 Langlobal 适配并发布后，才会通过这个入口提供。

| 部门 | Windows x64 | Apple 芯片 Mac |
| --- | --- | --- |
| 项目管理（PM） | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-pm-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-pm-darwin-arm64-full.zip) |
| 美术 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-art-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-art-darwin-arm64-full.zip) |
| 资源 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-resource-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-resource-darwin-arm64-full.zip) |
| 销售 | [下载 Windows 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-sales-win32-x64-full.zip) | [下载 Mac 包](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.2/workshop-sales-darwin-arm64-full.zip) |

完整解压到独立目录。Windows 双击带 Langlobal 标志的 **Start Agent**，旧包可先打开 **start_hermes.bat**。Mac 双击 **setup.command**。在浏览器里确认模型，默认是 DeepSeek Flash。项目配置、知识库和工作资料由获授权的同事在本机提供。

更新后，聊天首页和侧栏会显示 Langlobal 猫咪地球标志。新安装的推理强度默认为「高」（high）。升级会保留已有设置。如果仍显示「最高」，点击模型旁的档位即可切换。

## 已经能打开 Agent，想升级

**新版可以直接在聊天页升级。** 等当前任务结束，点「新建对话」，在首页点「填入完整提示词」。也可以点侧栏的「升级提示词」查看全文，再点「填入对话框」。两种方式选一种，核对后发送。

![Langlobal 聊天页的升级入口和推理强度](docs/chat.png)

**旧版看不到入口时**，把下面整段话发给平时使用的 Agent。它会从[最新发布页](https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest)选择与你的部门和系统匹配的更新文件，核对 SHA-256 后再处理。

```text
请把当前的 Langlobal Agent 更新到公开更新仓的 Latest（最新发布版）。

先根据当前启动器和包内标识核对安装目录、部门和操作系统。请自动把 https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest/download/workshop_update.py 下载到临时目录，用当前包内的 Python 执行，参数为 --root "<当前安装目录>" --open。如果遇到较早的版本，让更新器下载对应的完整包并自动迁移，等它完成。

保留旧安装里的会话、知识库、自定义技能和配置。请告诉我更新结果、部门、版本和该打开的启动器位置。如果识别不到安装目录或部门，请先问我。兼容版本原地更新后，提醒我等当前任务结束再重开 Agent。迁移到新目录时，请使用新目录里的启动器。
```

## 更新完成后打开哪个目录

- **0.23.4、0.23.5、1.0.4、1.0.6 和 1.0.7 便携版**通常在原目录更新。等任务结束后关闭聊天页，再打开原启动器。会话、模型配置和工作资料在 `data/`。升级到 Hermes 1.0.7 时，重开启动器后还要联网下载运行时和网页端。建议预留至少 2 GB 可用空间，等更新完成再使用。Windows 上如果只有旧启动器，先打开一次，再找 **Start Agent**。
- **0.14.0、0.18.2 等早期版本**会在旧目录旁解压完整包，初次迁移约需下载 550 MB。用更新器返回的新目录启动。旧安装保留，兼容的会话、知识库和自定义技能会复制到新目录。

重开启动器后，核对部门和原有会话。右下角「后端」版本应与最新发布说明一致。安装目录内的 `使用说明.html` 会随版本更新。启动页和聊天页默认使用简体中文，可以切换英文。美术和销售版在原地升级和自动迁移时会沿用已保存的 Embedding 地址和 API Key，单独解压新包不会读取旧目录。换地址时需填写对应的 Key。可在「设置 → 工具与密钥 → Embedding」修改知识库服务地址和密钥。PM 版内置 LQA 表格校验和日报同步。校验 Buglist 时，Agent 会根据当前环境分别验证能否读图、看视频、听音和核对声画。无法核实的附件会标为待核。

本次更新同步了 [微信数据导出](https://github.com/freanocank/wechat-data-export) 和 [企微助手](https://github.com/freanocank/wecom-agent) 的共享功能。感谢 [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) 对 Windows 微信大库读取的修复，以及 [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) 对企微合并转发图片导出的贡献。

## 维护与验收

[更新器](workshop_update.py)默认读取 Latest。验收指定版本时，使用管理员提供的 `--release <标签>`。维护者可在 [Windows PM 升级验收](https://github.com/freanocank/langlobal-agents-workshop-update/actions/workflows/windows-upgrade.yml) 手动输入发布标签，检查公开基础包升级、用户配置保留、附件自检素材及启动器。

上游 Webapp 由 Nous Research 开发，使用 [MIT 许可证](LICENSE.hermes)。
