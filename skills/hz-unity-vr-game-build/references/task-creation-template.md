# 3D Object Task Template

## Table of Contents
- [Template Rules](#template-rules)
- [Injection Clauses by Object Type](#injection-clauses-by-object-type)
- [Before/After Example](#beforeafter-example)

## Template Rules

Any task description that creates, places, or modifies a visible 3D object in the scene MUST include these clauses in the `task` field. This is not optional — the build skill executes the task description literally, and if the description doesn't mention asset search or visual verification, it will use primitives and skip screenshots.

Apply this template during publish planning and Step 1c enrichment. An external
design task is not executable until the applicable clauses are present and
`build_ready: true` has been written. Preserve its original player-visible text
in `design_intent` before enriching it.

**Task IDs:** assign `T-NNN` (sequential, project-wide). Every task ID starts with `T`; problems (`P-NNN`) are the only IDs that start with `P`. Problem-resolution tasks spawned from a problem use `TP-NNN{A,B,…}` (see SKILL.md Inputs).

**Task shape:** every enriched, split, or publish-planning task retains the six
required fields `id`, `phase`, `stage`, `task`, `verify`, and `passes`. Append
`design_intent` when preserving an external task, preserve `source_problem` when
present, and set `build_ready: true` only after the task satisfies this
reference.

### Pre-Template Checks (before writing any task)

1. **Phase scope:** Does this task belong in the current phase? Check the Phase Scope table in SKILL.md. Prototype builds mechanics in a testbed, not individual levels. Slice builds ONE level. Scale builds all levels. If the task is out of scope, do not create it.
2. **Implementation target:** Every task MUST include `BUILD IN <target>`
   naming the scene, project path, or release artifact it changes. Step 1c adds
   the target before setting `build_ready: true`; an ambiguous target is rejected
   at execution time.
3. **Criterion preservation:** Keep every leading `SC-NNN` reference in the
   task's `verify` value and copy it into each derived test-plan entry.

## Injection Clauses by Object Type

### Props, obstacles, themed walls, furniture, or any visually distinctive object

Add to task description:
> "Search Meta's asset library (MCP `vr_assets_search` or `metavr asset search`) for [object] model with 3 keyword variations. Import FBX with `hz-unity-fbx-import` and apply the checks in `references/quest-fbx-post-import-checks.md`. If no suitable model found, log a P-entry with search terms tried before using primitives."

Add to verify field:
> "Screenshot from 3m shows [object] with texture (not flat color). Renderer.bounds reasonable for object type."

### Level geometry (platforms, floors, walls, bumpers)

Add to verify field:
> "XRSIM: teleport player to surface, verify Y stability. Thumbstick into each wall, verify blocking. Pipeline `capture_game_view` from player height shows correct layout."

### Runtime-spawned objects

Add to task description:
> "Spawn at a test position during verification. Pipeline `capture_game_view` to confirm texture, scale, and orientation before wiring into gameplay."

### Audio — real-world sounds (animal, environmental, musical)

Add to task description:
> "Check existing project assets and project-approved sources for suitable real audio. Search for [terms] with at least 3 query variations when search is available. Prioritize sourced audio over procedural audio. Save sourced audio to Assets/Resources/Audio/[SFX|Music]/[name].mp3 and wire it via Resources.Load<AudioClip>(). If no suitable source is available after 3 query variations, a procedural fallback is allowed; record the attempted searches and why the fallback was needed."

Add to verify field:
> "Play mode: trigger the sound and confirm AudioSource.isPlaying and clip.length > 0. Record whether the sound uses an audio asset or a procedural fallback; for a fallback, confirm the task records the searches tried and why no source was suitable."

**When to apply:** Any task whose audio description names a real-world sound — instrument names (trumpet, xylophone), animal sounds (bark, snore, purr), environmental audio (water, wind, creak), or music styles (cartoon, upbeat, chase). Do NOT apply to abstract/synthetic sounds (UI chimes, laser hums, beeps).

## Before/After Example

**Before:**
```
"Build the Level 4 obstacle course — 2-3 turns, start marker, goal gate, boundary walls guiding the player path."
```

**After:**
```
"BUILD IN Assets/Scenes/Level_04_Obstacles.unity. Build the Level 4 obstacle course — 2-3 turns, start marker, goal gate, boundary walls guiding the player path. Search Meta's asset library (MCP `vr_assets_search` or `metavr asset search`) for obstacle/prop models with 3 keyword variations for any decorative elements. Import FBX with `hz-unity-fbx-import` and apply the checks in `references/quest-fbx-post-import-checks.md`. If no suitable model found, log a P-entry with search terms tried before using primitives. XRSIM verify: teleport player to the start marker, walk the path, Pipeline `capture_game_view` from the start marker showing the turns and goal gate."
```
