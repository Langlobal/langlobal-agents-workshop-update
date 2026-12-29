# Install and update Langlobal Agent

English | [中文](README.md)

[Work edition 2026.12.29.1](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.29.1) · Hermes Agent 1.0.7 · Python 3.14 · [Build record](https://github.com/Langlobal/langlobal-agents-workshop-update/actions/runs/52484788772)

<!-- workshop:account -->

**First sign-in.** Use a separate folder for work. Enter your work email and select **Open chat**. An administrator verifies your identity, department and device ID. Reopen the same launcher after approval. No enrollment code is needed.

**Device access.** Windows uses the TPM by default and Mac uses Secure Enclave. If Windows detects no compatible TPM at first sign-in, enter your work email and select Open chat to request compatibility access. Separate administrator approval lets this installation use a Windows software key until access is revoked. Installations bound to a TPM never switch automatically. Confirm the installation ID and fingerprint through a company channel. Never send credentials or key files.

**What syncs.** After approval, this installation automatically syncs user messages, visible assistant replies and usage statistics to the company server. It includes the past 30 days and continues syncing as you work. Authorized administrators can read individual exchanges.

**Who can see what.** On approved devices, employees can restore their own work memory for the same department and look up published material for projects they can access. Sharing a project does not grant access to a colleague’s private chats. Management reports require separate approval. Workbench administrators can read synced work conversations and manage device and project access.

**Sync agreement.** Optional sync is preselected at first setup. Updates preserve your choice. Save with sync enabled to backfill Agent data from this installation’s enrollment cutoff and sync subsequent changes. This includes DeepSeek thinking panels that remain visible in compacted conversations and can be traced to the original message on this device. Detected chat credentials are masked. Uncheck and save to stop optional sync. Existing records are retained.

**Tool calls.** The client records tool names, call order and whether a result was returned. For work tools, it also syncs verifiable business parameters and result text. If verification is unavailable, it records only the first three items. Sync excludes system commands, hidden reasoning, credentials such as passwords, tokens and private keys, and unauthorized material or files of unknown origin.

**Work attachments.** Work attachments you send or the Agent reads sync for cross-device access and cloud storage. When sync is enabled, the Agent also checks earlier messages within the authorized period for screenshots and pasted images. If the original file is missing, the only available copy may be a resized image in a local message.

**Research use.** The company uses these records to train and evaluate internal models and Agents, improve tool selection and call order, review failed tasks and verify updates. Employees use their registered names. Replies identify the department Agent and the model ID returned by the API, or state Model not recorded. The company server stores research text and original attachments that pass credential screening in plaintext in a dedicated private GitHub repository.

**Backups and access.** Research records are backed up locally and copied one way to a second private repository. Each repository has separate access controls. Only authorized users can view and download the records.

**Update records.** The new client reports program update progress, previous and current versions, timing, whether an update was automatic or manual, and the error category. Reports exclude local paths and raw error logs. Older clients may report only the current version.

**Activity statistics.** The workspace automatically records task run time, time spent actively composing and reviewing in the foreground, and actions such as copying a reply, editing and resending a message or requesting a conversation export. These records contain only the action type, duration and associated conversation. The workspace does not collect keystrokes, clipboard contents or activity in other apps. You can pause or leave in **Feedback and Settings**.

**Titles, work categories and time savings.** The company server automatically selects excerpts from synced conversations, filters out common sensitive information and sends the excerpts to DeepSeek to generate short titles and estimate workload and time saved. For unclassified replies, it also sends the filtered request and preceding context from the same conversation to DeepSeek to identify the type of work. Filters can miss names or business details.

The estimates also take into account later messages describing how results were revised or used. A copy or export alone cannot establish that someone used the result. Active interaction time covers only part of the work.

**Retention.** The company retains conversations, statistics, feedback, approvals, audit records and all versions of work memory and personal preferences indefinitely. Personal preferences and work memory (USER.md and MEMORY.md) sync verbatim in encrypted form. This includes any passwords or keys in these files. Other approved installations for the same account and department can restore them. Keep credentials out of memory. Encrypted backups, including copies in the company’s private GitHub repository, are also retained indefinitely. Keep secrets, personal information and unauthorized client material out of chat.

<!-- /workshop:account -->

## Installation and upgrades

**First installation.** Open `AI开发相关资料/AI Agent/微盘完整包` in WeCom WeDrive. Choose your department and platform below and extract the entire ZIP into a separate folder. GitHub hosts only source code and incremental updates.

| Department | Windows x64 | Apple silicon Mac |
| --- | --- | --- |
| Project Management (PM) | `PM-Windows-2026.12.23.13.zip` | `PM-Mac-2026.12.23.13.zip` |
| Art | `美术-Windows-2026.12.23.13.zip` | `美术-Mac-2026.12.23.13.zip` |
| Resources | `资源-Windows-2026.12.23.13.zip` | `资源-Mac-2026.12.23.13.zip` |
| Sales | `销售-Windows-2026.12.23.13.zip` | `销售-Mac-2026.12.23.13.zip` |

**Existing installations.** Save your work, quit Agent and its background windows, then reopen it from the original folder while online. Versions 2026.12.23.7 and later update automatically. For earlier versions, [upgrade once](#upgrading-older-versions). No reinstall is needed.


<!-- workshop:setup -->

1. Use Windows x64 or an Apple silicon Mac running macOS 14 or later. Extract the entire archive into a separate folder. Keep the old folder if you have one. Extracting a new package alone will not migrate existing data.
2. Open **Start Agent.exe** on Windows or **setup.command** on Mac. If your older Windows package only has **start_hermes.bat**, use that launcher to open the Agent and update it.
3. The model setup page opens in your browser. It starts in Simplified Chinese and remembers your language selection. The default endpoint is `https://api.deepseek.com` and the default model is DeepSeek Flash (`deepseek-flash`). Enter your API key on first use. On later launches, leave the key field blank to reuse the saved key.
4. In the work edition, enter your work email and select **Open chat**. After administrator approval, reopen the launcher in the same folder. Share only the details needed for verification, such as your work email and device ID. If the OS blocks the launcher, contact IT and leave system protections in place.

**First launch on Mac.** Keep the entire installation folder in your home folder. Press **⇧⌘H** in Finder to open it. For example, the Project Management folder can go in `~/pm-mac`. macOS may restrict background access to Downloads, Desktop, Documents, iCloud Drive and other cloud storage folders.

When you double-click **setup.command**, Terminal may ask to move a fresh installation or remove the download quarantine flag from specific runtime components. Read each action. **Type `YES` and press Return only if you have verified that the package came from an official company release channel and you agree to the listed actions.** Any other response cancels. The launcher checks the bundled manifest before proceeding. It limits quarantine changes to the listed components and leaves system security settings intact. If the source is unclear, verification fails or macOS blocks the launcher, stop and contact company IT.

The launcher will not overwrite an existing folder. If you have used this installation before or a folder with the same name already exists at the destination, close the WeCom connection and quit the Agent completely. Make a backup. In Finder, move the **entire installation folder, including hidden files**, to an unused location in your home folder. Avoid merging or replacing folders. From then on, double-click **setup.command** in the new location.

**Reasoning effort defaults to High** (`high`). Select the level next to the model in the composer to change it. Direct connections to DeepSeek Flash or V4 Pro offer Low, High and Max. Updates preserve your preferences. Med→High means you selected Medium and the provider is expected to use High. Other routes use the levels reported by the provider.

Both the full packages and incremental updates include the new handbook. Open **使用说明.html** in the installation folder after installation or update.

<!-- /workshop:setup -->

## Open chat, connect WeCom and look up past work

<!-- workshop:chat -->

**Desktop app.** After updating, open Langlobal Agent from the Windows Start menu or the Applications folder in your Mac home directory. If the shortcut is missing, reopen the original launcher. To open settings, press Ctrl + comma on Windows or ⌘ + comma on Mac.

**Large files**　Select, drag or paste attachments up to 512 MiB each. PSD and PSB files and media above the preview limit are sent as file references.

**WeCom.** Once approved, select **Connect** in the WeCom section on the startup page and scan the code with your own account. The launcher reuses a linked authorization on this computer. Only select **Use existing** if the local authorization belongs to you. Check Drive and Docs search permissions separately and renew in WeCom when prompted. Credentials stay on this computer.

**Windows sign-in after an update.** Save your work, quit Agent completely and double-click `Start Agent.exe` in the original folder. The update repairs legacy plugin paths during sign-in. If an older version requests a restart, wait for the download to finish, then quit and reopen it. Keep the original folder and settings.

**Cross-device chats.** Update both computers and sign in to the same department with the same approved account. After the first computer syncs, open **Cross-device chats**, select a conversation and click **Continue chat**. Add your question to the new draft and send it. Click a file name to download an archived attachment. Project access is checked each time.

**Look up past work.** On the original computer, sign in with the same account. Personal searches cover only your own personal sessions. For projects, start a new chat with `@project:project-id` and ask for the original text, date and message ID. Access is verified online. Older entries without verified ownership may be unavailable. [Download the one-page guide](https://github.com/Langlobal/langlobal-agents-workshop-update/raw/refs/heads/main/docs/Langlobal-Agent-Guide.zip)

**Daily management report.** If your account and computer have separate permission for this report, start a new private chat on that computer and ask in Chinese, “昨天大家用助手做了什么？” The report summarizes usage by department for the previous day in Beijing time. Ask follow-up questions in the same chat.

**Open chat.** Leave the key field blank to reuse a saved key. Keep the confirmation tab open. Chat opens in that tab when ready.

**WeCom private chat (off by default).** Link your own API bot on the startup page and open desktop chat. Open “反馈与设置” in the installation folder, choose `6`, enter the long-connection Secret locally, then send the entire `/pair …` line from the window to your bot in a private message within 5 minutes. Send `/list` and use `/resume SESSION_ID` to continue a conversation or `/new` to start another. Only text from the paired sender is accepted. The same company sync rules apply. Never send the Secret in chat or share the pairing code. Keep your computer, Agent and connection window running. A bot can connect to one workspace at a time.

For tasks started in the private chat, review the full command before replying with 同意 followed by the code to approve once, or 拒绝 followed by the code to deny. You can select options, type an answer or skip a question. Use the new code shown for each question. Handle credentials, edit reviews and commands you cannot see in full on your computer.

<!-- /workshop:chat -->

## Update an existing installation

<!-- workshop:updates -->

**Startup updates.** Open the original launcher to check and install the latest stable release. The idle gateway shuts down automatically. If work is still running or the launcher cannot confirm that the gateway is idle, finish the task and reopen the launcher. No computer restart is needed.

**Older versions.** Some versions download the update first and install it the next time you open Agent. If you already sent the upgrade prompt, you can leave it at that.

**If the update check fails.** Launchers with background retry open the installed version if the connection drops or the device cannot sign the update request. Sign-in still requires device authentication. After sign-in, Agent checks again and downloads updates in the background. Save your work and reopen Agent to install the update. If verification or installation fails, keep the installation folder and follow the retry instructions. Contact your administrator if the problem persists.

**Download sources.** For a new installation, use only WeCom WeDrive. Select the file for your department and platform in `AI开发相关资料/AI Agent/微盘完整包`. For older installations, use the WeDrive tool below. Once installed, this version checks the company server first for manifests and small files. Large files use a linked WeDrive account first. The company server also works without WeDrive. The window shows progress and retries. If verification fails, stop and contact an administrator.

### Upgrading older versions

GitHub Latest now points to work edition 2026.12.29.1. If an older installation remains on the same version after you reopen it, follow these steps once per computer.

1. Save your work, let tasks finish and close the Agent window.
2. Download the file for your system from `AI开发相关资料/AI Agent` in WeDrive. Place it beside the original launcher.
3. On Windows, double-click `2026.12.29.1-Langlobal-Update-Windows.cmd`. On Mac, open Terminal, type `bash `, drag `2026.12.29.1-Langlobal-Update-Mac.command` into Terminal and press Return.
4. Reopen the original launcher after “安装已完成” or “已是最新版”. If the connection drops, let the script retry automatically.

**Recovery.** Roll back only to resolve an incident. Follow your administrator’s instructions and keep the entire installation folder. Startup checks still apply after recovery. Rollback cannot permanently skip updates.

**Skill updates.** Each installation receives skills for its department and platform. When enabled, updates install at the first approved launch or a later full restart. During active work the Agent only checks and downloads. If local edits conflict, the original files are preserved. Contact your administrator for help. Scripts and dependencies ship with program updates.

<!-- /workshop:updates -->

## Which folder to reopen

| Installed Hermes version | Launcher | Your data |
| --- | --- | --- |
| 0.23.4, 0.23.5, 1.0.4, 1.0.6 or 1.0.7 | Usually the original launcher. Allow the runtime download to finish when changing versions. | The Agent continues to use the original `data/` folder. |
| Earlier versions such as 0.14.0 and 0.18.2 | Use the new folder reported by the updater. | Migration preserves the original folder and copies compatible conversations, knowledge bases and custom skills. |

Allow at least 2 GB of free space. After restarting, check your department and old conversations. **Backend** shows the Hermes version. The `release` field in `.workshop-release.json` should read `workshop-2026.12.29.1`. An approved, empty installation can restore personal preferences and long-term memory for the same employee and department. Use Cross-device chats to see synced conversations.

## Department features

<!-- workshop:features -->

| Department | What you can do |
| --- | --- |
| Project Management (PM) | Coordinate projects, evaluate translation quality (LQE), analyze style, validate Buglists and sync daily LQA reports |
| Art | Manage clients, artists and projects, and check delivery records in work history |
| Resources | Look up translator profiles, experience, rates and availability, screen résumés and process invoices |
| Sales | Check client records, review follow-ups and draft quotes and proposals |

**PM surveys.** In a new private chat, ask in Chinese how many responses a named project has received. Follow up in the same chat to compare feedback. The Agent checks your access and reads submitted responses only. No project ID is needed.

**PM quality checks.** Review LQA issues in batches and generate reports. LQE supports spreadsheets, SDLXLIFF 1.2 and XLIFF 2.0. Ask explicitly for iterative revision to a quality target. Before checking existing Buglist attachments, the Agent tests whether the session can read images, play video and audio, and match sound to video. Reports cite relevant frames or audio segments and flag gaps in the evidence. The standalone gameplay recording review module is not bundled.

**Resources.** Ask an administrator to connect the company translator directory. Use it as the source of record for profiles, rates and availability. Existing résumé caches stay on this computer. You can also request a separate review of specific spreadsheets or résumés.

**Art and Sales.** Look up information in work history, trackers and authorized files. No embedding service is required. Legacy knowledge bases stay in the original folder. Their contents do not transfer automatically into work history.

### Shared features

All four departments use [WeChat Data Export](https://github.com/freanocank/wechat-data-export) and [WeCom Agent](https://github.com/freanocank/wecom-agent) to search local chat history, transcribe voice messages and prepare meeting notes. WeCom office tools are also available within your account permissions.

- **WeCom secretary.** Ask the Agent to list tasks and delivery risks from today’s project chats, turn daily Markdown reports into an acceptance checklist or organize weekly goals. Check the account and permissions first. Email and scheduling are off by default.
- **WeChat Moments.** Only posts cached on this computer for the selected account are available. The cache may be incomplete. Filter by author, date or keyword and page through results. The skill CLI supports offline HTML, JSON and TXT exports and incremental archives. Ask explicitly for names of people who liked a post or for comment details.
- **WeCom meeting notes.** Authorize your own account first. The Agent can summarize a transcript once WeCom has generated it and you have permission to read it. Configure a group bot and explicitly request delivery to share notes with a project group. Hermes Gateway can also save transcripts on a schedule by meeting title.

<!-- /workshop:features -->

## Maintenance and verification

The [updater](workshop_update.py) follows the company’s signed stable release by default. Use `--release <tag>` to test a specific version. The [four-department workflow](.github/workflows/verify-installers.yml) checks fresh installs, upgrades, default reasoning effort and saved preferences on Windows x64 and Apple silicon Macs. It uses synthetic configuration and does not test live model responses. The [Windows PM workflow](.github/workflows/windows-upgrade.yml) also checks attachment test assets and the launcher.

Thanks to [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) for the large WeChat database fix on Windows and [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) for improving WeCom image exports from forwarded threads.

The upstream Webapp is developed by Nous Research under the [MIT license](LICENSE.hermes).
