# Install and update Langlobal Agent

English | [中文](README.md)

[Work edition pilot 2026.12.22.1](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.22.1) · Hermes Agent 1.0.7 · [Four-department build](https://github.com/freanocank/langlobal-agents-workshop-update/actions/runs/50882654880) · [Public stable release .4](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.21.4)

**Employees in the company pilot** should use the 2026.12.22.1 packages below. Check your department and platform first. If you already have an installation, read [update and migration](#update-an-existing-installation) before starting. The .4 public stable instructions are available separately below.

**First sign-in.** Use a separate folder for work. Enter your work email and select **Open chat**. An administrator verifies your identity, department and device ID. Reopen the same launcher after approval. No enrollment code is needed.

**What syncs.** After approval, this installation automatically syncs the past 30 days of user messages, visible assistant replies and usage statistics to the company server. New messages sync as you work. Authorized administrators can read individual conversations for 30 days. Preferences and work memory sync in encrypted form by employee account and department. Keep passwords, personal information and unauthorized client material out of chat.

Connect to the VPN before downloading or updating. Stay connected until the new chat page opens. The launcher may still need runtime and web files from GitHub after a restart.

## Install for the first time or replace a broken installation

| Department | Windows x64 | Apple silicon Mac |
| --- | --- | --- |
| Project Management (PM) | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-pm-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-pm-darwin-arm64-full.zip) |
| Art | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-art-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-art-darwin-arm64-full.zip) |
| Resources | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-resource-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-resource-darwin-arm64-full.zip) |
| Sales | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-sales-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.22.1/workshop-sales-darwin-arm64-full.zip) |

1. Extract the entire archive into a separate folder. Keep the old folder if you have one. Extracting a new package alone will not migrate existing data.
2. Open **Start Agent.exe** on Windows or **setup.command** on Mac. If your older Windows package only has **start_hermes.bat**, use that launcher to open the Agent and update it.
3. The model setup page opens in your browser. The default endpoint is `https://api.deepseek.com` and the default model is DeepSeek Flash (`deepseek-flash`). Enter your API key on first use. On later launches, leave the key field blank to reuse the saved key.
4. In the work edition, enter your work email and select **Open chat**. After administrator approval, reopen the launcher in the same folder. Share only the details needed for verification, such as your work email and device ID. If the OS blocks the launcher, contact IT and leave system protections in place.

**Reasoning effort defaults to High** (`high`). Updates preserve a saved effort level, disabled thinking and per-model preferences. If you still see Max, select the level next to the model in the composer to change it. Available levels depend on the model.

Both the full packages and incremental updates include the new handbook. Open **使用说明.html** in the installation folder after installation or update.

## Update an existing installation

**Moving to the 2026.12.22.1 work edition.** Finish active tasks and back up the entire old folder, including hidden files. Ask your administrator to run the bundled updater in the original installation with `--release workshop-2026.12.22.1`. The default update prompt follows GitHub Latest, which still points to .4 at this release. Extracting a new ZIP alone leaves old conversations and work files in the original folder.

**Skill updates.** All four departments receive signed updates by department, platform and rollout group. Downloads can run in the background. Changes take effect at the next full restart. Application releases handle scripts and dependencies.

<details>
<summary>Administrator commands to upgrade an existing installation to 2026.12.22.1</summary>

For versions that already include the updater. Exit the application, back up the full folder and verify the department and target. Run the pair for your platform from the old installation directory. The first line checks the update and the second applies it.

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
<summary>Public stable .4 downloads and its optional enrollment process (for existing stable users)</summary>

These controls target the public stable channel. Do not use them to downgrade a work installation to .4.

