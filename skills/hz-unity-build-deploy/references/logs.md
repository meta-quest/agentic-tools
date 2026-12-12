# Unity Build and Runtime Logs

## Contents

- [Build logs](#build-logs)
- [Editor.log locations](#editorlog-locations)
- [Build errors](#build-errors)
- [Runtime logs on the device](#runtime-logs-on-the-device)

## Build logs

| Build path | Log file |
|---|---|
| Unity CLI | `<project>/Logs/build-<target>-<timestamp>.log`; override with `--log-file` |
| Editor batchmode | The absolute `-logFile` path passed to the Editor |
| Open-Editor bridge | The log path the bridge reports, otherwise the interactive [Editor.log](#editorlog-locations) |

Use the log for the current build when following a background build or
investigating a failure.

## Editor.log locations

An interactive Editor writes to `Editor.log`:

| OS | Editor.log |
|---|---|
| macOS | `$HOME/Library/Logs/Unity/Editor.log` |
| Windows (PowerShell) | `$env:LOCALAPPDATA\Unity\Editor\Editor.log` |
| Linux | `$HOME/.config/unity3d/Editor.log` |

Each Editor start overwrites `Editor.log`. After an Editor crash or restart, read `Editor-prev.log` in the same directory.

## Build errors

Fix the first error of the current build, not the last. A CLI or batchmode
log holds only this build, so search the whole file. `Editor.log` holds every
compile since the Editor started, so for a bridge build record its line count
before building (`wc -l < "<log>"`, or `(Get-Content "<log>").Count` in
PowerShell) and search only the lines after it, for example with
`tail -n +<count+1> "<log>"` or `Get-Content "<log>" | Select-Object -Skip <count>`.

```bash
grep -nE "error CS[0-9]+|Scripts have compiler errors|Build completed with a result of|Gradle build failed|What went wrong|failed with output:|Aborting batchmode|Multiple Unity instances" "<log>"
```

```powershell
Select-String -Path "<log>" -Pattern 'error CS\d+', 'Scripts have compiler errors', 'Build completed with a result of', 'Gradle build failed', 'What went wrong', 'failed with output:', 'Aborting batchmode', 'Multiple Unity instances'
```

| Pattern | Meaning | Next step |
|---|---|---|
| `error CS` followed by a number | C# compile error, prefixed with `file(line,col)` | Fix the file and line named; rebuild |
| `Scripts have compiler errors` | The build stopped before the player build | Fix every `error CS` line first |
| `Build completed with a result of` | Final build result: `'Succeeded'`, `'Failed'`, or `'Cancelled'` | On `'Failed'`, search upward for the first error |
| `Gradle build failed`, `What went wrong` | Android Gradle step failed | Read the lines after `What went wrong` |
| `failed with output:` | A native build step (IL2CPP, linker) failed | Read the output block that follows |
| `Aborting batchmode` | The `-executeMethod` method threw or could not be found | Check the class and method name, and that scripts compile |
| `Multiple Unity instances cannot open the same project` | An Editor has the project open | Resolve the open Editor before rebuilding |

When a Meta XR package, Android setting, or manifest entry is involved in the error, search the current docs before changing it:

```bash
metavr docs search "<error text or setting name>"
```

## Runtime logs on the device

| Tag | Contents | Command |
|---|---|---|
| `Unity` | `Debug.Log` output and managed exceptions | `metavr log --tag Unity -n 0` |
| `CRASH` | Unity native crash reports | `metavr log --tag CRASH -n 0` |
| `AndroidRuntime` | Java `FATAL EXCEPTION` stack traces | `metavr log --tag AndroidRuntime -n 0` |
| `DEBUG` | Native crash tombstone summaries | `metavr log --tag DEBUG -n 0` |

Run `metavr log --clear` before each launch. `-n` limits the whole device log before `--tag` or `--level` filters it, so read with `-n 0` to get every matching line since the clear. Show only errors from every tag with `metavr log --level E -n 0`. To capture a fresh repro, run `metavr log --clear`, then `metavr app launch <package> --cold-start --verify` once; without `--cold-start` the launch only resumes the running app.
