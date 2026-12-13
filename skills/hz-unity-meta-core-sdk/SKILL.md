---
name: hz-unity-meta-core-sdk
license: Apache-2.0
description: "Sets up and uses the Meta XR Core SDK (com.meta.xr.sdk.core) in Unity projects for Meta VR and Horizon OS via unity-cli: OVRManager, OVRCameraRig, passthrough, hand tracking, anchors, controller input, Scene API, and manifest generation. Use when the project already depends on com.meta.xr.sdk.core or the user asks to adopt it. Not for projects built on another XR rig, such as Unity OpenXR with an XR Interaction Toolkit XR Origin."
---

# Meta XR Core SDK (com.meta.xr.sdk.core)

The Meta XR Core SDK is the foundational Unity package for developing VR and MR applications targeting Meta VR devices. It provides the core XR rig, device management, input handling, and access to platform features like passthrough, hand tracking, spatial anchors, and scene understanding.

Package: `com.meta.xr.sdk.core`

## First: Confirm the Project Uses the Core SDK

Not every Unity project that targets Meta VR devices uses this SDK. Before applying anything
below, check the project's XR stack:

1. Read `Packages/manifest.json` and `Packages/packages-lock.json` for `com.meta.xr.sdk.core`,
   and note other XR packages such as `com.unity.xr.openxr`, `com.unity.xr.interaction.toolkit`,
   and `com.unity.xr.oculus`.
2. Inspect the target scenes for the rig in use: `OVRCameraRig`, an XR Interaction Toolkit
   `XR Origin`, or a project-specific rig.

Then:

- **Core SDK present, or the user asked to adopt it (including in a new project), and no other
  rig in use:** follow this skill.
- **Core SDK absent and not requested, or the scenes use another rig:** this skill does not
  apply. Do not install the package, add `OVRCameraRig` or `OVRManager`, or run Project Setup
  Tool fixes. Work with the project's existing XR stack. Adopting the Core SDK is a migration
  only the user can request.
- **User or project instructions** (for example `AGENTS.md` or `CLAUDE.md`) override this skill's
  defaults. When they conflict, follow them and say which step of this skill you skipped.

## Running SDK setup code — drive a live Editor with the `unity` CLI

The **authoring and project-configuration snippets** here run in the Editor. Runtime APIs
such as `OVRInput` and `OVRSpatialAnchor` belong in runtime scripts instead. Drive an open
Editor rather than hand-editing scene YAML; connection and Safe Mode recovery are covered by the
`unity-cli` skill (if installed) and by `unity --help`.
These examples use the grouped command names in `com.unity.pipeline` 0.9.0-exp.1 and later;
earlier packages have different names, so inspect the connected Editor's catalog first.

```bash
unity --proxy-disable --format json command --project-path "<proj>" "editor status"
unity --proxy-disable --format json command --project-path "<proj>" "script run" --file /abs/path/Setup.cs --entry Setup.Run
```

Use the quoted grouped name `"script run"`. Keep one-shot `.cs` files **outside `Assets/`
and `Packages/`** to avoid imports/domain reloads. Global flags such as `--format` and
`--proxy-disable` precede `command`; its `--project-path` option follows `command`. Run
`unity --proxy-disable --format json list --project-path "<proj>"` for the Editor catalog;
`unity command --help` describes CLI flags, not that catalog. Inspect the selected command's
parameters before invoking it. The examples pass `--proxy-disable` so the connection to the local
Editor bridge skips any configured proxy.

SDK-specific gotchas:

- The script compiler can reference loaded SDK assemblies; public SDK APIs can be called directly.
  That does **not** make internal members public: inspect visibility before using them. The
  UPST registry internals (`_principalRegistry`, `_tasks`, `GetTasks`) are reached through
  `System.Reflection` / `BindingFlags.NonPublic` after inspecting the installed source; see
  [project-setup-tool.md](references/project-setup-tool.md).
- **Pass `silentMode: true`** to APIs that may open `EditorUtility.DisplayDialog`.
- Package/UPST work is asynchronous. Return control to Unity, then verify in a separate command;
  never block the Editor thread with `Task.Wait()`, `.Result`, or `Thread.Sleep()` polling.
- Do not create transient `Assets/Editor/` scripts or automatic initialization hooks merely to run
  setup. A compile error can prevent the bridge from loading. Inspect Editor logs before retrying
  a timed-out write; it may already have changed the project.
