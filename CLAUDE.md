# Agent Guide — Meta VR Agentic Tools

This file helps AI agents navigate and use this repository effectively.

## What this repo is

A skills repository for AI coding agents that provides domain-specific guidance for **Meta VR and Horizon OS** development. Skills are not code libraries — they are structured prompts and reference documentation that teach agents how to perform Meta VR development tasks. The repo includes Claude Code, Cursor, Codex, GitHub Copilot CLI, and Gemini-compatible packaging, and the skill format is intended to remain compatible with the broader open Agent Skills ecosystem.

## How skills work

Each skill is a directory under `skills/` with:

- `SKILL.md` — required; the main skill definition and prompt
- optional supporting files/directories such as `references/`, `scripts/`, `assets/`, `examples/`, and `agents/`

Agents should read `SKILL.md` first, then selectively load only the supporting files needed for the current task. Do not assume every skill has a `references/` directory, and avoid loading all supporting files upfront.

## Shared references

The current repo keeps general metavr reference material in:

- `docs/metavr-cli.md` for the generated end-to-end CLI reference
- `skills/metavr-cli/` for install guidance, MCP usage, and focused metavr deep dives

When a skill needs generic metavr command guidance, prefer referencing those existing docs instead of creating another parallel copy.

## Skill index

<!-- BEGIN GENERATED: skills-table (managed by tools/export_skills.py) -->
| Skill | Directory | When to use |
|-------|-----------|-------------|
| metavr-cli | `skills/metavr-cli/` | Installs and uses metavr, the Meta VR CLI and MCP server for Meta VR and Horizon OS: device setup, app install, logs, screenshots, UI dumps/taps, perf capture, and docs search. Use when looking up a metavr command, flag, or capability, when scripting taps on a device, or when a device is not found, unauthorized, offline, or USB permissions fail. |
| hz-meta-xr-operator | `skills/hz-meta-xr-operator/` | Drives Meta VR and Horizon OS XR apps from an agent via the Meta XR Operator OpenXR layer and openxr_* MCP tools: setup, head pose, controller input, runtime checks, and multiplayer runs with one connection per player. Use when an agent must play, test, or verify a running XR app, including a host and a client at once. Start here before the other hz-meta-xr-operator-* skills. |
| hz-meta-xr-operator-coordinates | `skills/hz-meta-xr-operator-coordinates/` | Converts between Unity, OpenXR, and tracking-origin coordinates for Meta XR Operator on Meta VR and Horizon OS. Use when positioning the head or controllers at a Unity object, matching tracking origins, or aiming a controller ray at a UI element. |
| hz-meta-xr-operator-grabbed-objects | `skills/hz-meta-xr-operator-grabbed-objects/` | Aims and positions objects held by Meta XR Operator's simulated controllers or hands in Meta VR and Horizon OS apps, with grip and aim pose-offset calibration and quaternion math. Use when a grabbed object must point at, touch, or land on a target. |
| hz-meta-xr-operator-hand-tracking | `skills/hz-meta-xr-operator-hand-tracking/` | Drives the Meta XR Operator synthetic hand in Meta VR and Horizon OS apps via openxr_* MCP tools, in Unity/ISDK scenes or apps that read the OpenXR hand interaction profile (Godot, Unreal, native): poke, pinch, grab, fist, aim, gaze+pinch, microgestures, and custom gestures. Use when a test needs hand gestures instead of controllers, a hand shape that is not built in, or when switching between hands and controllers. |
| hz-meta-xr-operator-interaction-grab | `skills/hz-meta-xr-operator-interaction-grab/` | Grabs and manipulates Interaction SDK grabbables in Unity with Meta XR Operator on Meta VR and Horizon OS: hand grab, distance grab, and hinged lids, doors, and drawers. Use when a test must pick up, move, open, or pull an interactable. |
| hz-meta-xr-operator-interaction-poke | `skills/hz-meta-xr-operator-interaction-poke/` | Presses Interaction SDK poke interactables in Unity with Meta XR Operator on Meta VR and Horizon OS: 3D buttons, tilted keypads, and canvas UI buttons. Use when a test must press a button or PokeInteractable and verify the press registered. |
| hz-meta-xr-operator-unity-meta-quest | `skills/hz-meta-xr-operator-unity-meta-quest/` | Fixes Meta Quest device-only failures when testing Meta VR and Horizon OS Unity apps with Meta XR Operator: OpenXR controller profile, Development build, OVRRaycaster aim offset, capture consent, and sysprops. Use when Operator input works in the simulator but not on a Meta Quest device. |
| hz-meta-xr-operator-unity-test-mechanics | `skills/hz-meta-xr-operator-unity-test-mechanics/` | Runs AI-driven test attempts in Unity Meta VR and Horizon OS projects with a bounded 3-attempt retry loop: understand, set up, execute, evaluate, report. Use when asked to test a game mechanic or interaction in a Unity XR app with Meta XR Operator, including multiplayer behavior across a host and a client. |
| hz-meta-xr-operator-unity-cli-workflow | `skills/hz-meta-xr-operator-unity-cli-workflow/` | Runs a develop-test loop for Unity XR on Meta VR and Horizon OS in the XR Simulator: edits the live Editor with the `unity` CLI (scene edits, C# eval, compile, Play Mode) and verifies at runtime with Meta XR Operator. Use when iterating on a Unity XR scene without a physical device. |
| hz-android-2d-porting | `skills/hz-android-2d-porting/` | Ports existing Android 2D phone or tablet apps to Meta VR and Horizon OS: input adaptation (including Look and Pinch), panel layout, and store design requirements. For panel UI design, use hz-panel-designer. |
| hz-android-2d-readiness | `skills/hz-android-2d-readiness/` | Audits an Android 2D app's Meta VR and Horizon OS readiness before Store submission against the public 2D VRCs and Look and Pinch requirements. Use when asked whether a phone, tablet, or ported Android app is ready for Meta Quest or Meta VR Glasses. For fixes, use hz-android-2d-porting. |
| hz-api-upgrade | `skills/hz-api-upgrade/` | Upgrades Meta VR apps to newer Horizon OS SDK versions on any build path: migration guides, deprecated API replacements, and changelogs. Use when bumping SDK versions or fixing deprecation warnings. For Unity Meta XR SDK upgrades, use hz-unity-sdk-upgrade. |
| hz-unity-sdk-upgrade | `skills/hz-unity-sdk-upgrade/` | Upgrades Unity projects between Meta XR SDK versions for Meta VR and Horizon OS, including from Oculus Integration, grounded in current metavr docs. Use when moving to newer com.meta.xr packages or fixing post-upgrade compile or runtime errors. Unity only. |
| hz-immersive-designer | `skills/hz-immersive-designer/` | Reviews immersive VR/MR designs for Meta VR and Horizon OS: comfort, interaction patterns, spatial layout, and accessibility. Use during UX design or comfort review of Spatial SDK, Unity, Unreal, OpenXR, or WebXR apps. For 2D panel apps, use hz-panel-designer. |
| hz-iwsdk-webxr | `skills/hz-iwsdk-webxr/` | Builds WebXR experiences for Meta VR and Horizon OS with the Immersive Web SDK (IWSDK): ECS, Three.js, and spatial UI. Use for web-based VR/MR apps in the Quest Browser, or when IWSDK MCP tools report readiness failures, runtime errors, or invalid input. |
| hz-metavrx-layout-sdk | `skills/hz-metavrx-layout-sdk/` | Builds multi-window Meta VR and Horizon OS apps with the MetaVrx Layout SDK in Jetpack Compose or React Native: anchoring, offsets, window promotion, and lifecycle. Use when an Android app needs several app-owned panels. Not for immersive Spatial SDK scenes. |
| hz-metavrx-ui-set | `skills/hz-metavrx-ui-set/` | Builds Jetpack Compose app UI for Meta VR and Horizon OS with the MetaVrx UI Set: UiSetTheme, buttons, cards, dialogs, inputs, navigation, and icons, plus Gradle setup and migration from the Spatial SDK UI Set. Use when building or restyling Android panel UI. |
| hz-new-project-creation | `skills/hz-new-project-creation/` | Scaffolds new Meta VR and Horizon OS apps from scratch for Standard Android, Meta Spatial SDK, Unity, Unreal, or WebXR. Use once a build path is chosen; to choose, use hz-quest-verify-first. |
| hz-panel-designer | `skills/hz-panel-designer/` | Guides UI design for 2D panel apps on Meta VR and Horizon OS: panel sizing, readability, contrast, hit targets, hover and focus states, and navigation. Use when designing or reviewing an Android, React Native, or PWA panel interface. For immersive apps, use hz-immersive-designer. |
| hz-perfetto-debug | `skills/hz-perfetto-debug/` | Analyzes Meta VR and Horizon OS performance from Perfetto traces: frame timing, CPU/GPU bottlenecks, and render passes. Use when profiling frame drops, jank, or thermal issues on any build path. |
| hz-platform-sdk | `skills/hz-platform-sdk/` | Provides the Horizon Platform SDK API reference for Meta VR and Horizon OS Android/Kotlin apps: achievements, IAP, users, leaderboards, presence, and more. Use when calling a platform API or debugging its errors. Guided integration: hz-psdk-integration. Unity: hz-unity-platform-sdk. |
| hz-psdk-integration | `skills/hz-psdk-integration/` | Guides an interactive Horizon Platform SDK integration for Meta VR and Horizon OS Android/Kotlin apps. Use when adding IAP, achievements, or other platform features end to end. API details: hz-platform-sdk. |
| hz-quest-verify-first | `skills/hz-quest-verify-first/` | Verifies Meta Quest, Meta VR Glasses, and Horizon OS facts against current Meta docs via metavr, not training data. Meta VR Glasses is not Ray-Ban Meta. Use first for any Horizon OS question or code: Oculus/OVR/Meta XR packages, com.oculus.* or com.meta.* IDs, manifests, store rules, .meta files, developers.meta.com URLs, or an unclear build path. |
| hz-simpleperf-debug | `skills/hz-simpleperf-debug/` | Profiles Meta VR and Horizon OS app CPU performance with simpleperf: CPU hotspots and kernel overhead. Use when deciding whether an app is CPU-, memory-, or I/O-bound on device. |
| hz-spatial-sdk | `skills/hz-spatial-sdk/` | Builds and updates spatial Android apps for Meta VR and Horizon OS with the Meta Spatial SDK in Kotlin: ECS, 2D panels, 3D objects, and hybrid experiences. |
| hz-store-pwa | `skills/hz-store-pwa/` | Ships a web app to the Meta VR and Horizon OS Store as a PWA/TWA, 2D or immersive WebXR: hosting, web manifest and icons, bubblewrap packaging, Digital Asset Links, and ovr-platform-util upload. Use when deploying a web or WebXR app or packaging it for the Store. |
| hz-store-share | `skills/hz-store-share/` | Shares a Meta VR and Horizon OS build or APK with testers or friends through one unlisted `metavr store share` link: uploads or updates an APK, reads the link, and explains tester install. Use to set up a playtest or beta testing link, or to replace a leaked link. Not for Store release (hz-store-submit). |
| hz-store-submit | `skills/hz-store-submit/` | Guides Meta VR and Horizon OS app submission to the Meta Horizon Store for public release: store-readiness checks, assets, upload, and review tracking. For tester links, use `metavr store share`. |
| hz-unity-build-deploy | `skills/hz-unity-build-deploy/` | Builds, installs, and launches a Unity APK on Meta VR and Horizon OS devices from Unity CLI or batchmode, outside the Editor UI, with a logcat loop. Use when batchmode fails while the Editor has the project open, or for Unity build or Editor.log errors. |
| hz-unity-code-review | `skills/hz-unity-code-review/` | Reviews Unity code for Meta VR and Horizon OS: performance, rendering practices, and common VR pitfalls. Use during Unity code review or to diagnose Meta VR performance problems in Unity. |
| hz-unity-face-tracking | `skills/hz-unity-face-tracking/` | Drives ARKit-blendshape face models in Unity on Meta VR and Horizon OS using camera-based face tracking on Quest Pro or audio-driven A2E on Quest 2, Quest 3, Quest 3S, and Meta VR Glasses. Use when an FBX has the 52 ARKit blendshapes and needs expression animation. |
| hz-unity-fbx-import | `skills/hz-unity-fbx-import/` | Imports external FBX models into Unity projects for Meta VR and Horizon OS using complete URLs or absolute paths. Use when adding FBX files, 3D models, or other external assets. |
| hz-unity-meta-core-sdk | `skills/hz-unity-meta-core-sdk/` | Sets up and uses the Meta XR Core SDK (com.meta.xr.sdk.core) in Unity projects for Meta VR and Horizon OS via unity-cli: OVRManager, OVRCameraRig, passthrough, hand tracking, anchors, controller input, Scene API, and manifest generation. Use when the project already depends on com.meta.xr.sdk.core or the user asks to adopt it. Not for projects built on another XR rig, such as Unity OpenXR with an XR Interaction Toolkit XR Origin. |
| hz-unity-meta-mixed-reality-utility-kit | `skills/hz-unity-meta-mixed-reality-utility-kit/` | Builds scene-aware mixed reality in Unity for Meta VR and Horizon OS with MRUK: room and furniture data, spawning on anchors, world locking, raycasts, environment depth, Passthrough Camera Access, QR and keyboard tracking, and room sharing. Use for any MR feature that reads the real room. |
| hz-unity-meta-movement-sdk-retargeting | `skills/hz-unity-meta-movement-sdk-retargeting/` | Sets up and edits Meta Movement SDK body-tracking retargeting for a humanoid character in Unity on Meta VR and Horizon OS, starting from MSDKUtilityEditor.RunDefaultRetargetingSetup. Use when retargeting an FBX or prefab or hand-editing its retargeting JSON. Not for runtime retargeting code. |
| hz-unity-meta-quest-ui | `skills/hz-unity-meta-quest-ui/` | Configures Unity UI for Meta VR and Horizon OS: world-space canvases, TextMesh Pro, comfortable sizing and viewing distance, and interaction readiness. Use for UI, menus, or HUDs in a Unity VR project. |
| hz-unity-passthrough-camera-access | `skills/hz-unity-passthrough-camera-access/` | Accesses the Quest 3 and 3S passthrough RGB cameras in Unity on Meta VR and Horizon OS for computer vision and ML: frames, camera pose, intrinsics, permissions, and pixel-to-world rays. Use when feeding camera frames to a model or placing detections in 3D. Not for casting; use Media Projection. |
| hz-unity-placement | `skills/hz-unity-placement/` | Places objects in Unity scenes for Meta VR and Horizon OS by Renderer and Collider bounds, not pivots. Use when putting or stacking objects on, beside, behind, or a set distance from others. |
| hz-unity-platform-sdk | `skills/hz-unity-platform-sdk/` | Guides Horizon Platform SDK integration for Meta VR and Horizon OS Unity/C# apps: achievements, IAP, entitlements, users, leaderboards, challenges, presence, and more. Use when adding or debugging platform features in Unity. For Android/Kotlin, use hz-platform-sdk. |
| hz-unity-project-analyzer | `skills/hz-unity-project-analyzer/` | Builds and maintains a `.agent-docs/` knowledge base for Unity projects targeting Meta VR and Horizon OS. Use when asked to scan project structure, explain how a Unity system works, or refresh project docs after structural changes. |
| hz-unity-tmp-resources | `skills/hz-unity-tmp-resources/` | Imports and configures TextMesh Pro Essential Resources in Unity projects for Meta VR and Horizon OS. Use when setting up TMP UI or fixing missing TMP fonts or materials and pink or magenta text. |
| hz-vr-debug | `skills/hz-vr-debug/` | Debugs Meta VR and Horizon OS apps with the metavr CLI: logs and screenshots. Use when troubleshooting crashes, errors, or unexpected behavior on a device, or when a device is not found, unauthorized, or offline. |
| hz-xr-simulator-control | `skills/hz-xr-simulator-control/` | Drives a running Meta XR Simulator with `metavr xrsim` for Meta VR and Horizon OS (input, layers, runtime state) and picks between xrsim, ssim, capture, and tapedeck. Use when work targets a simulated device, xrsim fails to connect, or for Meta XR Operator issues in a simulator session. To install, use hz-xr-simulator-install-and-configure. |
| hz-xr-simulator-linux-vm | `skills/hz-xr-simulator-linux-vm/` | Runs OpenXR apps for Meta VR and Horizon OS on Meta XR Simulator on Linux without a GPU or display. Installs with metavr, sets up lavapipe and Xvfb, and enables Meta XR Operator and the Web XRSim browser viewer. Use when running XR Simulator on a Linux host or VM. For Godot games, also use hz-godot-vr-on-xr-simulator. |
| hz-godot-vr-on-xr-simulator | `skills/hz-godot-vr-on-xr-simulator/` | Builds Godot 4 OpenXR games for Meta VR and Horizon OS on Meta XR Simulator on Linux with software rendering. Installs Godot, starts from a VR template, playtests through Meta XR Operator, and shows the session in a browser. Use when building, running, testing, or showing a Godot VR game on XR Simulator. Requires hz-xr-simulator-linux-vm. |
| hz-xr-simulator-install-and-configure | `skills/hz-xr-simulator-install-and-configure/` | Installs the Meta XR Simulator and configures it into Unity, Unreal, or native OpenXR projects to test Meta VR and Horizon OS apps without a physical device. To control a running simulator, use hz-xr-simulator-control. |
| hz-quest-link | `skills/hz-quest-link/` | Sets up and troubleshoots Meta Horizon Link on Meta VR and Horizon OS, which streams Unity and Unreal editor sessions over USB or Wi-Fi. Use when connecting a Meta Quest device to a PC, or when Link shows a black screen, disconnects, or conflicts with the OpenXR runtime. |
| portal | `skills/portal/` | Builds and sideloads Android apps for Meta Portal devices with metavr, the Meta VR and Horizon OS development CLI: ADB enablement, no-GMS constraints, launcher manifest, PNG mipmap icons, camera capture, and the Gradle deployment loop. Use when targeting Portal, Portal+, Mini, Go, or Portal TV, or the com.facebook.portal package. |
| hz-unity-device-readiness | `skills/hz-unity-device-readiness/` | Audits Unity projects for Meta VR Glasses readiness on Horizon OS: controller-only input (OVRInput, XR Interaction Toolkit) needing hand tracking, eye gaze opportunities, and head-locked UI a narrower FoV clips. Use when adding hand tracking, pinch gestures, or gaze to a Unity app, or porting a Meta Quest app to Meta VR Glasses. |
| hz-react-native-expo | `skills/hz-react-native-expo/` | Builds and iterates on React Native apps for Meta VR and Horizon OS with Expo: Expo Go and Metro with Fast Refresh on the device, or development builds with expo-horizon-core and its `quest` product flavor. Use when building or running a React Native/Expo app on a device or setting up live reload. |
| hz-unity-meta-interaction-sdk | `skills/hz-unity-meta-interaction-sdk/` | Adds Meta XR Interaction SDK interactions in Unity for Meta VR and Horizon OS via QuickActionsAPI: grab (hand, distance, ray), poke, teleport, gaze, and UI canvases. Use when making an object grabbable, adding interactors or a rig, or baking interactions into a prefab. Defaults to the OVR backend. |
| hz-unity-vr-game-design | `skills/hz-unity-vr-game-design/` | Plans creative VR game design documents and build-task queues for Unity projects targeting Meta VR devices on Horizon OS, covering creative direction, player motivation and rewards, gameplay structure, optional narrative, and phase planning. Produces design artifacts only; never implements or validates the game. |
| hz-unity-vr-game-build | `skills/hz-unity-vr-game-build/` | Builds Unity VR games for Meta VR devices on Horizon OS from game_design_spec.md and build_tasks.md. Each invocation enriches or executes one phase task, verifies it, and exits. |
| hz-unity-vr-game-test | `skills/hz-unity-vr-game-test/` | Tests and iterates on Unity game phases for Meta VR and Horizon OS, records criterion evidence in the GDD, and routes creative changes back to the design skill. Use when the developer says 'test', 'run tests', 'iterate', 'fix', or provides gameplay feedback. |
| hz-unity-vr-game-bug-report | `skills/hz-unity-vr-game-bug-report/` | Triages bug reports for Unity games targeting Meta VR and Horizon OS. Detects an active build orchestrator, logs problems for it, or guides direct fixes when none is running. Use when users report gameplay bugs or request fixes. |
<!-- END GENERATED: skills-table -->

## Key tool: metavr

metavr is the primary action layer for the device-interacting skills in this repo. It runs as an MCP server or directly via command line.

```bash
# MCP server mode (for agent integration)
metavr mcp server

# Direct CLI
metavr device list
metavr app install ./app.apk
metavr perf capture
metavr docs search "hand tracking"
```

> If you use the npm distribution instead of the standalone binary, prefix with `npx -y` (or `bunx` for Bun users; no `-y` needed).

### metavr installs these skills, so the GitHub release is a contract

`metavr skills install` reads this repo's **published GitHub release**: it takes
`releases/latest`, resolves the tag to a commit, and installs `skills/*` from that
commit's tarball into the user's `~/.agents/skills`.

Two things follow for anyone publishing here:

- **A tag must never move.** metavr records the commit each tag resolved to and
  refuses to update when the same tag later points somewhere else, because a
  moved tag is indistinguishable from a compromise. Re-cutting a release breaks
  installed clients on purpose — publish a new version instead. Enabling GitHub
  immutable releases and tag protection would make this impossible rather than
  merely detected.
- **A release must be pushed and published.** metavr installs the published GitHub
  bundle, so changes in a local checkout are unavailable to users until the new
  release is published.

Each skill is validated on the way in: `SKILL.md` must parse, and its frontmatter
`name` must equal its directory name. One invalid skill fails the whole bundle, so
a malformed skill blocks the release for all of them rather than shipping partially.

**Deprecating or removing a skill is unaffected by any of that.** Tag immutability
constrains republishing *an already-published version*, not what the next version
contains. To retire a skill, remove its directory from the next published bundle and cut
a new release. On the next `metavr skills update`, a user who has it installed
gets it removed — but only if it is still byte-identical to what metavr wrote. A
copy the user edited is kept and reported as no longer published, so retiring a
skill upstream never silently deletes someone's local work. `metavr skills update
--check` lists the pending removals before anything is touched.

Plugin versions must increase across releases. Keep the version declarations in all
plugin and marketplace manifests in sync; the bundle version is independent of the metavr CLI
version. Do not lower a bundle version to match a CLI release number.

## Directory structure

```
.
├── .plugin/                 # Older Open Plugins manifest + marketplace
├── .claude-plugin/          # Claude Code plugin metadata
├── .cursor-plugin/          # Cursor plugin manifest
├── .codex-plugin/           # Codex plugin manifest
├── .agents/plugins/         # Codex / Open Plugins repo marketplace
├── .github/plugin/          # GitHub Copilot CLI plugin metadata
├── .mcp.json                # Shared MCP server configuration
├── plugin.json              # Agent Plugins manifest
├── mcp.json                 # Agent Plugins MCP server configuration
├── docs/                    # Generated metavr CLI reference
├── gemini-extension.json    # Gemini extension manifest
├── server.json              # MCP Registry entry for metavr
├── skills/
│   └── ...
├── AGENTS.md                # This file
├── CLAUDE.md                # Same guide for Claude Code
├── CODE_OF_CONDUCT.md
├── CONTRIBUTING.md
├── SECURITY.md
├── LICENSE                  # Apache 2.0
└── README.md
```

## Guidelines for agents working in this repo

- **Do not duplicate generic metavr docs.** If a skill needs baseline metavr command guidance, prefer `docs/metavr-cli.md` or `skills/metavr-cli/`.
- **Keep SKILL.md under 500 lines.** Move detailed content to `references/` files.
- **References should be one level deep.** SKILL.md links to `references/*.md`. Reference files should not link to other reference files.
- **Descriptions must be third-person.** Use "Analyzes..." not "Analyze...". Include "Meta VR" and "Horizon OS" in every skill description.
- **Be concise.** Agents already know general programming concepts. Only document Meta VR-specific details, metavr commands, and platform-specific gotchas.
