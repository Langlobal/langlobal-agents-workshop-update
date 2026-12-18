# Langlobal Agent 安装与更新

## 第一次安装，或原来的程序打不开

在下表选择部门，打开发布页，展开 **Assets**，下载文件名以 `-full.zip` 结尾的完整包。Windows x64 选 `win32-x64`，Apple 芯片 Mac 选 `darwin-arm64`。页面底部的 `Source code` 是源码，不能直接启动。

| 部门 | 完整安装包 | 文件名前缀 |
| --- | --- | --- |
| 项目管理 | [PM 下载页](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.18.1) | `workshop-pm-` |
| 美术、资源、销售 | [美术、资源、销售下载页](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.11.27.1) | `workshop-art-`、`workshop-resource-`、`workshop-sales-` |

解压到独立目录。Windows 建议用文件资源管理器的「全部解压」，再双击带 Langlobal 标志的 **Start Agent**，Mac 双击 **setup.command**。在浏览器里确认对话模型，默认是 DeepSeek Flash。PM 完整包已包含 Hermes 1.0.6。美术、资源、销售版首次启动后，请按下一节更新。项目配置、知识库和工作资料由获授权的同事在本机提供。

打开新会话后，左上角和欢迎区会显示 Langlobal 猫咪地球标志。新版和经典界面默认使用绿色主题。推理强度默认选「最高」（max），实际档位取决于模型。升级会保留你手动选择的推理强度。

## 已经能打开 Agent，想升级

**新版可以直接在聊天页升级。** 在新会话首页点「填入完整提示词」，或在侧栏点「升级提示词」查看全文。等手头任务结束，核对提示词后发送。输入框已有草稿时，先另开会话。

**旧版看不到入口时**，把下面整段话发给平时使用的 Agent。它会从[最新发布页](https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest)选择与你的部门和系统匹配的更新文件，核对 SHA-256 后再处理。

```text
请把当前的 Langlobal Agent 更新到公开更新仓的 Latest（最新发布版）。

先根据当前启动器和包内标识核对安装目录、部门和操作系统。请自动把 https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest/download/workshop_update.py 下载到临时目录，用当前包内的 Python 执行，参数为 --root "<当前安装目录>" --open。如果遇到较早的版本，让更新器下载对应的完整包并自动迁移，等它完成。

保留旧安装里的会话、知识库、自定义技能和配置。请告诉我更新结果、部门、版本和该打开的启动器位置。如果识别不到安装目录或部门，请先问我。兼容版本原地更新后，提醒我等当前任务结束再重开 Agent。迁移到新目录时，请使用新目录里的启动器。
```

## 更新完成后打开哪个目录

- **0.23.4、0.23.5、1.0.4 和 1.0.6 便携版**通常在原目录更新。等任务结束后关闭聊天页，再打开原启动器。会话、模型配置和工作资料在 `data/`。从 0.23.4、0.23.5 或 1.0.4 升级到 Hermes 1.0.6 时，重开启动器后还要联网下载运行时和网页端。建议预留至少 2 GB 可用空间，等更新完成再使用。Windows 上如果只有旧启动器，先打开一次，再找 **Start Agent**。
- **0.14.0、0.18.2 等早期版本**会在旧目录旁解压完整包，初次迁移约需下载 550 MB。用更新器返回的新目录启动。旧安装保留，兼容的会话、知识库和自定义技能会复制到新目录。

启动后核对部门、版本和原有会话。安装目录内的 `使用说明.html` 会随版本更新。启动页和聊天页默认使用简体中文，可以切换英文。美术和销售版可在「设置 → 工具与密钥 → Embedding」修改知识库服务地址和密钥。PM 版内置 LQA 表格校验和日报同步。校验 Buglist 时，Agent 会根据当前环境分别验证能否读图、看视频、听音和核对声画。无法核实的附件会标为待核。

本次更新同步了 [微信数据导出](https://github.com/freanocank/wechat-data-export) 和 [企微助手](https://github.com/freanocank/wecom-agent) 的共享功能。感谢 [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) 对 Windows 微信大库读取的修复，以及 [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) 对企微合并转发图片导出的贡献。

## 维护与验收

[更新器](workshop_update.py)默认读取 Latest。验收指定版本时，使用管理员提供的 `--release <标签>`。维护者可在 [Windows PM 升级验收](https://github.com/freanocank/langlobal-agents-workshop-update/actions/workflows/windows-upgrade.yml) 手动输入发布标签，检查公开基础包升级、用户配置保留、附件自检素材及启动器。

上游 Webapp 由 Nous Research 开发，使用 [MIT 许可证](LICENSE.hermes)。
