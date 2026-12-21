# Install and update Langlobal Agent

English | [中文](README.md)

[Workshop 2026.12.21.4](https://github.com/freanocank/langlobal-agents-workshop-update/releases/tag/workshop-2026.12.21.4) · Hermes 1.0.7 · [Installation and upgrade tests](https://github.com/freanocank/langlobal-agents-workshop-update/actions/runs/50763534979)

**Already installed?** [Update your existing installation](#update-an-existing-installation) to keep your conversations and work files. For a new installation, choose your department below.

**Optional company workspace.** Use a work-only installation. After updating, quit the Agent completely and relaunch it. On the model setup page, expand “Join company workspace”, enter a single-use code and confirm. The company server receives all new user and assistant message text, including ordinary chat, and usage statistics. Administrators can read this data for 30 days. Importing the past 30 days requires a separate selection. Leave the form blank to keep using the Agent locally. Use “反馈与设置” in the installation folder to pause or leave. Keep passwords and unauthorized material out of chats.

Connect to the VPN before downloading or updating. Stay connected until the new chat page opens. The launcher may still need runtime and web files from GitHub after a restart.

## Install for the first time or replace a broken installation

| Department | Windows x64 | Apple silicon Mac |
| --- | --- | --- |
| Project management (PM) | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-pm-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-pm-darwin-arm64-full.zip) |
| Art | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-art-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-art-darwin-arm64-full.zip) |
| Resource | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-resource-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-resource-darwin-arm64-full.zip) |
| Sales | [Download for Windows](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-sales-win32-x64-full.zip) | [Download for Mac](https://github.com/freanocank/langlobal-agents-workshop-update/releases/download/workshop-2026.12.21.4/workshop-sales-darwin-arm64-full.zip) |

1. Extract the entire archive into a separate folder. Keep the old folder if you have one. Extracting a new package alone will not migrate existing data.
2. Open **Start Agent.exe** on Windows or **setup.command** on Mac. If your older Windows package only has **start_hermes.bat**, use that launcher to open the Agent and update it.
3. The model setup page opens in your browser. The default endpoint is `https://api.deepseek.com` and the default model is DeepSeek Flash (`deepseek-flash`). Enter your API key on first use. On later launches, leave the key field blank to reuse the saved key.
4. Confirm to open chat. The setup page starts in Simplified Chinese. Switch to English at the top right. Ask an authorized colleague for any project settings, knowledge bases or work files you need locally.

**Reasoning effort defaults to High** (`high`). Updates preserve a saved effort level, disabled thinking and per-model preferences. If you still see Max, select the level next to the model in the composer to change it. Available levels depend on the model.

## Update an existing installation

Finish active tasks, choose **New chat**, then **Insert full prompt**. You can also open **Update prompt** from the sidebar and select **Insert into chat**. Review the message before sending it.

![Update controls and High reasoning effort next to the model](docs/chat-en.png)

**If the update controls are missing**, send the following message to your current Agent. The updater selects files for your department and platform from the [latest stable release](https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest) and verifies their SHA-256 checksums.

```text
Update this Langlobal Agent to the latest public release.

Check the launcher and package metadata for the installation directory, department and operating system. Ask me first if the directory or department is unclear. Download https://github.com/freanocank/langlobal-agents-workshop-update/releases/latest/download/workshop_update.py to a temporary directory and run it with the bundled Python using --root "<current installation directory>" --open. For older versions, let the updater download the matching full package and finish migration.

Preserve conversations, knowledge bases, custom skills and settings. Report the outcome, department, version and launcher path. For an in-place update, remind me to finish active tasks before reopening the Agent. After migration, use the launcher in the new directory.
```

## Which folder to reopen

| Installed version | Launcher | Your data |
| --- | --- | --- |
| 0.23.4, 0.23.5, 1.0.4, 1.0.6 or 1.0.7 | Usually the original launcher. Allow the runtime download to finish when changing versions. | The Agent continues to use the original `data/` folder. |
| Earlier versions such as 0.14.0 and 0.18.2 | Use the new folder reported by the updater. | Migration preserves the original folder and copies compatible conversations, knowledge bases and custom skills. |

Allow at least 2 GB of free space. An older installation may need a full download of about 550 MB. After restarting, check the department, your previous conversations and the **Backend** version at the bottom right. The updater also refreshes the local guide, `使用说明.html`.

## Department features

- **Project management (PM)** covers project coordination, translation quality evaluation (LQE), style analysis, Buglist validation and daily LQA reporting. Before verifying an existing Buglist attachment, PM checks access to images, video, audio and synchronized playback. Missing evidence goes to review. The standalone gameplay recording review module is not bundled.
- **Art and Sales** can change the knowledge base endpoint and key under **Settings → Tools & Keys → Embedding**. In-place upgrades and automatic migration preserve both. Supply the corresponding key when changing endpoints.
- **Resource** supports recruitment screening, invoicing, rate analysis and negotiation history searches.
- **All departments** share [WeChat Data Export](https://github.com/freanocank/wechat-data-export) and [WeCom Agent](https://github.com/freanocank/wecom-agent).

## Maintenance and verification

The [updater](workshop_update.py) follows Latest by default. Use `--release <tag>` to test a specific version. The [four-department workflow](.github/workflows/verify-installers.yml) checks fresh installs, upgrades, default reasoning effort and saved preferences on Windows x64 and Apple silicon Macs. It uses synthetic configuration and does not test live model responses. The [Windows PM workflow](.github/workflows/windows-upgrade.yml) also checks attachment test assets and the launcher.

Thanks to [@thomascatlee](https://github.com/freanocank/wechat-data-export/pull/22) for the large WeChat database fix on Windows and [@wdfk-prog](https://github.com/freanocank/wecom-agent/pull/4) for improving WeCom image exports from forwarded threads.

The upstream Webapp is developed by Nous Research under the [MIT license](LICENSE.hermes).
