# Environment Checks — Step 1 Full Verification Procedures

## Table of Contents
- [Unity CLI Pre-Flight](#unity-cli-pre-flight)
- [Unity CLI/Pipeline Functional Test](#unity-clipipeline-functional-test)
- [Project Path Verification](#project-path-verification)
- [Scene Verification](#scene-verification)
- [XRSIM/Meta XR Operator 3-Attempt Retry](#xrsimmeta-xr-operator-3-attempt-retry)
- [MetaVR CLI Functional Test](#metavr-cli-functional-test)
- [Related references](#related-references)

## Unity CLI Pre-Flight

The Unity CLI is required for Editor and scene-internal operations. Check `unity --version`, then run `unity doctor --format json` and `unity projects list --format json`. Confirm the project's version from `ProjectVersion.txt` is installed and the project path is recognized. Headless `unity test` additionally requires healthy authentication and licensing.

If the CLI is absent and cannot be installed, the required Editor is unavailable, or the Pipeline command bridge cannot be reached after setup, print `[TEST] Pre-flight FAIL: <reason>`, output `SIGNAL:UNITY_CLI_UNAVAILABLE`, and exit.

## Unity CLI/Pipeline Functional Test

Prove the live Editor bridge works rather than checking configuration alone:

1. `unity --proxy-disable --format json command editor_status` must return a ready Editor state.
2. `unity --proxy-disable --format json command get_console_logs --severity error` must return without a transport error (an empty result is valid).
3. If either fails during compilation or domain reload, retry up to 3 times with a 20-second delay. If all retries fail, output `SIGNAL:UNITY_CLI_UNAVAILABLE` and exit immediately.

## Project Path Verification

Run `unity --proxy-disable --format json command eval 'return UnityEngine.Application.dataPath;'`. The returned path must contain your working directory name. If it does not, output `SIGNAL:UNITY_CLI_UNAVAILABLE` and exit.

## Scene Verification

Run `unity --proxy-disable --format json command eval 'return UnityEngine.SceneManagement.SceneManager.GetActiveScene().name;'` and verify it matches the expected scene for the current phase.

**Read `scene-config.json`** (project root, created by the `hz-unity-vr-game-build` skill during its Step 1c Task Enrichment) for the phase→scene mapping. Phase names are top-level keys (NOT nested under a `"phases"` wrapper); look up the current phase directly. Each has `scenes` (allowed) and `frozen` (must NOT be modified). Example:
```json
{ "prototype": { "scenes": ["MyPrototypeScene"], "frozen": [] } }
```
**If `scene-config.json` is missing:** create a default by scanning `Assets/Scenes/` and asking the user to confirm the mapping — do not guess.

**Rules:**
- Active scene is a frozen scene for the phase → make no changes; log a warning and EXIT.
- Active scene matches no expected scene for the phase → make no scene changes; log a warning and EXIT (the user must load the correct scene first).
- **Shared scripts are append-only across phase boundaries.** New public methods OK; changing signatures, removing methods, or altering behavior requires a versioned copy (`ClassName_v{N}.cs`).

## XRSIM/Meta XR Operator 3-Attempt Retry

XRSIM and XR Operator runtime tools are offline until Unity enters play mode. Do not declare them unavailable without up to three complete attempts.

**Install and project readiness (once):**

1. Confirm `xrsim` and `xroperator` in `metavr tools list`; install missing tools with `metavr tools install xrsim` and `metavr tools install xroperator`.
2. Run `metavr xroperator enable` and `metavr xroperator status`.
3. Query `UnityEditor.PlayerSettings.runInBackground` through Unity CLI. If false, set it to true through Unity CLI and verify the returned value. An unfocused Editor must continue advancing play-mode frames for XRSIM input to work.

**Each attempt:**

1. Stop play mode. If a prior frontend is running, close it with `metavr xrsim app quit`; then run `metavr xrsim app ensure-running`.
2. Enter play mode through Unity Pipeline and poll through compilation/domain reload.
3. Query `UnityEngine.Time.frameCount` twice several seconds apart; require it to advance.
4. Confirm an attached runtime: `metavr xrsim runtime list --format json --timeout 2` lists at least one runtime, and `metavr xrsim runtime ping --format json` exits 0 with `"message": "pong"`. Let `runtime ping` decide why: `[]` from `runtime list` is not conclusive, because newer metavr also prints it when the frontend is down. `state: no_app_connected` (newer metavr, exit 0) or a non-zero exit with `…no app is connected…` means the app has not attached yet: re-check a few seconds apart for up to a minute; if it still answers that way, this attempt has failed, so restart it. `state: not_running` or `XR Simulator is not running…` means the frontend is down: run the `start_command` it prints (or `metavr xrsim app ensure-running`) before checking again, rather than waiting. Any other non-zero exit (several runtimes, a runtime that stopped responding, a `--runtime-addr` without a port, a gRPC error) is not a wait-and-retry condition: handle it with the error table in `hz-xr-simulator-control` (for several runtimes, pin one with `--runtime-addr`) or report it.
5. Call `openxr_get_session_info`. If the XR tools are unavailable, retry. If the session is not `FOCUSED`, wait and retry the query for up to 20 seconds before restarting the attempt.
6. Once `FOCUSED`, call `openxr_get_head_pose` and require finite values with a pose that is not all zeros. Inspect the live tool list and require `openxr_set_head_pose`, `openxr_set_controller_pose`, and `openxr_set_controller_input`.
7. Save a Pipeline Game-view screenshot and verify the returned path.
8. Stop play mode as the final runtime action.

After three failed attempts:

- XR Operator calls remain unavailable or disconnected: output `SIGNAL:META_XR_OPERATOR_PROXY_DOWN` and block XR-Operator-dependent checks.
- The OpenXR session never reaches `FOCUSED`: output `SIGNAL:META_XR_OPERATOR_NOT_FOCUSED` and block XRSIM-required checks.

Use only public MetaVR/Pipeline lifecycle commands; do not recover simulator binaries, ports, or child processes directly.

## MetaVR CLI Functional Test

Run `metavr docs search "Unity setup"`. It must return a non-empty list of results. If unavailable, continue without docs (not a blocking dependency).

## Related references

Content that used to live here (not Step-1 environment gates) now has its own files:
- **Animated characters** (bone-based vs procedural, prefab checklist): [animated-model-verification.md](animated-model-verification.md)
- **Runtime UI panels** (overlap detection, play-mode verification): [runtime-ui-verification.md](runtime-ui-verification.md)
