# Installing the Meta XR Interaction SDK

## Contents

- [Install one package](#install-one-package-commetaxrsdkinteractionovr)
- [Check resolution before changing anything](#check-resolution-before-changing-anything)
- [Install separately from authoring](#install-separately-from-authoring)
- [Install by editing the manifest](#install-by-editing-the-manifest)
- [UI and local package routes](#ui-and-local-package-routes)
- [Resolve installed filesystem paths](#resolve-installed-filesystem-paths)
- [Verify the install](#verify-the-install)
- [Assemblies](#assemblies)
- [Version and runtime checks](#version-and-runtime-checks)
- [After installing](#after-installing)

## Install one package: `com.meta.xr.sdk.interaction.ovr`

It is the Meta VR-facing package and its manifest declares the rest as dependencies, so UPM
resolves the whole stack for you.

```
com.meta.xr.sdk.interaction.ovr        "Meta XR Interaction SDK"
  ├── com.meta.xr.sdk.interaction      "Meta XR Interaction SDK Essentials"
  │     ├── com.unity.textmeshpro
  │     └── com.unity.ugui
  └── com.meta.xr.sdk.core             "Meta XR Core SDK"
```

Keep `core` / `interaction` / `interaction.ovr` on a compatible release family and the versions
required by the installed package manifests. Mixing release families produces compile errors and
missing-type errors that look like corruption but are just a version skew. Do not force exact
version-string equality: release builds can have different build suffixes.

## Check resolution before changing anything

Read `Packages/manifest.json` and `Packages/packages-lock.json`, then inspect the Editor's
registered packages. Preserve intentional versions and `file:`/Git references. A manifest entry
means **requested**, not necessarily downloaded, resolved, imported, or compiled. Do not re-add
an existing reference to fix an unrelated Editor/bridge failure.

Check the resolved/registered packages as well as the manifest for
`com.meta.xr.sdk.interaction.ovr` specifically - not just any `com.meta.xr.sdk` entry. Its
`package.json` declares Essentials (`com.meta.xr.sdk.interaction`) and Core (`com.meta.xr.sdk.core`)
dependencies. If only Core or Essentials is installed and the OVR package is neither resolved
nor requested, install `com.meta.xr.sdk.interaction.ovr`: Essentials alone does not provide the
OVR rig or `OVRQuickActionsAPI`. A package can be present transitively even when it has no direct
manifest entry; do not re-add an already resolved OVR package.

A `file:` or `https://` value means the project deliberately pins a specific build rather than
the registry - leave it alone unless you have been told to change it.

## Install separately from authoring

With a live Editor, inspect the connected project's command catalog with:

```bash
unity --proxy-disable --format json list --project-path "<proj>"
```

Use the catalog's grouped names and confirmation/wait/dry-run parameters. `command --help`
describes the CLI's own options, not the Editor command catalog. The `unity-cli` skill owns
transport setup. Pass each grouped name as one quoted argument and put `--project-path` after
`command`; global `--format` and `--proxy-disable` go before it. The installation workflow needs:

1. **Add** the package identifier, with the required confirmation; preview first when a dry-run
   option exists, and wait for the request or poll its status.
2. **Wait** for compilation/domain reload to finish (an Editor/compile status command).
3. **List** installed/registered packages and confirm the OVR, Essentials, and Core entries.

Before requesting a Meta package by ID, confirm the project's configured registry serves it.
Otherwise use an approved local folder/tarball or the supported Package Manager/Asset Store
route. Do not try a Meta ID against Unity's default registry and assume it will resolve.
The following UPM example is for a project with that resolving registry already configured:

```csharp
using UnityEditor.PackageManager;

public static class AddIsdk
{
    public static string Run()
    {
        Client.Add("com.meta.xr.sdk.interaction.ovr@<compatible-version>");
        return "Package add requested; resolution and compilation are not verified yet";
    }
}
```

Replace the version placeholder with the chosen compatible release. Keep this one-shot file
outside `Assets/` and `Packages/`, and run it with `unity ... command "script run"` as described
in SKILL.md. If the project does not have a registry/distribution route that resolves the
package, use the supported Package Manager/Asset Store route; report resolution errors rather
than assuming a bare package name can be fetched everywhere.

The identifier accepts the same forms as the manifest:

| Form | Example |
|---|---|
| Latest compatible | `com.meta.xr.sdk.interaction.ovr` |
| Pinned version | `com.meta.xr.sdk.interaction.ovr@<version>` |
| Local tarball | `file:/abs/path/com.meta.xr.sdk.interaction.ovr-<version>.tgz` |
| Local folder | `file:../RelativePath` |
| Git URL | `https://github.com/org/repo.git#tag` |

Companions on the same class: `Client.List()`, `Client.Remove(name)`, `Client.Resolve()`,
`Client.Search(name)`. `Client.List()` is the programmatic check for registered packages.

`Client.Add` is asynchronous. An add can trigger compilation and domain reload, which discards
transient state. **Never install a package and use its newly installed API in the same script.**
Let Unity process the request. After reload, use a fresh package-list invocation to verify
registration, the intended version/source, and completed compilation; the old `AddRequest`
cannot be recovered. Do not block the main thread with `Task.Wait()`, `.Result`, or
`Thread.Sleep()` loops.

For reusable project tooling, an `EditorApplication.update` callback can inspect an `AddRequest`
while the domain survives: `IsCompleted`, `Status`, `Result`, `Error`. Unregister the callback
on completion/failure. A lost callback after reload is not installation proof.

```csharp
using UnityEditor;
using UnityEditor.PackageManager;
using UnityEditor.PackageManager.Requests;
using UnityEngine;

public static class AddIsdkWithProgress
{
    static AddRequest _request;

    public static void Install()
    {
        _request = Client.Add("com.meta.xr.sdk.interaction.ovr@<compatible-version>");
        EditorApplication.update += Progress;
    }

    static void Progress()
    {
        if (!_request.IsCompleted) return;
        EditorApplication.update -= Progress;

        if (_request.Status == StatusCode.Success)
            Debug.Log("Installed " + _request.Result.packageId);
        else
            Debug.LogError(_request.Error.message);   // Status == StatusCode.Failure
    }
}
```

## Install by editing the manifest

When no Editor bridge is available, add the single entry to `Packages/manifest.json`, preserving
every existing entry and pin, and let the Editor resolve on its next focus/launch:

```json
{
  "dependencies": {
    "com.meta.xr.sdk.interaction.ovr": "<compatible-version>"
  }
}
```

This records a request only. After the Editor resolves, confirm the entries in
`packages-lock.json`, then verify registration and compilation as below.

## UI and local package routes

- **Window > Package Manager**: use the supported package distribution and let dependencies
  resolve before authoring.
- `Client.Add` accepts a package ID/version, a local `file:` folder or tarball, or a supported
  Git URL. Preserve the project's existing distribution choice.
- For local tarballs, inspect each `package.json`. Supply local references for companion
  packages when their declared registry dependencies cannot resolve through the project's
  registry. Do not assume all local-package dependencies always require explicit overrides.
  When they do, give each Meta package its own `file:` entry at a matching release:

```json
{
  "dependencies": {
    "com.meta.xr.sdk.core": "file:/abs/path/com.meta.xr.sdk.core-<version>.tgz",
    "com.meta.xr.sdk.interaction": "file:/abs/path/com.meta.xr.sdk.interaction-<version>.tgz",
    "com.meta.xr.sdk.interaction.ovr": "file:/abs/path/com.meta.xr.sdk.interaction.ovr-<version>.tgz"
  }
}
```

## Resolve installed filesystem paths

From an Editor script, after package resolution:

```csharp
var package = UnityEditor.PackageManager.PackageInfo.FindForAssetPath(
    "Packages/com.meta.xr.sdk.interaction.ovr/package.json");
if (package == null) throw new System.InvalidOperationException("OVR package is not resolved");
UnityEngine.Debug.Log($"{package.name} {package.version}: {package.resolvedPath}");
```

Use `resolvedPath` for **filesystem** reads, even when the actual local folder has an unrelated
name. Use `Packages/<package-id>/...` for **AssetDatabase** lookups. Registry caches may be
under `Library/PackageCache/<id>@<version-or-hash>`, but do not hard-code that physical path or
recursively search the whole project to guess it.

## Verify the install

1. Confirm the OVR, Essentials, and Core registered package IDs/versions and read their dependency
   manifests. Resolve each package root separately.
2. Wait for compilation/reload to finish and inspect compile errors in the console/Editor log.
   A clean install compiles with no console errors.
3. Check that both runtime types resolve:

```csharp
var isdk = System.Type.GetType("Oculus.Interaction.Grabbable, Oculus.Interaction");
var ovr = System.Type.GetType("Oculus.Interaction.Input.OVRCameraRigRef, Oculus.Interaction.OVR");
if (isdk == null || ovr == null)
    throw new System.InvalidOperationException("Interaction runtime assemblies are not loaded");
```

4. Confirm the **Editor** APIs too by inspecting the installed `QuickActionsAPI.cs` and
   `OVRQuickActionsAPI.cs` and compiling a separate authoring script. Runtime type presence alone
   does not prove those Editor APIs are available.
5. Load a known rig prefab as `GameObject`, not `Prefab`:

```csharp
var prefab = UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.GameObject>(
    "Packages/com.meta.xr.sdk.interaction.ovr/Runtime/Prefabs/OVRComprehensiveInteractionRig.prefab");
if (prefab == null) throw new System.InvalidOperationException("Interaction rig prefab not found");
```

The example path exists in the v205 package; inspect the installed package if it differs.

6. Confirm the **`GameObject > Interaction SDK`** menu is registered, without opening a wizard:

```csharp
using System.Linq;

var items = UnityEditor.TypeCache.GetMethodsWithAttribute<UnityEditor.MenuItem>()
    .SelectMany(m => m.GetCustomAttributes(typeof(UnityEditor.MenuItem), false)
                      .OfType<UnityEditor.MenuItem>())
    .Where(a => a.menuItem.StartsWith("GameObject/Interaction SDK/"))
    .ToList();
if (items.Count == 0) throw new System.InvalidOperationException("Interaction SDK menu not registered");
```

## Assemblies

Reference these from an `.asmdef` if you write code against ISDK.

| Assembly | Package | Contains |
|---|---|---|
| `Oculus.Interaction` | interaction | Runtime interactors/interactables, `Grabbable`, `Hand`, `Controller` |
| `Oculus.Interaction.Editor` | interaction | `QuickActionsAPI`, wizards |
| `Oculus.Interaction.OVR` | interaction.ovr | `OVRCameraRigRef`, OVR data sources, `TrackingToWorldTransformerOVR` |
| `Oculus.Interaction.OVR.Editor` | interaction.ovr | `OVRQuickActionsAPI`, rig wizard, Building Blocks |

Package Editor assemblies can only be referenced from Editor tooling, not player code.

## Version and runtime checks

Supported devices and the Unity version floor change with every release, so they are deliberately
not listed here - always look them up. Read the installed `package.json` (`version`, `unity`,
`unityRelease`, dependencies) for its install contract. For the supported configuration, consult
[Interaction SDK Packages and Requirements](https://developers.meta.com/vr/documentation/unity/unity-isdk-packages-and-requirements).
Do not mistake the manifest's install minimum for the complete support matrix; quote whichever
source you actually used.

That doc page also carries a **Package Feature Comparison** table - the authoritative answer to
"is this feature in Essentials or only in the OVR package?" Read it there; the table changes.

> Note: that page's *Dependencies* section has lagged behind the manifests, naming the legacy
> `com.oculus.integration.vr`. Trust `package.json`.

## After installing

Run the Meta project setup checks - the Interaction SDK expects a correctly configured XR project
(XR plug-in provider, target devices, hand tracking support). Use **`hz-unity-meta-core-sdk`** and
its Project Setup Tool reference for project configuration. A rig does not activate an XR loader:
XR Simulator/Editor Play Mode needs Standalone OpenXR configuration, separately from the Android
settings for device builds. If you change hand tracking support or any `OVRProjectConfig`
feature, generate and verify the AndroidManifest per that skill. Report installation, authoring,
compilation, and runtime verification as separate results.
