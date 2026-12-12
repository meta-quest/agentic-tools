---
name: hz-unity-build-deploy
license: Apache-2.0
description: >-
  Builds, installs, and launches a Unity APK on Meta VR and Horizon OS devices
  from Unity CLI or batchmode, outside the Editor UI, with a logcat loop. Use
  when batchmode fails while the Editor has the project open, or for Unity build
  or Editor.log errors.
allowed-tools: Bash(metavr:*), Bash(unity:*), Bash(grep:*)
---

# Unity Build and Deploy

Build once, install once, launch once, read the logs. Fix the first error, then repeat.

## Step 1 — Prerequisites

Read the Editor version from `ProjectSettings/ProjectVersion.txt` (`m_EditorVersion`) and build with exactly that version.

Read the package name from `ProjectSettings/ProjectSettings.asset`, under `applicationIdentifier` → `Android`.

Use an absolute `<project-path>` throughout this workflow.

Check for the official Unity CLI once:

```bash
unity --version
```

If it succeeds, inspect the environment and installed Editors:

```bash
unity doctor --format json
unity editors
```

Check authentication and licensing diagnostics before choosing the CLI build
path. If the CLI is unavailable or unusable, report the diagnostic and use
the Hub discovery or direct Editor path below. A valid Editor license is
required for both CLI and direct batchmode builds; ask the user to resolve
missing authentication or licensing before attempting a build that needs it.

If that version or its Android modules are missing, and the user has approved
the installation and module licenses:

```bash
unity install <version> -m android --child-modules --accept-eula --yes
```

This installs Android Build Support with its child modules without requiring
Unity Hub. If discovery or installation fails, report the error and look for
an already installed matching Editor before trying another installation.

