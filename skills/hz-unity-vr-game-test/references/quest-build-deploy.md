# Build, Deploy & Performance

## Table of Contents
- [Performance Budget](#performance-budget)
- [Unity Editor / CLI Process](#unity-editor--cli-process)
- [Build & Deploy](#build--deploy)
- [Quaternion Normalization](#quaternion-normalization)

## Performance Budget
- **72fps sustained** with headroom (68fps minimum). Memory: budget app RSS below device limit (Quest 3: ~4.2 GiB app)
- Static batch non-moving geometry (`BatchingStatic`). Do NOT static-batch animated/moving objects
- Compress textures (ASTC). Reuse materials from `Resources/Materials/` — don't import unique textures per prop
- Minimize real-time lights — use emissive materials for decorative lighting instead
- No thermal throttling during full play session
- GDD must define FPS target, memory budget, draw call limit, texture memory limit

## Unity Editor / CLI Process
- Stop Play Mode before editing scripts and restart after compilation and domain reload. Unity can recompile while playing depending on Editor preferences; the stop/restart is a workflow rule.
- Never import multiple FBX files in parallel through the Editor command pipeline — IO deadlock. Sequential only
- Unity CLI/Pipeline commands are sequential — never overlap scene mutations or lifecycle transitions
- After a play-mode transition, poll `editor_status` and `recompile_status` before the next Editor command
- Prefer structured commands for scene queries and mutations; use short `eval` only for a one-off gap and a checked-in/shared `run_script` for repeatable or multi-step checks

## Build & Deploy
- Set proper package name before first device build — default causes OpenXR IOException
- Disable XRSIM/Meta XR Operator API layers on Android tab before the device build
- After a package name change, uninstalling the old package deletes its app data: wait for the user's approval, then run `adb uninstall com.old.name`
- Delete duplicate ExternalModels folders and scene instances after each import
- Use `textWrappingMode = TextWrappingModes.Normal` (not deprecated `enableWordWrapping`)

## Quaternion Normalization
- **All scene YAML quaternions must be normalized (magnitude = 1.0).** `ValidTRS()` crashes if magnitude deviates even by 0.0002
- Never hand-type quaternion values — use `Quaternion.Euler()` which auto-normalizes
- For raw YAML: Y-rotation `a°` → `{x:0, y:sin(a/2·π/180), z:0, w:cos(a/2·π/180)}`. Verify `x²+y²+z²+w²=1.000`
