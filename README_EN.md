# Install and update Langlobal Agent

English | [中文](README.md)

[Work edition 2026.12.23.4](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.23.4) · Hermes Agent 1.0.7 · Python 3.14 · [Full installer build for 2026.12.22.10](https://github.com/Langlobal/langlobal-agents-workshop-update/actions/runs/51073636687)

This release is an incremental update. Keep your current work folder when upgrading. For a new installation, download the 2026.12.22.10 package. After approval and sign-in, let the update download in the background, then quit the Agent completely and reopen it to install the update.

Check the [department features](#department-features), then choose your department and platform below. For an existing work folder, see [updating in place](#update-an-existing-installation).

<!-- workshop:account -->

**First sign-in.** Use a separate folder for work. Enter your work email and select **Open chat**. An administrator verifies your identity, department and device ID. Reopen the same launcher after approval. No enrollment code is needed.

**Device access.** The new client uses the Windows TPM or Mac Secure Enclave. Existing installations migrate in stages. Confirm the installation ID and key fingerprint shown at startup with your administrator through a company channel. After binding, moving to another computer or operating system account requires new approval. Never send credential or key files.

**What syncs.** After approval, this installation automatically syncs user messages, visible assistant replies and usage statistics to the company server. It includes the past 30 days and continues syncing as you work. Authorized administrators can read individual exchanges.

**Update records.** The new client reports program update progress, previous and current versions, timing, whether an update was automatic or manual, and the error category. Reports exclude local paths and raw error logs. Older clients may report only the current version.

**Activity statistics.** The workspace automatically records task run time, time spent actively composing and reviewing in the foreground, and actions such as copying a reply, editing and resending a message or requesting a conversation export. These records contain only the action type, duration and associated conversation. The workspace does not collect keystrokes, clipboard contents or activity in other apps. You can pause or leave in **Feedback and Settings**.

**Titles, work categories and time savings.** The company server automatically selects excerpts from synced conversations, filters out common sensitive information and sends the excerpts to DeepSeek to generate short titles and estimate workload and time saved. For unclassified replies, it also sends the filtered request and preceding context from the same conversation to DeepSeek to identify the type of work. Filters can miss names or business details.

The estimates also take into account later messages describing how results were revised or used. A copy or export alone cannot establish that someone used the result. Active interaction time covers only part of the work.

**Retention.** The company retains conversations, statistics, feedback, approvals, audit records and all versions of work memory and personal preferences indefinitely. Personal preferences and work memory (USER.md and MEMORY.md) sync verbatim in encrypted form. This includes any passwords or keys in these files. Other approved installations for the same account and department can restore them. Keep credentials out of memory. Encrypted backups, including manual copies in the company’s private GitHub repository, are also retained indefinitely. Keep secrets, personal information and unauthorized client material out of chat.

<!-- /workshop:account -->

Stay online during downloads and updates. If you cannot reach GitHub, ask an administrator for the full installer listed above.

## Install for the first time or replace a broken installation

| Department | Windows x64 | Apple silicon Mac |
| --- | --- | --- |
| Project Management (PM) | [Download for Windows](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-pm-win32-x64-full.zip) | [Download for Mac](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-pm-darwin-arm64-full.zip) |
| Art | [Download for Windows](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-art-win32-x64-full.zip) | [Download for Mac](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-art-darwin-arm64-full.zip) |
| Resources | [Download for Windows](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-resource-win32-x64-full.zip) | [Download for Mac](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-resource-darwin-arm64-full.zip) |
| Sales | [Download for Windows](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-sales-win32-x64-full.zip) | [Download for Mac](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.10/workshop-sales-darwin-arm64-full.zip) |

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

**Look up past work.** On the original computer, sign in with the same account. Personal searches cover only your own personal sessions. For projects, start a new chat with `@project:project-id` and ask for the original text, date and message ID. Access is verified online. Older entries with uncertain ownership and history on another computer may be unavailable. [Download the installation and user guides](https://github.com/Langlobal/langlobal-agents-workshop-update/raw/refs/heads/main/docs/Langlobal-Agent-Guide.zip)

**Daily management report.** If your account and computer have separate permission for this report, start a new private chat on that computer and ask in Chinese, “昨天大家用助手做了什么？” The report summarizes usage by department for the previous day in Beijing time. Ask follow-up questions in the same chat.

**Open chat.** Leave the key field blank to reuse a saved key. Keep the confirmation tab open. Chat opens in that tab when ready.

**WeCom private chat (off by default).** Link your own API bot on the startup page and open desktop chat. Open “反馈与设置” in the installation folder, choose `6`, enter the long-connection Secret locally, then send the entire `/pair …` line from the window to your bot in a private message within 5 minutes. Send `/list` and use `/resume SESSION_ID` to continue a conversation or `/new` to start another. Only text from the paired sender is accepted. The same company sync rules apply. Never send the Secret in chat or share the pairing code. Keep your computer, Agent and connection window running. A bot can connect to one workspace at a time.

For tasks started in the private chat, review the full command before replying with 同意 followed by the code to approve once, or 拒绝 followed by the code to deny. You can select options, type an answer or skip a question. Use the new code shown for each question. Handle credentials, edit reviews and commands you cannot see in full on your computer.

<!-- /workshop:chat -->

## Update an existing installation

<!-- workshop:updates -->

**Automatic updates.** Upgrade versions before 2026.12.22.4 manually once. Starting with 2026.12.22.4, approved, signed-in installations download compatible signed updates in the background at startup. Clients with background checks also look for updates about every 15 minutes while running. The Agent requests one system notification per downloaded version. Finish your work, close the WeCom connection window if open, then quit the Agent. Updates install at the next launch. Reconnect WeCom if you use private chat. Follow manual upgrade instructions for runtime or model configuration changes.

**Update settings.** Administrators can pause or resume automatic updates in **Devices and updates**. Under **Advanced settings**, they can control program and skill updates separately for the company, each department and individual devices. A pause at any level applies to its entire scope. Resuming the main switch preserves these settings. Program controls take effect starting with 2026.12.23.1. Older clients still follow their previous rules. If the new client cannot reach the company service, it defers automatic installation. Manual upgrades remain available.

**Download sources.** Initial installation and upgrades from earlier versions may require access to GitHub. Once installed, this version checks the company server first for manifests and small files. Large files use a linked WeDrive account first. The company server also works without WeDrive. The window shows progress and retries. If verification fails, stop and contact an administrator.

**Manual upgrade.** Finish active tasks and back up the entire folder, including hidden files. Upgrade dedicated work folders only. Open **Manual update prompt** (**Update prompt** on older versions), verify the department and target release, send the prompt, then reopen the launcher when the update finishes. GitHub Latest now points to work edition 2026.12.23.4. Extracting a fresh copy does not migrate local conversations or files.

**One-click rollback.** Close other tasks, choose **Restore** at the bottom of the startup page and reopen the launcher. This option appears when the previous installation can be verified. It restores the previous launcher and interface while keeping your chats, files, settings and device access. You can retry a failed restore. After a successful restore, you cannot roll back again until you upgrade. Future updates skip all releases you rolled back from.

**Skill updates.** Each installation receives skills for its department and platform. When enabled, updates install at the first approved launch or a later full restart. During active work the Agent only checks and downloads. If local edits conflict, the original files are preserved. Contact your administrator for help. Scripts and dependencies ship with program updates.

<!-- /workshop:updates -->

<details>
<summary>Administrator commands to upgrade an existing installation to 2026.12.23.4</summary>

Use these commands only if the built-in updater supports the company download service. For earlier versions, use the legacy upgrade prompt below. Exit the application, back up the full folder and verify the department and target. Run the pair for your platform from the old installation directory. The first line checks the update and the second applies it.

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

Finish active tasks, select the double-arrow icon at the top of the chat sidebar and choose **Insert into chat**. In the classic interface, choose **Insert full prompt** in a new chat. Review the message before sending it.

![Update controls and High reasoning effort next to the model](docs/chat-en.png)

**If the update controls are missing**, send the following message to your current Agent. This older upgrade route first downloads the updater from the [latest GitHub release](https://github.com/Langlobal/langlobal-agents-workshop-update/releases/latest). Stay online and check the department and platform before proceeding.

```text
Update this Langlobal Agent to the latest public release.

Check the launcher and package metadata for the installation directory, department and operating system. Ask me first if the directory or department is unclear. Download https://github.com/Langlobal/langlobal-agents-workshop-update/releases/latest/download/workshop_update.py to a temporary directory and run it with the bundled Python using --root "<current installation directory>" --open. For older versions, let the updater download the matching full package and finish migration.

Preserve conversations, knowledge bases, custom skills and settings. Report the outcome, department, version and launcher path. For an in-place update, remind me to finish active tasks before reopening the Agent. After migration, use the launcher in the new directory.
```

## Which folder to reopen

| Installed Hermes version | Launcher | Your data |
| --- | --- | --- |
| 0.23.4, 0.23.5, 1.0.4, 1.0.6 or 1.0.7 | Usually the original launcher. Allow the runtime download to finish when changing versions. | The Agent continues to use the original `data/` folder. |
| Earlier versions such as 0.14.0 and 0.18.2 | Use the new folder reported by the updater. | Migration preserves the original folder and copies compatible conversations, knowledge bases and custom skills. |

Allow at least 2 GB of free space. After restarting, check your department and old conversations. **Backend** shows the Hermes version. The `release` field in `.workshop-release.json` should read `workshop-2026.12.23.4`. An approved, empty installation can restore personal preferences and long-term memory for the same employee and department. Old conversations stay on the original computer.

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
