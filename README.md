# AI WorkStation — Linux Edition (Linux Mint)

A local workstation for working with AI agents — **Linux Edition** (Ver 0.1.1a). The Linux Mint client (AIWL).

[Русский](README.ru.md)

## What's new in 0.1.1a

- **Linux Edition:** the app is titled **AI WorkStation — Linux Edition** everywhere — window title, side panel, About window, server banner and `run.sh` comment.
- **10 graffiti themes:** the new **Interface themes** button in the bottom panel (left of “General settings”) opens a grid with 10 themes and “Standard theme”; the choice is stored in `localStorage` (`oc-chat-graffiti`).
- **Learning tab:** shared learning of work structure and of memory handling — two independent toggles and an optional cloud storage path in **Settings → Learning**.
- **Launcher:** `install.sh` and `ai-workstation-linux.desktop` (“AI WorkStation — Linux Edition” in the application menu, `StartupWMClass` matches the Chromium window).
- **Startup:** the side panels are closed by default and hidden in the HTML from the start, no flash at launch.

## Features

- Chat with the agent via OpenCode
- Conversation topics, search, task calendar
- Activity panel (agent work)
- Dashboard: time, weather, calendar, crypto pair chart
- Interface and connection settings
- 6 interface languages (Russian, English, German, French, Chinese, Japanese); English is the default
- Shared learning: exchange of work-structure and memory-handling files with other devices
- 10 graffiti themes: the “Interface themes” button in the bottom panel (left of “General settings”)

## Installation (terminal)

```bash
git clone https://github.com/ADaMNoue/ai-workstation.git
cd ai-workstation
sh install.sh
```

`install.sh` copies the app to `~/.local/share/ai-workstation-linux`, marks `run.sh` executable and adds a launcher shortcut `~/.local/share/applications/ai-workstation-linux.desktop` — an application-menu entry **AI WorkStation — Linux Edition** with the app icon (`StartupWMClass` matches the Chromium window, no duplicate icon). Options: `sh install.sh --no-desktop` (files only), `sh install.sh --uninstall` (remove the app and the shortcut). To run straight from the clone without installing: `./run.sh`.

Manual alternative: copy `ai-workstation-linux.desktop` to `~/.local/share/applications/` and replace `@APP_DIR@` in `Exec=`, `TryExec=`, `Icon=` with the absolute path to the app folder (`sed "s|@APP_DIR@|/path/to/ai-workstation|g"`).

Requirements: `python3`, `curl`, a Chromium-based browser, OpenCode (`opencode`) with the OpenCode service running. For cloud memory sync — `rclone` with the `yandex` remote (see below).

The app opens in Chromium and uses the local `server.py` plus the OpenCode service. If the browser did not open automatically, open `http://127.0.0.1:8741` (the port can be changed via `OPENCODE_CHAT_PORT`).

## Support the project

https://www.donationalerts.com/r/adamnoue

![DonationAlerts QR](donationalerts-qr.png)

## Shared memory via Yandex Disk

AIWL can read the shared AI WorkStation memory from the PC and upload the Mint conversation to the same cloud folder. It requires `rclone` with the `yandex` remote and OpenCode v2.6.7+.

Installing rclone on Linux Mint:

```bash
sudo apt update && sudo apt install -y rclone
rclone config
```

In the wizard choose `yandex`, leave `client_id` and `client_secret` empty and complete the browser login. Then check:

```bash
rclone lsd 'yandex:AI Work Station'
rclone ls 'yandex:AI Work Station/AI Work Station Cloud/AI Memory'
```

On every `run.sh` start:

- `tools/enable_memory.py` adds `~/AI Memory/*.md` paths to the `instructions` array of `~/.config/opencode/opencode.json` (other fields are preserved): among them `INDEX.md` (catalog of small memory blocks, `blocks/*.md` are read on demand), `WORKLOG.md` (detailed AIW work log with lessons; full records are in `WORKLOG.jsonl`, one line — one JSON), `TEAM.md` (summary of the work structures of all agents: AIW, AIWM, AIWL) and `MEMORY_TEAM.md` (summary of how agents work with memory). Mint learns from this log;
- `tools/sync_memory.py --loop` with the `MINT` prefix fetches memory files from `yandex:AI Work Station/AI Work Station Cloud/AI Memory` into `~/AI Memory`, exports OpenCode sessions to `MINT-LATEST.md`/`MINT-HISTORY.md`, uploads these two files back, rebuilds its own work structure `Mint_work_structure.md` and uploads it to the cloud folder `AI Team` (from there it also fetches other devices' structures `Aiw_work_structure.md`, `Aiwm_work_structure.md` — read-only);
- when the Chromium window is closed, the sync loop stops.

Manual single cycle:

```bash
AIWM_MEMORY_PREFIX=MINT AIWM_MEMORY_SOURCE="on Linux Mint" python3 tools/sync_memory.py --once
```

Windows AIW imports `MINT-LATEST.md`/`MINT-HISTORY.md` from the cloud into the local `AI Memory` and adds the latest Mint messages to the context.

## Shared learning of work structure and memory handling

In **Settings → Learning** there are two independent toggles:

- **Shared learning of work structure** (`teamLearning`, on by default) — the device puts its own `Mint_work_structure.md` into the cloud folder `AI Team`, fetches work-structure files of other devices from there (for example `Aiw_work_structure.md`, `Aiwm_work_structure.md` or any other `<name>_work_structure.md`) and learns from the summary `TEAM.md`;
- **Shared learning of memory handling** (`memoryLearning`, on by default) — the same exchange for `Mint_memory_structure.md` and the summary `MEMORY_TEAM.md` (how each agent reads and writes memory, keeps its budget and avoids clutter).

Both can be turned off separately; local files stay. The optional field **Cloud storage** sets your own cloud folder (an rclone path such as `AI Work Station/AI Work Station Cloud`); inside it the `AI Team` folder is used. When the mode is off, no upload and no fetches happen.

## Files

- `server.py` — local HTTP server: static files, OpenCode API proxy, weather, chart, limits.
- `app.js`, `style.css`, `index.html`, `i18n.js` — the app interface and translations.
- `run.sh` — starts the server and Chromium.
- `tools/enable_memory.py`, `tools/sync_memory.py` — memory instructions and cloud sync.
