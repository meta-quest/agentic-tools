# Meta XR Operator / XRSIM Rules

## Prerequisites
- For general Meta XR Operator setup and orientation, run `metavr xroperator readme` and `metavr xroperator status`
- This document covers **VR game-specific** usage patterns
- Unity must be in **Play Mode** with an active XR session before Meta XR Operator tools work

## Coordinate Conversion
- **Position:** OpenXR negates Z from Unity. Unity Z=32 → OpenXR Z=-32
- **Orientation:** OpenXR negates X and Y quaternion components. Unity quat [0, 0.707, 0, 0.707] → OpenXR [0, -0.707, 0, 0.707]
- **Head pose is relative to rig, not world:** `set_head_pose` with `local_floor` sets position relative to OVRCameraRig. To reach world position W: `local = W - rigPosition`, then convert to OpenXR
- Always use `convert_unity_pose_to_openxr` / `convert_openxr_pose_to_unity` tools before setting poses

## Movement Speeds (Variable)
- Forward: ~3-6 m/s, Strafe: ~2-7 m/s, Backward: ~2.5 m/s
- **Speeds vary wildly** when Editor queries or domain reloads pause/slow the game. Accumulated thumbstick input can process as a burst when the game resumes
- **NEVER use fixed sleep durations to estimate distance.** Always use a feedback loop:
  1. Set thumbstick for a SHORT burst (0.3-0.5s)
  2. STOP (set to 0)
  3. Read position
  4. Compare to target, repeat
- For diagonal movement, set both X and Y simultaneously (e.g., X=0.3, Y=1.0 for rightward drift)

## Input Injection
- Controller **pose** injection works reliably for both grip and aim poses
- Setting the aim pose separately can override the grip pose orientation — set grip pose AFTER aim pose, or verify mode didn't change


## XRSIM Readiness
- The XRSIM frontend can remain in `READY` between play-mode sessions instead of advancing to `FOCUSED`; controllers then do not bind and input is not received.
- Before each play-mode entry, close a prior frontend with `metavr xrsim app quit` when it is running, then call `metavr xrsim app ensure-running`.
- Enter play mode only after compilation/domain reload completes. Poll `openxr_get_session_info` until the session is `FOCUSED`, then call `openxr_get_head_pose` and require finite values with a pose that is not all zeros before driving input.
- If readiness fails, stop play mode and repeat the public XRSIM lifecycle within the bounded attempt budget.
- Do not set a raw `[0,1,0,0]` head orientation; preserve a queried orientation or use a validated quaternion.

## Runtime Query Ordering
- Keep Meta XR Operator input sequences contiguous: perform the input first, then query state through its runtime `unity_*` tools.
- Avoid alternating runtime input with Editor-side Unity CLI checks. Use a Pipeline-backed `run_script` only for scene-internal data the runtime tools do not expose.

## XRSIM Limitations
- Use Pipeline `capture_game_view` through `pipeline_exec.py capture` for XRSIM screenshots. Do not call `openxr_capture_composited_image` in this workflow.
- If the session remains `READY`, stop play mode and repeat the public XRSIM lifecycle above
- Cannot simulate two-handed interactions, weapon swing velocity, or bow mechanics
- XRSIM locomotion controller pose doesn't follow ISDK rig teleports

## Pipeline Command Issues
- If a Unity CLI command stalls during domain reload, poll `recompile_status` and `editor_status` before retrying.
- Avoid Editor actions that open blocking dialogs during unattended sessions.
- If no response arrives in ~30 seconds, check whether Unity is running (`ps aux | grep Unity`). Report a crash immediately; otherwise wait for the Pipeline bridge to become ready.
