---
name: hz-unity-meta-interaction-sdk
license: Apache-2.0
description: "Adds Meta XR Interaction SDK interactions in Unity for Meta VR and Horizon OS via QuickActionsAPI: grab (hand, distance, ray), poke, teleport, gaze, and UI canvases. Use when making an object grabbable, adding interactors or a rig, or baking interactions into a prefab. Defaults to the OVR backend."
---

# Meta XR Interaction SDK (com.meta.xr.sdk.interaction.ovr)

## Use ISDK for interaction on Meta VR

The Core SDK (`com.meta.xr.sdk.core`) gives you the basics - camera rig, tracking, `OVRManager`.
It does not give you interaction. **ISDK is the interaction layer.** Don't hand-roll grabbing on
`OVRInput`, raycasts, or trigger colliders: ISDK already models hover/select state, pose
conforming, throw velocity, and interactor arbitration, and a hand-rolled version drifts from
platform behavior.

| Target | What to do |
|---|---|
| Meta VR / Horizon OS, or platform not stated | **OVR backend** (`com.meta.xr.sdk.interaction.ovr`) - the rest of this skill |
| Cross-platform, still on ISDK | UnityXR backend (Essentials + Unity XR Hands). Same model, different entry points - look them up, don't assume the OVR ones |
| Cross-platform **not** using ISDK | **Stop. This skill does not apply.** |

**Do not infer cross-platform intent** - default to OVR, switch only if the user says so, and
state which backend you used.

> **Set interactions up through the Quick Actions APIs, not by hand.** `OVRQuickActionsAPI`
> builds the rig; `QuickActionsAPI` makes objects interactive and equips interactors. Reach for
> manual prefab assembly only when a Quick Action cannot express what you need - and say so.

