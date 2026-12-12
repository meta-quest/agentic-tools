# Phase Isolation — Cross-Phase Asset and Script Versioning Rules

## Table of Contents
- [Scene Isolation](#scene-isolation)
- [Asset Reuse Rules](#asset-reuse-rules)
- [Script Versioning](#script-versioning)
- [Completion Gate Conditions](#completion-gate-conditions)

## Phase Scope

**Before creating tasks or building content, check the Phase Scope table in SKILL.md.** Each phase has strict boundaries:

- **Prototype** = prove mechanics in a single testbed scene. Do NOT build individual levels or story content.
- **Slice** = build ONE level to ship quality. Do NOT build other levels.
- **Scale** = build all remaining levels to slice quality. Do NOT add new mechanics.
- **Publish** = optimize and submit. Do NOT add new content.

If a task belongs in a later phase, do not create it now. Apply the test: *"Does this task prove a mechanic (prototype), polish one level (slice), or build out breadth (scale)?"*

## Scene Isolation

- **Never modify a completed phase's scene file or bootstrapper during later phases.** Prototype is frozen during slice, slice is frozen during scale.
- Each phase gets its own scene file(s) as defined in `scene-config.json`. See the SKILL.md Phase Scope table for scene naming conventions.
- Shared assets in `Assets/Resources/` used by an earlier phase must not be modified in later phases. Create copies with a phase prefix if variants are needed (e.g., `Mat_Wall_VS1.mat`).

## Scene Infrastructure Must Come First

When the game design spec recommends Hub+Additive or Addressables architecture, scene infrastructure tasks MUST be the first tasks in the phase — before ANY gameplay content.

**Infrastructure tasks include:** Hub scene creation (extract persistent objects), additive scene creation (extract per-area geometry), async loading manager, Build Settings configuration, and regression testing of the split.

**Every content task MUST specify its target scene** — `BUILD IN
Level_NN.unity` or `BUILD IN Hub.unity`. A non-scene technical task names its
actual target after `BUILD IN`, such as `ProjectSettings/`, `Packages/`, or a
release artifact. An unready task with no concrete target is a planning failure.

**Shared assets (scripts, materials, FBX models, textures) stay in `Assets/Scripts/`, `Assets/Resources/`, and `Assets/ExternalModels/`.** They are NOT duplicated per scene — all additive scenes reference the same shared assets. Only scene-specific geometry (GameObjects, colliders, lights) lives in the additive scene files.

**This rule exists because:** if scene infrastructure tasks are skipped, the scale phase can end up building every level directly into the slice scene, irreversibly modifying a frozen scene that then has to be restored from version control.

## Asset Reuse Rules

**Asset and code reuse from earlier phases is mandatory.** Before importing ANY new FBX model or creating a new script for something that already exists in an earlier phase, check if the earlier phase's version works. If it does, use it.

- Only import new assets or create new scripts for genuinely new objects and mechanics.
- When reusing an earlier phase's asset, copy the EXACT material, scale, rotation, and collider setup.
- If it renders correctly on device in the earlier phase, the later phase must use the same pipeline.

**Never modify shared assets or scripts in ways that break earlier phases:**
- **Scripts:** Create a versioned copy (`ClassName_v{N}.cs`). Keep the original unchanged.
- **Materials:** Create a phase-prefixed copy (`Mat_Thing_Prod.mat`). Keep the original unchanged.
- **FBX models:** Reuse the same FBX. If different scale/rotation is needed, change it on the scene instance, not the import settings.
- **Prefabs:** Reference the original. If modifications are needed, create a variant prefab, not an override.

Creating a new asset or script for something an earlier phase already has is a rule violation — unless the earlier phase's version genuinely cannot support the new requirement (document why in the activity log).

## Script Versioning

- Prototype scripts keep original names. Never rename them.
- Only create versioned copies when modifying for later scenes. Copy as `ClassName_v1.cs` with `class ClassName_v1`.
- Later scene bootstrappers use versioned scripts where they exist: `AddIfMissing<ClassName_v1>()`.
- Scene-specific scripts get a scene prefix. These don't need `_v1` since they're not shared.
- Test all scenes after shared utility changes.
- Shared scripts are append-only. Adding new public methods is OK. Changing signatures, removing methods, or altering behavior requires a versioned copy.

## Completion Gate Conditions

A phase is complete when:
- All build tasks for the phase have `passes: true`
- No OPEN problems remain in `docs/problem_log.md` (all must be FIX SUBMITTED or higher)
- `SIGNAL:STAGE_COMPLETE` — emitted when the last task in a stage is done and device-only tests exist
- `SIGNAL:ALL_COMPLETE` — emitted only when ALL tasks for the phase are done AND no OPEN problems remain

Do NOT emit STAGE_COMPLETE for infrastructure-only stages (platforms, floors, walls, lighting, safety nets, debug tools) where all tests were verified via XRSIM or structural checks. Log stage completion in activity.md and continue to the next stage.

Emit STAGE_COMPLETE only when:
- The stage added interactive gameplay content (new mechanics, controller-gesture interactions)
- There are BLOCKED tests that genuinely require a device (arm-swing locomotion, two-handed full-body gestures, climb feel, haptics, audio)
- The user explicitly requested a gate at this stage boundary
