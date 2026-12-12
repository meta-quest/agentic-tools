# Scene & Audio Rules

## Table of Contents
- [Scene Design](#scene-design)
- [Audio Design](#audio-design)
- [Physics & Collision](#physics--collision)
- [Runtime Code](#runtime-code)
- [Multi-Scene / Multi-Phase Rules](#multi-scene--multi-phase-rules)

## Scene Design
- **ALL static geometry SHOULD be scene-placed, not runtime-created.** Create walls, floors, ceilings, and props with structured Unity CLI commands (`create_gameobject`, `set_transform`, `add_component`) or direct scene-file editing so they are visible in Scene view without Play. `CreatePrimitive` is only for initial scene setup, never runtime
- **Runtime spawning only for:** projectiles, VFX, enemy activations, procedural audio, HUD elements
- **Runtime scripts wire behavior, not geometry.** Find existing objects via `GameObject.Find()`, add components. Don't create walls/floors/doors in code
- **SpawnPoint:** Empty GameObject at player start position. Scripts find via `GameObject.Find("SpawnPoint")`
- **VS polish:** textured walls/floors, environmental props, atmospheric lighting, material variety

## Audio Design
- Every VS level needs ambient audio (drone, hum) with intensity escalation per area
- Gameplay actions need audio feedback — `PlayOneShot()` for one-off, looping `AudioSource` for sustained
- Spatial: combat sounds `spatialBlend=1f` (3D), ambient `spatialBlend=0f` (2D)

### Real Audio vs Procedural Audio
- **Real audio is preferred** when the GDD describes a real-world sound: instrument names (xylophone, trumpet, brass), animal vocalizations (bark, snore, purr, hiss, yowl), environmental audio (water, wind, creaking wood), or music genres (cartoon, chase, upbeat). Procedural sine/noise generators usually cannot produce these sounds convincingly.
- **Procedural audio is directly suitable** for abstract/synthetic sounds: UI chimes, laser hums, collect pings, damage buzzes, beeps, and tones — sounds that don't exist in the real world and don't need to mimic one.
- **Never use procedural audio as an unlabeled temporary placeholder.** Either wire sourced audio or use the documented fallback rule below as the task's deliberate result.
- **Source real audio from existing project assets and sources permitted by the project's licensing policy.** When an approved searchable source is available, try at least 3 query variations. Save sourced clips to `Assets/Resources/Audio/SFX/` or `Assets/Resources/Audio/Music/`. Load via `Resources.Load<AudioClip>()`.
- **Audio tasks source first, wire second.** Never split into "generate procedural now, replace with real later" — that creates two tasks where one suffices and the second never happens.
- **Fallback rule:** If no approved searchable source is available, or no suitable clip is found after 3+ query variations, a procedural fallback is allowed. Record the available sources, attempted searches, and why the fallback was needed.

## Physics & Collision
- Identify the controller before debugging triggers. Unity’s built-in `UnityEngine.CharacterController` can produce trigger contacts when moved; check `Move`/`SimpleMove`, the trigger collider, and the physics layer collision matrix first. The Interaction SDK locomotion controller is a different component: verify that the rig has a trigger-capable physics setup and add a companion collider/Rigidbody only if needed.
- Collider `size` is LOCAL space — multiply by `lossyScale` for world size
- `Destroy()` deferred to end of frame — `Find()` still finds destroyed objects same frame
- Physics timing gap: floor colliders in `Awake()` may not register until next `FixedUpdate` — grace period 3-5 frames, spawn at Y=0.2
- Fall-through safety net: if Y < -50, teleport to last safe position
- Projectiles: `Physics.IgnoreCollision` with shooter, don't disable collider

## Runtime Code
- Never `#if UNITY_EDITOR` for device functionality — stripped from APK
- Use `Resources.Load<GameObject>()` not `AssetDatabase` (editor-only)
- OVRControllerHelper overrides rotation in `Update()` — apply offsets in `LateUpdate()`
- A button = Jump (ISDK). Use B button and index trigger for game mechanics
- Test on a Meta VR device — materials, triggers, grab detection differ from editor

## Multi-Scene / Multi-Phase Rules

### Scene Isolation
- Each phase gets its own scene. Never modify a completed phase's scene
- Scene-specific bootstrappers (`VS_Bootstrapper.cs`, `Prod_Bootstrapper.cs`)
- Shared assets (Resources/) are read-only across phase boundaries — create phase-prefixed copies for variants
- Shared scripts are append-only — new methods OK, changing signatures requires versioned copy (`_v2`)

### Script Versioning
- First-phase scripts keep original names forever
- Versioned copies: `ClassName_v{N}.cs` when behavior must change. Originals unchanged
- Test ALL scenes after shared utility changes

### Asset Reuse
- Reuse earlier phase assets before importing new ones
- Copy exact material/scale/rotation/collider setup from earlier phase
- Never modify shared assets for later-phase fixes — create `Mat_Thing_Prod.mat`

### Phase Integrity
- After every change: verify current phase scene + spot-check one earlier phase scene
- Never delete `Library/ScriptAssemblies` while Unity is running
