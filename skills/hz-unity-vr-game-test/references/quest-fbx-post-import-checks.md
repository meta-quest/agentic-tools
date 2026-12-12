# FBX Import & Materials

## Table of Contents
- [Meta SDK Documentation](#meta-sdk-documentation)
- [FBX Import Checklist](#fbx-import-checklist)
- [On-Device Rendering Pre-Commit Gate](#on-device-rendering-pre-commit-gate-mandatory)
- [Runtime Materials](#runtime-materials)
- [Procedural Textures on Cube Primitives](#procedural-textures-on-cube-primitives)

## Meta SDK Documentation
- Use `metavr docs search "<topic>"` to find current public Meta VR developer documentation, then `metavr docs fetch <result-url>` before implementing Meta-specific features
- Key searches: "isdk-poke", "isdk-grab", "unity-isdk-getting-started", "unity-passthrough"

## FBX Import Checklist
1. Import through the `hz-unity-fbx-import` Unity CLI/`run_script` flow or source from Meta's asset library (MCP `vr_assets_search` or `metavr asset search`) — prefer real assets over `CreatePrimitive()`
2. Directory: `Assets/Resources/Models/{ModelName}/` with `Textures/` and `Materials/` subdirs
3. **BLOCKING: Set `materialImportMode: 1`** — Unity's importer can default to `2` (None), which strips materials in device builds. Always verify in `.fbx.meta` immediately after import
4. **Runtime texture assignment:** `Material.SetTexture` works in URP device builds. Verify that the material uses the expected shader property (for example, `_BaseMap` on URP Lit), that the shader variant is included, and that the texture loads on device. Pre-authored `.mat` assets are also valid.
5. Place textures next to FBX file (not in subdirs) — Unity searches FBX's directory first
6. Extract textures to `Textures/`, materials to `Materials/`. Map via `ModelImporter.AddRemap()`. Verify `.fbx.meta` has entries for both
7. Check `useFileScale`/`globalScale` before setting `localScale`. FBX vertices may be in mm
8. FBX from `Resources.Load` have NO colliders — add `BoxCollider` explicitly
9. Never copy raw meshes and scale up — use `Object.Instantiate(fbxPrefab)` for correct pivot
10. Never load multiple FBX in the same frame — stagger with `yield return null`
11. Never copy `.prefab` files between folders — GUIDs break
12. **Post-import gate:** Verify materialImportMode=1, valid shader, collider if on gameplay path, bounds > 0.01m, no z-fighting
13. **Unexpected white objects:** For asset-bound textures, check the serialized reference in the active shader’s expected property (such as `_BaseMap` on URP Lit) and remap the imported texture if missing. For runtime-bound textures, check the binding on the rendered material after initialization.

## On-Device Rendering Pre-Commit Gate (MANDATORY)

Before committing ANY FBX import, material change, or animated model placement, verify all of the following. These checks exist because problems can pass editor verification and still fail on device — the editor does not simulate Android shader stripping, static batching, or mobile physics.

**Material checks:**
- `materialImportMode: 1` in `.fbx.meta` (NOT `2` which strips materials in device builds)
- For textures assigned in the material asset, verify a non-null serialized reference in the active shader’s expected property (such as `_BaseMap` on URP Lit). For textures assigned by `Material.SetTexture`, a null serialized slot is expected if there is no fallback texture. Check the shader property, included variant, and texture-loading path, then verify the texture on the rendered material after the runtime binding executes in the target build.
- `_BaseColor` is near white (>0.8 per channel) — dark tints make textures invisible in URP device builds
- No `staticFlags` on objects that need to render dynamically (animated characters, runtime-spawned objects)

**Animation checks (non-humanoid characters):**
- Model has `SkinnedMeshRenderer` (NOT `MeshRenderer`) — static meshes cannot be bone-animated
- Verify the Animator plays the intended clips and moves the expected bones. Check the model FBX’s clip import settings only when the clips come from that FBX; clips assigned from elsewhere do not require a nonempty clip array in that model’s metadata.
- Using the vendor's **prefab** (not raw FBX) — prefabs include pre-configured Animator + Avatar
- `GetComponent<Animator>()` is non-null at runtime
- `applyRootMotion = false` for script-driven movement

**Texture checks:**
- For imported FBX textures, verify the importer can resolve the texture files. For runtime-bound textures, verify the source texture is available to the target build.
- UV mapping matches the mesh — cube primitives have different UVs than FBX meshes, so the same texture will look different. If replacing an FBX mesh with a cube (or vice versa), the tiling must be adjusted.

**If ANY check fails, fix it before committing.** Do not mark FIX SUBMITTED with known rendering issues — they will fail on device 100% of the time.

## Runtime Materials
- For general URP shader rules, runtime code anti-patterns (`Shader.Find()`, `CreatePrimitive()`), apply rules from the `hz-unity-code-review` skill.
- **URP 3-tier pipeline:** (1) URP shader → keep. (2) Non-URP → remap to URP Lit. (3) Null/error → pre-made `.mat` from Resources/
- Never replace materials on textured objects — destroys FBX texture. Use emission to tint
- Emission overwhelms textures — use scene lighting instead
- `Material.color` sets the shader's `[MainColor]` property, or `_Color` by default. If the shader marks `_BaseColor` as `[MainColor]`, `Material.color` sets `_BaseColor`; use `SetColor("_BaseColor", ...)` when explicitly targeting a shader that uses that property.
- Keep `_BaseColor` near white (0.9) — darkening below 0.8 makes textures invisible

## Procedural Textures on Cube Primitives
- Cube UVs are 0-1 per face regardless of scale — tiling must account for wall aspect ratio
- Calculate: `block_width = W / (Tx × Bx)`, `block_height = H / (Ty × By)`. Target: 0.4m × 0.2m for cinder blocks
- Different wall sizes need different tiling — accept the compromise, optimize for most visible wall
- Verify visually in Scene view after generating procedural textures