- Save scene edits with an explicit path and check `SaveScene`'s result. Save assets, then verify
  persistence from a reopened scene or a fresh Editor, not only the in-memory component.
- Driving Unity **MCP** instead of the CLI? See [unity-mcp-fallback.md](references/unity-mcp-fallback.md).

## Finding the SDK Source

Resolve the installed package rather than assuming a cache filename. In an Editor script:

```csharp
var package = UnityEditor.PackageManager.PackageInfo.FindForAssetPath(
    "Packages/com.meta.xr.sdk.core/Scripts/OVRManager.cs");
if (package == null) throw new System.InvalidOperationException("Core SDK is not resolved");
UnityEngine.Debug.Log($"{package.name} {package.version}: {package.resolvedPath}");
```

`resolvedPath` is the **filesystem root** for source reads; `Packages/com.meta.xr.sdk.core/...`
is an **AssetDatabase path**, not necessarily a physical folder. This handles registry caches,
embedded packages, and local folders whose names do not contain the package ID. Before the
Editor resolves packages, inspect `Packages/manifest.json` and `packages-lock.json`; a manifest
entry alone is not proof the package imported or compiled.

With no Editor reachable, take the package's source from `packages-lock.json`:

- `Library/PackageCache/com.meta.xr.sdk.core@<version-or-hash>/` (cached from registry)
- `Packages/<dir>/` (embedded package)
- the `file:` path (local folder or tarball reference)

Then search only within that root, e.g. the filename pattern
`**/com.meta.xr.sdk.core*/Scripts/OVRManager.cs` when the folder carries the package ID, and use
the resolved parent path for all subsequent source lookups.

## CRITICAL: After Any OVRProjectConfig or OVRManager Feature Change

**Any time you modify `OVRProjectConfig` or OVRManager feature settings (hand tracking, passthrough, boundaryless, target devices, etc.), you MUST call `GenerateOrUpdateAndroidManifest()` and verify the result.** See [references/android-manifest.md](references/android-manifest.md) for the full workflow.

## Quick Reference

| Component | Purpose |
|---|---|
| **OVRCameraRig** | Core SDK XR rig prefab replacing Unity's Main Camera |
| **OVRManager** | Singleton managing device state, features, and configuration |
| **OVRInput** | Unified API for controller input and tracking |
| **OVROverlay** | Compositor layers for sharper text, UI, and video |
| **OVRPassthroughLayer** | Enables passthrough visualization |
| **OVRSpatialAnchor** | World-locked spatial anchors |
| **OVRBoundary** | Guardian boundary system access |
| **OVRProjectSetup** | Project Setup Tool for configuration tasks |

## OVRCameraRig: The Primary XR Rig

In a Core SDK project, the **OVRCameraRig** prefab is the XR rig. It replaces Unity's conventional Main Camera and provides:

- Stereo rendering for left/right eyes
- Head and positional tracking via the TrackingSpace hierarchy
- Anchors for eyes (CenterEyeAnchor, LeftEyeAnchor, RightEyeAnchor)
- Anchors for hands/controllers (LeftHandAnchor, RightHandAnchor)

### Hierarchy Structure

The OVRCameraRig hierarchy includes eye anchors, hand/controller anchors, and multimodal anchors. To see the current structure, inspect the OVRCameraRig prefab or instantiate it in a scene and examine the TrackingSpace children.

### Adding OVRCameraRig to a Scene

When working with a scene that needs XR support:

1. Inspect the loaded scene set and project bootstrap/additive-scene setup for an existing rig.
2. Reuse it when appropriate; do not add a second rig or delete unrelated cameras.
3. If the rig lives in another project scene the task targets, open that scene instead of
   adding one. If the target scene is ambiguous and the task does not determine it, report that
   as a blocker rather than guessing. If the requested XR setup needs a rig and none exists,
   add it to the intended scene. If the scene already uses another rig, such as an XR
   Interaction Toolkit `XR Origin`, do not add `OVRCameraRig`; see the scope check above.
   For ISDK use `OVRQuickActionsAPI.AddOVRInteractionRig()`; it creates a camera rig when needed.
4. For Core-only setup, load the camera prefab as a **`GameObject`**, never a nonexistent
   `Prefab` type, instantiate, configure, and save. See [ovr-camera-rig.md](references/ovr-camera-rig.md).

## OVRManager: Feature Configuration

