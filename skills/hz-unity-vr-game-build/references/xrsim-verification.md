# XRSIM Verification — Mandatory Interactive Tests

> **Editor control & capture mechanism:** drive the live editor through Unity CLI and the **Pipeline HTTP API** (`editor_play` / `editor_status` / `capture_game_view` / `capture_scene_view` / `editor_stop`) — see [SKILL Step 4c](../SKILL.md) and [Unity Pipeline HTTP API](pipeline-http-api.md). Prefer structured commands, use `eval` for one-off checks, and use a checked-in/shared `run_script` helper for repeatable bounds, physics, or raycast checks. Use `pipeline_exec.py capture <path>` when the screenshot must be normalized to an exact output path.
>
> **Input-injection gap:** tests that DRIVE input — teleporting the player (`openxr_set_head_pose`) or pushing a thumbstick (`openxr_set_controller_input`) — use **Meta XR Operator tools exposed through Meta VR CLI**, which the Pipeline API does NOT provide. Those require Meta XR Operator (play-mode OpenXR) or an on-device test — mark just those sub-checks BLOCKED with the reason. The Pipeline API can save a frame for visual checks. Inspect it against the expected result; a successful capture alone does not verify the layout.

## Table of Contents
- [When These Tests Apply](#when-these-tests-apply)
- [Floor Stability Test](#floor-stability-test)
- [Boundary Wall Blocking Test](#boundary-wall-blocking-test)
- [Safety Net Fall-Through Test](#safety-net-fall-through-test)
- [Visual Verification](#visual-verification)
- [Pipeline Capture Workarounds](#pipeline-capture-workarounds)
- [Genuinely Device-Only Tests](#genuinely-device-only-tests)
- [Tests That Are NEVER Device-Only](#tests-that-are-never-device-only)

## When These Tests Apply

This section applies to ALL tasks that build platforms, levels, floors, boundary walls, safety nets, climbing walls, or any walkable geometry. It ALSO applies to code changes that affect what the player sees — scene loading, object visibility, UI creation, renderer enable/disable, material assignment, camera behavior. The test is whether the outcome is VISIBLE to the player, not whether the change is to a .cs or .unity file.

If the problem entry explicitly requires XRSIM verification, these tests are MANDATORY regardless of fix type.

These tests run reliably in XRSIM and MUST be run for every new level/platform — they are NOT device-only.

Marking these as "BLOCKED — pending device" is NOT acceptable — they are XRSIM-testable.

**Play-mode lifecycle (enter once, STOP at the end).** Enter play mode once via the Pipeline API `editor_play`, then poll `editor_status` until `playMode:"playing"` + `domainReloadInProgress:false` (recover from the domain reload; re-read `Library/Pipeline/.unity-pipeline-port` if the port stops responding). Run all applicable captures (`capture_game_view` / `capture_scene_view`), and when finished **exit with `editor_stop` as the LAST play-mode action** — confirm `editor_status` returns `playMode:"stopped"`. Never leave the editor in play mode when the iteration ends: it forces the orchestrator to stop-and-restart Unity next iteration and can wedge the XRSIM/OpenXR session at `READY`. See SKILL.md Step 4e. (Input-driven tests below additionally need meta-xr-operator — see the callout at the top.)

## Floor Stability Test

Per new level:
1. Teleport player to the level center via `openxr_set_head_pose` (convert Unity to OpenXR coords)
2. Wait 2 seconds
3. Read the player's world pose with Meta XR Operator `unity_get_world_pose`
4. Verify Y >= floor surface Y (player standing, not falling through)
5. PASS/FAIL — no device needed

## Boundary Wall Blocking Test

Per new level:
1. Position player 1m inside each boundary wall
2. Set thumbstick input toward the wall (`openxr_set_controller_input` left thumbstick Y=1.0 or X=+/-1.0)
3. Wait 1 second, then stop input (thumbstick to 0)
4. Read player position with Meta XR Operator `unity_get_world_pose` — verify player did NOT pass through the wall
5. Repeat for all 4-5 boundary walls on the level
6. PASS/FAIL — no device needed

## Safety Net Fall-Through Test

One per iteration that adds safety nets:
1. Teleport player to Y=-20 (or below the lowest floor)
2. Wait 3 seconds
3. Read player position with Meta XR Operator `unity_get_world_pose` — verify player was teleported to a safe position (spawn point or last floor)
4. PASS/FAIL — no device needed

## Visual Verification

Per new level:
1. Move the SceneView pivot to the new level with a one-off `unity --proxy-disable command eval` that sets `SceneView.lastActiveSceneView.pivot`
2. Call Pipeline `capture_scene_view` (or `pipeline_exec.py capture <path> scene`) — **do NOT skip visual verification.**
3. Verify the screenshot shows correct layout — ground, walls, and the features the level should contain
4. Take a second screenshot from a different angle if the first doesn't show all walls
5. PASS/FAIL — no device needed

## Pipeline Capture Workarounds

If `capture_scene_view` returns an image that does not match the expected pivot position, try:
1. Run a one-off `eval` calling `SceneView.lastActiveSceneView.Repaint()`, then wait 1 second before capture
2. Set several SceneView pivots/orientations with short `eval` calls and capture each angle
3. Set the SceneView to a top-down orthographic orientation with `eval`, then call `capture_scene_view`

Do NOT mark visual tests as BLOCKED without trying all 3 alternatives.

## Genuinely Device-Only Tests

Do NOT attempt in XRSIM:
- Haptic feel quality
- Audio spatialization quality
- Arm-swing locomotion (requires real arm pumping)
- Two-handed full-body gestures (for example, a jump-and-grab)
- Repeated rubbing or scratching motions against a surface
- Sustained grip+pull climbing feel
- 72fps framerate verification
- Thermal throttle testing

## Tests That Are NEVER Device-Only

Always test these in XRSIM — marking any as "BLOCKED — pending device" is a skill violation:
- "Player can stand on surface" — teleport + check Y stability
- "Boundary walls block movement" — thumbstick toward wall + check position
- "Player falls then respawn" — teleport below floor + check respawn
- "Object visible from position X" — move SceneView with one-off `eval` + Pipeline `capture_scene_view`
- "Rigidbody physics on surface" — checked-in/shared `run_script` helper to set `rb.linearVelocity` and sample position over time
- "Floor gaps / fall-through" — checked-in/shared `run_script` raycast helper at 0.5m intervals
- "Z-fighting between surfaces" — set player-height view with Meta XR Operator, then Pipeline `capture_game_view`