When the Unity CLI is absent or unusable, follow
[Hub discovery and Android support](references/building.md#hub-discovery-and-android-support)
for Editor paths and module installation.

## Step 2 — Check for an open Editor before touching the project

Run this before writing any file into the project or starting a headless build
(`unity build` or Editor batchmode):

```bash
metavr unity projects status "<project-path>" --format json
```

`"running": true` means an Editor has the project open. `Temp/UnityLockfile` also exists while the project is open. If the lockfile exists but status reports not running, ask the user to confirm that no Editor has the project open before writing files or starting a headless build.

If an Editor has the project open, resolve it in this order:

1. **Build through the open Editor** when its connected bridge supports building. Check its help, note the line count of `Editor.log` (see [references/logs.md](references/logs.md#build-errors)), build once, and record the actual output path from the current build output. The bridge uses the Editor's own Build Settings, so confirm the output is an `.apk`; if it is an `.aab`, ask the user to turn off **Build App Bundle (Google Play)** in Build Settings, or to close the Editor so you can use a headless build, then rebuild. Follow [Build result and failures](#build-result-and-failures) before Step 4, including on failure. The `unity build` command below is headless and still requires the Editor to be closed.
2. **Ask the user to save and close the Editor.** Re-run `metavr unity projects status "<project-path>" --format json` and continue only when it reports `"running": false` for that project.
3. **Never kill the Editor without the user's explicit consent.** `metavr unity projects close` counts as killing: it can fall back to a forced kill, and with no path it closes every running Editor. With consent, always pass the project path. Never kill all Unity processes.

Write build scripts into the project only after the Editor is closed, or through the bridge.

## Step 3 — Build the APK

Reuse the project's static build method (search `Assets` for
`BuildPipeline.BuildPlayer`). Otherwise add `Assets/Editor/CommandLineBuild.cs`
from the [minimal APK build method](references/building.md#minimal-apk-build-method).
Set `<build-method>` to the existing method or `CommandLineBuild.Android`.

### Preferred: installed Unity CLI

From the project root, run the headless-build preflight:

```bash
unity doctor --ci --format json
```

Continue when it passes. If a CLI-specific failure blocks it, report the
diagnostic and use the matching licensed Editor directly. If the Editor
license is missing or invalid, ask the user to resolve it before either
build path.

`unity build` selects the Editor from `ProjectVersion.txt` by default;
`--editor-version` overrides it. Build with the project's required version:

```bash
unity build "<project-path>" --target Android --execute-method "<build-method>" --output-path "<project-path>/Builds/Android/app.apk" --allow-dirty-build
```

`--allow-dirty-build` permits local iteration on uncommitted code, including
the new build script. The CLI writes and streams its timestamped build log
and returns the build exit code. `--output-path` forwards `-buildOutput` to
the custom method; that method must honor it, as the referenced build method does.
If an existing method sets its own output path, omit `--output-path` and
install the APK that method produces.
Use `--allow-install` only when provisioning a missing Editor is authorized.

### Fallback: Editor batchmode

For an absent or unusable CLI, resolve `<unity-executable>` from the detected
Editor or [Hub discovery](references/building.md#hub-discovery-and-android-support).
Use the matching licensed Editor with the
[batchmode commands](references/building.md#editor-batchmode), including the
PowerShell form on Windows. Choose a new absolute log path for every build.

### Build result and failures

For CLI, batchmode, and open-Editor bridge builds:

- Success requires exit code `0` for a headless build or a successful build result from the bridge, plus `Build completed with a result of 'Succeeded'` in the current build log. On failure, read [references/logs.md](references/logs.md) and fix the first error before installing.
- Set `<apk-path>` to the APK reported by this successful build. The supplied recipe writes `<project-path>/Builds/Android/app.apk`; an existing method or bridge can use another destination.
- A first import without a `Library/` folder can take many minutes. Use a long shell/tool timeout, or run the build in the background and follow the log. `unity build` has no build timeout by default; if you set `--timeout`, allow for the first import. Never start a second build while one is running.
- `Multiple Unity instances cannot open the same project` in the log means an Editor has the project open: go back to Step 2.

## Step 4 — Install, launch, and read logs

Check the device once:

```bash
metavr device list
```

- **No device:** fix the connection with the Device Connection steps in the `metavr-cli` skill (data-capable cable, Developer Mode, accept the USB debugging prompt), then run `metavr device list` once more. Do not poll `adb devices` or loop with `sleep`.
- **More than one device:** add `-d <serial>` to every command below.

```bash
metavr app install --replace "<apk-path>"
metavr log --clear
metavr app launch <package> --verify
metavr log --tag Unity -n 0
```

Install the absolute path from the current build output. See
[Output paths](references/building.md#output-paths) for CLI and batchmode resolution.

`-n` limits the whole device log before `--tag` or `--level` filters it, so after `metavr log --clear` always read with `-n 0`. `--verify` exits `1` when it finds a FATAL EXCEPTION, ANR, or native crash for the package in the most recent log lines; a pass is not proof. On a failure or unexpected behavior, read `metavr log --level E -n 0` and the crash tags in [references/logs.md](references/logs.md).

The crash check waits 3 seconds by default. If the Unity log is empty or
shows scene loading, allow up to 30 more
seconds and read it once again. If startup is still unclear, report that state
and the available logs before another build or launch.

| Install error | Action |
|---|---|
| `INSTALL_FAILED_VERSION_DOWNGRADE` | Increase Android `versionCode` (`PlayerSettings.Android.bundleVersionCode`) above the installed version and rebuild. Use `--downgrade` only after confirming the installed app is debuggable; retail Horizon OS rejects it for non-debuggable builds, including the supplied `BuildOptions.None` build method |
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | The installed build has a different signature. Uninstalling deletes its app data: wait for the user's approval, then run `metavr app uninstall --yes <package>` and install again. `--yes` is required in a non-TTY agent shell |
| `Device unauthorized` | Ask the user to accept the USB debugging prompt on the device, then retry once |
| `Multiple devices connected` | Add `-d <serial>` |

Change code or settings between iterations. Do not reinstall an unchanged APK. To capture a repro, run `metavr log --clear`, then `metavr app launch <package> --cold-start --verify` once; a plain relaunch only resumes the running app.

## Related skills

- `metavr-cli` — device connection, metavr install, and the full command reference
- `hz-vr-debug` — deeper on-device debugging: logs, screenshots, and crash patterns
- `hz-unity-sdk-upgrade` — compile errors after a Meta XR SDK upgrade
