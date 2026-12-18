---
name: metavr-cli
license: Apache-2.0
description: >-
  Installs and uses metavr, the Meta VR CLI and MCP server for Meta VR and
  Horizon OS: device setup, app install, logs, screenshots, UI dumps/taps, perf
  capture, and docs search. Use when looking up a metavr command, flag, or
  capability, when scripting taps on a device, or when a device is not found,
  unauthorized, offline, or USB permissions fail.
allowed-tools: Bash(metavr:*), Bash(npx:*)
---

# metavr CLI Reference

## What metavr Does

metavr (Meta VR CLI) is a CLI for Meta VR and Horizon OS development.
It wraps ADB and Meta developer APIs into higher-level commands for device
management, app lifecycle, documentation lookup, screenshots, audio control,
test-device preparation, MCP integration, and Perfetto performance analysis.

Keep this `SKILL.md` as the routing layer. For exact flags and complete command
syntax, use the full CLI reference at
<https://github.com/meta-quest/agentic-tools/blob/main/docs/metavr-cli.md>. For a local
look, `metavr <command> --markdown-help` prints one command level at a time:

```bash
metavr --markdown-help
metavr perf --markdown-help
```

## Installation

Install the `metavr` CLI first.

### Standalone binary

The standalone binary goes on your PATH (no prerequisites):

```bash
# macOS and Linux
curl -fsSL https://developers.meta.com/vr/install-cli/ | sh
```

```powershell
# Windows (PowerShell)
iwr -useb https://developers.meta.com/vr/install-cli/windows/ | iex
```

The installer adds `metavr` to your PATH (source your shell rc or open a new
terminal to pick it up). If you installed the standalone binary, keep it
current with `metavr update`.

### npm distribution

The npm distribution requires Node.js 16 or newer, and needs no install of
its own:

```bash
npx -y metavr --version
```

or install it globally with `npm install -g metavr` (update later with
`npm update -g metavr`).

Examples in the rest of the documentation use the bare `metavr` command. If
you use the npm distribution, prefix with `npx -y` (e.g.
`npx -y metavr device list`).

## Device Connection

Before using on-device commands:

1. Turn on **Developer Mode** in the Meta Horizon mobile app, in your device's
   settings. Developer Mode is turned on from the mobile app, not the device.
2. Connect your Meta VR device to your computer with a data-capable USB-C cable.
3. Put on the device and choose **Always allow from this computer** at the USB
   debugging prompt.

Verify the connection once:

```bash
metavr device list
```

For any metavr or adb device-command failure, or when more than one device is
listed, follow [Device Connection](references/device-connection.md). When the
fix needs the user, wait for confirmation, recover once, and re-check once;
if the re-check fails, stop and report it.

## Command Discovery

Use progressive disclosure:

