# Build, Deploy & Performance

## Table of Contents
- [Performance Budget](#performance-budget)
- [Unity Editor / CLI Process](#unity-editor--cli-process)
- [Build & Deploy](#build--deploy)
- [Headless APK Build via Unity CLI](#headless-apk-build-via-unity-cli)
- [Quaternion Normalization](#quaternion-normalization)

## Performance Budget
- For draw call budgets, batching rules, texture compression, and rendering pipeline configuration, apply rules from the `hz-unity-code-review` skill.
- GDD must define FPS target, memory budget, draw call limit, texture memory limit

## Unity Editor / CLI Process
- Stop Play Mode before editing scripts and restart after compilation and domain reload. Unity can recompile while playing depending on Editor preferences; the stop/restart is a workflow rule.
- Never import multiple FBX files in parallel through the Editor command pipeline — IO deadlock. Sequential only
- Unity CLI/Pipeline commands are sequential — never overlap scene mutations or lifecycle transitions
- After a play-mode transition, poll `editor_status` and `recompile_status` before the next Editor command

## Build & Deploy
- Set proper package name before first device build — default causes OpenXR IOException
- Disable XRSIM/Meta XR Operator API layers on Android tab before the device build
- After a package name change, uninstalling the old package deletes its app data: wait for the user's approval, then run `adb uninstall com.old.name`
- Delete duplicate ExternalModels folders and scene instances after each import
- Use `textWrappingMode = TextWrappingModes.Normal` (not deprecated `enableWordWrapping`)

## Headless APK Build via Unity CLI

*Optional — use for reproducible publish-phase builds. If headless `unity build` is unavailable, build through the Editor GUI (File → Build Settings) or a Pipeline-backed in-Editor build command instead; nothing below is a hard dependency.*

The Unity CLI can produce a signed APK/AAB from the terminal without an interactive Editor session. This headless path complements the live Pipeline-backed iteration loop; use it for producing shippable artifacts.

**Editor-lock precondition (MANDATORY — this is the FIRST step, before anything else below):**
A headless `unity build` needs the Editor closed (Unity holds a single-instance `Temp/UnityLockfile` project lock), and writing an `Assets/Editor/*.cs` build script into an *open* project forces a live recompile / domain reload that can discard unsaved work. So the lock check must come **before** the `Builder.AndroidBuild` script is authored and **before** `unity build` (or the availability gate) runs — never after. Gate the whole build on the reusable helper so it *cannot* proceed while locked:
```bash
python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/editor_lock.py" guard --project "$UNITY_PROJECT_PATH" || {
  echo "Project is open in the Editor — resolve the lock before building (see below). NOT writing any build script."; exit 3;
}
```
`guard` exits `3` (LOCKED) if an Editor holds the project, `0` if it is safe to build. `editor_lock.py check --project "$UNITY_PROJECT_PATH" --json` returns the machine-readable status + ranked resolutions. **If locked, do NOT modify the project** — do not write the build script and do not start a headless build. Resolve in the order the helper ranks them:
1. **Build through the already-open Editor** (drive a Pipeline-backed `executeMethod`-style build) — no close, no project write needed.
2. **Safe default for a headless artifact: save + close, then build** — save the open scene, close the Editor gracefully, confirm the lock is gone (`editor_lock.py guard` now exits 0), then proceed.
3. **Killing the Unity process discards unsaved work — offer it ONLY as an explicitly-confirmed last resort.** Any `pkill`/`pgrep` MUST include the project name — never a blanket kill of all Unity processes.

**On Windows, never hand-roll the "is Unity open?" check.** Typing a
`Get-CimInstance Win32_Process -Filter "Name='Unity.exe'"` one-liner into the shell
looks equivalent but is not: the nested quotes are stripped when the string is
relayed through a shell, and PowerShell exits `1` on a parse error — which reads as
"no Editor is running" and lets the build write into an open project. `editor_lock.py`
passes the same query base64-encoded (`-EncodedCommand`), which has nothing left for a
shell to re-tokenize. Always go through `editor_lock.py`.

Only once `guard` exits 0 (or you are building through the open Editor) proceed below.

**Availability gate:**
```bash
unity --version >/dev/null 2>&1 || { echo "unity CLI absent — build in-Editor instead"; }
```

**Build command:**
```bash
unity build "$UNITY_PROJECT_PATH" \
  --target Android \
  --execute-method Builder.AndroidBuild \
  --output-path ./build.apk \
  --editor-version "$UNITY_REQUIRED_VERSION"
```

**Key facts / caveats:**
- `--target` and `--execute-method` are **required** — Unity has no built-in command-line build. You must author a static C# `Builder.AndroidBuild` method (Editor script) that calls `BuildPipeline.BuildPlayer(...)` and honors `-buildOutput` (the value from `--output-path`).
- **Signing lives in your `executeMethod`**, not on the command line: do not rely on `unity build` keystore or export-type flags. Set `PlayerSettings.Android.keystoreName/keyaliasName/keystorePass/keyaliasPass` and `EditorUserBuildSettings.buildAppBundle` inside the method.
- Before the first device build: set a non-default package name (default causes an OpenXR IOException) and disable the XRSIM/Meta XR Operator OpenXR API layers on the Android tab — see [Build & Deploy](#build--deploy).
- Exit code 0 = success; non-zero = build failed (check the log path printed on stdout, default `<project>/Logs/build-Android-<timestamp>.log`).

**Deploy** (unchanged — use the metavr CLI, already a dependency):
```bash
metavr adb install -r ./build.apk
```

## Quaternion Normalization
- **All scene YAML quaternions must be normalized (magnitude = 1.0).** `ValidTRS()` crashes if magnitude deviates even by 0.0002
- Never hand-type quaternion values — use `Quaternion.Euler()` which auto-normalizes
- For raw YAML: Y-rotation `a°` → `{x:0, y:sin(a/2·π/180), z:0, w:cos(a/2·π/180)}`. Verify `x²+y²+z²+w²=1.000`
