# Project Setup Workflow Reference

Complete workflow for setting up a new Unity project with Meta XR Core SDK for VR/MR development,
from Unity Hub project creation through SDK configuration, building, and device validation.
For an existing project, inspect its configuration and apply only the missing setup steps; do not
recreate it or replace deliberate package, render-pipeline, or XR provider choices.

Execute the UI steps with the available UI automation. If that automation is unavailable, report
the blocked step rather than silently assuming a project already exists. A supported CLI equivalent
can produce the same project setup, but does not verify the Unity Hub UI workflow. In either case,
verify that the created project appears in the Hub project registry; do not leave registration as
an unreported manual step for the user.

## Contents

- [Prerequisites](#prerequisites)
- [Step-by-step new-project setup](#step-by-step-new-project-setup)
- [Work from the installed project](#work-from-the-installed-project)
- [Install packages before using their APIs](#install-packages-before-using-their-apis)
- [Verify from fresh installed state after each request](#verify-from-fresh-installed-state-after-each-request)
- [Configure the XR loader for the correct target](#configure-the-xr-loader-for-the-correct-target)
- [Run Project Setup Tool](#run-project-setup-tool-without-assuming-it-configures-everything)
- [Author, persist, verify](#author-persist-verify)
- [Quality settings](#quality-settings)
- [Building and deploying](#building-and-deploying)
- [Testing during development](#testing-during-development)
- [Doc reference](#doc-reference)

## Prerequisites

### Hardware

- A Windows or macOS host supported by the selected Unity Editor and installed SDK/tool versions.
- The target Meta VR device (Quest 2, Quest Pro, Quest 3, Quest 3S, or Meta VR Glasses) for device
  validation; verify that the selected SDK/features support that device. Simulator testing does
  not replace this device check.

### Software

- A Unity Editor version supported by the selected Meta XR Core SDK and XR provider versions.
  Verify their requirements before installation rather than treating a historical minimum as
  support for every later Editor release.
- Unity Hub for the Hub setup workflow.
- Android Build Support with OpenJDK and Android SDK & NDK Tools for Android builds.

### Accounts

- Unity ID and the required active Unity license.
- Meta Horizon developer account and Developer Mode setup for deployment to the target device.
  Report any account action that requires the user; do not claim it completed without evidence.

## Step-by-step new-project setup

### 1. Install Android Build Support

In Unity Hub:

1. Open **Installs**, select the compatible Unity version, then **Manage > Add modules**.
2. Select **Android Build Support**, **OpenJDK**, and **Android SDK & NDK Tools**.
3. Click **Install**, wait for completion, and verify that the modules are installed.

### 2. Create project and verify Hub registration

1. Open **Projects > New Project** in Unity Hub.
2. Select the compatible Editor version and **Universal 3D** template (URP).
   Use a different template only when the task specifies one; do not change an existing project's
   render pipeline to match this new-project example.
3. Set the project name and a deliberate, non-conflicting filesystem location, then click
   **Create project**. Wait for template download, project creation, and Editor startup.
4. Verify the project root contains `Assets/`, `Packages/`, and `ProjectSettings/`, the selected
   Editor opened that project, and its path appears in Hub's **Projects** list.
5. If a project was created outside Hub and is missing from the list, register it through Hub's
   **Add project from disk** action or the installed CLI's discovered `projects` registry command.
   Read the project list back to verify registration.

### 3. Set build platform

1. Open **File > Build Profiles** and select **Meta Quest > Enable Platform** where the selected
   Editor exposes that platform. On versions without it, select **Android** in Build Profiles
   or Build Settings.
2. Wait for the platform switch/imports and verify the selected Android build target.
   Standalone configuration for Editor simulation is separate from this device-build target.

### 4. Install XR provider plugin

1. Open **Edit > Project Settings > XR Plug-in Management** and install XR Plug-in Management
   if needed, using versions compatible with the selected Editor and SDK.
2. Configure **OpenXR** in **Windows/Mac/Linux / Standalone** for Editor/simulator or Link testing.
3. Configure **OpenXR** in **Android / Meta Quest** for the device build.
4. Verify loader assignment for each target. Feature toggles alone do not assign a loader;
   use the corrected XR configuration procedure below.

### 5. Import Meta XR Core SDK

1. Open the **Meta XR Core SDK** listing in Unity Asset Store and use **Add to My Assets**.
2. Use **Open in Unity > Install** for the compatible package version and wait for completion.
   For automation, first establish a supported package source: an already configured scoped
   registry, or a local folder/tarball downloaded from Meta's NPM registry
   (<https://npm.developer.oculus.com>). Core is not served from Unity's default registry; the programmatic path below requires that source.
   Verify resolved versions rather than merely recording an installation request.
3. Enable the required Meta XR Feature Set when prompted and allow any required Editor restart.
4. Verify package resolution, compilation, and the installed Core SDK version after the restart.

### 6. Configure OpenXR features

In **Project Settings > XR Plug-in Management > OpenXR**, configure each intended target's
features. Inspect **Meta XR Feature**, **Meta XR Foveation**, **Meta XR Subsampled Layout**, and
required interaction profiles; enable those the application needs and the installed versions
support. Preserve intentional settings rather than enabling every feature indiscriminately.

### 7. Run Project Setup Tool

Run the Android and Standalone checks for the respective device-build and Editor/Link paths.
Use **Meta > Tools > Project Setup Tool**, select the target, then **Fix All / Apply All**, or
queue `OVRProjectSetup.FixAllAsync(group)` programmatically. Verify the remaining tasks in a
separate follow-up after Unity processes the fixes. Manual tasks and XR loader verification
remain explicit work; automatic fixes do not prove all setup is complete.

### 8. Add OVRCameraRig to the scene

Inspect the intended scene/bootstrap for a rig first. Reuse it when present and remove only the
default **Main Camera** being replaced. Search for **OVRCameraRig** in the Project tab with
**All / In Packages** and instantiate the Core prefab, or load it as a `GameObject` through
`AssetDatabase`. For ISDK, use `OVRQuickActionsAPI.AddOVRInteractionRig()` instead of adding
another independent rig. Verify the resulting rig belongs to the intended scene.

### 9. Configure OVRManager

Inspect the rig's OVRManager settings and configure serialized fields so prefab overrides persist:

- **Tracking Origin Type**: choose Floor Level or Eye Level to match the authored geometry and
  intended VR/MR experience; do not assume MR versus VR alone determines the origin.
- **Hand Tracking Support** and **Passthrough Support**: configure as needed.
- **Target Devices**: select the devices the application actually supports.

### 10. Generate AndroidManifest and save

After feature changes, call `OVRManifestPreprocessor.GenerateOrUpdateAndroidManifest(true)` and
inspect the generated entries. Save the scene to an explicit non-empty path, check the save
result, save assets, and reopen the scene to verify the persistent configuration. Continue with
quality settings, building/deploying, and development testing below.

## Work from the installed project

Read the intended scene/bootstrap setup, `Packages/manifest.json`, `packages-lock.json`, and
registered package roots/versions. Preserve existing package pins and deliberate XR provider
choices. Follow the installed packages' supported Unity/platform requirements; do not upgrade
or reinstall a working project merely to match a skill example.

For a new Android project, install Android Build Support (SDK/NDK/OpenJDK) through Unity Hub.
Use the project's selected render pipeline/template and target platform. Editor simulation
and an Android device build are different targets; configure each one you actually need.

## Install packages before using their APIs

For OpenXR setup, the relevant packages are `com.unity.xr.management`, `com.unity.xr.openxr`,
and `com.meta.xr.sdk.core` (ISDK's OVR package declares Core as a dependency).

Inspect the connected Editor's commands with:

```bash
unity --proxy-disable --format json list --project-path "<proj>"
```

The JSON catalog describes the connected Editor's commands and their parameter schemas.
`command --help` only describes CLI options; bare `unity command` may default to a tag index,
so do not use it as the full parameter catalog.

Preserve packages that are already resolved and preserve their existing pins. For a new install,
choose compatible versions first; replace each `<compatible-version>` below rather than submit
the placeholder. These C# statements go inside public static entry methods in a file **outside
`Assets/` and `Packages/`**, executed through separate `"script run"` invocations:

```bash
unity --proxy-disable --format json command --project-path "<proj>" "script run" \
  --file /absolute/path/InstallPackage.cs --entry InstallPackage.Run
```

Install only one missing package per invocation:

1. XR Plug-in Management:

   ```csharp
   UnityEditor.PackageManager.Client.Add("com.unity.xr.management@<compatible-version>");
   ```

2. After fresh verification of XR Management, install OpenXR:

   ```csharp
   UnityEditor.PackageManager.Client.Add("com.unity.xr.openxr@<compatible-version>");
   ```

3. After verifying OpenXR, install Meta XR Core SDK **only from a resolving source**. Check the
   manifest/lockfile and `scopedRegistries` before making this request. If Core has no configured
   distribution, use the Unity Asset Store/Package Manager route in step 5, or download the Core
   package tarball from Meta's NPM registry (<https://npm.developer.oculus.com>). Do not try a bare Core ID against Unity's default registry. For a local
   package, inspect its `package.json` to confirm `name` is `com.meta.xr.sdk.core` and its version
   is compatible, then use that actual path:

   ```csharp
   UnityEditor.PackageManager.Client.Add("file:/absolute/path/to/core-sdk-package");
   ```

   With a verified scoped registry that serves Core, use
   `Client.Add("com.meta.xr.sdk.core@<compatible-version>")` instead. Do not replace an existing
   intentional `file:`/Git reference with a registry package.

### Verify from fresh installed state after each request

Return control to Unity; never hold its main thread waiting for an `AddRequest`. Its
`IsCompleted`/`Status`/`Error` members are not CLI output, and a reference lost on domain reload
cannot be recovered by reconnecting. Use **fresh invocations** to inspect installed state and
compilation instead:

```bash
unity --proxy-disable --format json command --project-path "<proj>" "package list" --scope installed
unity --proxy-disable --format json command --project-path "<proj>" "script recompile_status"
unity --proxy-disable --format json command --project-path "<proj>" "console get" --level error --tail 50
```

Check the catalog for these commands and their parameters in the installed Pipeline version.
The installed-package result must contain the requested package and intended version/source;
check its `isInstalled` and resolved-path fields where provided. Inspect `failed`, `errors`, and
`compilationFailed` in the compilation-status response: a successful CLI exit alone does not
prove compilation passed. Compilation must finish without errors before the next install or
SDK authoring. An absent
package or a still-busy Editor means wait and inspect the current operation/logs, not issue
another add. A console with no errors alone is not installation proof. Do not issue multiple
`Client.Add` requests concurrently or retry an installation with an unknown outcome. A manifest
entry records a request, not success. Start the XR-configuration script only after XR Management,
OpenXR and Core are resolved and compilation/reload have finished; that script does not install
packages.

## Configure the XR loader for the correct target

**Installing OpenXR, enabling an OpenXR feature, adding a camera/interaction rig, or generating
AndroidManifest does not activate a loader.** XR Plug-in Management stores loaders per target.

- **Editor / XR Simulator**: configure **Windows/Mac/Linux / Standalone** OpenXR and automatic
  XR initialization (unless the application intentionally manages XR lifetime itself).
- **Android device build**: configure **Android / Meta Quest** OpenXR separately.
- Enable only the Meta XR OpenXR features and interaction profiles required by the application
  and supported by its installed versions. Do not blindly enable every feature.

Through the UI: **Edit > Project Settings > XR Plug-in Management**, select the appropriate
target tab, enable **OpenXR**, and check **Initialize XR on Startup** for automatic startup.
Then configure that target's OpenXR features. Do not replace an intentional provider without
understanding the project's startup path.

### Programmatic Standalone setup

The public XR Management APIs are `XRGeneralSettingsPerBuildTarget`,
`XRPackageMetadataStore.AssignLoader(XRManagerSettings, string, BuildTargetGroup)`, and
`XRGeneralSettings.InitManagerOnStart`. Inspect them in the installed package before use.
The example below opts into **automatic** Standalone OpenXR startup for a simulator project;
it is not a replacement for a deliberate manual XR lifecycle.

Run outside Play Mode, from a file outside `Assets/` and `Packages/`:

```csharp
using System;
using System.Linq;
using UnityEditor;
using UnityEditor.XR.Management;
using UnityEditor.XR.Management.Metadata;
using UnityEngine;
using UnityEngine.XR.Management;
using UnityEngine.XR.OpenXR;

public static class ConfigureEditorOpenXR
{
    public static string Run()
    {
        if (EditorApplication.isPlayingOrWillChangePlaymode)
            throw new InvalidOperationException("Exit Play Mode before configuring XR");
        var group = BuildTargetGroup.Standalone;
        EditorBuildSettings.TryGetConfigObject<XRGeneralSettingsPerBuildTarget>(
            XRGeneralSettings.k_SettingsKey, out var perTarget);
        if (perTarget == null)
        {
            var guids = AssetDatabase.FindAssets("t:XRGeneralSettingsPerBuildTarget");
            if (guids.Length > 1)
                throw new InvalidOperationException("Multiple XR settings assets; inspect which the project uses");
            if (guids.Length == 1)
                perTarget = AssetDatabase.LoadAssetAtPath<XRGeneralSettingsPerBuildTarget>(
                    AssetDatabase.GUIDToAssetPath(guids[0]));
            else
            {
                perTarget = ScriptableObject.CreateInstance<XRGeneralSettingsPerBuildTarget>();
                AssetDatabase.CreateAsset(perTarget, AssetDatabase.GenerateUniqueAssetPath(
                    "Assets/XRGeneralSettingsPerBuildTarget.asset"));
            }
            EditorBuildSettings.AddConfigObject(XRGeneralSettings.k_SettingsKey, perTarget, true);
        }
        // This creation API overwrites managers, so call it only when missing.
        if (!perTarget.HasManagerSettingsForBuildTarget(group))
            perTarget.CreateDefaultManagerSettingsForBuildTarget(group);
        var general = perTarget.SettingsForBuildTarget(group);
        var manager = general.Manager;
        if (!manager.activeLoaders.Any(loader => loader is OpenXRLoader) &&
            !XRPackageMetadataStore.AssignLoader(manager, typeof(OpenXRLoader).FullName, group))
            throw new InvalidOperationException("OpenXR loader assignment failed");
        general.InitManagerOnStart = true;
        EditorUtility.SetDirty(general);
        EditorUtility.SetDirty(manager);
        EditorUtility.SetDirty(perTarget);
        AssetDatabase.SaveAssets();
        if (!manager.activeLoaders.Any(loader => loader is OpenXRLoader))
            throw new InvalidOperationException("No configured Standalone OpenXR loader");
        return "Standalone OpenXR configured; runtime initialization still needs verification";
    }
}
```

For Android, use `BuildTargetGroup.Android` and configure its required OpenXR features separately.
Read the settings back after saving/reloading. A configured `activeLoaders` list is **not** the
runtime `activeLoader`: enter Play Mode with the compatible simulator running and confirm a
non-null active loader, a running XR display, and tracked input. If a loader is configured but
fails to initialize, inspect OpenXR startup errors, enabled features, and requested API-layer
libraries before changing unrelated settings.

Do not infer a failure merely from `XRManagerSettings.automaticLoading` or `automaticRunning`
being false. XR Management's `XRGeneralSettings` startup path sets those flags false itself,
then calls `InitializeLoaderSync()` and `StartSubsystems()` when `InitManagerOnStart` is enabled.
Inspect the installed lifecycle implementation. If the project manages startup manually, verify
that its initialization/startup code actually runs instead of forcing automatic settings or
treating an absent active loader as benign.

## Run Project Setup Tool without assuming it configures everything

List outstanding tasks for the target in use. `OVRProjectSetup.FixAllAsync(group)` queues fixes;
verify in a separate follow-up command after Unity has processed them. Do not wait on the main
thread. Run Standalone checks for simulator/Link testing and Android checks for device builds.
Some tasks require manual setup; automatic fixes are not proof every issue or loader is resolved.
See the Project Setup Tool section in SKILL.md for registry inspection and remaining tasks.

## Author, persist, verify

1. Reuse the intended rig. For ISDK use `OVRQuickActionsAPI.AddOVRInteractionRig()`; otherwise
   instantiate Core's `OVRCameraRig` prefab as a `GameObject`, not a nonexistent `Prefab` type.
   Remove only the replaced default camera, not unrelated project cameras.
2. Configure serialized OVRManager fields with `SerializedObject` so prefab overrides persist.
   Use a tracking origin appropriate to the authored geometry and configure only needed features.
3. Generate the AndroidManifest with `OVRManifestPreprocessor.GenerateOrUpdateAndroidManifest(true)`
   after feature changes, then inspect the generated entries.
4. Save each modified scene with an explicit non-empty path and check `SaveScene`'s boolean result.
   For an untitled scene choose a non-conflicting `Assets/... .unity` path. Save assets too.
5. Reopen the saved scene or use a fresh Editor to verify persistent settings and wiring.
6. Verify compilation, actual Play Mode startup/XR state, logs, and the requested interaction.
   Report which checks ran; simulator/device checks that did not run remain unverified.

## Quality Settings

For a new project, configure the original quality baseline through the selected render pipeline's
supported settings, then save and read them back. In an existing project, inspect deliberate
quality/performance choices before changing them.

1. Open **Edit > Project Settings > Quality**.
2. Set **Anti Aliasing** to **4x**; for URP, inspect and configure the assigned URP asset's MSAA
   setting rather than assuming the global Quality setting controls it.
3. Set **Global Mipmap Limit** to **Full Resolution**.
4. Set **Anisotropic Textures** to **Per Texture**.
5. Enable **Billboards Face Camera Position**.
6. Enable **Realtime Reflection Probes** if needed.

Verify these settings are available in the installed Editor/render pipeline and measure the
result on the target device; configured quality is not evidence that performance requirements
are met.

## Building and Deploying

1. Connect the target Meta VR device via USB-C and verify Developer Mode and device authorization.
2. Open **File > Build Profiles / Build Settings**, select the configured Android/Meta Quest
   target and the intended device in **Run Device**, and click **Build and Run**.
3. Alternatively build through the installed CLI's discovered build command and install the APK
   with `metavr app install <apk>`. Verify build success, the installed application, and startup.
   A CLI build does not establish that the Editor's **Build and Run** UI path was exercised.
4. Capture logs while exercising the requested features. Project Setup Tool checks or a clean
   device-less console are not hardware verification; report an unavailable device as unverified.

## Testing During Development

- **Meta Horizon Link** (Windows): stream the Editor application to the device without an Android
  build. Verify the connection and the requested features in the live app.
- **Meta XR Simulator**: configure and run the simulator supported by the host and installed
  versions, then verify Play Mode startup, XR display/input, and the requested features.
- **Meta Quest Developer Hub**: exercise device management, log capture, screenshots, and recording
  as needed through the available automation. Do not claim these UI workflows ran when only a
  CLI equivalent was used.

Record which development path was exercised and which simulator/device checks remain unverified.

## Doc Reference

- https://developers.meta.com/vr/documentation/unity/unity-project-setup
- https://developers.meta.com/vr/documentation/unity/unity-project-configuration
- https://developers.meta.com/vr/documentation/unity/unity-build
- https://developers.meta.com/vr/documentation/unity/unity-development-overview