**OVRManager** (`OVRManager.cs`) is the main interface to VR hardware. It is a **singleton** attached to the OVRCameraRig prefab that exposes the Meta XR SDK to Unity. It controls:

- **Target Devices** - Which Meta VR devices to target
- **Performance & Quality** - MSAA, adaptive resolution, dynamic resolution
- **Tracking** - Tracking origin type (Eye Level, Floor Level, Stage, Stationary)
- **Display** - Color gamut settings
- **Quest Features** - Hand tracking, passthrough, keyboard, focus awareness, security, experimental features
- **Mixed Reality Capture** - Real-world compositing

### Analyzing OVRManager for Features

To understand what features are available and how they're configured, **analyze the OVRManager component** on the OVRCameraRig in the scene. The OVRManager Inspector exposes all configurable XR features grouped into sections.

For the full settings reference (tracking origin, passthrough, boundary, hand tracking on OVRProjectConfig, etc.), see [references/ovr-manager.md](references/ovr-manager.md).

## CRITICAL: Changing Serialized Fields — Use SerializedObject, Not Reflection

To change a serialized field on any component, edit it via `SerializedObject` + `FindProperty(name)` + `ApplyModifiedProperties()` — never reflection (`FieldInfo`/`PropertyInfo.SetValue`). Reflection mutates the in-memory object but bypasses serialization: for a component on a **prefab instance** (e.g. OVRManager on OVRCameraRig), the change isn't recorded as a prefab override and is **silently dropped on save** (`SaveScene` returns `true`, but the field reverts to the prefab default).

- Get the component as `UnityEngine.Object` (`FindObjectOfType` / `GetComponent`); `SerializedObject`/`FindProperty` work by name, so no asmref is needed.
- The serialized name is the `[SerializeField]` backing field (often `_camelCase`), **not** the public property. If `FindProperty` returns null, discover names by iterating `so.GetIterator()` (`Next(true)` → log `propertyPath`).
- After `ApplyModifiedProperties()`, call `MarkSceneDirty` → `SaveScene` → `SaveAssets`, then read the field back to confirm it persisted.

```csharp
// component obtained as UnityEngine.Object (e.g. FindObjectOfType(type) as Object)
var so = new SerializedObject(component);
so.FindProperty("_SERIALIZED_FIELD_NAME").boolValue = true;   // typed accessor: boolValue/floatValue/intValue/...
so.ApplyModifiedProperties();                                 // records the prefab-instance override + marks dirty

var scene = UnityEngine.SceneManagement.SceneManager.GetActiveScene();
if (string.IsNullOrEmpty(scene.path))
    throw new System.InvalidOperationException("Choose an Assets/... .unity path for this unsaved scene first");
EditorSceneManager.MarkSceneDirty(scene);
if (!EditorSceneManager.SaveScene(scene, scene.path))
    throw new System.InvalidOperationException("Scene save failed: " + scene.path);
AssetDatabase.SaveAssets();
```

For an untitled scene, save to a deliberate, non-conflicting `Assets/... .unity` path first.
After saving, reopen the scene (once other dirty scenes are preserved) or use a fresh Editor
and read the serialized field again. Reading the same component immediately after `SaveScene`
only checks memory; it does not prove the prefab override persisted.

## OVRProjectSetup (UPST): Listing and Fixing Project Issues

The **Unity Project Setup Tool (UPST)** (`OVRProjectSetup`) is a Unity Editor extension that validates project configuration for Meta VR. It maintains a registry of **Configuration Tasks** — each task checks a specific setting and reports whether it is satisfied or outstanding.

**Primary use: list all outstanding issues for the current platform, then fix them.**

- **List issues** — Query all tasks, filter by platform/validity, and report those where `IsDone` is false. Each issue has a level (Required, Recommended, Optional), a group (Compatibility, Rendering, Features, etc.), and a fix type (Auto-fix or Manual).
- **Fix issues** — Use `FixAllAsync(BuildTargetGroup)` to auto-fix all fixable issues, or invoke individual `FixAction` delegates directly.

**Drive UPST programmatically against a live Editor with the `unity` CLI** (see [references/project-setup-tool.md](references/project-setup-tool.md) for the full API, task registry access, property reading, and fix invocation patterns).

Access via UI: **Meta > Tools > Project Setup Tool**.

