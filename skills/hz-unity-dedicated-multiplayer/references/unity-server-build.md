# Build a Headless Linux Server from a Quest Project

## 1. Build target

- Target **Linux x64**, subtarget **Dedicated Server**
  (`StandaloneBuildSubtarget.Server`). Unity defines `UNITY_SERVER` and strips
  rendering.
- Install the **Linux Build Support (Mono)** and **Linux Dedicated Server
  Build Support** modules for the project's Unity version. With the `unity`
  CLI: `unity install-modules --editor-version <version> -m linux-mono linux-server`.
- Mono builds in minutes. Use IL2CPP only when a library needs it (see the
  Fusion reference); Linux IL2CPP on Windows also needs Unity's Linux toolchain
  package.
- Build from batchmode with a static method:

```csharp
// Assets/Editor/ServerBuild.cs
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;

public static class ServerBuild
{
    public static void Build()
    {
        EditorUserBuildSettings.standaloneBuildSubtarget = StandaloneBuildSubtarget.Server;
        if (EditorUserBuildSettings.activeBuildTarget != BuildTarget.StandaloneLinux64)
            EditorUserBuildSettings.SwitchActiveBuildTarget(BuildTargetGroup.Standalone, BuildTarget.StandaloneLinux64);
        BuildReport report;
        try
        {
            report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
                target = BuildTarget.StandaloneLinux64,
                subtarget = (int)StandaloneBuildSubtarget.Server,
                locationPathName = "Builds/Server/Server",
            });
        }
        finally
        {
            ServerBuildXR.Restore(); // section 2
        }
        EditorApplication.Exit(report.summary.result == BuildResult.Succeeded ? 0 : 1);
    }
}
```

```bash
<Unity> -batchmode -nographics -projectPath . \
  -buildTarget Linux64 -standaloneBuildSubtarget Server \
  -executeMethod ServerBuild.Build -logFile build-server.log
```

Use one Unity process per target, and pass **both** `-buildTarget` and
`-standaloneBuildSubtarget` on every command line. The subtarget persists in
`Library/`: after a server build, a new session started with only
`-buildTarget Win64` still compiles with `UNITY_SERVER` and fails with
`script class layout is incompatible between the editor and the player`.
Use `-buildTarget Win64 -standaloneBuildSubtarget Player` for desktop clients
and `-buildTarget Android` for Quest.

In batchmode, a domain reload (package install, Project Setup Tool fix,
define change) drops `EditorApplication.update` callbacks and static state.
Keep each batch method synchronous, or store progress in `SessionState` and
resume it from `[InitializeOnLoad]`.

## 2. XR loaders

XR Plug-in Management keeps one loader list for **Standalone**, shared by
Windows and Linux. With OpenXR enabled there, a Linux build fails its
validation step: `The only standalone targets supported are Windows x64 and
OSX with OpenXR` followed by `BuildFailedException: OpenXR Build Failed`.

A dedicated server needs no XR. Remove the Standalone loaders for the length
of the server build and restore them afterwards, so the Editor and PC builds
keep XR:

```csharp
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.XR.Management;
using UnityEditor.XR.Management.Metadata;

public class ServerBuildXR : IPreprocessBuildWithReport
{
    public int callbackOrder => -1000; // before OpenXR's validation
    static List<string> s_removed;

    public void OnPreprocessBuild(BuildReport report)
    {
        if (report.summary.platform != BuildTarget.StandaloneLinux64 ||
            EditorUserBuildSettings.standaloneBuildSubtarget != StandaloneBuildSubtarget.Server) return;
        var manager = XRGeneralSettingsPerBuildTarget
            .XRGeneralSettingsForBuildTarget(BuildTargetGroup.Standalone)?.Manager;
        if (manager == null) return;
        s_removed = manager.activeLoaders.Select(l => l.GetType().FullName).ToList();
        foreach (var l in s_removed)
            XRPackageMetadataStore.RemoveLoader(manager, l, BuildTargetGroup.Standalone);
    }

    public static void Restore() // call after BuildPlayer returns
    {
        if (s_removed == null) return;
        var manager = XRGeneralSettingsPerBuildTarget
            .XRGeneralSettingsForBuildTarget(BuildTargetGroup.Standalone)?.Manager;
        foreach (var l in s_removed)
            XRPackageMetadataStore.AssignLoader(manager, l, BuildTargetGroup.Standalone);
        AssetDatabase.SaveAssets();
        s_removed = null;
    }
}
```

`ServerBuild.Build` calls `Restore()` in a `finally`: in batchmode the process
exits before any later editor update runs.

Desktop test clients (Windows, no headset) need the same removal: a Windows
build with the OpenXR loader still assigned starts XR and waits for a headset.
The Android loader list is separate and stays untouched.

