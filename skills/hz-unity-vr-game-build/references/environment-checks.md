# Environment Checks — Step 1 Full Verification Procedures

## Table of Contents
- [Unity CLI Pre-Flight](#unity-cli-pre-flight)
- [Unity Pipeline HTTP API (REQUIRED — editor control)](#unity-pipeline-http-api-required--editor-control)
- [Project Path Verification](#project-path-verification)
- [Scene Verification](#scene-verification)
- [XRSIM/Meta XR Operator 3-Attempt Retry](#xrsimmeta-xr-operator-3-attempt-retry)
- [MetaVR CLI Functional Test](#metavr-cli-functional-test)
- [Related references](#related-references)

## Unity CLI Pre-Flight

The Unity CLI is required for Editor and scene-internal operations. Follow [Unity CLI — Installation, Syntax, and Command Selection](unity-cli.md) for installation, current v1.x syntax, the structured-command hierarchy, script compilation, and subsystem boundaries.

**Gate:**
1. `unity --version` must succeed. If the CLI is missing, install it using [unity-cli.md](unity-cli.md#install-the-cli), then re-check.
2. `unity doctor --format json` must list the project's required Editor version from `ProjectSettings/ProjectVersion.txt`.
3. `unity projects list --format json` should report the project path, version, target, and render pipeline.
4. Headless `unity test`/`unity build` additionally require healthy authentication and licensing; live-editor commands are checked through the Pipeline gate below.

If the CLI is absent and cannot be installed or the required Editor cannot be opened, output `SIGNAL:UNITY_CLI_UNAVAILABLE` with the failing command and error, then exit.

## Unity Pipeline HTTP API (REQUIRED — editor control)

Editor control for unattended runs (your agent's non-interactive mode, for example `claude -p`) — enter play mode (→ XRSIM launches), query state, and capture the sim — goes through the `com.unity.pipeline` local HTTP API, always driven via the `pipeline_exec.py` helper (never hand-composed curl). **Requires `com.unity.pipeline` ≥ `0.3.1-exp.1`** (for `capture_game_view` support) plus the Unity CLI.

**Gate:** `python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" editor_status` must return `{"status":"ready","compiling":false}`. If the descriptor file is missing or the server returns `401`, the package isn't installed or the editor isn't open — resolve before any XRSIM verification. The Pipeline API has **no runtime input injection**, so scripting a controller/hand grab still needs Meta XR Operator tools exposed through Meta VR CLI or an on-device test.

Full setup, install, helper usage, context discipline, key commands, and the input-injection gap live in **[pipeline-http-api.md](pipeline-http-api.md)**.

The `ORCHESTRATOR PRE-VERIFIED ENVIRONMENT` note skips editor-control and project
path checks only; scene verification still runs after Step 1c enrichment.

## Project Path Verification

Run `unity --proxy-disable --format json command eval 'return UnityEngine.Application.dataPath;'`. The returned path must contain your working directory name. If it does not, output `SIGNAL:UNITY_CLI_UNAVAILABLE` and exit.

## Scene Verification

Run `unity --proxy-disable --format json command eval 'return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;'` and verify it matches the expected scene for the current phase.

**Read `scene-config.json`** after Step 1c enrichment. Phase names are top-level
keys (not nested under a `phases` wrapper); each has `scenes` (allowed) and
`frozen` (must not be modified). Example:
```json
{ "prototype": { "scenes": ["Assets/Scenes/Testbed.unity"], "frozen": [] } }
```
**If `scene-config.json` is missing:** Step 1c inventories `Assets/Scenes/`. A
single valid scene can seed the current phase deterministically. Multiple
plausible scenes remain ambiguous and emit `SIGNAL:TASK_NEEDS_SCENE_TARGET`;
interactive use asks the user to confirm, while unattended use exits without
guessing.

**Rules:**
- Active scene is a frozen scene for the phase → make no changes; log a warning and EXIT.
- Active scene matches no expected scene for the phase → make no scene changes; log a warning and EXIT (the user must load the correct scene first).
- **Shared scripts are append-only across phase boundaries.** New public methods OK; changing signatures, removing methods, or altering behavior requires a versioned copy (`ClassName_v{N}.cs`).

## XRSIM/Meta XR Operator 3-Attempt Retry

XRSIM and XR Operator runtime tools are offline until Unity enters play mode. Do not declare them unavailable without up to three complete attempts.

**Install and project readiness (once):**

1. Confirm `xrsim` and `xroperator` in `metavr tools list`; install missing tools with `metavr tools install xrsim` and `metavr tools install xroperator`.
2. Run `metavr xroperator enable` and `metavr xroperator status`. XR Operator is mandatory for runtime input and perception; if installation, enablement, or status fails, do not enter the attempt loop. During Step 1, emit `SIGNAL:META_XR_OPERATOR_PROXY_DOWN` and exit; during a selected Step 2 probe, return the exact readiness failure immediately as a non-budget cause.
3. Query `UnityEditor.PlayerSettings.runInBackground` through Unity CLI. If false, set it to true through Unity CLI and verify the returned value. An unfocused Editor must continue advancing play-mode frames for XRSIM input to work.

**Each attempt:**

1. Stop play mode. If a prior frontend is running, close it with `metavr xrsim app quit`; then run `metavr xrsim app ensure-running`.
2. Run `pipeline_exec.py wait_playing` and poll through compilation/domain reload.
3. Query `UnityEngine.Time.frameCount` twice several seconds apart; require it to advance.
4. Confirm an attached runtime: `metavr xrsim runtime list --format json --timeout 2` lists at least one runtime, and `metavr xrsim runtime ping --format json` exits 0 with `"message": "pong"`. Let `runtime ping` decide why: `[]` from `runtime list` is not conclusive, because newer metavr also prints it when the frontend is down. `state: no_app_connected` (newer metavr, exit 0) or a non-zero exit with `…no app is connected…` means the app has not attached yet: re-check a few seconds apart for up to a minute; if it still answers that way, this attempt has failed, so restart it. `state: not_running` or `XR Simulator is not running…` means the frontend is down: run the `start_command` it prints (or `metavr xrsim app ensure-running`) before checking again, rather than waiting. Any other non-zero exit (several runtimes, a runtime that stopped responding, a `--runtime-addr` without a port, a gRPC error) is not a wait-and-retry condition: handle it with the error table in `hz-xr-simulator-control` (for several runtimes, pin one with `--runtime-addr`) or report it.
5. Call `openxr_get_session_info`. If the XR tools are unavailable, retry. If the session is not `FOCUSED`, wait and retry the query for up to 20 seconds before restarting the attempt.
6. Once `FOCUSED`, call `openxr_get_head_pose` and require finite values with a pose that is not all zeros. Inspect the live tool list and require `openxr_set_head_pose`, `openxr_set_controller_pose`, and `openxr_set_controller_input`.
7. Save a Pipeline Game-view capture and verify `ok:true` plus a non-trivial byte count.
8. Stop play mode as the final runtime action.

After three failed runtime attempts, preserve the exact failing call and error, then route one signal based on why this lifecycle ran:

- During the normal Step 1 environment gate, XR Operator unavailable/disconnected emits `SIGNAL:META_XR_OPERATOR_PROXY_DOWN`; a session that never reaches `FOCUSED` emits `SIGNAL:META_XR_OPERATOR_NOT_FOCUSED`. Exit after that single signal.
- During a selected Step 2 transient probe, return the failure classification and evidence to the problem/task handler without emitting a signal here. Step 2 persists the cross-invocation counter and emits the invocation's single `SIGNAL:DONE`.

Use only public MetaVR/Pipeline lifecycle commands; do not recover simulator binaries, ports, or child processes directly.

## MetaVR CLI Functional Test

Run `metavr docs search "Unity setup"`. It must return a non-empty list of results. If unavailable, continue without docs (not a blocking dependency).

## Related references

Content that used to live here (not Step-1 environment gates) now has its own files:
- **Animated characters** (bone-based vs procedural, prefab checklist): [animated-model-verification.md](animated-model-verification.md)
- **Runtime UI panels** (overlap detection, play-mode verification): [runtime-ui-verification.md](runtime-ui-verification.md)