After UPST checks, verify the intended runtime separately. **Standalone OpenXR is required for
Editor/XR Simulator testing; Android OpenXR settings alone do not cover it.** Installing the
package or adding a rig does not assign or initialize the loader. See the setup workflow's
programmatic example and verify the runtime `activeLoader`, XR display and input before claiming
an XR pass. Device testing remains a separate check: build an APK, `metavr app install <apk>`, and confirm
the expected features initialized in a `metavr log --tag Unity` snapshot. Say when it did not run.

### CRITICAL: AndroidManifest Update

**NEVER directly edit AndroidManifest.xml for features managed by OVRProjectConfig.** See [references/android-manifest.md](references/android-manifest.md) for the full manifest update workflow and rules.

## Core Features

### Passthrough (Mixed Reality)

Passthrough provides real-time visualization of the physical world on the device, enabling mixed reality experiences. See [references/passthrough.md](references/passthrough.md) for setup steps and configuration.

### Hand Tracking

Hand tracking enables natural hand interaction without controllers. See [references/hand-tracking.md](references/hand-tracking.md) for setup and configuration.

### Spatial Anchors

Spatial anchors anchor virtual content to real-world locations that persist across sessions.

For spatial anchors details, see [references/spatial-anchors.md](references/spatial-anchors.md).

### Scene API

Scene provides access to the user's physical environment model (walls, floor, furniture) for scene-aware MR experiences.

For Scene API details, see [references/scene-api.md](references/scene-api.md).

### Boundaryless Mode

Boundaryless mode disables the Guardian boundary for MR experiences where the physical world is visible.

For boundaryless setup, see [references/boundaryless.md](references/boundaryless.md).

### Compositor Layers (OVROverlay)

OVROverlay renders textures directly via the VR compositor, bypassing eye buffer resampling for sharper text, UI, and video. Supports up to 15 overlay layers per scene with quad, cylinder, cubemap, equirect, and fisheye shapes.

For compositor layer details, see [references/ovr-overlay.md](references/ovr-overlay.md).

### Controller Input (OVRInput)

OVRInput provides unified access to controller buttons, triggers, thumbsticks, and tracking.

For controller input details, see [references/controller-input.md](references/controller-input.md).

## Project Setup Workflow

For the full new-project setup workflow (Unity Hub modules and project creation, Hub registration, SDK installation, build platform, XR provider, OVRCameraRig, OVRManager, AndroidManifest, quality settings, building and device validation), see [references/project-setup-workflow.md](references/project-setup-workflow.md). Existing projects reuse their configuration and apply only missing steps.

## Documentation Links

All documentation references point to the official Meta developer docs at developers.meta.com:

- [Meta XR Core SDK Overview](https://developers.meta.com/vr/documentation/unity/book-unity-dg)
- [OVRCameraRig Configuration](https://developers.meta.com/vr/documentation/unity/unity-ovrcamerarig)
- [Project Setup Tool](https://developers.meta.com/vr/documentation/unity/unity-upst-overview)
- [Android Manifest Generation](https://developers.meta.com/vr/documentation/unity/unity-android-manifest)
- [Passthrough API](https://developers.meta.com/vr/documentation/unity/unity-passthrough)
- [Hand Tracking Overview](https://developers.meta.com/vr/documentation/unity/unity-handtracking-overview)
- [Spatial Anchors Overview](https://developers.meta.com/vr/documentation/unity/unity-spatial-anchors-overview)
- [Scene Overview](https://developers.meta.com/vr/documentation/unity/unity-scene-overview)
- [Compositor Layers (OVROverlay)](https://developers.meta.com/vr/documentation/unity/unity-ovroverlay)
- [Controller Input](https://developers.meta.com/vr/documentation/unity/unity-ovrinput)
- [Project Configuration](https://developers.meta.com/vr/documentation/unity/unity-project-configuration)

## Using metavr Tools for Latest Docs

If the `metavr` MCP server is available, use the `mcp__metavr__vr_docs_search` and `mcp__metavr__vr_docs_get_page` tools to verify current API details, as Meta SDK documentation updates frequently. Use `mcp__metavr__vr_api_search` with `engine='unity'` to look up exact method signatures for OVRManager, OVRCameraRig, OVRInput, and other classes.

## Related skills

- **`unity-cli`** (if installed) — drive a live Editor, install editors, build/test
- **`hz-unity-meta-interaction-sdk`** — interaction layer (grab, poke, teleport, interaction rig)
- **`hz-xr-simulator-install-and-configure`** / **`hz-vr-debug`** — run and debug beyond Play mode