```csharp
// Assets/Editor/TestClientBuild.cs. Run with -buildTarget Win64 -standaloneBuildSubtarget Player
using System.Collections.Generic;
using System.Linq;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.XR.Management;
using UnityEditor.XR.Management.Metadata;

public static class TestClientBuild
{
    public static void Build()
    {
        EditorUserBuildSettings.standaloneBuildSubtarget = StandaloneBuildSubtarget.Player;
        var manager = XRGeneralSettingsPerBuildTarget
            .XRGeneralSettingsForBuildTarget(BuildTargetGroup.Standalone)?.Manager;
        var removed = manager != null
            ? manager.activeLoaders.Select(l => l.GetType().FullName).ToList()
            : new List<string>();
        foreach (var l in removed)
            XRPackageMetadataStore.RemoveLoader(manager, l, BuildTargetGroup.Standalone);
        BuildReport report;
        try
        {
            report = BuildPipeline.BuildPlayer(new BuildPlayerOptions
            {
                scenes = EditorBuildSettings.scenes.Where(s => s.enabled).Select(s => s.path).ToArray(),
                target = BuildTarget.StandaloneWindows64,
                locationPathName = "Builds/WinClient/Client.exe",
                options = BuildOptions.Development,
            });
        }
        finally
        {
            foreach (var l in removed)
                XRPackageMetadataStore.AssignLoader(manager, l, BuildTargetGroup.Standalone);
            AssetDatabase.SaveAssets();
        }
        EditorApplication.Exit(report.summary.result == BuildResult.Succeeded ? 0 : 1);
    }
}
```

Expect a cold server build of a Quest sample to take 5 to 15 minutes and a
cached one about 3. Check with `git diff`
that the XR settings asset (`Assets/XR/XRGeneralSettingsPerBuildTarget.asset`
with XR Plug-in Management 4.x) has no content change after a build.

## 3. Native plugin collisions

`Plugin 'libfoo.so' is used from several locations ... would be copied to
<PluginPath>/libfoo.so` means two copies of a library are enabled for Linux
x64. Common with voice SDKs that ship `Linux/x86` and `Linux/x86_64` folders.
Open the 32-bit copy's import settings (or its `.meta`) and untick **Linux
x64** (`Standalone: Linux64` → `enabled: 0`).

## 4. Client-only code on the server

The server loads the same scenes but skips client start-up (Platform SDK
login, avatars, audio, UI managers). Code that assumes those exist throws on
the server:

- `NullReferenceException` in `Awake`/`Start` on networked prefabs: audio
  mixer, icon, or UI singletons that only client start-up creates. An
  exception in `Awake` also skips every line after it, which can leave
  network-relevant setup undone. Guard with a null check, or skip the block
  with `#if !UNITY_SERVER`.
- `DllNotFoundException` for Meta Avatars or spatial audio native libraries:
  they have no Linux build. Keep avatar entities from initializing on the
  server; the server never renders them.
- `The referenced script (MetaXRAudioSource) on this Behaviour is missing!`:
  packages excluded from Linux leave missing-script warnings. Harmless.
- Desktop test clients hit the same nulls: singletons created in a start-up
  scene without `DontDestroyOnLoad` are gone once the match scene loads, on
  clients as well as the server. Grep client logs for exceptions too, not only
  the server's.
- Avatar packages may still create an avatar entity on the server and log one
  `NullReferenceException` per avatar from inside the Avatar SDK
  (`OvrAvatarEntity...`). Harmless for networking; avatars still replicate.
- `different serialization layout` warnings for editor-only fields. Harmless.
- Exceptions from `OnDestroy` while the process shuts down. Harmless.
- Input actions that register composites at runtime may log
  `No binding composite with name ... has been registered`. Harmless on a
  server that reads no input.

## 5. Entry point

Branch at the application's entry point before any client initialization:

```csharp
void Start()
{
#if UNITY_SERVER
    StartDedicatedServer(); // no Platform SDK, no XR, no avatars
    return;
#endif
    StartClient();
}
```

`Application.isBatchMode` also catches desktop test clients started with
`-batchmode`; prefer `UNITY_SERVER` for the server decision.

In the server branch, cap the frame rate (`Application.targetFrameRate = 60`,
or the game's tick rate): a headless player otherwise spins a full core.

Read the listen port from an environment variable the orchestrator sets, with
a default for local runs (for example `GAME_PORT`, default `7777`). Each
orchestrator names its own variable; map it in one place.

## 6. Check

- The build log ends with `Build Finished, Result: Success.`
- In a Linux container the server starts and loads the first networked
  scene. A game on a room-based transport (Photon) only logs a listen address
  (`0.0.0.0:<port>`) once its transport is swapped in the netcode step.
- Grep the server log for `Exception` and fix every one that comes from game
  code.
