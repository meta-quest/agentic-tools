# Unity CLI — Installation, Syntax, and Command Selection

Use the official Unity CLI for Editor and Unity scene-internal operations. Live-editor commands are provided by the `com.unity.pipeline` package; the CLI and Pipeline package are required together.

## Table of Contents

- [Install the CLI](#install-the-cli)
- [Check the environment](#check-the-environment)
- [Command syntax](#command-syntax)
- [Command selection hierarchy](#command-selection-hierarchy)
- [Common authoring loop](#common-authoring-loop)
- [Scripts, compilation, and logs](#scripts-compilation-and-logs)
- [Play mode and visual evidence](#play-mode-and-visual-evidence)
- [Unattended verification](#unattended-verification)
- [Subsystem boundaries](#subsystem-boundaries)
- [Failure policy](#failure-policy)

## Install the CLI

Check whether the CLI is already available:

```bash
unity --version
```

If it is missing, install the beta channel and then reopen the shell or add the install directory to `PATH`.

```bash
# macOS / Linux
curl -fsSL https://public-cdn.cloud.unity3d.com/hub/prod/cli/install.sh | UNITY_CLI_CHANNEL=beta bash
```

```powershell
# Windows PowerShell
$env:UNITY_CLI_CHANNEL = 'beta'
irm https://public-cdn.cloud.unity3d.com/hub/prod/cli/install.ps1 | iex
```

Verify with `unity --version`. Update an existing installation with `unity upgrade`.

The CLI is self-contained and does not require the Unity Hub application. Its default install location is `%LOCALAPPDATA%\Unity\bin` on Windows and under `~/.local/` on macOS/Linux.

## Check the Environment

Use current Unity CLI v1.x commands; the older `unity projects info` and `unity editors --installed` forms do not exist.

```bash
unity doctor --format json
unity projects list --format json
```

- `unity doctor` reports the CLI version, authentication state, licensing environment, and installed Editor versions. Confirm the version in `ProjectSettings/ProjectVersion.txt` is installed. Use `unity install <version>` or Unity Hub if it is missing.
- `unity projects list` confirms the project path, Editor version, build target, and render pipeline. Registration is useful diagnostics but is not required by `unity open`, `unity test`, or `unity build`.
- Headless `unity test` and `unity build` require healthy authentication and licensing. Use `unity auth login` when `unity doctor` reports that authentication is missing.
- Live-editor `unity command` operations require an open Editor and `com.unity.pipeline`. For unattended runs, pin the required package version in `Packages/manifest.json` rather than starting an interactive package-install flow; see [Required package](pipeline-http-api.md#required-package) for the version and capability check.

Confirm the running bridge and the available command set:

```bash
unity pipeline list
unity --proxy-disable --format json list
unity --proxy-disable --format json command editor_status
```

Expected state: `status` is `ready` and `compiling` is `false`.

## Command Syntax

Global options go **before** the `command` subcommand:

```bash
unity --proxy-disable --format json command <tool> [--key value ...]
```

- Global flags are `--proxy-disable`, `--no-banner`, and `--format json`. Placed after the `command` subcommand they are swallowed as tool arguments, so the ordering above is required, not stylistic.
- Use **`--proxy-disable`** when proxy environment variables redirect localhost traffic through a proxy. The examples enable it so requests to the local Pipeline bridge stay local.
- Structured command arguments use `--key value`. A bare JSON positional is not parsed as filters.

For headless operations, the project path is positional:

```bash
unity test "$UNITY_PROJECT_PATH" --mode EditMode --output ./Logs/test-editmode.xml
unity build "$UNITY_PROJECT_PATH" --target Android --execute-method Builder.AndroidBuild --output-path ./build.apk
```

## Command Selection Hierarchy

Choose the narrowest command that preserves the required behavior.

### 1. Prefer structured commands

Use typed commands for ordinary scene inspection and mutation:

```bash
unity --proxy-disable --format json command get_scene_hierarchy
unity --proxy-disable --format json command find_gameobjects --name "Panel"
unity --proxy-disable --format json command create_gameobject --name "Panel"
unity --proxy-disable --format json command add_component --target <handle> --type "UnityEngine.BoxCollider"
unity --proxy-disable --format json command set_transform --target <handle> --position "0,1,-2"
unity --proxy-disable --format json command get_component_properties --target <handle>
unity --proxy-disable --format json command set_component_properties --target <handle> --properties '{"enabled":true}'
unity --proxy-disable --format json command save_scene
```

Structured commands provide typed arguments, validation, and predictable JSON. Do not replace them with C# string evaluation. `find_gameobjects` and `get_scene_hierarchy` return the `instanceId`/handles that later commands take as `--target`.

### 2. Use `eval` for a short one-off gap

Use `eval` only when no structured command exposes the needed value or small edit. Return values directly:

```bash
unity --proxy-disable --format json command eval 'return UnityEngine.Application.dataPath;'
unity --proxy-disable --format json command eval 'return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;'
```

Keep an `eval` body short and ad hoc. A bare expression needs `return`; terminate statements with semicolons. Mark persistent editor changes dirty and save them.

### 3. Use `run_script` or `eval_file` for substantial code

Use a file when C# is repeatable, parameterized, multi-step, SDK-specific, or too large to audit safely in shell quoting:

```bash
unity --proxy-disable --format json command run_script \
  --file AgentScripts/GetBounds.cs \
  --entry GetBounds.Run \
  --args '[["Cube","Table"]]'

unity --proxy-disable --format json command eval_file --path AgentScripts/SceneCheck.cs
```

Keep shared helpers outside `Assets/` unless the project intentionally needs them as source. Return structured results instead of logging them as the primary output. Use this path for repeated bounds, physics, and raycast checks.

### 4. Add a custom `[CliCommand]` only for a stable capability

A frequently reused capability with a stable contract may justify a custom `[CliCommand]`. Do not add one for a single check. If the command implementation belongs outside the current skill or project scope, flag it as a follow-up instead of widening the change.

## Common Authoring Loop

Inspect and mutate the Editor scene with structured commands, then save:

```bash
unity --proxy-disable --format json command get_scene_hierarchy
unity --proxy-disable --format json command find_gameobjects --name "Target"
# Apply the narrow structured mutation.
unity --proxy-disable --format json command save_scene
```

## Scripts, Compilation, and Logs

Create scripts through the CLI, require the explicit recompile request to succeed, then check completion status and error logs before using the new type:

```bash
unity --proxy-disable --format json command create_script --path "Assets/Scripts/Foo.cs" --contents "..."
unity --proxy-disable --format json command recompile
unity --proxy-disable --format json command recompile_status  # poll until completed/up_to_date
unity --proxy-disable --format json command get_console_logs --severity error
```

`recompile` works even while the Editor is unfocused. `recompile_status` reports completion, not success: poll it within the bounded retry budget until it reports `completed` or `up_to_date`, then read the console. Zero new error and exception entries is the completion bar; an intermediate compile transition may be hidden by domain reload and is not required.

## Play Mode and Visual Evidence

Enter play mode, poll `editor_status` until `playMode: playing` with compilation and domain reload complete, run the checks, then stop play mode as the last runtime action:

```bash
unity --proxy-disable --format json command editor_play
unity --proxy-disable --format json command editor_status
unity --proxy-disable --format json command capture_game_view
unity --proxy-disable --format json command capture_scene_view
unity --proxy-disable --format json command editor_stop
```

Use `capture_game_view` for the player-camera result and `capture_scene_view` only when an editor-camera view is explicitly required. Use `screenshot` when a filesystem artifact of the player Game view is required; record and verify the path the CLI returns. The path confirms where the capture was saved, not what it shows.

**Do not load inline/base64 capture data into the model context.** A base64 image costs roughly 70K tokens, and `capture_game_view` / `capture_scene_view` may return `savedPath: null`. Inspect a downscaled preview or a crop of the saved image against the visual criterion and keep the original as evidence. If the preview is unavailable or inconclusive, leave the criterion unverified. If the preview shows the wrong result, record a visual failure rather than a missing capture.

Exit play mode before making persistent changes to scripts, scenes, or settings — edits made in play mode are discarded.

## Unattended Verification

Unattended game-skill verification runs through the shipped `pipeline_exec.py` helper rather than bare CLI calls, because it adds bounded domain-reload polling, descriptor/token refresh, and capture-file normalization. The helper is the supported route to the Pipeline HTTP endpoint; do not hand-compose `curl` or `Invoke-RestMethod` requests against that endpoint.

A connection error during domain reload is retryable, not a failure. After `editor_play` the server may drop requests for several seconds or report `domainReloadInProgress: true`. Re-read `Library/Pipeline/.unity-pipeline-port` if requests fail outright — the watchdog can restart the server on a new port and token after a reload. Only failure to recover within the bounded verification budget is a genuine failure; record the exact call and error.

## Subsystem Boundaries

- **Unity CLI through Pipeline:** Editor state, scene internals, GameObjects, components, scripts, compilation, console logs, play-mode lifecycle, and Editor/Game-view capture.
- **Meta XR Operator:** runtime `unity_*` perception plus `openxr_*` head/controller poses and input, available only after play mode starts. Do not replace supported runtime operations with Editor-side `eval`.
- **MetaVR:** tool installation, XRSIM/operator setup, devices, deployment, logs, documentation, profiling, and result collection. Do not use MetaVR for Unity scene internals.
- **XRSIM capture:** follow the VR game skill's XRSIM rules. `openxr_capture_composited_image` is unsafe in the documented macOS/XRSIM configuration, so use Pipeline capture there.

## Failure Policy

If the CLI is absent and cannot be installed, the required Editor version cannot be opened, or the Pipeline bridge remains unavailable after setup, output `SIGNAL:UNITY_CLI_UNAVAILABLE` with the exact failing command and error.

Compilation and domain reload are transient states, not immediate failures. Poll `recompile_status` and `editor_status` within the workflow's bounded retry budget before declaring the bridge unavailable.
