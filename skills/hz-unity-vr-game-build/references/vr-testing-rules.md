# VR Testing Rules

## Table of Contents
- [Locomotion-Based Testing](#locomotion-based-testing)
- [Compilation Verification](#compilation-verification)
- [Visual Verification](#visual-verification)
- [Spatial Verification](#spatial-verification)
- [Asset Verification](#asset-verification)
- [Full-Path Testing Protocol](#full-path-testing-protocol)
- [Common Testing Failures](#common-testing-failures)
- [Test Classification](#test-classification)
- [Test Workflow Discipline](#test-workflow-discipline)

## Locomotion-Based Testing
- Test by walking the full player path with joystick locomotion — don't teleport to isolated spots. Side effects, occlusion, and flow issues only appear when traversing naturally
- Follow the designed player journey from spawn through every room transition, interaction, and combat encounter
- Take screenshots at each major transition point (room entry, after interaction, after combat)
- Enter every room via the intended entrance — don't skip rooms or spawn inside them

## Compilation Verification
- Before editing scripts, stop Play Mode. Wait for compilation and domain reload before restarting Play Mode.
- Verify log line numbers match current source file before testing — if they don't match, the code hasn't recompiled
- Unity’s **Script Changes While Playing** preference can allow recompilation during Play Mode. Follow the stop/restart sequence anyway to test from a known state.
- NEVER declare code fixes "verified" without confirming the running code matches the edited source

## Visual Verification
- **Distance rule**: move at least 3m away from an object before screenshotting to confirm visibility, disappearance, or appearance — standing on top of an object proves nothing
- **Before/after pairs**: always capture before AND after screenshots from the same viewpoint and distance
- **Never verify from inside the object** — you can't see an object from within it
- **Check all angles**: look left, right, up, down — not just forward. Clipping and gaps hide at oblique angles
- **Data is not proof**: a scale value of 0.5 doesn't mean it LOOKS right. A component list doesn't mean grab WORKS. Always visually confirm
- **Screenshot every spawned model** from 3-5m away showing orientation, scale, and material

## Spatial Verification
- Verify spawn positions are geometrically inside the correct room — check coordinates against wall positions before placing
- After placing a door, verify its bottom touches the floor (check `bounds.min.y`)
- After any wall/room resize, verify ALL associated geometry (floor, ceiling, side walls, lights) matches the new dimensions
- Check for overlapping colliders when a character gets stuck — two colliders competing for the same space is more common than algorithm bugs
- Geometry from one room can extend into adjacent areas and occlude or block — always verify wall endpoints

## Asset Verification
- After spawning any 3D model, verify: correct orientation (upright), reasonable scale, touching the floor, not clipping through walls, material rendering correctly
- FBX model orientation cannot be auto-detected — some models appear on their side. Verify visually and apply -90° X rotation if needed
- Check that materials work on device — scene-borrowed materials render correctly, `Shader.Find` materials render purple on device
- Resources.Load FBX files may not include materials for device builds — always verify rendering on device hardware

## Full-Path Testing Protocol
- Don't test only the specific fix — test the full flow to catch side effects
- Walk the complete gameplay path after every change, not just the area you modified
- Room transitions, barrier crossings, and floor level changes are where bugs hide
- If a CharacterController gets stuck at a consistent position across multiple tests, there is almost certainly a hidden collider at that exact coordinate — check ALL objects in the scene, including objects from rooms above or below

## Common Testing Failures
- Declaring objects "present" based on logs without screenshot proof
- Testing with stale compiled code (most common failure)
- Verifying data (component exists, scale value set) without visual confirmation
- Testing isolated spots instead of the full player path
- Forgetting device-specific issues (materials, shaders, triggers differ from editor)
- Overlapping Unity CLI/Pipeline scene mutations, lifecycle transitions, or Meta XR Operator input sequences during testing (do them sequentially)

## Test Classification
- Distinguish **failures** (code bugs) from **blocked** (environment/tooling limitations) — don't report environment issues as code failures
- Editor-only code (`AssetDatabase`, `#if UNITY_EDITOR`) flagged as runtime failures is a **false positive** — verify the code's runtime context before classifying
- Always note whether a test was verified **structurally** (code review) vs **visually** (screenshot) vs **interactively** (controller input) — structural verification alone is not proof of correctness
- **Never close a user-reopened problem without a code change.** If the user tested on device and reopened a problem, they observed a failure that structural checks missed. Concluding "the components are wired correctly, so it should work" is the exact reasoning that failed. You must make a concrete change — different approach, different parameters, different asset — and explain what's different from the attempt that failed
- **Verification tiers escalate on reopened problems.** Every fix states its verification level: STRUCTURAL (code review, structured Unity CLI query, or focused `run_script`), VISUAL (screenshot from XRSIM/Unity), or INTERACTIVE (XRSIM input test). If a problem failed on device after structural verification, the next attempt MUST use visual or interactive verification — never the same or lower tier. Structural → Visual → Interactive. A problem that failed twice at visual verification must be tested interactively before resubmitting.
- **Do not skip verification you are capable of performing.** If a fix can be tested in XRSIM (climbing, movement, collisions, visibility, physics), you MUST test it before submitting — even if Meta XR Operator is offline, even if the scene is dark, even if it's "just a code change." Workarounds exist: add a temporary light for dark scenes, set the required game state directly (for example, a stamina or charge meter) for climbing tests, and use Meta XR Operator `openxr_set_head_pose` to teleport the player. "Device-only" is reserved for mechanics that physically cannot be simulated (arm-swing locomotion, two-handed full-body gestures, haptic feel). Do NOT label problems as "device-only" to avoid testing — if XRSIM can simulate the interaction, test it there. If you submit a fix without testing it and it fails on device, the iteration was wasted.

## Test Workflow Discipline
- **Never mark issues as fixed/completed** until the user explicitly confirms the fix on device. Use "FIX SUBMITTED" status for all code fixes
- **Update test reports incrementally** after each finding or fix — never batch updates at the end. A session reset or crash will lose all undocumented progress
- **Record date and time on every test case** — use format "YYYY-MM-DD HH:MM AM/PM TZ"