1. Start with this skill for command groups and common workflows.
2. Open a focused reference file when the user is working in that area.
3. Use the [full CLI reference](https://github.com/meta-quest/agentic-tools/blob/main/docs/metavr-cli.md) or `metavr <command> --markdown-help` for exact
   flags, arguments, and less common subcommands.

Current top-level command groups:

| Group | Use for |
|---|---|
| `adb` / `shell` | Low-level ADB-compatible commands and direct device shell access |
| `app` | Install, list, launch, stop, clear, inspect, and detect the foreground app |
| `asset` | Search Meta's 3D asset library |
| `audio` | Read volume, set volume, mute, and unmute device audio |
| `capture` | Capture screenshots from a connected device |
| `config` | Read, write, reset, and list metavr configuration |
| `device` | List/connect devices, wait for ADB state, inspect controllers, configure test devices, run health checks, and manage proximity |
| `docs` | Search/fetch Meta VR docs and API reference entries |
| `files` | List, pull, push, remove, and create directories on the device |
| `log` | View recent device logs; use `adb logcat` for advanced filters and streaming |
| `mcp` | Start or install the metavr MCP server for AI tools |
| `perf` | Capture, open, analyze, query, compare, and manage Perfetto traces |
| `store` | Share a build with testers through one unlisted link (`store share`; see the `hz-store-share` skill), list a team's apps and an app's release channels and builds, and upload to release channels |
| `ui` | Script UI input: dump the hierarchy (`ui dump`, `ui actions`), then tap, select, swipe, type into, or wait for elements. Coordinates in and out are screen-space pixels; prefer `--id`/`--text`/`--content-desc` over `--coords` |

To script taps on Meta Spatial Simulator, use `metavr ui tap --id`/`--text`/`--content-desc`. A raw `adb shell input tap` there takes screen-space pixels, not the window coordinates a plain `uiautomator dump` reports; see [Device Management](references/metavr-device-management.md).

## MCP Server Mode

metavr includes a built-in MCP (Model Context Protocol) server with ~40 tools that
enable AI agents to interact with Meta VR devices programmatically.

Add this command to any MCP configuration to use the MCP server:

```bash
metavr mcp server
```

The server exposes tools for device management, app lifecycle, performance trace
analysis, documentation search, file operations, and 3D asset search.

Install MCP configuration into other AI tools:

```bash
metavr mcp install claude-code --execute
metavr mcp install cursor
metavr mcp install claude-desktop
metavr mcp install vscode
```

To list every supported AI tool, run `metavr mcp install --help`.

For project-local agent setup, install the MCP config into the current repository:

```bash
cd your-project
metavr mcp install project
```

This is the best default when a coding agent already has repository access on the
host machine and should be able to call metavr tools from that project.

### MCP tool validation errors

If VS Code Copilot reports `Failed to validate tool mcp_metavr_ui_swipe: Error:
tool parameters array type must have items`, the client is running an old
metavr. Older builds (reported on 1.8.0) advertise an array parameter without
`items`; metavr 1.10.0 and later pass the check. Copilot drops every tool from
the server when one tool fails ([microsoft/vscode#325618](https://github.com/microsoft/vscode/issues/325618)),
so all metavr tools disappear, not only `ui_swipe`.

1. Update metavr: `metavr update` (standalone) or `npm update -g metavr`. For
   `npx`, use `npx -y metavr@latest` so a cached old version is not reused.
2. Check the command in the client's MCP config. An entry that still runs
   `hzdb mcp server` starts the pre-rename binary; reinstall it with
   `metavr mcp install vscode`.
3. Restart the MCP server in the client and confirm `metavr --version` reports
   1.10.0 or later.

## Common Agent Workflow

If you are building a Meta VR-native developer tool or pairing a UI on a Meta VR device
with a host-side coding agent, keep the architecture simple:

- Let the host-side coding agent own repository access, file edits, builds, tests,
  and metavr tool calls
- Let the on-device app or browser experience act as a thin client for preview,
  prompt capture, status, and approval
- Prefer project-local MCP installation with `metavr mcp install project` so the
  integration is explicit and travels with the repository

```bash
# 1. Verify the current docs before coding against an API or workflow
metavr docs search "spatial sdk panel"
metavr docs fetch https://developers.meta.com/horizon/documentation/...

# 2. Build and deploy your app
./gradlew assembleDebug
metavr app install app/build/outputs/apk/debug/app-debug.apk
metavr app launch com.example.app

# 3. Observe on-device behavior
metavr log --tag MyApp
metavr capture screenshot -o latest.png

# 4. Prepare a stable test device when running repeatable tests
metavr device health-check
metavr device configure-testing setup
# ...run tests...
metavr device configure-testing restore
```

## Relationship to ADB

metavr wraps ADB and provides higher-level commands. You do not need to use `adb`
directly for most Meta VR development tasks. metavr handles device selection, provides
structured output, and adds Meta VR-specific functionality (screenshots via metacam,
Perfetto trace analysis, doc search) that raw ADB does not support.

If you need raw shell access to the device, use `metavr shell` or `metavr adb shell`.

## Full Command Reference

The complete generated reference is
<https://github.com/meta-quest/agentic-tools/blob/main/docs/metavr-cli.md>. Without network
access, run `metavr <command> --markdown-help` (for example `metavr perf --markdown-help`);
it prints one command level at a time, so repeat it for each subcommand you need.

## References

For detailed usage guides with workflows, examples, and troubleshooting:

- [Device Connection](references/device-connection.md) — device not found, Linux USB permissions, unauthorized, offline, multiple devices, Wi-Fi, check-once rule
- [Device Management](references/metavr-device-management.md) — device commands, audio, screenshots, scripted UI input (`ui dump`, `ui tap`, Spatial Simulator coordinates), logs, test setup, health checks, shell access
- [App Management](references/metavr-app-management.md) — app lifecycle, foreground app detection, crash debugging, common log tags
- [Agent Workflows](references/metavr-agent-workflows.md) — project-local MCP install, docs verification, safety, thin-client architecture
- [Performance Tools](references/metavr-perf-tools.md) — trace capture, guided analysis, Perfetto UI, SQL queries, comparisons, GPU counters
- [Documentation Search](references/metavr-docs-search.md) — doc search, API search, category filtering
- [Developer Tools](references/metavr-dev-tools.md) — install, update, and launch simulators, debuggers, and SDKs via `metavr tools`