Meta's own guidance too: Quick Actions are "the fastest and recommended way" to add the rig
([docs](https://developers.meta.com/vr/documentation/unity/unity-isdk-add-comprehensive-interaction-rig)).

## Quick start

The snippets below are Editor authoring code. Put them inside a public static entry method
for `script run`; do not paste bare statements into a project runtime script. Inspect the scene
before repeating creation calls so retries do not duplicate rigs or interactables.

```csharp
using UnityEngine;
using Oculus.Interaction.Editor.QuickActions;         // QuickActionsAPI
using Oculus.Interaction.OVR.Editor.QuickActions;     // OVRQuickActionsAPI

// Delete the default Main Camera first - ISDK brings its own camera rig.

// 1. Rig: comprehensive interaction rig (hands + controllers, standard interactors + visuals),
//    plus an OVRCameraRig if the scene has none. Verify opt-in types such as Gaze separately.
OVRQuickActionsAPI.AddOVRInteractionRig();

// 2. Interactable: adds Rigidbody + Grabbable + a HandGrab/Grab interactable child.
var cube = GameObject.CreatePrimitive(PrimitiveType.Cube);
cube.transform.localScale = Vector3.one * 0.1f;
cube.transform.position = new Vector3(0f, 1.0f, 0.4f);   // in reach at a FloorLevel origin
QuickActionsAPI.AddGrabInteraction(cube);
```

Set the intended tracking origin through `SerializedObject` and verify it after saving; do not
assume a wizard's in-memory default became a persisted prefab override. Use the Core SDK skill
for that configuration before placing content at a FloorLevel-relative height.

Every method returns the **root GameObjects it created** - not the target you passed. Use that
to find what to configure or rename.

## Which call for which interaction

| Feature | Call |
|---|---|
| Interaction rig (+ camera rig) | `OVRQuickActionsAPI.AddOVRInteractionRig()` |
| Hand grab (near) | `QuickActionsAPI.AddGrabInteraction(go)` |
| Distance grab | `QuickActionsAPI.AddDistanceGrabInteraction(go, mode)` |
| Ray grab | `QuickActionsAPI.AddRayGrabInteraction(go)` |
| Gaze grab (eye tracking) | `QuickActionsAPI.AddGazeInteraction(go)` |
| Teleport surface | `QuickActionsAPI.AddTeleportInteraction(go, surfaceType)` |
| Poke / ray / gaze a Canvas | `QuickActionsAPI.AddPokeCanvasInteraction(go)` · `AddRayCanvasInteraction` · `AddGazeCanvasInteraction` |
| Interactors on a hand / controller | `QuickActionsAPI.AddHandInteractors(go, types)` · `AddControllerInteractors` · `AddControllerHandInteractors` |
| Touch hand grab, plain poke, plain ray | *no API - menu item only* |

**Except for the parameterless/optional-boolean rig call, these take a `GameObject target`** - never a component. Passing a `Canvas` to a
Canvas call is a compile error (`cannot convert from 'UnityEngine.Canvas' to 'UnityEngine.GameObject'`);
pass `canvas.gameObject` or the result of `GameObject.Find`. Likewise the interactor calls take the
GameObject that carries the `Hand`/`Controller`, not the component.

**Check the installed SDK version before using this table.** The v205 API has no gaze methods,
and its controller/controller-hand interactor calls accept only `GameObject`. The v207 API adds
gaze calls and optional interactor masks to those controller calls. Do not invent an overload or
upgrade an existing project merely to match this reference.

Signatures, parameters, and what each call builds:
[quick-actions-api.md](references/quick-actions-api.md) ·
[ovr-quick-actions-api.md](references/ovr-quick-actions-api.md).
Per-feature Meta docs: [documentation.md](references/documentation.md).

Use interactor calls to equip a custom runtime rig or add an opt-in type it lacks. Avoid
re-adding standard interactors already provided by `AddOVRInteractionRig()`. `Gaze` is excluded
from the v207 `All` mask: verify the intended runtime rig and explicitly add the gaze interactor
when required rather than treating the default mask as all possible interactions.

## When the rig isn't in your scene

An interaction needs a matching **interactor at runtime**, in the loaded scene set. It does not
need the rig present at author time.

| Quick Action | Needs a rig in the scene? |
|---|---|
| Interactables (grab, distance grab, ray grab, gaze, canvas, teleport) | **No** - everything they require is on the target itself |
| Interactors (`AddHandInteractors` and siblings) | **Yes** - `target` must carry the `Hand` / `Controller` |
| `AddOVRInteractionRig()` | It *creates* the rig |

So all of these are fine: the rig is instantiated at runtime, lives in a bootstrap scene under
`DontDestroyOnLoad`, arrives from an additive scene, or you are authoring a **prefab**.

**The consequence.** An interactable Quick Action also tops up the rig with matching interactors
*when it finds one* - silently skipped when there is no rig. Nothing breaks, but nobody added
those interactors, so the rig that eventually loads must already carry the types your interactable
needs. A `DistanceHandGrabInteractable` with no `DistanceHandGrabInteractor` on the runtime rig is
inert and logs nothing. When you author against an absent rig, say which interactor types the
runtime rig must provide.

### Baking interaction into a prefab

Run the interactable call on a scene instance, then save the prefab. Check serialized references
in the saved asset to establish that its wiring is self-contained, with no leaked scene reference.

```csharp
var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
QuickActionsAPI.AddGrabInteraction(go);                       // no rig needed
PrefabUtility.SaveAsPrefabAsset(go, "Assets/Grabbable.prefab", out bool ok);
if (!ok) throw new System.InvalidOperationException("Prefab save failed");
Object.DestroyImmediate(go);
```

- **Don't verify a prefab asset via `interactable.PointableElement`** - it is assigned in
  `Awake()`, which never runs on an asset, so it is *always* null there even when the prefab is
  correct. Read the serialized field:
  `new SerializedObject(interactable).FindProperty("_pointableElement").objectReferenceValue`.
- **Canvas calls:** pass `fixPointableCanvasModule: false` when the `PointableCanvasModule` comes
  from a prefab or an unloaded additive scene, or you get a second one in the open scene.

## Running the calls - both APIs are Editor-only

They live in Editor assemblies and **cannot** run from a `MonoBehaviour` or anything in a build.

**1. Live Editor via `unity-cli`** (preferred when one is open — drive it instead of editing
scene YAML). These examples target `com.unity.pipeline` 0.9.0-exp.1 and later; an earlier package
may expose flat names instead. Inspect the connected Editor's catalog for its actual commands.

```bash
unity --proxy-disable --format json command --project-path "<proj>" "editor status"
unity --proxy-disable --format json command --project-path "<proj>" "script run" --file /abs/path/DoTheThing.cs --entry MyClass.Run
```

Use a `.cs` file with `"script run"` rather than inline evaluation: shell quoting can mangle
C# literals, and the file is re-runnable. Inspect async options in the installed command catalog
rather than assuming a timeout/await flag. Keep one-shot scripts **outside `Assets/` and
`Packages/`** so writing them does not trigger imports or compilation. Pass the grouped name as
one quoted argument. Global flags such as `--format` and `--proxy-disable` precede `command`;
`--project-path` is scoped to `command` and follows it. Run `unity --proxy-disable --format json
list` for the connected Editor's commands and their parameters; `command --help` only describes
CLI options. Do not guess underscore aliases. Follow any additional connection flags supplied
by the environment.

**Do not write a transient script into `Assets/Editor/` just to execute it.** A compile error
there can prevent the Editor bridge from loading. Reserve project Editor scripts for tooling
the user wants to retain; do not add `[InitializeOnLoad]`/`[InitializeOnLoadMethod]` setup hooks
or blocking package/compilation waits. If a request times out, inspect Editor state and logs
before retrying: a timeout does not mean the scene mutation never ran.

**2. A project Editor script** under `Assets/Editor/` (or an Editor-only asmdef referencing
`Oculus.Interaction.Editor` and `Oculus.Interaction.OVR.Editor`), exposed as a `[MenuItem]` -
when a human should be able to repeat the setup.

**3. MCP**, if a Unity MCP server is connected. Some Unity AI Assistant wrappers restrict
imports and package Editor assembly references; check the connected server's actual diagnostics
instead of assuming those restrictions apply to every MCP server or CLI `script run`.
See [unity-mcp-fallback.md](references/unity-mcp-fallback.md).

Finish by saving **each modified scene** before Play Mode. For an untitled scene choose a
non-conflicting `Assets/... .unity` path first; an empty path can invoke a save dialog.

```csharp
var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
if (string.IsNullOrEmpty(scene.path))
    throw new System.InvalidOperationException("Save the untitled scene to an explicit Assets/... .unity path first");
UnityEditor.SceneManagement.EditorSceneManager.MarkSceneDirty(scene);
if (!UnityEditor.SceneManagement.EditorSceneManager.SaveScene(scene, scene.path))
    throw new System.InvalidOperationException("Scene save failed: " + scene.path);
UnityEditor.AssetDatabase.SaveAssets();
```

Verify the saved result from a reopened scene or fresh Editor, preserving other dirty scenes.
A successful authoring call or an in-memory check does not prove the on-disk scene changed.

## Installing

**Install `com.meta.xr.sdk.interaction.ovr`** for the OVR backend; it declares Essentials and Core
dependencies. First inspect the manifest/lockfile and registered packages. Preserve existing pins
and verify resolution rather than re-adding a requested or transitively installed package. Essentials
alone (`com.meta.xr.sdk.interaction`) has no OVR binding, rig, or `OVRQuickActionsAPI`.

Install in a separate step through the installed CLI's discovered package command or UPM's
`Client.Add`:

```csharp
using UnityEditor.PackageManager;
var request = Client.Add("com.meta.xr.sdk.interaction.ovr@<compatible-version>");   // async - inspect request.IsCompleted/Status
```

Let the request, compilation, and domain reload finish before authoring against the
new APIs. Do not block the main thread or run install-plus-authoring in one script.
Details: [installation.md](references/installation.md).

## Finding the truth: source first, docs second

**Don't answer ISDK questions from memory.** The installed package is authoritative for
*behavior*; Meta's docs for *intent* and design guidance.

Resolve each installed package with `UnityEditor.PackageManager.PackageInfo.FindForAssetPath`
and use its `resolvedPath` for source reads (see [installation.md](references/installation.md)).
A local package folder need not contain the package ID, so filename patterns containing
`com.meta.xr.sdk.*` do not cover every install form. Read these paths relative to their roots:

- Essentials: `Editor/QuickActions/Scripts/QuickActionsAPI.cs`
- OVR: `Editor/QuickActions/Scripts/OVRQuickActionsAPI.cs`

Before the Editor has resolved packages (or with no Editor reachable), find each package's
source in `Packages/packages-lock.json` - a registry entry lives in
`Library/PackageCache/<id>@<version-or-hash>/`, a `file:` entry at that path, an embedded package
under `Packages/<dir>/` - then search for the files above only within that root, e.g. the
filename patterns `**/com.meta.xr.sdk.interaction*/Editor/QuickActions/Scripts/QuickActionsAPI.cs`
and `**/com.meta.xr.sdk.interaction.ovr*/Editor/QuickActions/Scripts/OVRQuickActionsAPI.cs` when
the folder carries the package ID.

`Packages/com.meta.xr.sdk.interaction.ovr/Runtime/Prefabs/...` is a virtual **AssetDatabase** path,
not necessarily a filesystem directory. Load prefab assets as `GameObject`, never `Prefab`.

For docs, query `metavr` - `vr_docs_search(query, scope="unity")` for the `doc_path`, then
`vr_docs_get_page`, and `vr_api_search(query, engine="unity")` for signatures. **Never
hand-construct a doc URL**; the namespace varies. Curated map:
[documentation.md](references/documentation.md).

**The two APIs are the supported entry points; the machinery under them is not public API.** If
you are reaching for reflection to invoke a wizard, you have probably missed a method - re-read
the two files first. The same actions exist under the **`GameObject > Interaction SDK`** menu as
blocking wizard windows; open one when you want to see what a call will create.

## What the docs don't tell you

Each of these is visible only from the source or from a runtime failure.

- **You get the optional components too.** A call is equivalent to clicking **Fix All** *and*
  **Add All** in the wizard. `AddDistanceGrabInteraction` additionally creates a root
  `ISDK_SnapZone (<target>)` that pulls the object back after it goes untouched - delete it to
  opt out. Detail: [quick-actions-api.md](references/quick-actions-api.md).
- **Grab calls make the Rigidbody kinematic** (`useGravity = false; isKinematic = true`). Objects
  float where you put them; that is intended.
- **Created names come from the wizard** - `ISDK_HandGrabInteraction`, `ISDK_SnapZone (...)`.
  Rename afterwards if it matters; components track by reference, so renaming is safe.
- **Interactor calls target the `Hand`/`Controller` object itself.** `Hand`-derived components on
  child objects log `Could not execute HandInteractorWizard`; filter with
  `.Where(h => h.GetType() == typeof(Hand))`.
- **Enum names don't match the components they select.** `DistanceGrabMode` vs. the Movement
  Provider in the scene vs. Meta's doc label are three vocabularies - never guess the mapping.
- **The wizards expose settings the APIs don't.** If you need one that isn't a parameter, use the
  menu item or post-process the result. Smooth Locomotion on the rig is the common case.
- **Building Blocks are another route to the same result**, not a better one. Prefer the APIs: no
  block-tracking components, no project-setup side pass, readable names.
- **No API means no API.** If there is no method for what you want, use the menu item or build it
  from components - don't reflect into the wizard.

## Always verify in Play mode

ISDK asserts its wiring in `Start()`, so a scene that looks correct in the Inspector can still
throw. Edit-time component checks are **not** sufficient.

1. Save first, finish compilation, clear the console or establish a log baseline, then enter
   Play Mode and confirm the transition completed before reading startup logs.
2. Zero errors **and zero exceptions** is the bar; an error or exception that is not fixed or
   triaged per [verification.md](references/verification.md) fails the run. Every
   `AssertionException` names the exact component and field - treat it as a real defect. A
   silent console is not runtime proof: confirm the intended XR loader, running display and
   tracked input.
3. **XR Simulator needs Standalone OpenXR configuration**, separately from Android settings.
   A missing active loader or `ErrorFormFactorUnavailable xrGetSystem` blocks runtime verification;
   do not call it benign or claim an XR Simulator pass.
4. Exercise the requested interactions, not just startup. See [verification.md](references/verification.md)
   for persistence, XR state and silent failures.
5. When a device is available, confirm on it: build an APK, `metavr app install <apk>`, then
   stream `metavr adb logcat --follow --tag Unity` while exercising each interaction.
6. Report saved-scene, compilation, Play Mode, simulator interaction and device checks separately.
   State which ran and which remain unverified; a later build is not evidence for a current claim.

## References

- [quick-actions-api.md](references/quick-actions-api.md) - signatures, enums, what each call builds
- [ovr-quick-actions-api.md](references/ovr-quick-actions-api.md) - the rig call and the rig it creates
- [interaction-model.md](references/interaction-model.md) - interactor/interactable model, rig anatomy, placement
- [installation.md](references/installation.md) - install paths, dependency chain, assemblies
- [verification.md](references/verification.md) - Play-mode loop, assertion table, silent failures
- [documentation.md](references/documentation.md) - curated Meta doc map and lookup recipe
- [unity-mcp-fallback.md](references/unity-mcp-fallback.md) - running the calls over Unity MCP instead of `unity-cli`

## Related skills

- **`hz-unity-meta-core-sdk`** - camera rig, `OVRManager`, tracking origin, hand tracking support,
  Project Setup Tool, AndroidManifest
- **`unity-cli`** - drive a live Editor
- **`hz-xr-simulator-install-and-configure`** / **`hz-vr-debug`** - run and debug beyond Play mode
