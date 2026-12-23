# Langlobal Agent 安装与更新

[English](README_EN.md) | 中文

[公司工作版 2026.12.23.4](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.23.4) · Hermes Agent 1.0.7 · Python 3.14 · [完整包 2026.12.22.10 构建记录](https://github.com/Langlobal/langlobal-agents-workshop-update/actions/runs/51073636687)

本次发布的是增量更新。已有用户请在原目录升级。首次安装请下载 2026.12.22.10 完整包。获批登录并完成后台下载后，完全退出并重开 Agent，即可安装更新。

先看[部门功能](#部门功能)，再按部门和系统下载下表中的完整包。已有工作目录的同事请先看[原地更新与迁移](#已经能打开-agent想升级)。

<!-- workshop:account -->

**首次登录**　请使用独立工作目录。填写工作邮箱，点「打开对话」，等管理员核实本人、部门和设备号后，重开原启动器。工作版需要审批，员工无需接入码。

**设备授权**　新版使用 Windows TPM 或 Mac 安全隔区，旧安装分批绑定。管理员审批前，请通过公司渠道核对启动页的安装号与密钥指纹。绑定后，复制目录到其他电脑或切换系统用户都需要重新申请。请勿发送凭据或密钥文件。

**同步范围**　获批后，本安装最近 30 天及新增的用户提问、助手可见回复和使用统计会自动同步到公司服务器。授权管理员可以逐条查看。

**更新记录**　新版会向公司后台报告程序更新进度、更新前后的版本、时间、自动或手动升级方式和错误类型。回执不含本机路径或原始错误日志。旧版可能只报告当前版本。

**操作统计**　工作台自动统计任务执行耗时、在前台输入和复核的交互时长，以及复制回复、编辑重发、发起会话导出等操作。这些操作记录只包含类型、时长和对应会话，不采集按键、剪贴板内容或其他应用的活动。可在「反馈与设置」中暂停或退出。

**会话标题、工作场景与节时估算**　公司服务器会自动选取已同步的会话片段，过滤常见敏感信息后发送给 DeepSeek 生成短标题，估计工作量和节省的时间。遇到未归类的回复，还会把过滤后的提问和同一会话的前文发给 DeepSeek 判断工作场景。过滤可能遗漏姓名或业务细节。

估算还会参考后续对话中对修改和采用情况的描述。复制或导出本身不能证明成果已被采用，交互时长也不能代表全部工时。

**保留时间**　对话、统计、反馈、审批、审计记录、各版本工作记忆和个人偏好均永久保留。个人偏好和工作记忆（USER.md、MEMORY.md）按原文加密同步。文件中的密码和密钥也会保存，同账号同部门的其他获批安装可恢复。请勿把凭据写入记忆。加密备份永久保留，包括手动备份到公司私有 GitHub 仓库的副本。请勿在聊天中输入密钥、私人信息或无权共享的客户资料。

<!-- /workshop:account -->

下载和更新时请保持联网。如果无法访问 GitHub，可向管理员索取上方所列版本的完整包。

## 第一次安装，或原来的程序打不开

| 部门 | Windows x64 | Apple 芯片 Mac |
| --- | --- | --- |
| 项目管理（PM） | [下载 Windows 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-pm-win32-x64-full.zip) | [下载 Mac 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-pm-darwin-arm64-full.zip) |
| 美术 | [下载 Windows 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-art-win32-x64-full.zip) | [下载 Mac 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-art-darwin-arm64-full.zip) |
| 资源 | [下载 Windows 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-resource-win32-x64-full.zip) | [下载 Mac 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-resource-darwin-arm64-full.zip) |
| 销售 | [下载 Windows 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-sales-win32-x64-full.zip) | [下载 Mac 包](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-sales-darwin-arm64-full.zip) |

<!-- workshop:setup -->

1. 支持 Windows x64 和运行 macOS 14 或更新系统的 Apple 芯片 Mac。把完整包解压到独立目录。如果电脑上有旧版，保留旧目录。单独解压新包不会自动带入旧数据。
2. Windows 双击 **Start Agent.exe**，Mac 双击 **setup.command**。旧版 Windows 只有 **start_hermes.bat** 时，先用它打开 Agent 并升级。
3. 浏览器会打开模型确认页。页面默认使用简体中文，并记住上次选择的语言。默认地址为 `https://api.deepseek.com`，模型为 DeepSeek Flash（`deepseek-flash`）。首次使用请在启动页填写 API Key。以后保留密钥栏为空即可沿用已保存的密钥。
4. 工作版请填写本人工作邮箱，点「打开对话」。管理员核实后，在原目录重新启动。待审时请核对邮箱与设备号，不要发送访问凭据。若系统拦截启动器，请让公司 IT 核验，保留系统安全设置。

**Mac 首次启动**　建议把整个安装文件夹放在个人主目录。打开访达，按 **⇧⌘H** 即可进入。例如，项目管理版可放在 `~/pm-mac`。下载、桌面、文稿、iCloud 云盘和其他云同步目录可能限制后台服务访问文件。

双击 **setup.command** 后，终端可能提示移动全新安装，或移除指定运行组件的下载隔离标记。请逐项阅读提示。**只有确认安装包来自公司正式发布渠道，且同意列出的操作时，才输入 `YES` 并按回车。** 输入其他内容会取消。启动器会先核对内置清单，只处理指定组件，不会更改系统安全设置。来源不明、校验失败或系统拦截时，请停止并联系公司 IT。

启动器不会覆盖已有目录。若已使用过这份安装，或目标位置已有同名文件夹，请先关闭企微连接并完全退出 Agent，备份后在访达中把**整个安装文件夹连同隐藏文件**移到主目录下的空闲位置。不要合并或替换已有目录。以后请双击新位置的 **setup.command**。

**推理强度默认选「高」（high）。** 点输入框里模型旁的档位即可调整。直连 DeepSeek Flash 或 V4 Pro 时可选「低」「高」「最高」。升级会保留原有设置，「中→高」表示原来选了「中」，预计按「高」执行。其他线路按供应商提供的档位显示。

完整包和增量更新均附带新版手册。安装或更新完成后，打开安装目录中的 **使用说明.html**。

<!-- /workshop:setup -->

## 打开对话、连接企微与回查历史

<!-- workshop:chat -->

**企业微信**　获批后，在启动页点「连接企微」，用本人企业微信扫码确认。已绑定的授权在本机自动复用。若本机已有未绑定的授权，请核对归属后点「使用本机授权」。可分别检查微盘和在线文档的搜索权限，过期后按企微提示续期。凭据保留在本机。

**历史回查**　在原电脑上用同一工作账号查询。个人会话只查本人的个人历史。项目请用新会话，以 `@project:项目编号` 开头，要求助手列出原话、日期和消息号。回查需要联网核实权限。旧记录归属不明或换机后可能查不到。[下载使用手册和安装说明](https://github.com/Langlobal/langlobal-agents-workshop-update/raw/refs/heads/main/docs/Langlobal-Agent-Guide.zip)

**管理日报**　账号和设备需要单独授权。获授权后，在这台电脑上新开私人对话，直接问“昨天大家用助手做了什么？”日报按北京时间汇总昨日各部门的使用情况，可在同一对话中追问。

**打开对话**　已有密钥可以留空沿用。确认后请保留当前页面，启动完成会在同一页打开对话。

**企微私聊（默认关闭）**　在启动页绑定本人 API 机器人，打开桌面对话。双击安装目录的「反馈与设置」，输入 `6`，按提示在本机输入长连接 Secret，在 5 分钟内把窗口显示的整行 `/pair …` 私发给自己的机器人完成配对。发送 `/list` 后选择 `/resume 会话ID` 接续原对话，发 `/new` 开新对话。仅支持配对者文字私聊，工作问答沿用公司同步规则。不要在聊天里发送 Secret 或分享配对码。电脑、Agent 和连接窗口需保持运行，同一机器人只能连接一个工作区。

私聊发起的任务需要确认时，请核对完整命令，按提示回复「同意 编号」或「拒绝 编号」，仅对本次操作有效。需要补充信息时，可以选择、填写答案或跳过。每题使用对应的新编号。涉及密码、密钥、编辑差异或命令未完整显示时，请回电脑处理。

<!-- /workshop:chat -->

## 已经能打开 Agent，想升级

<!-- workshop:updates -->

**自动更新**　早于 2026.12.22.4 的版本请先手动升级一次。从 2026.12.22.4 起，已获批且登录的工作目录会在启动时后台下载兼容的签名更新。支持运行中检查的客户端还会约每 15 分钟检查一次。每个版本下载完成后，Agent 会尝试发送一次系统通知。完成任务后，先关闭企微连接窗口，再退出 Agent。下次启动时安装更新，使用企微私聊的同事请重新连接。运行环境或模型配置变更仍按通知手动升级。

**自动更新设置**　管理员可在「设备与更新」用「Agent 自动更新」总开关暂停或恢复更新。在「高级设置」中，可按公司、部门或设备分别控制程序和技能。任一层暂停，对应范围就会暂停。恢复总开关后，原有设置仍保留。程序开关从 2026.12.23.1 起生效，旧客户端仍按原规则升级。新版无法联系后台时会暂缓自动安装，仍可手动升级。

**下载来源**　首次安装和从旧版升级到本版可能需要访问 GitHub。装好本版后，更新器优先从公司服务器下载清单和小文件，优先从已绑定的企业微信微盘下载大文件。未绑定微盘也可走公司服务器。窗口显示进度和重试状态，校验失败时请停止安装并联系管理员。

**手动升级**　结束其他任务，备份整个工作目录（含隐藏文件）。只升级工作专用目录。打开「手动升级提示词」（旧版为「升级提示词」），核对部门和目标版本后发送，完成后重开启动器。当前为工作版 2026.12.23.4。单独解压新包不会自动带入原目录的对话和资料。

**一键回滚**　关闭其他任务，在启动页底部点击「回滚到」并重新打开启动器。只有能核实上一版时才会提供此选项。回滚恢复升级前的启动器和界面，保留对话、文件、配置和设备授权。失败可重试，成功后无法连续回退。后续更新会跳过所有已回滚掉的版本。

**技能更新**　技能按部门和系统匹配，启用后会在首次获批启动或之后完整重启时安装，工作中只检查和下载。遇到本机改动冲突会保留原文件，请联系管理员。脚本和依赖随程序更新。

<!-- /workshop:updates -->

<details>
<summary>管理员在旧安装根目录升级到 2026.12.23.4 的命令</summary>

仅用于已支持公司下载源的内置更新器。更早的版本请使用下方旧版升级提示词。退出程序并备份，再核查部门和目标版本。两套命令分别在本机对应的系统使用，第一行只检查，第二行执行。

**Apple silicon Mac**

```bash
./hermes-runtime/python/bin/python3.14 -B scripts/workshop_update.py --root . --release workshop-2026.12.23.4 --check
./hermes-runtime/python/bin/python3.14 -B scripts/workshop_update.py --root . --release workshop-2026.12.23.4
```

**Windows x64 · PowerShell**

```powershell
.\python\python.exe -B -X utf8 .\scripts\workshop_update.py --root . --release workshop-2026.12.23.4 --check
.\python\python.exe -B -X utf8 .\scripts\workshop_update.py --root . --release workshop-2026.12.23.4
```

</details>

结束当前任务，在对话侧栏顶部点双箭头图标「手动升级提示词」，再选「填入对话框」。经典界面也可以在新对话点「填入完整提示词」。核对后发送。

![聊天页的升级入口和模型旁的「高」档位](docs/chat.png)

**旧版看不到升级入口时**，将下面整段话发给正在使用的 Agent。这条旧版升级路径会先从 [GitHub 正式版](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/latest)下载更新器。请保持联网，并在执行前核对部门和系统。

```text
请把当前的 Langlobal Agent 更新到公开更新仓的 Latest（最新发布版）。

先根据当前启动器和包内标识核对安装目录、部门和操作系统。请自动把 https://github.com/Langlobal/langlobal-agents-workshop-update/releases/latest/download/workshop_update.py 下载到临时目录，用当前包内的 Python 执行，参数为 --root "<当前安装目录>" --open。如果遇到较早的版本，让更新器下载对应的完整包并自动迁移，等它完成。

保留旧安装里的会话、知识库、自定义技能和配置。请告诉我更新结果、部门、版本和该打开的启动器位置。如果识别不到安装目录或部门，请先问我。兼容版本原地更新后，提醒我等当前任务结束再重开 Agent。迁移到新目录时，请使用新目录里的启动器。
```

## 更新完成后打开哪个目录

| 当前 Hermes 版本 | 启动位置 | 资料保留方式 |
| --- | --- | --- |
| 0.23.4、0.23.5、1.0.4、1.0.6、1.0.7 | 通常重开原目录的启动器。跨版本升级时等运行时下载完成。 | 继续使用原目录的 `data/`。 |
| 0.14.0、0.18.2 等早期版本 | 打开更新器返回的新目录。 | 保留旧目录，将兼容的会话、知识库和自定义技能复制到新目录。 |

建议至少预留 2 GB 可用空间。重启后检查部门和旧对话。右下角的「后端」显示 Hermes 版本。工作版发布号请核对安装目录 `.workshop-release.json` 内的 `release`，当前版本为 `workshop-2026.12.23.4`。同账号同部门的空白新安装经核实后可以恢复个人偏好与长期记忆，聊天列表仍在原电脑。

## 部门功能

<!-- workshop:features -->

| 部门 | 主要用途 |
| --- | --- |
| 项目管理（PM） | 项目协作、译文质量评估（LQE）、风格归纳、Buglist 校验和 LQA 日报同步 |
| 美术 | 管理客户、画师和项目，按工作历史查交付记录 |
| 资源 | 查译员档案、项目经验、费率和档期，筛选简历和处理发票 |
| 销售 | 核对客户资料、查跟进记录、拟报价和提案 |

**PM 质检**　LQE 支持表格、SDLXLIFF 1.2 和 XLIFF 2.0，按明确要求启用自动迭代达标。核对已有 Buglist 附件时，Agent 先检查当前会话能否读图、看视频、听音和对齐音画，报告会引用画面或音频片段，证据不足的条目标为待核。当前版本未集成独立的录屏跑测模块。

**资源部**　请先让管理员配置公司译员系统。查档案、费率和档期以系统记录为准。旧版简历缓存保留在本机，临时表格和简历可按需单独处理。

**美术和销售**　从工作历史、台账和获准使用的文件查资料，无需配置向量服务。旧知识库保留在原目录，内容不会自动进入工作历史。

### 四部门共用功能

四个部门都可以用[微信数据导出](https://github.com/freanocank/wechat-data-export)和[企微助手](https://github.com/freanocank/wecom-agent)查询本机消息、转写语音和整理会议纪要。

- **企微秘书**　可以说“根据今天的企微项目群整理我的待办和交付风险”，也可以用团队 Markdown 日报做验收清单或整理每周目标。请先核对账号和读取权限。默认不发邮件、不创建定时任务。
- **微信朋友圈**　只能查询所选账号在本机缓存的内容，记录可能不完整。可按作者、日期或关键词筛选并分页查看。技能命令行支持导出离线 HTML、JSON、TXT 和增量归档。需要点赞人或评论详情时请明确说明。
- **企微会议纪要**　先用本人账号授权。企微已生成逐字稿且你有读取权限时，可以整理会议纪要。配置项目群机器人后，可按明确要求把纪要发到指定群。还可以通过 Hermes Gateway 按会议标题定时保存逐字稿。

<!-- /workshop:features -->

## 维护与验收

[更新器](workshop_update.py)默认跟随公司的签名正式版。测试指定版本时使用 `--release <标签>`。[四部门验收流程](.github/workflows/verify-installers.yml)覆盖 Windows x64 和 Apple 芯片 Mac 的新装、旧版升级、默认档位和已保存设置。测试使用模拟配置，不验证在线模型回复。[Windows PM 专项验收](.github/workflows/windows-upgrade.yml)另查附件自检素材和启动器。

感谢 [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) 修复 Windows 微信大库读取问题，感谢 [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) 改进企微合并转发图片导出。

上游 Webapp 由 Nous Research 开发，使用 [MIT 许可证](LICENSE.hermes)。
