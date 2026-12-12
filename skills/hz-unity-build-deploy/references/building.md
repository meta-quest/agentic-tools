# Unity Editor Discovery and Build Recipes

## Contents

- [Hub discovery and Android support](#hub-discovery-and-android-support)
- [Minimal APK build method](#minimal-apk-build-method)
- [Output paths](#output-paths)
- [Editor batchmode](#editor-batchmode)

## Hub discovery and Android support

When the Unity CLI is absent or unusable, use the Hub-based path:

```bash
metavr unity editors list
```

This lists editors installed through Unity Hub. If it reports that Unity Hub is missing or cannot run, look for the editor at the default Hub location:

| OS | Editor executable | Android Build Support directory |
|---|---|---|
| macOS | `/Applications/Unity/Hub/Editor/<version>/Unity.app/Contents/MacOS/Unity` | `/Applications/Unity/Hub/Editor/<version>/PlaybackEngines/AndroidPlayer`, next to `Unity.app` |
| Windows | `C:\Program Files\Unity\Hub\Editor\<version>\Editor\Unity.exe` | `C:\Program Files\Unity\Hub\Editor\<version>\Editor\Data\PlaybackEngines\AndroidPlayer` |
| Linux | `$HOME/Unity/Hub/Editor/<version>/Editor/Unity` | `$HOME/Unity/Hub/Editor/<version>/Editor/Data/PlaybackEngines/AndroidPlayer` |

Check both macOS locations before declaring Android Build Support missing.

If Android Build Support is missing and Unity Hub is installed:

```bash
metavr unity editors add-modules <version> --modules android --cm
```

If this fails, or the editor was not installed through Unity Hub, ask the user to add Android Build Support (with OpenJDK and Android SDK & NDK Tools) to that editor version in Unity Hub, then check the `AndroidPlayer` directory again. If the required version is not installed, ask the user to install it through Unity Hub. Do not build with a different version.

## Minimal APK build method

Close the Editor or use its bridge before adding the script below.

If the project already has a build method (search `Assets` for `BuildPipeline.BuildPlayer`), use it. Otherwise add `Assets/Editor/CommandLineBuild.cs`:

```csharp
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;

public static class CommandLineBuild
{
    public static void Android()
    {
        bool previousBuildAppBundle = EditorUserBuildSettings.buildAppBundle;
        BuildReport report;
        try
        {
            EditorUserBuildSettings.buildAppBundle = false;
            string[] scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray();
            string output = System.Environment.GetCommandLineArgs()
                .SkipWhile(arg => arg != "-buildOutput").Skip(1).FirstOrDefault()
                ?? "Builds/Android/app.apk";
            report = BuildPipeline.BuildPlayer(scenes, output, BuildTarget.Android, BuildOptions.None);
        }
        finally
        {
            EditorUserBuildSettings.buildAppBundle = previousBuildAppBundle;
        }
        EditorApplication.Exit(report.summary.result == BuildResult.Succeeded ? 0 : 1);
    }
}
```

Set `<build-method>` to the project's existing static build method, or
`CommandLineBuild.Android` if you added the script above.

The method restores the prior App Bundle setting, including when the build throws.

## Output paths

- The Unity CLI resolves a relative `--output-path` against the shell's current
  directory and passes Unity an absolute `-buildOutput`. Use an absolute path.
- In direct Editor batchmode without `-buildOutput`, Unity resolves the sample
  method's `Builds/Android/app.apk` default against the project root.
- With an existing method or open-Editor bridge, read the actual APK path from
  the current successful build output. Install that artifact.

## Editor batchmode

When the Unity CLI is absent or unusable, invoke the matching licensed Editor directly with a new
absolute log path for every build:

```bash
"<unity-executable>" -batchmode -quit -projectPath "<project-path>" \
  -buildTarget Android -executeMethod <build-method> \
  -logFile "<absolute-dir>/unity-build.log"
echo "exit code: $?"
```

In Windows PowerShell, run Unity through `Start-Process -Wait -PassThru` and read `ExitCode`:

```powershell
$p = Start-Process -FilePath "<unity-executable>" -Wait -PassThru -ArgumentList @(
  '-batchmode', '-quit', '-projectPath', '"<project-path>"', '-buildTarget', 'Android',
  '-executeMethod', '<build-method>', '-logFile', '"<absolute-dir>\unity-build.log"')
$p.ExitCode
```
