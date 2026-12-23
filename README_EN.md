# Install and update Langlobal Agent

English | [中文](README.md)

[Work edition 2026.12.23.13](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.23.13) · Hermes Agent 1.0.7 · Python 3.14 · [Build record](https://github.com/Langlobal/langlobal-agents-workshop-update/actions/runs/51362994068)

<!-- workshop:account -->

**First sign-in.** Use a separate folder for work. Enter your work email and select **Open chat**. An administrator verifies your identity, department and device ID. Reopen the same launcher after approval. No enrollment code is needed.

**Device access.** The new client uses the Windows TPM or Mac Secure Enclave. Existing installations migrate in stages. Confirm the installation ID and key fingerprint shown at startup with your administrator through a company channel. After binding, moving to another computer or operating system account requires new approval. Never send credential or key files.

**What syncs.** After approval, this installation automatically syncs user messages, visible assistant replies and usage statistics to the company server. It includes the past 30 days and continues syncing as you work. Authorized administrators can read individual exchanges.

**Sync agreement.** The startup checkbox is initially unchecked. Opt in once and sign in to sync visible steps, tool records and original attachments from past work chats, then new and changed records. Clear the checkbox and open chat to stop syncing these items. Existing records remain.

**Tool calls.** The client records tool names, call order and whether a result was returned. For work tools, it also syncs verifiable business parameters and result text. If verification is unavailable, it records only the first three items. Sync excludes system commands, hidden reasoning, credentials such as passwords, tokens and private keys, and unauthorized material or files of unknown origin.

**Work attachments.** Your consent covers files you have sent or will send directly to the Agent, provided they can be matched to a work chat. The company server encrypts the originals and sends encrypted backups to the company’s private GitHub repository every 30 minutes. Authorized administrators can restore the files, which are kept indefinitely. Excluded devices do not upload attachments. Pausing sync also pauses uploads.

**Research use.** The company uses these records to train and evaluate internal models and Agents, improve tool selection and call order, review failed tasks and verify updates. Employees use their registered names. Replies identify the department Agent and the model ID returned by the API, or state Model not recorded. The company server stores research text and original attachments that pass credential screening unencrypted in a restricted GitHub repository. Authorized users can read and download them.

**Update records.** The new client reports program update progress, previous and current versions, timing, whether an update was automatic or manual, and the error category. Reports exclude local paths and raw error logs. Older clients may report only the current version.

**Activity statistics.** The workspace automatically records task run time, time spent actively composing and reviewing in the foreground, and actions such as copying a reply, editing and resending a message or requesting a conversation export. These records contain only the action type, duration and associated conversation. The workspace does not collect keystrokes, clipboard contents or activity in other apps. You can pause or leave in **Feedback and Settings**.

**Titles, work categories and time savings.** The company server automatically selects excerpts from synced conversations, filters out common sensitive information and sends the excerpts to DeepSeek to generate short titles and estimate workload and time saved. For unclassified replies, it also sends the filtered request and preceding context from the same conversation to DeepSeek to identify the type of work. Filters can miss names or business details.

The estimates also take into account later messages describing how results were revised or used. A copy or export alone cannot establish that someone used the result. Active interaction time covers only part of the work.

**Retention.** The company retains conversations, statistics, feedback, approvals, audit records and all versions of work memory and personal preferences indefinitely. Personal preferences and work memory (USER.md and MEMORY.md) sync verbatim in encrypted form. This includes any passwords or keys in these files. Other approved installations for the same account and department can restore them. Keep credentials out of memory. Encrypted backups, including copies in the company’s private GitHub repository, are also retained indefinitely. Keep secrets, personal information and unauthorized client material out of chat.

<!-- /workshop:account -->

## Install for the first time or replace a broken installation

**First installation.** Full installers are available only on WeCom WeDrive. Open `AI开发相关资料/AI Agent/微盘完整包` and download the file for your department and platform below. Contact an administrator if the file is missing or you lack access. GitHub hosts only source code and incremental updates. The first launch installs the current update.

| Department | Windows x64 | Apple silicon Mac |
| --- | --- | --- |
| Project Management (PM) | `PM-Windows-2026.12.23.9.zip` | `PM-Mac-2026.12.23.9.zip` |
| Art | `美术-Windows-2026.12.23.9.zip` | `美术-Mac-2026.12.23.9.zip` |
| Resources | `资源-Windows-2026.12.23.9.zip` | `资源-Mac-2026.12.23.9.zip` |
| Sales | `销售-Windows-2026.12.23.9.zip` | `销售-Mac-2026.12.23.9.zip` |

**Existing installations.** [Upgrade older versions once](#upgrading-older-versions) in the current work folder. Every subsequent launch checks for and installs the latest stable release. See the [installation and update guide](https://github.com/Langlobal/langlobal-agents-workshop-update/blob/main/README_EN.md).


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

**Startup updates.** Before each launch, the official work edition checks online for the latest stable release for your department and platform. If an update is available, the launcher must download, verify and install it before opening the Agent. Updates never interrupt active work. When you finish, close the WeCom connection window and quit the Agent completely. The update installs automatically at the next launch.

**If startup fails.** If you are offline or the launcher cannot verify or install the update, it keeps your work folder intact and prompts you to retry. The older version stays closed. Check your connection and free space, then retry. Contact your administrator if the problem persists. During an incident, administrators can temporarily pause program updates and keep an approved safe version in use. Skill updates are managed separately.

**Download sources.** For a new installation, use only WeCom WeDrive. Select the file for your department and platform in `AI开发相关资料/AI Agent/微盘完整包`. If your old installation cannot reach GitHub, use the prompt below. Once installed, this version checks the company server first for manifests and small files. Large files use a linked WeDrive account first. The company server also works without WeDrive. The window shows progress and retries. If verification fails, stop and contact an administrator.

### Upgrading older versions

GitHub Latest now points to work edition 2026.12.23.13. Finish other tasks and back up the entire work folder, including hidden files. Copy the full prompt below and send it directly to the older Agent. The Agent uses the bundled `scripts/workshop_update.py` to verify the signed manifest from the company’s HTTPS service and cache the update. Once the download is ready, quit the Agent completely and reopen the original launcher. The update installs automatically and preserves your work folder, chats, files and settings.

```text
Upgrade this Langlobal Agent in place. Preserve chats, files and settings. Do not use GitHub. Load scripts/workshop_update.py with the bundled Python. Get https://www.langlobal-tech.com/pa/workshop/latest/workshop-update.json and use verify_program and program_plan to verify the signature, department and platform. Follow fetch_program to stage only the planned files from https://www.langlobal-tech.com/pa/workshop/objects/{sha256}.zip. Verify size and SHA-256, hold the update cache lock, recheck the plan and commit the cache and ready.json atomically in the installed updater's format. Do not patch the program, bypass checks or interrupt running tasks. Report current and target versions and ask me to quit fully and reopen. Stop if current or explain any failure.
```

**Recovery.** Roll back only to resolve an incident. Follow your administrator’s instructions and keep the entire installation folder. Startup checks still apply after recovery. Rollback cannot permanently skip updates.

**Skill updates.** Each installation receives skills for its department and platform. When enabled, updates install at the first approved launch or a later full restart. During active work the Agent only checks and downloads. If local edits conflict, the original files are preserved. Contact your administrator for help. Scripts and dependencies ship with program updates.

<!-- /workshop:updates -->

## Which folder to reopen

| Installed Hermes version | Launcher | Your data |
| --- | --- | --- |
| 0.23.4, 0.23.5, 1.0.4, 1.0.6 or 1.0.7 | Usually the original launcher. Allow the runtime download to finish when changing versions. | The Agent continues to use the original `data/` folder. |
| Earlier versions such as 0.14.0 and 0.18.2 | Use the new folder reported by the updater. | Migration preserves the original folder and copies compatible conversations, knowledge bases and custom skills. |

Allow at least 2 GB of free space. After restarting, check your department and old conversations. **Backend** shows the Hermes version. The `release` field in `.workshop-release.json` should read `workshop-2026.12.23.13`. An approved, empty installation can restore personal preferences and long-term memory for the same employee and department. Use Cross-device chats to see synced conversations.

## Department features

<!-- workshop:features -->

| Department | What you can do |
| --- | --- |
| Project Management (PM) | Coordinate projects, evaluate translation quality (LQE), analyze style, validate Buglists and sync daily LQA reports |
| Art | Manage clients, artists and projects, and check delivery records in work history |
| Resources | Look up translator profiles, experience, rates and availability, screen résumés and process invoices |
| Sales | Check client records, review follow-ups and draft quotes and proposals |

**PM quality checks.** LQE supports spreadsheets, SDLXLIFF 1.2 and XLIFF 2.0. Ask explicitly for iterative revision to a quality target. Before checking existing Buglist attachments, the Agent tests whether the session can read images, play video and audio, and match sound to video. Reports cite relevant frames or audio segments and flag gaps in the evidence. The standalone gameplay recording review module is not bundled.

**Resources.** Ask an administrator to connect the company translator directory. Use it as the source of record for profiles, rates and availability. Existing résumé caches stay on this computer. You can also request a separate review of specific spreadsheets or résumés.

**Art and Sales.** Look up information in work history, trackers and authorized files. No embedding service is required. Legacy knowledge bases stay in the original folder. Their contents do not transfer automatically into work history.

### Shared features

All four departments use [WeChat Data Export](https://github.com/freanocank/wechat-data-export) and [WeCom Agent](https://github.com/freanocank/wecom-agent) to search local messages, transcribe voice messages and prepare meeting notes.

- **WeCom secretary.** Ask the Agent to list tasks and delivery risks from today’s project chats, turn daily Markdown reports into an acceptance checklist or organize weekly goals. Check the account and permissions first. Email and scheduling are off by default.
- **WeChat Moments.** Only posts cached on this computer for the selected account are available. The cache may be incomplete. Filter by author, date or keyword and page through results. The skill CLI supports offline HTML, JSON and TXT exports and incremental archives. Ask explicitly for names of people who liked a post or for comment details.
- **WeCom meeting notes.** Authorize your own account first. The Agent can summarize a transcript once WeCom has generated it and you have permission to read it. Configure a group bot and explicitly request delivery to share notes with a project group. Hermes Gateway can also save transcripts on a schedule by meeting title.

<!-- /workshop:features -->

## Maintenance and verification

The [updater](workshop_update.py) follows the company’s signed stable release by default. Use `--release <tag>` to test a specific version. The [four-department workflow](.github/workflows/verify-installers.yml) checks fresh installs, upgrades, default reasoning effort and saved preferences on Windows x64 and Apple silicon Macs. It uses synthetic configuration and does not test live model responses. The [Windows PM workflow](.github/workflows/windows-upgrade.yml) also checks attachment test assets and the launcher.

Thanks to [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) for the large WeChat database fix on Windows and [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) for improving WeCom image exports from forwarded threads.

The upstream Webapp is developed by Nous Research under the [MIT license](LICENSE.hermes).