[Workshop 2026.12.21.4](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.21.4) · Hermes 1.0.7 · [Installation and upgrade tests](https://github.com/freanocank/langlobal-agents-workshop-update/actions/runs/50763534979)

**Optional company workspace.** Use a work-only installation. After updating, quit the Agent completely and relaunch it. On the model setup page, expand “Join company workspace”, enter a single-use code and confirm. The company server receives all new user and assistant message text, including ordinary chat, and usage statistics. Administrators can read this data for 30 days. Importing the past 30 days requires a separate selection. Leave the form blank to keep using the Agent locally. Use “反馈与设置” in the installation folder to pause or leave. Keep passwords and unauthorized material out of chats.

| Department | Windows x64 | Apple silicon Mac |
| --- | --- | --- |
| Project management (PM) | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-pm-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-pm-darwin-arm64-full.zip) |
| Art | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-art-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-art-darwin-arm64-full.zip) |
| Resource | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-resource-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-resource-darwin-arm64-full.zip) |
| Sales | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-sales-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-sales-darwin-arm64-full.zip) |

Finish active tasks, choose **New chat**, then **Insert full prompt**. You can also open **Update prompt** from the sidebar and select **Insert into chat**. Review the message before sending it.

![Update controls and High reasoning effort next to the model](docs/chat-en.png)

**If the update controls are missing**, send the following message to your current Agent. The updater selects files for your department and platform from the [latest stable release](https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest) and verifies their SHA-256 checksums.

```text
Update this Langlobal Agent to the latest public release.

Check the launcher and package metadata for the installation directory, department and operating system. Ask me first if the directory or department is unclear. Download https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest/download/workshop_update.py to a temporary directory and run it with the bundled Python using --root "<current installation directory>" --open. For older versions, let the updater download the matching full package and finish migration.

Preserve conversations, knowledge bases, custom skills and settings. Report the outcome, department, version and launcher path. For an in-place update, remind me to finish active tasks before reopening the Agent. After migration, use the launcher in the new directory.
```

</details>

## Which folder to reopen

| Installed version | Launcher | Your data |
| --- | --- | --- |
| 0.23.4, 0.23.5, 1.0.4, 1.0.6 or 1.0.7 | Usually the original launcher. Allow the runtime download to finish when changing versions. | The Agent continues to use the original `data/` folder. |
| Earlier versions such as 0.14.0 and 0.18.2 | Use the new folder reported by the updater. | Migration preserves the original folder and copies compatible conversations, knowledge bases and custom skills. |

Allow at least 2 GB of free space. After restarting, check your department and old conversations. **Backend** shows the Hermes version. The `release` field in `.workshop-release.json` should read `workshop-2026.12.22.1` for this pilot. An approved, empty installation can restore personal preferences and long-term memory for the same employee and department. Old conversations stay on the original computer.

## Department features

- **Project management (PM)** covers project coordination, translation quality evaluation (LQE), style analysis, Buglist validation and daily LQA reporting. Before verifying an existing Buglist attachment, PM checks access to images, video, audio and synchronized playback. Missing evidence goes to review. The standalone gameplay recording review module is not bundled.
- **Art and Sales** can change the knowledge base endpoint and key under **Settings → Tools & Keys → Embedding**. In-place upgrades and automatic migration preserve both. Supply the corresponding key when changing endpoints.
- **Resource** supports recruitment screening, invoicing, rate analysis and negotiation history searches.
- **All departments** share [WeChat Data Export](https://github.com/freanocank/wechat-data-export) and [WeCom Agent](https://github.com/freanocank/wecom-agent).

## Maintenance and verification

The [updater](workshop_update.py) follows Latest by default. Use `--release <tag>` to test a specific version. The [four-department workflow](.github/workflows/verify-installers.yml) checks fresh installs, upgrades, default reasoning effort and saved preferences on Windows x64 and Apple silicon Macs. It uses synthetic configuration and does not test live model responses. The [Windows PM workflow](.github/workflows/windows-upgrade.yml) also checks attachment test assets and the launcher.

Thanks to [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) for the large WeChat database fix on Windows and [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) for improving WeCom image exports from forwarded threads.

The upstream Webapp is developed by Nous Research under the [MIT license](LICENSE.hermes).
