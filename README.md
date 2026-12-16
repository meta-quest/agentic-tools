# Meta VR Agentic Tools

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Meta VR](https://img.shields.io/badge/Meta_VR-Developer-1877F2)](https://developers.meta.com/vr/)

Agentic skills and tools for Meta VR and Horizon OS development.

## What is this?

This repository packages a curated set of agentic tools and skills for Meta VR and Horizon OS development, along with shared `metavr` references and contribution/process documentation for maintaining the skill ecosystem.

The skills follow the open Agent Skills model: each skill has a required `SKILL.md` plus optional supporting files that are loaded on demand. This repo includes packaging artifacts for Claude Code, Cursor, Codex, GitHub Copilot CLI, and Gemini-compatible environments.

Skills are powered by the **metavr** (Meta VR CLI), which provides device management, app management, performance tooling, and documentation search through both direct commands and an MCP server.

## Prerequisites

- **metavr CLI**: install it natively or invoke via `npx` with no install (see [Install the metavr CLI](#install-the-metavr-cli))
- **Meta VR device** with [Developer Mode](https://developers.meta.com/vr/documentation/native/android/mobile-device-setup/) enabled (for on-device skills)

## Install the metavr CLI

### Standalone binary

Install the standalone binary on your PATH (no prerequisites):

```bash
# macOS and Linux
curl -fsSL https://developers.meta.com/vr/install-cli/ | sh
```

```powershell
# Windows (PowerShell)
iwr -useb https://developers.meta.com/vr/install-cli/windows/ | iex
```

The installer adds `metavr` to your PATH (source your shell rc or open a new terminal to pick it up). If you installed the standalone binary, keep it current with `metavr update`.

### npm distribution

The npm distribution requires Node.js 16 or newer, and needs no install of its own:

```bash
npx -y metavr --version
```

With [Bun](https://bun.sh), substitute `bunx metavr` for `npx -y metavr` (no `-y` needed).

Commands in this README use the bare `metavr` form. If you use the npm distribution, prefix with `npx -y`.

## Installation

### Quick setup

Run `metavr init` to set up skills and the MCP server for supported installed agents:

```bash
metavr init
```

Agent-specific plugin installation instructions follow below.

### Claude Code

Add Meta VR Agentic Tools marketplace and install the agentic tools plugin

Within claude run:

```
/plugin marketplace add meta-quest/agentic-tools
/plugin install meta-vr@meta-vr
```

### Cursor

Install from the [Cursor marketplace](https://cursor.com/marketplace/meta-reality-labs) with:

```
/add-plugin meta-quest-agentic-tools
```

Or install online at: https://cursor.com/marketplace/meta-reality-labs

### Codex

```bash
codex plugin marketplace add meta-quest/agentic-tools
codex plugin add meta-vr
```

### GitHub Copilot CLI

```bash
copilot plugin marketplace add meta-quest/agentic-tools
copilot plugin install meta-vr@meta-quest
```

### Gemini

```bash
gemini extensions install https://github.com/meta-quest/agentic-tools
```

## Install with a skills CLI

### Direct install

These editor-agnostic CLIs install the skills from this repo into whichever agent you choose, independent of any editor or plugin marketplace.

### Agent Skills CLI (`gh skill`)

Published as [Agent Skills](https://agentskills.io) releases and installable with the built-in `gh skill` command. Requires a recent [GitHub CLI](https://cli.github.com) (`gh`) — `gh skill` is a preview feature.

```bash
# Install all skills from this repo
gh skill install meta-quest/agentic-tools

# Install a single skill
gh skill install meta-quest/agentic-tools hz-spatial-sdk

# Target a specific agent, or install for all projects
gh skill install meta-quest/agentic-tools --agent claude-code --scope user
```

### skills.sh (`npx skills`)

```bash
# Add every skill from this repo
npx skills add meta-quest/agentic-tools
```

Browse the catalog at [skills.sh/meta-quest/agentic-tools](https://skills.sh/meta-quest/agentic-tools).

### Context7 (`npx ctx7`)

```bash
# Interactive — pick from a list
npx ctx7@latest skills install /meta-quest/agentic-tools

# Install a specific skill, or everything
npx ctx7@latest skills install /meta-quest/agentic-tools hz-spatial-sdk
npx ctx7@latest skills install /meta-quest/agentic-tools --all

# Target a specific IDE: --claude, --cursor, --universal (.agents/skills/), or --global
npx ctx7@latest skills install /meta-quest/agentic-tools --all --claude
```


## MCP Server

metavr includes a built-in [Model Context Protocol](https://modelcontextprotocol.io) (MCP) server with 40+ tools for device management, app control, file operations, documentation search, performance tracing, and more. This lets AI coding assistants interact directly with your Meta VR device.

### Install the MCP server into your AI tool

> If you use the npm distribution instead of the standalone binary, prefix every command below with `npx -y` (or `bunx` for [Bun](https://bun.sh) users; no `-y` needed).

```bash
# Claude Code
metavr mcp install claude-code --execute

# Claude Desktop
metavr mcp install claude-desktop

# Cursor
metavr mcp install cursor

# VS Code / VS Code Insiders
metavr mcp install vscode
metavr mcp install vscode-insiders

# Windsurf
metavr mcp install windsurf

# Zed
metavr mcp install zed

# Android Studio (Gemini)
metavr mcp install android-studio

# Gemini CLI
metavr mcp install gemini-cli

# OpenAI Codex CLI
metavr mcp install codex

# LM Studio
metavr mcp install lm-studio

# OpenCode
metavr mcp install open-code

# Google Antigravity (Gemini)
metavr mcp install antigravity

# Generic project-local config
metavr mcp install project
```

Or start the MCP server directly:

```bash
metavr mcp server
```

## Skills

<!-- BEGIN GENERATED: skills-table (managed by tools/export_skills.py) -->
| Skill | Description |
|-------|-------------|
| `metavr-cli` | Installs and uses metavr, the Meta VR CLI and MCP server for Meta VR and Horizon OS: device setup, app install, logs, screenshots, UI dumps/taps, perf capture, and docs search. Use when looking up a metavr command, flag, or capability, when scripting taps on a device, or when a device is not found, unauthorized, offline, or USB permissions fail. |
| `hz-meta-xr-operator` | Drives Meta VR and Horizon OS XR apps from an agent via the Meta XR Operator OpenXR layer and openxr_* MCP tools: setup, head pose, controller input, runtime checks, and multiplayer runs with one connection per player. Use when an agent must play, test, or verify a running XR app, including a host and a client at once. Start here before the other hz-meta-xr-operator-* skills. |
| `hz-meta-xr-operator-coordinates` | Converts between Unity, OpenXR, and tracking-origin coordinates for Meta XR Operator on Meta VR and Horizon OS. Use when positioning the head or controllers at a Unity object, matching tracking origins, or aiming a controller ray at a UI element. |
| `hz-meta-xr-operator-grabbed-objects` | Aims and positions objects held by Meta XR Operator's simulated controllers or hands in Meta VR and Horizon OS apps, with grip and aim pose-offset calibration and quaternion math. Use when a grabbed object must point at, touch, or land on a target. |
| `hz-meta-xr-operator-hand-tracking` | Drives the Meta XR Operator synthetic hand in Meta VR and Horizon OS apps via openxr_* MCP tools, in Unity/ISDK scenes or apps that read the OpenXR hand interaction profile (Godot, Unreal, native): poke, pinch, grab, fist, aim, gaze+pinch, microgestures, and custom gestures. Use when a test needs hand gestures instead of controllers, a hand shape that is not built in, or when switching between hands and controllers. |
| `hz-meta-xr-operator-interaction-grab` | Grabs and manipulates Interaction SDK grabbables in Unity with Meta XR Operator on Meta VR and Horizon OS: hand grab, distance grab, and hinged lids, doors, and drawers. Use when a test must pick up, move, open, or pull an interactable. |
| `hz-meta-xr-operator-interaction-poke` | Presses Interaction SDK poke interactables in Unity with Meta XR Operator on Meta VR and Horizon OS: 3D buttons, tilted keypads, and canvas UI buttons. Use when a test must press a button or PokeInteractable and verify the press registered. |
| `hz-meta-xr-operator-unity-meta-quest` | Fixes Meta Quest device-only failures when testing Meta VR and Horizon OS Unity apps with Meta XR Operator: OpenXR controller profile, Development build, OVRRaycaster aim offset, capture consent, and sysprops. Use when Operator input works in the simulator but not on a Meta Quest device. |
| `hz-meta-xr-operator-unity-test-mechanics` | Runs AI-driven test attempts in Unity Meta VR and Horizon OS projects with a bounded 3-attempt retry loop: understand, set up, execute, evaluate, report. Use when asked to test a game mechanic or interaction in a Unity XR app with Meta XR Operator, including multiplayer behavior across a host and a client. |
| `hz-meta-xr-operator-unity-cli-workflow` | Runs a develop-test loop for Unity XR on Meta VR and Horizon OS in the XR Simulator: edits the live Editor with the `unity` CLI (scene edits, C# eval, compile, Play Mode) and verifies at runtime with Meta XR Operator. Use when iterating on a Unity XR scene without a physical device. |
| `hz-android-2d-porting` | Ports existing Android 2D phone or tablet apps to Meta VR and Horizon OS: input adaptation (including Look and Pinch), panel layout, and store design requirements. For panel UI design, use hz-panel-designer. |
| `hz-android-2d-readiness` | Audits an Android 2D app's Meta VR and Horizon OS readiness before Store submission against the public 2D VRCs and Look and Pinch requirements. Use when asked whether a phone, tablet, or ported Android app is ready for Meta Quest or Meta VR Glasses. For fixes, use hz-android-2d-porting. |
| `hz-api-upgrade` | Upgrades Meta VR apps to newer Horizon OS SDK versions on any build path: migration guides, deprecated API replacements, and changelogs. Use when bumping SDK versions or fixing deprecation warnings. For Unity Meta XR SDK upgrades, use hz-unity-sdk-upgrade. |
| `hz-unity-sdk-upgrade` | Upgrades Unity projects between Meta XR SDK versions for Meta VR and Horizon OS, including from Oculus Integration, grounded in current metavr docs. Use when moving to newer com.meta.xr packages or fixing post-upgrade compile or runtime errors. Unity only. |
| `hz-immersive-designer` | Reviews immersive VR/MR designs for Meta VR and Horizon OS: comfort, interaction patterns, spatial layout, and accessibility. Use during UX design or comfort review of Spatial SDK, Unity, Unreal, OpenXR, or WebXR apps. For 2D panel apps, use hz-panel-designer. |
| `hz-iwsdk-webxr` | Builds WebXR experiences for Meta VR and Horizon OS with the Immersive Web SDK (IWSDK): ECS, Three.js, and spatial UI. Use for web-based VR/MR apps in the Quest Browser, or when IWSDK MCP tools report readiness failures, runtime errors, or invalid input. |
| `hz-metavrx-layout-sdk` | Builds multi-window Meta VR and Horizon OS apps with the MetaVrx Layout SDK in Jetpack Compose or React Native: anchoring, offsets, window promotion, and lifecycle. Use when an Android app needs several app-owned panels. Not for immersive Spatial SDK scenes. |
| `hz-metavrx-ui-set` | Builds Jetpack Compose app UI for Meta VR and Horizon OS with the MetaVrx UI Set: UiSetTheme, buttons, cards, dialogs, inputs, navigation, and icons, plus Gradle setup and migration from the Spatial SDK UI Set. Use when building or restyling Android panel UI. |
| `hz-new-project-creation` | Scaffolds new Meta VR and Horizon OS apps from scratch for Standard Android, Meta Spatial SDK, Unity, Unreal, or WebXR. Use once a build path is chosen; to choose, use hz-quest-verify-first. |
| `hz-panel-designer` | Guides UI design for 2D panel apps on Meta VR and Horizon OS: panel sizing, readability, contrast, hit targets, hover and focus states, and navigation. Use when designing or reviewing an Android, React Native, or PWA panel interface. For immersive apps, use hz-immersive-designer. |
| `hz-perfetto-debug` | Analyzes Meta VR and Horizon OS performance from Perfetto traces: frame timing, CPU/GPU bottlenecks, and render passes. Use when profiling frame drops, jank, or thermal issues on any build path. |
| `hz-platform-sdk` | Provides the Horizon Platform SDK API reference for Meta VR and Horizon OS Android/Kotlin apps: achievements, IAP, users, leaderboards, presence, and more. Use when calling a platform API or debugging its errors. Guided integration: hz-psdk-integration. Unity: hz-unity-platform-sdk. |
| `hz-psdk-integration` | Guides an interactive Horizon Platform SDK integration for Meta VR and Horizon OS Android/Kotlin apps. Use when adding IAP, achievements, or other platform features end to end. API details: hz-platform-sdk. |
| `hz-quest-verify-first` | Verifies Meta Quest, Meta VR Glasses, and Horizon OS facts against current Meta docs via metavr, not training data. Meta VR Glasses is not Ray-Ban Meta. Use first for any Horizon OS question or code: Oculus/OVR/Meta XR packages, com.oculus.* or com.meta.* IDs, manifests, store rules, .meta files, developers.meta.com URLs, or an unclear build path. |
| `hz-simpleperf-debug` | Profiles Meta VR and Horizon OS app CPU performance with simpleperf: CPU hotspots and kernel overhead. Use when deciding whether an app is CPU-, memory-, or I/O-bound on device. |
| `hz-spatial-sdk` | Builds and updates spatial Android apps for Meta VR and Horizon OS with the Meta Spatial SDK in Kotlin: ECS, 2D panels, 3D objects, and hybrid experiences. |
| `hz-store-pwa` | Ships a web app to the Meta VR and Horizon OS Store as a PWA/TWA, 2D or immersive WebXR: hosting, web manifest and icons, bubblewrap packaging, Digital Asset Links, and ovr-platform-util upload. Use when deploying a web or WebXR app or packaging it for the Store. |
| `hz-store-share` | Shares a Meta VR and Horizon OS build or APK with testers or friends through one unlisted `metavr store share` link: uploads or updates an APK, reads the link, and explains tester install. Use to set up a playtest or beta testing link, or to replace a leaked link. Not for Store release (hz-store-submit). |
| `hz-store-submit` | Guides Meta VR and Horizon OS app submission to the Meta Horizon Store for public release: store-readiness checks, assets, upload, and review tracking. For tester links, use `metavr store share`. |
| `hz-unity-build-deploy` | Builds, installs, and launches a Unity APK on Meta VR and Horizon OS devices from Unity CLI or batchmode, outside the Editor UI, with a logcat loop. Use when batchmode fails while the Editor has the project open, or for Unity build or Editor.log errors. |
| `hz-unity-code-review` | Reviews Unity code for Meta VR and Horizon OS: performance, rendering practices, and common VR pitfalls. Use during Unity code review or to diagnose Meta VR performance problems in Unity. |
| `hz-unity-face-tracking` | Drives ARKit-blendshape face models in Unity on Meta VR and Horizon OS using camera-based face tracking on Quest Pro or audio-driven A2E on Quest 2, Quest 3, Quest 3S, and Meta VR Glasses. Use when an FBX has the 52 ARKit blendshapes and needs expression animation. |
| `hz-unity-fbx-import` | Imports external FBX models into Unity projects for Meta VR and Horizon OS using complete URLs or absolute paths. Use when adding FBX files, 3D models, or other external assets. |
| `hz-unity-meta-core-sdk` | Sets up and uses the Meta XR Core SDK (com.meta.xr.sdk.core) in Unity projects for Meta VR and Horizon OS via unity-cli: OVRManager, OVRCameraRig, passthrough, hand tracking, anchors, controller input, Scene API, and manifest generation. Use when the project already depends on com.meta.xr.sdk.core or the user asks to adopt it. Not for projects built on another XR rig, such as Unity OpenXR with an XR Interaction Toolkit XR Origin. |
| `hz-unity-meta-mixed-reality-utility-kit` | Builds scene-aware mixed reality in Unity for Meta VR and Horizon OS with MRUK: room and furniture data, spawning on anchors, world locking, raycasts, environment depth, Passthrough Camera Access, QR and keyboard tracking, and room sharing. Use for any MR feature that reads the real room. |
| `hz-unity-meta-movement-sdk-retargeting` | Sets up and edits Meta Movement SDK body-tracking retargeting for a humanoid character in Unity on Meta VR and Horizon OS, starting from MSDKUtilityEditor.RunDefaultRetargetingSetup. Use when retargeting an FBX or prefab or hand-editing its retargeting JSON. Not for runtime retargeting code. |
| `hz-unity-meta-quest-ui` | Configures Unity UI for Meta VR and Horizon OS: world-space canvases, TextMesh Pro, comfortable sizing and viewing distance, and interaction readiness. Use for UI, menus, or HUDs in a Unity VR project. |
| `hz-unity-passthrough-camera-access` | Accesses the Quest 3 and 3S passthrough RGB cameras in Unity on Meta VR and Horizon OS for computer vision and ML: frames, camera pose, intrinsics, permissions, and pixel-to-world rays. Use when feeding camera frames to a model or placing detections in 3D. Not for casting; use Media Projection. |
| `hz-unity-placement` | Places objects in Unity scenes for Meta VR and Horizon OS by Renderer and Collider bounds, not pivots. Use when putting or stacking objects on, beside, behind, or a set distance from others. |
| `hz-unity-platform-sdk` | Guides Horizon Platform SDK integration for Meta VR and Horizon OS Unity/C# apps: achievements, IAP, entitlements, users, leaderboards, challenges, presence, and more. Use when adding or debugging platform features in Unity. For Android/Kotlin, use hz-platform-sdk. |
| `hz-unity-project-analyzer` | Builds and maintains a `.agent-docs/` knowledge base for Unity projects targeting Meta VR and Horizon OS. Use when asked to scan project structure, explain how a Unity system works, or refresh project docs after structural changes. |
| `hz-unity-tmp-resources` | Imports and configures TextMesh Pro Essential Resources in Unity projects for Meta VR and Horizon OS. Use when setting up TMP UI or fixing missing TMP fonts or materials and pink or magenta text. |
| `hz-vr-debug` | Debugs Meta VR and Horizon OS apps with the metavr CLI: logs and screenshots. Use when troubleshooting crashes, errors, or unexpected behavior on a device, or when a device is not found, unauthorized, or offline. |
| `hz-xr-simulator-control` | Drives a running Meta XR Simulator with `metavr xrsim` for Meta VR and Horizon OS (input, layers, runtime state) and picks between xrsim, ssim, capture, and tapedeck. Use when work targets a simulated device, xrsim fails to connect, or for Meta XR Operator issues in a simulator session. To install, use hz-xr-simulator-install-and-configure. |
| `hz-xr-simulator-linux-vm` | Runs OpenXR apps for Meta VR and Horizon OS on Meta XR Simulator on Linux without a GPU or display. Installs with metavr, sets up lavapipe and Xvfb, and enables Meta XR Operator and the Web XRSim browser viewer. Use when running XR Simulator on a Linux host or VM. For Godot games, also use hz-godot-vr-on-xr-simulator. |
| `hz-godot-vr-on-xr-simulator` | Builds Godot 4 OpenXR games for Meta VR and Horizon OS on Meta XR Simulator on Linux with software rendering. Installs Godot, starts from a VR template, playtests through Meta XR Operator, and shows the session in a browser. Use when building, running, testing, or showing a Godot VR game on XR Simulator. Requires hz-xr-simulator-linux-vm. |
| `hz-xr-simulator-install-and-configure` | Installs the Meta XR Simulator and configures it into Unity, Unreal, or native OpenXR projects to test Meta VR and Horizon OS apps without a physical device. To control a running simulator, use hz-xr-simulator-control. |
| `hz-quest-link` | Sets up and troubleshoots Meta Horizon Link on Meta VR and Horizon OS, which streams Unity and Unreal editor sessions over USB or Wi-Fi. Use when connecting a Meta Quest device to a PC, or when Link shows a black screen, disconnects, or conflicts with the OpenXR runtime. |
| `portal` | Builds and sideloads Android apps for Meta Portal devices with metavr, the Meta VR and Horizon OS development CLI: ADB enablement, no-GMS constraints, launcher manifest, PNG mipmap icons, camera capture, and the Gradle deployment loop. Use when targeting Portal, Portal+, Mini, Go, or Portal TV, or the com.facebook.portal package. |
| `hz-unity-device-readiness` | Audits Unity projects for Meta VR Glasses readiness on Horizon OS: controller-only input (OVRInput, XR Interaction Toolkit) needing hand tracking, eye gaze opportunities, and head-locked UI a narrower FoV clips. Use when adding hand tracking, pinch gestures, or gaze to a Unity app, or porting a Meta Quest app to Meta VR Glasses. |
| `hz-react-native-expo` | Builds and iterates on React Native apps for Meta VR and Horizon OS with Expo: Expo Go and Metro with Fast Refresh on the device, or development builds with expo-horizon-core and its `quest` product flavor. Use when building or running a React Native/Expo app on a device or setting up live reload. |
| `hz-unity-meta-interaction-sdk` | Adds Meta XR Interaction SDK interactions in Unity for Meta VR and Horizon OS via QuickActionsAPI: grab (hand, distance, ray), poke, teleport, gaze, and UI canvases. Use when making an object grabbable, adding interactors or a rig, or baking interactions into a prefab. Defaults to the OVR backend. |
| `hz-unity-vr-game-design` | Plans creative VR game design documents and build-task queues for Unity projects targeting Meta VR devices on Horizon OS, covering creative direction, player motivation and rewards, gameplay structure, optional narrative, and phase planning. Produces design artifacts only; never implements or validates the game. |
| `hz-unity-vr-game-build` | Builds Unity VR games for Meta VR devices on Horizon OS from game_design_spec.md and build_tasks.md. Each invocation enriches or executes one phase task, verifies it, and exits. |
| `hz-unity-vr-game-test` | Tests and iterates on Unity game phases for Meta VR and Horizon OS, records criterion evidence in the GDD, and routes creative changes back to the design skill. Use when the developer says 'test', 'run tests', 'iterate', 'fix', or provides gameplay feedback. |
| `hz-unity-vr-game-bug-report` | Triages bug reports for Unity games targeting Meta VR and Horizon OS. Detects an active build orchestrator, logs problems for it, or guides direct fixes when none is running. Use when users report gameplay bugs or request fixes. |
<!-- END GENERATED: skills-table -->

## metavr CLI quick reference

metavr organizes commands into groups:

| Command group | Purpose |
|---------------|---------|
| `metavr init` | Set up `metavr` — install AI agent skills and configure MCP servers |
| `metavr auth` | Manage authentication (login, logout, status) |
| `metavr adb` | Low-level ADB-compatible commands (devices, shell, logcat, etc.) |
| `metavr app` | Manage applications on the device (install, uninstall, launch, etc.) |
| `metavr asset` | Search Meta's 3D asset library for models |
| `metavr audio` | Device audio volume and mute control |
| `metavr capture` | Capture screenshots and screen recordings from the device |
| `metavr casting` | Start or stop device casting |
| `metavr config` | Manage metavr configuration settings |
| `metavr device` | List, connect, reboot, and query connected Meta VR devices |
| `metavr store` | Meta Horizon Store operations — app distribution and test accounts |
| `metavr docs` | Search Meta VR developer documentation |
| `metavr doctor` | Review your developer setup and report detected software + paths |
| `metavr files` | Manage files on the device (ls, push, pull, rm, mkdir) |
| `metavr input` | Send input events to the device (keyevents, etc.) |
| `metavr log` | View device logs (shortcut for adb logcat) |
| `metavr mcp` | Start the MCP server for AI-agent integration |
| `metavr perf` | Capture and analyze Perfetto performance traces |
| `metavr update` | Update `metavr` to the latest version |
| `metavr shell` | Run shell commands on the device |
| `metavr skills` | Install and update the Meta Agent Skills bundle |
| `metavr ssim` | Manage the SpatialSim emulator (download, start, status) |
| `metavr tapedeck` | Record and replay OpenXR sessions via the Tapedeck API layer |
| `metavr telemetry` | Manage telemetry consent settings (opt-in, opt-out, status) |
| `metavr tools` | Manage developer tools (install, update, list, etc.) |
| `metavr ui` | UI automation commands (dump hierarchy, tap elements, etc.) |
| `metavr unity` | Unity Hub editor management (list installed editors, available releases) |
| `metavr window` | Multi-window management (list windows, show focus) |
| `metavr xroperator` | Manage the Meta XR Operator MCP proxy (readme, status, enable, disable) |
| `metavr vrc-local` | VRC-local perf toolset (store-listing-check, perf-check, perf-agent, renderdoc-agent, perfetto-agent) |
| `metavr xrsim` | Control the Meta XR Simulator frontend and connected OpenXR runtime |

Run `metavr --help` or `metavr <group> --help` for full usage details.

## Repository structure

```
.
├── .plugin/                 # Older Open Plugins manifest + marketplace
├── .agents/plugins/         # Codex / Open Plugins repo marketplace
├── .claude-plugin/          # Claude Code plugin configuration
│   ├── plugin.json          # Plugin metadata (name, version, keywords)
│   └── marketplace.json     # Marketplace listing
├── .cursor-plugin/          # Cursor plugin configuration
│   ├── plugin.json          # Plugin manifest with skills paths
│   └── marketplace.json     # Marketplace listing
├── .codex-plugin/           # Codex plugin manifest
├── .github/plugin/          # GitHub Copilot CLI plugin configuration
│   ├── plugin.json          # Plugin metadata with skills paths
│   └── marketplace.json     # Marketplace listing
├── .mcp.json                # Shared MCP server config used by supported clients
├── plugin.json              # Agent Plugins manifest (agent-plugins.org)
├── mcp.json                 # Agent Plugins MCP server configuration
├── docs/
│   └── metavr-cli.md        # Full metavr CLI reference
├── gemini-extension.json    # Gemini-compatible MCP configuration
├── server.json              # MCP Registry entry for metavr
├── skills/                  # One directory per skill
│   └── ...
├── skills.sh.json           # skills.sh catalog groupings
├── LICENSE                  # Apache 2.0
├── AGENTS.md                # Agent navigation guide
├── CLAUDE.md                # Same guide for Claude Code
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── SECURITY.md
└── README.md
```

Each skill directory contains a `SKILL.md` file. Supporting directories such as `references/`, `scripts/`, `assets/`, `examples/`, and `agents/` are optional and will be used only when they materially help the skill.

## Documentation map

- [CONTRIBUTING.md](CONTRIBUTING.md) covers the general pull request flow for this repository.
- [AGENTS.md](AGENTS.md) explains the current repo structure and the live skill inventory for coding agents.
- [docs/metavr-cli.md](docs/metavr-cli.md) is the generated metavr CLI reference.

## Contributing

We welcome contributions! Please read our [Contributing Guide](CONTRIBUTING.md) for details on how to submit pull requests, report issues, and contribute to the project.

Note: PRs are not merged directly into this repo. Instead, they are pulled into a private fork, integrated there, and then mirrored back. Public PRs will typically be closed rather than merged directly.

## Code of Conduct

This project follows the [Contributor Covenant Code of Conduct](CODE_OF_CONDUCT.md). By participating, you are expected to uphold this code. Please report unacceptable behavior to opensource-conduct@meta.com.

## License

Apache 2.0 — see [LICENSE](LICENSE) for details.

Copyright (c) 2026 Meta Platforms, Inc.
