---
name: hz-meta-xr-operator-unity-cli-workflow
license: Apache-2.0
description: "Runs a develop-test loop for Unity XR on Meta VR and Horizon OS in the XR Simulator: edits the live Editor with the `unity` CLI (scene edits, C# eval, compile, Play Mode) and verifies at runtime with Meta XR Operator. Use when iterating on a Unity XR scene without a physical device."
allowed-tools: Bash(unity:*), Bash(metavr:*)
---

# Meta XR Operator + Unity CLI Development

Full develop-test cycle for Unity XR projects on the **XR Simulator** (Play Mode):

- **Edit the project** with the `unity` CLI, which drives the running Editor through the **Unity Editor Pipeline** bridge (scene queries, GameObject/component edits, live C# `script eval`, compilation, Play Mode).
- **Validate at runtime** with the **Meta XR Operator** MCP tools (`openxr_*`, `unity_*`) once the app is in Play Mode.
- **Verify visually** with `openxr_capture_composited_image`.

The `unity` CLI replaces the old MCP-based scene-*editing* tools, but runtime perception and interaction still go through the **Meta XR Operator** MCP tools — `openxr_*` for the head/controllers and `unity_*` for reading the live scene. Two tool families, two phases: **edit** with the CLI (Editor), then **validate** with Meta XR Operator (running app).

Related skills:

- **hz-meta-xr-operator** — general runtime interaction and scene navigation (`unity_get_scene_root_objects`, `unity_get_children`, `unity_get_world_pose`).
- **hz-meta-xr-operator-coordinates** — Unity ↔ OpenXR coordinate math and UI-element targeting.
- **hz-meta-xr-operator-interaction-poke** — poking UI buttons/toggles and physical pokeables; state verification.
- **hz-meta-xr-operator-interaction-grab** — grabbing and manipulating grabbables.
- **hz-meta-xr-operator-unity-test-mechanics** — bounded pass/fail test-attempt policy.

## The `unity` CLI Bridge

The CLI (`unity`, on PATH at `~/.unity/bin/unity`) talks to the live Editor over the Pipeline package's local HTTP server. The project's `com.unity.pipeline` package defines the commands and their parameters; the commands below are those of version 1.0, checked with Unity CLI 1.0.0-beta.13.

**One-time setup (per project).** Set `PROJECT` to the Unity project's root folder, the one that contains `Assets/`:

```bash
unity pipeline install --project-path "$PROJECT"   # adds com.unity.pipeline to the project
unity pipeline list                                # confirm Version 1.0.0 or later, Running=true, Server Reachable=true
```

**Invocation form:**

```bash
unity command "<group> <name>" [--key value ...]
```

- **Option placement:** the options of `command` itself (`--project-path`, `--timeout`) go after `command`, before or after the quoted name; before `command` they fail with `unknown option`. Global options (`--proxy-disable`, `--no-banner`, `--json`) work anywhere on the line.
- **`--proxy-disable`** keeps the request to the local Editor off `HTTP_PROXY` and `HTTPS_PROXY`. Unity CLI 1.0.0-beta.13 reaches the local Editor directly even when a proxy is set; an older build sends the request through the proxy and reports no reachable Pipeline server, which this flag fixes. It is harmless either way.
- **Use the full command name, quoted:** `"editor status"`, `"script eval"`. Older flat names such as `editor_status` fail with `Command Not Found`, and the `Did you mean` suggestion is not an alias.
- **Structured args use `--key value` flags** (mapped to JSON params). Vectors are JSON arrays (`--position "[0,1,-2]"`), and component properties use their serialized names (`m_IsTrigger`, not `isTrigger`).
- Results return as a table with a JSON `Result` column; add `--json` (short for `--format json`) for machine-readable output.
- `unity list --project-path "$PROJECT"` prints every command the project's Pipeline package registers, with its `Group` and `Name` (pass them as `"<group> <name>"`); `unity command "pipeline list_commands" --detail full --group <group>` shows a group's parameters.

**Check the bridge before editing:**

```bash
unity command "editor status"
# → {"status":"ready","compiling":false,"playMode":"stopped",...}
```

## Iteration Loop

### 1. Inspect Scene

```bash
unity command "scene get_hierarchy"
unity command "gameobject find" --name "MyObject"
unity command "component get_properties" --target "/MyObject" --type "UnityEngine.BoxCollider"
```

`"gameobject find"` and `"scene get_hierarchy"` return each object's `hierarchyPath` (such as `/MyObject`), which later commands take as `--target`. If the open scene was never saved, run `"scene create" --path "Scenes/MyScene"` before you build anything: it opens a new, empty scene at that path.

> **Editor-time vs runtime inspection.** These `unity` CLI tools read the **Editor** scene. Once you enter Play Mode, inspect the *running* scene with the Meta XR Operator `unity_*` tools instead (`unity_get_world_pose`, `unity_find_canvases`, `unity_find_interactables`, `unity_get_children`) — see step 8.

### 2. Create / Modify GameObjects

```bash
unity command "gameobject create" --name "Panel"
unity command "component add" --target "/Panel" --type "UnityEngine.BoxCollider"
unity command "gameobject set_transform" --target "/Panel" --position "[0,1,-2]"
unity command "component set_properties" --target "/Panel" --type "UnityEngine.BoxCollider" --properties '{"m_IsTrigger":true}'
```

### 3. Live C# `script eval` (the universal edit path)

`"script eval"` runs arbitrary C# in the live Editor and **replaces the old "temporary [MenuItem] editor-script" workaround entirely.** Use it whenever a structured command doesn't cover the edit — e.g. setting **TextMeshPro** text, which the structured setters don't reliably apply.

- The value of the last expression comes back (`return` works too); separate statements with `;`.

```bash
# Read a value
unity command "script eval" --code 'return UnityEngine.Application.unityVersion;'

# Set TextMeshPro text (guaranteed path)
unity command "script eval" --code '
  var go = UnityEngine.GameObject.Find("TARGET_NAME");
  var tmp = go.GetComponent<TMPro.TextMeshPro>();
  tmp.text = "TEXT_CONTENT"; tmp.fontSize = 10;
  tmp.alignment = TMPro.TextAlignmentOptions.Center;
  UnityEditor.EditorUtility.SetDirty(go);
  return "done";'
```

For a whole file of C#, use `"script eval" --file /absolute/path/to/file.cs`.

### 4. Compile & Check

After writing a script (or a `script eval` that adds new types), trigger a recompile and wait before using the new types:

```bash
unity command "asset write_text" --path "Assets/Scripts/Foo.cs" --contents "..."
unity command "script recompile"
unity command "script recompile_status"            # poll until "completed"/"up_to_date"
unity command "console get" --level error --tail 50  # verify no errors
```

While the Editor reloads scripts, and right after `"editor.playmode start"`, commands fail for a second or two with `No Pipeline instance found for project` (exit 6): retry them, and keep polling `"script recompile_status"` through that error. `"asset write_text"` refuses to replace an existing file unless you add `--confirm true`. `"script recompile"` works even while the Editor is unfocused. `"editor set_auto_tick" --enabled true` keeps the Editor ticking in the background if needed.

### 5. Save and Enter Play Mode

```bash
unity command "scene save"              # or "editor save_all"
unity command "editor.playmode start"   # enter Play Mode → openxr_* becomes available
```

`"scene save"` saves the active scene, which needs a path (step 1). **Exit Play Mode (`"editor.playmode stop"`) before making persistent changes** to scripts, scenes, or settings — edits made in Play Mode are discarded.

### 6. Wait for XR Runtime

The XR session must reach `XR_SESSION_STATE_FOCUSED` before interaction is possible.

- Wait ~10 seconds after Play Mode starts.
- If an `openxr_*` tool returns "Server unavailable", wait and retry (5s interval, up to ~10 times).

### 7. Validate XR Session

```
openxr_get_session_info(include_history=true)
```

Expected lifecycle: IDLE → READY → SYNCHRONIZED → VISIBLE → FOCUSED.

```
openxr_get_head_pose()
```

Confirm all tracking flags (`position_valid`, `orientation_valid`, `position_tracked`, `orientation_tracked`) are true. (Controller poses may read inactive until you first set them — expected, not an error; see **hz-meta-xr-operator**.)

### 8. Navigate & Interact at Runtime

In Play Mode, read and drive the *running* scene through the **Meta XR Operator** MCP tools — `unity_*` for scene data, `openxr_*` for the head/controllers. These are a different family from the `unity` CLI (which targets the Editor) and only work while the app runs.

- **Navigate the hierarchy:** `unity_get_scene_root_objects` → `unity_get_children("Canvas/Panel/StartButton")` to drill down; `unity_get_world_pose("path")` for coordinates (then convert to OpenXR). See **hz-meta-xr-operator**.
- **Discover UI:** `unity_find_canvases` → `unity_find_interactables("CanvasPath")` to locate buttons, toggles, and sliders.
- **Interact through the controller, not a game script** — drive the real input path:
  - Point the controller with its **grip** pose (`openxr_set_controller_pose(pose_type="grip")`), then act: Meta's UI rays start from a controller-attached transform, so aim with the measure-and-correct loop in **hz-meta-xr-operator-coordinates**. If rotating the controller suffices, don't move its position; if you must move it, keep it in front of the head, ≤1.5m away.
  - Poke UI buttons/toggles and pokeables (fires on **release**; verify with `unity_get_toggle_state` or a side effect, not screenshots alone) → **hz-meta-xr-operator-interaction-poke**.
  - Grab and manipulate grabbables (objects, lids, doors, drawers) → **hz-meta-xr-operator-interaction-grab**.
  - Controller positioning math (Unity ↔ OpenXR, aim vs grip, `openxr_set_controller_input`) → **hz-meta-xr-operator-coordinates**.

### 9. Visual Verification

Reposition the head if needed, then capture:

```
openxr_set_head_pose(position=[x,y,z], orientation=[qx,qy,qz,qw])
# wait ~2s
openxr_capture_composited_image(eye="left")
```

Common head orientations (OpenXR quaternion `[x, y, z, w]`, relative to the rig's forward):

- Forward: `[0, 0, 0, 1]`
- Turn around: `[0, 1, 0, 0]`
- Turn left 90°: `[0, 0.707, 0, 0.707]`
- Turn right 90°: `[0, -0.707, 0, 0.707]`
- Look down 90°: `[-0.707, 0, 0, 0.707]`

Confirm results with **both** scene data (`unity_get_world_pose`, `unity_get_toggle_state`) and a composited screenshot — data is authoritative, vision confirms.

### 10. Stop the App

```bash
unity command "editor.playmode stop"
```

Then repeat from step 1.

## Validation Strategy

**Start focused, then broaden when it's meaningful.** Verifying the exact thing you changed first is faster to write, faster to run, and pinpoints failures precisely.

1. **Start from a focused test.** Validate the specific behavior you just changed — the one GameObject, the one interaction, the one value. Prove that path works end to end before doing anything else.
2. **Extend to broad coverage when meaningful.** Once the focused test passes, widen it — related interactions, edge poses, adjacent scene state, regression-prone neighbors — *when the added coverage is worth it* (the feature is user-facing, the area is fragile, or a regression here would be costly). Don't pad with broad checks that exercise nothing your change touched.

Reach a clear pass/fail conclusion quickly rather than iterating endlessly — see the bounded 3-attempt retry policy in **hz-meta-xr-operator-unity-test-mechanics**. Report what you tested, what you expected, what happened, and any console errors.

## Two Editors (Multiplayer)

A host and a client need two Editors, each on its own copy of the project, and one Meta XR Operator connection per Editor (see Multiplayer in **hz-meta-xr-operator**). This needs Meta XR Core SDK v207 or later in both projects.

1. **Give each Editor its own Operator port before it enters Play Mode.** The layer reads `AGENTICXR_MCP_PORT` from the Editor's own environment each time Play Mode starts. Without it, the layer uses 8720, or, from Meta XR Core SDK v210, the first free port from 8722 to 8730 when 8720 is taken, so unpinned Editors trade ports when they enter Play Mode in another order. Launch each Editor from a terminal with its own port and log:

   ```bash
   AGENTICXR_MCP_PORT=8740 "$UNITY" -projectPath "$HOST_PROJECT" -logFile "$HOST_LOG" &
   AGENTICXR_MCP_PORT=8741 "$UNITY" -projectPath "$CLIENT_PROJECT" -logFile "$CLIENT_LOG" &
   ```

   `$UNITY` is the Editor executable, by default `/Applications/Unity/Hub/Editor/<version>/Unity.app/Contents/MacOS/Unity` on macOS, `C:\Program Files\Unity\Hub\Editor\<version>\Editor\Unity.exe` on Windows (set `$env:AGENTICXR_MCP_PORT` first in PowerShell), and `~/Unity/Hub/Editor/<version>/Editor/Unity` on Linux.

   An Editor that is already open, such as one opened from Unity Hub, can set the variable in its own process; it lasts until that Editor quits:

   ```bash
   unity command --project-path "$CLIENT_PROJECT" "script eval" --code 'System.Environment.SetEnvironmentVariable("AGENTICXR_MCP_PORT", "8741"); return 0;'
   ```

   On Windows, a layer older than Meta XR Core SDK v211 reads only the environment the Editor started with and ignores a variable set this way: if that Editor's next Play logs another port than the one you set, quit it and launch it from a terminal as above.

   With Meta XR Core SDK v209 or earlier, if that Editor already entered Play Mode with Meta XR Operator active and **Reload Domain** is off, also reload its scripts (`"script eval" --code 'UnityEditor.EditorUtility.RequestScriptReload(); return 0;'`) so its `unity_*` tools register again.
2. **Pass `--project-path` on every `unity` command**, so each goes to the Editor you mean. A clone of the project (ParrelSync, or a copy with its `Library`) starts with the host's Pipeline port in its copied `Library`, so its commands time out until its own Editor has started its server: wait until `"editor status"` reports the clone's `projectPath`. In a ParrelSync clone, then run `"script eval" --code 'ParrelSync.Preferences.AssetModPref.Value = false; return 0;'` before anything else, or the first asset save there opens ParrelSync's blocking dialog (see Troubleshooting). That turns off ParrelSync's guard against a clone saving assets for every later run on this computer, so set it back to `true` when you clean up.
3. **Activate Meta XR Simulator in each Editor, and Meta XR Operator once.** XR Simulator activation belongs to each Editor process. Meta XR Operator activation is a per-user preference that every Unity Editor on the computer shares; with the OpenXR Plugin 1.17 or later on Windows, activating also adds the layer to the project's OpenXR API Layers settings, which a copy of the project made before activation lacks (the Project Setup Tool lists it).

   ```bash
   unity command --project-path "$HOST_PROJECT" "editor invoke_menu" --path "Window/Meta/Meta XR Operator/Activate"
   unity command --project-path "$HOST_PROJECT" "console get" --tail 20
   ```

   Run `Window/Meta/Meta XR Simulator/Activate` the same way in each Editor where XR Simulator is not active. A successful Activate logs `[MetaXROperator] Activated…` to the Console. An Activate item is disabled while its feature is already active and while its native binaries are missing, and `editor invoke_menu` then fails with `not found or is currently disabled`; the layer's port line in step 4 shows whether Meta XR Operator loaded. With the OpenXR Plugin older than 1.17, and on macOS, each Play also logs `[MetaXROperator] XR_APILAYER_METAX_operator enabled for Play Mode.` to the Console. Do not run the **Status** items from automation: they open a modal dialog that blocks the Editor until someone closes it.
4. **Enter Play Mode in each** (`"editor.playmode start"`) and find `MCP Server started successfully on port <N>` in each Editor's layer log; Multiplayer in **hz-meta-xr-operator** says where it is (on Windows it is not in the Editor log). It is not in the Console. Play Mode runs the open scene, and a clone of the project (ParrelSync, or a copy) can open on an Untitled scene, so open the scene you test in each Editor first (`"script eval" --code 'UnityEditor.SceneManagement.EditorSceneManager.OpenScene("Assets/<scene>.unity"); return 0;'`).
5. **Clean up:** release input through each Editor's connection and run `"editor.playmode stop"` in each. If Meta XR Operator was not active before the test, then run `Window/Meta/Meta XR Operator/Deactivate` in one Editor; the setting is shared.

## Unity Gotchas

### Scripts & Assets

- **Script types aren't available immediately** — after writing a script or a `script eval` that adds new types, run `"script recompile"` and poll `"script recompile_status"` until done (retrying through `No Pipeline instance found`) before you `"component add"` / `"script attach"` the new type.
- **Update serialized values in the Editor, not just code defaults** — public fields are serialized in the scene. Set them via `"script eval"` and call `EditorUtility.SetDirty(go)` so the live values update.
- **Reimport shaders/scripts after editing** — `AssetDatabase.ImportAsset(path, ImportAssetOptions.ForceUpdate)` then `SceneView.RepaintAll()`. `Shader.Find()` returns null for unimported shaders. Reassign the shader to the material after adding/removing properties to avoid stale bindings.

### Colliders & Physics

- **Check `isTrigger`** — `OnCollisionEnter` only fires on non-trigger colliders; triggers require `OnTriggerEnter`. When in doubt, implement both.
- **Use `ContinuousDynamic` for fast projectiles** — the default `Discrete` mode lets fast objects tunnel through colliders.
- **Never spawn GameObjects from `OnDestroy`** — Unity calls it during scene teardown. Move spawn logic to the caller.

### Input

- **Controller input succeeds but the game never reacts** — the project may enable no OpenXR controller interaction profile for Standalone, the build target Play Mode uses on Windows and macOS, so the Input System has no XR controller (`"script eval" --code 'return UnityEngine.InputSystem.XR.XRController.leftHand == null;'` returns `true` during Play). The Project Setup Tool lists this as a required fix. Stop Play Mode, enable a profile such as the Oculus Touch Controller Profile, and enter Play Mode again:

  ```bash
  unity command --project-path "$PROJECT" "script eval" --code 'var g = UnityEditor.BuildTargetGroup.Standalone; var s = UnityEngine.XR.OpenXR.OpenXRSettings.GetSettingsForBuildTargetGroup(g); var touch = s.GetFeature<UnityEngine.XR.OpenXR.Features.Interactions.OculusTouchControllerProfile>(); touch.enabled = true; UnityEditor.XR.OpenXR.Features.FeatureHelpers.RefreshFeatures(g); UnityEditor.EditorUtility.SetDirty(s); UnityEditor.EditorUtility.SetDirty(touch); UnityEditor.AssetDatabase.SaveAssets(); return touch.enabled;'
  ```
- **Read input from the game, not from the Input System** — `ReadValue()` on an XR control from `"script eval"` returns 0 in Play Mode even while the game reacts to it. Read the game's own state instead, such as the field where its input component stores the move vector, or the player's position.

## Key Facts

- **`unity` CLI:** `--project-path` and `--timeout` go after `command`, global options (`--proxy-disable`, `--no-banner`, `--json`) anywhere; command names are group-qualified and quoted (`"script eval"`); structured args are `--key value`; `"script eval" --code` is the universal escape hatch and returns the value of its last expression.
- **Two runtimes, two tool families:** the `unity` CLI edits the **Editor**; the `openxr_*` / `unity_*` MCP tools drive the **running app** and only work in Play Mode.
- XR head default height: ~1.7m.
- OpenXR quaternion format: `[x, y, z, w]`; `base_space` defaults to `local_floor` for the pose tools.
- Meta XR Operator (`openxr_*`) uses the **OpenXR** coordinate system (X right, Y up, **Z backward** / -Z forward, right-handed). Unity uses **Y up, Z forward** (left-handed). Convert with `convert_unity_pose_to_openxr` / `convert_openxr_pose_to_unity` (and the `*_position_*` / `*_rotation_*` variants). See **hz-meta-xr-operator-coordinates**.

## Using metavr docs (if available)

When the exact behavior is uncertain, query current docs before answering: `metavr docs search "<feature>"` (hand tracking, passthrough, spatial anchors, etc.), then `metavr docs fetch <url>` for the full page. If the CLI is unavailable, proceed with general VR knowledge.

## Troubleshooting

| Symptom | Fix |
|---------|-----|
| `unity command` says "No ... reachable Pipeline servers" but `unity pipeline list` shows the server running | An older Unity CLI is sending the request through `HTTP_PROXY`/`HTTPS_PROXY`: add `--proxy-disable`. |
| `error: unknown option '--project-path'` (or `'--timeout'`) | Options of `command` go after `command`: `unity command --project-path "$PROJECT" "editor status"`. |
| `No Pipeline instance found for project: …` for a second or two | The Editor is reloading scripts (after a recompile, or on entering Play Mode): retry. |
| `unity pipeline list` shows Pipeline=false | Run `unity pipeline install --project-path "$PROJECT"` (adds `com.unity.pipeline`), then retry. |
| `Command Not Found. No command named …` | Use the full name, such as `"editor status"`; `unity list --project-path "$PROJECT"` prints the names the project's package registers. If `unity pipeline list` shows a version below 1.0, update it with `unity pipeline install --project-path "$PROJECT" --force`; that changes the command names for every tool and skill that drives this project through the `unity` CLI. |
| `"gameobject set_transform"` fails with `expects Single[]` | Pass the vector as a JSON array: `--position "[0,1,-2]"`. |
| `"component set_properties"` reports no serialized property | Use the serialized name (`m_IsTrigger`); `"component get_properties"` lists them. |
| `"script eval"` returns `; expected` (CS1002) | Separate statements with `;`. Only a trailing bare expression may omit it; `return x;` always needs one. |
| `"component set_properties"` didn't apply (e.g. TextMeshPro) | Use `"script eval"` (Step 3) — set the value in C# and `EditorUtility.SetDirty`. |
| New script type not found (`"script attach"`/`"component add"`) | Run `"script recompile"`, poll `"script recompile_status"` until done (retrying through `No Pipeline instance found`), then retry. |
| `openxr_*` "Server unavailable" | Confirm Play Mode (`"editor status"`), wait 5+s after Play, then retry. |
| Captured image is gray | `"editor.playmode stop"` then `"editor.playmode start"` again. |
| Editor unresponsive to CLI | It's likely compiling or reloading: poll `"script recompile_status"`, which answers `No Pipeline instance found` for a second or two during a reload; commands resume when idle. |
| An Editor launched from a terminal quits on entering Play Mode; its log shows `ForceInsecureProxy not set for http proxy` | Launch it again without `HTTP_PROXY`, `HTTPS_PROXY` (or their lowercase forms) in its environment. |
| An Editor's layer log shows `Failed to start MCP Server` | Its pinned port is taken, or every port the layer tries is (8720, and 8722-8730 from Meta XR Core SDK v210): stop Play Mode, give it a free `AGENTICXR_MCP_PORT` (see Two Editors), and enter Play Mode again. |
| On Windows, an Editor serves on another port than the `AGENTICXR_MCP_PORT` set through `"script eval"` | Its layer is older than Meta XR Core SDK v211 and reads only the environment the Editor started with: quit that Editor and launch it from a terminal with the variable. |
| `editor invoke_menu` on an Activate item fails with `not found or is currently disabled` | The feature is already active, or its native binaries are missing for this platform. Enter Play Mode and look for the layer's port line (Two Editors, step 4); without it, install Meta XR Operator from **Meta > AI Tools** or the Project Setup Tool. |
| `503 Service Unavailable: Server Busy` | The Editor is still importing or compiling (a new clone of the project imports everything first, which can take ten minutes); retry. If it still answers 503 after about 15 minutes, look for a modal dialog (rows below). |
| Every command to one Editor times out after 30 s | A modal dialog blocks that Editor, such as ParrelSync's `Asset modifications saving detected and blocked` in a clone; close it. `"script eval" --code 'ParrelSync.Preferences.AssetModPref.Value = false; return 0;'` stops that dialog by turning off ParrelSync's guard against a clone saving assets, for every later run on this computer; set it back to `true` when you clean up. |
| `"script eval"` and Play Mode time out while `unity list` and `"editor status"` still answer | A modal window blocks the Editor's main thread, such as Unity 6.3's **Missing Signature** for a package without a signature (a local tarball, a git package), or **Restart Unity** ("Changes to OVRPlugin…") after the Meta XR Core SDK package changed; close it (**Not Now** keeps the plugin the Editor started with). In Play Mode the blocked Editor's XR session stops at `XR_SESSION_STATE_READY` and renders no frames. |
| A long command (opening a large scene, entering Play Mode) fails with `timed out after 30000ms` | Pass `--timeout <seconds>` after `command`, before or after the command name: `unity command --project-path "$PROJECT" --timeout 300 "script eval" ...`. |
| An Editor reopens on a **Recovering Scene Backups** dialog and never answers the CLI | It was killed with a scene open or in Play Mode; answer the dialog. End Editors with `"script eval" --code 'UnityEditor.EditorApplication.Exit(0); return 0;'` instead of killing them. |
| `unity_*` tools are missing after Play Mode is entered again (Meta XR Core SDK v209 or earlier) | Reload scripts before entering Play Mode (`"script eval" --code 'UnityEditor.EditorUtility.RequestScriptReload(); return 0;'`), turn on **Reload Domain** in Project Settings > Editor > Enter Play Mode Settings, or restart the Editor. |
