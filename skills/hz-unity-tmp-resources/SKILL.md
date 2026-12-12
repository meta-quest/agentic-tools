---
name: hz-unity-tmp-resources
license: Apache-2.0
description: Imports and configures TextMesh Pro Essential Resources in Unity projects for Meta VR and Horizon OS. Use when setting up TMP UI or fixing missing TMP fonts or materials and pink or magenta text.
---

# TextMesh Pro Resources Import

## When to use this skill

Use this skill automatically when any of the following are detected:

- TMP text appears **pink/magenta** in the scene
- Console errors mentioning `LiberationSans SDF`, `TMP Settings`, or missing TMP materials
- Creating the first TMP text element in a project
- User asks to set up TextMesh Pro or create UI text
- `Assets/TextMesh Pro/Resources/` folder does not exist

## Driving the Editor

Every step below runs through `unity-cli` against an open Editor — no C# required. Confirm one is
reachable first, and pass `--project-path <proj>` when more than one may be running:

```bash
unity status --format json          # look for state "ready"
```

Connecting, `--project-path`, and Safe Mode recovery are covered by the **`unity-cli`** skill. On a
Unity MCP server instead, see [references/unity-mcp-fallback.md](references/unity-mcp-fallback.md).

## Step 1: Check if TMP resources are already imported

```bash
unity --format json command find_assets --type TMP_Settings
unity --format json command find_assets --name "LiberationSans SDF"
```

`find_assets` needs **at least one** of `--type` / `--name` / `--label` — with none it fails
*"At least one of type, name, or label is required."* Any one of them is enough on its own;
`--search_in` only narrows the scope and is optional.

Read `data.result.count`; `0` for both means the resources are **not imported**. If they are found,
stop here — no action needed.

Two ways `count: 0` is *not* an error, so always judge on `count` rather than `success`:

- An **unresolvable `--type`** (TMP not imported, so `TMP_Settings` is not a loaded type) returns
  `success` with `count: 0` — which is exactly the "not imported" signal here.
- A **nonexistent `--search_in`** folder also returns `success` with `count: 0`.

## Step 2: Import TMP Essential Resources

Two routes, and they are **not** interchangeable. **Default to 2a.** Use the menu item only when a
human is at the Editor and available to click, because it opens a modal dialog that nothing can
dismiss for them.

### 2a. Default: the importer API (no dialog)

Use the importer API directly. The call below passes `interactive: false`, which
`ImportResources` forwards to `AssetDatabase.ImportPackage(path, interactive)`, so
**no dialog opens** and nothing blocks:

```csharp
// AgentScripts/ImportTmp.cs — keep it outside Assets/ so writing it does not
// trigger an import and a domain reload of its own.
using UnityEditor;
using TMPro;

public static class ImportTmp
{
    public static void Run()
    {
        // Subscribe BEFORE importing: the import completes on this callback, not
        // when ImportResources returns.
        AssetDatabase.importPackageCompleted += _ => UnityEngine.Debug.Log("TMP import complete");
        TMP_PackageResourceImporter.ImportResources(true, false, false);
    }
}
```

```bash
unity --format json command run_script --file AgentScripts/ImportTmp.cs --entry ImportTmp.Run
```

The three arguments are `(importEssentials, importExamples, interactive)` — pass `true, false,
false`. For the samples use `true, true, false`; they are large and rarely wanted. Never pass
`true` as the third argument from an automated context: it opens the modal import dialog.

**The import is asynchronous.** `ImportResources` returns before the assets exist; completion arrives
on `AssetDatabase.importPackageCompleted`. So do not check for the assets in the same call — run
Step 3 as a separate command, and if it reports `0`, wait and re-run rather than concluding the import
failed.

### 2b. Only when a human is at the Editor: the menu item

**IMPORTANT**: This route opens a modal Unity dialog that requires manual user interaction. It
cannot be automated.

```bash
unity command menu --path "Window/TextMeshPro/Import TMP Essential Resources"
```

After executing, **you MUST**:

1. Tell the user: "The Import Unity Package dialog has opened in Unity. Please click the **Import** button, then let me know when it's done."
2. **Wait** for the user to confirm before proceeding.
3. Do NOT assume import succeeded without confirmation.

The modal blocks the Editor, so expect this request to time out or return late — that is the dialog
waiting on the user, not a failure.

The dialog is not incidental: the menu item resolves to
`TMP_PackageUtilities.ImportEssentialResources()`, which calls
`AssetDatabase.ImportPackage(path, interactive: true)`. Nothing you pass to the menu command changes
that.

### Which route applies

| Situation | Route |
|---|---|
| Anything automated, or no user to ask | **2a (importer API)** |
| Interactive session, user available to click | 2b (menu item) |
| Unsure | Ask the user — do not guess, and do not report an import you did not verify |

If only the menu item is available to you and nobody is there to click it, say so plainly rather
than calling it and reporting success: the dialog will sit open and the assets will not appear.

## Step 3: Verify import succeeded

Re-run the checks and require both assets to exist — after the `importPackageCompleted` callback on
route 2a, or after the user confirms on route 2b:

```bash
unity --format json command find_assets --name "LiberationSans SDF"
unity --format json command find_assets --type TMP_Settings
```

A non-zero `count` for both is the bar. If either is `0`, the import did not complete — do not
proceed to UI work. Editor import is only half the story: after deploying, confirm text actually
renders with `metavr capture screenshot` (pink/magenta text means the TMP shaders need a reimport —
see Troubleshooting).

## Troubleshooting

### Pink/magenta text after import

Force a reimport of the TMP shaders. This one needs C# (there is no reimport command), so run it via
`run_script` with the file outside `Assets/`:

```csharp
// AgentScripts/ReimportTmpShaders.cs
using UnityEditor;

public static class ReimportTmpShaders
{
    public static string Run()
    {
        var guids = AssetDatabase.FindAssets("t:Shader TextMeshPro");
        foreach (var guid in guids)
            AssetDatabase.ImportAsset(AssetDatabase.GUIDToAssetPath(guid), ImportAssetOptions.ForceUpdate);
        return $"Reimported {guids.Length} TMP shaders.";
    }
}
```

```bash
unity --format json command run_script --file AgentScripts/ReimportTmpShaders.cs --entry ReimportTmpShaders.Run
```

`--file` resolves against the project root, and keeping the script outside `Assets/` means writing it
triggers no asset import or domain reload.

### Menu item grayed out or missing

If `Window/TextMeshPro/Import TMP Essential Resources` is not available:

- Resources may already be imported — run Step 1 to check.
- TMP package may not be installed:

  ```bash
  unity --format json command package_add --identifier com.unity.textmeshpro --confirm true --wait true
  unity --format json command package_list --scope installed          # verify
  ```

  `--wait true` blocks until the package resolves. A successful add forces a recompile and domain
  reload, so treat anything after it as a **separate** command rather than chaining in one script.

## Integration with hz-unity-meta-quest-ui skill

This skill handles **importing TMP resources**. For VR-specific UI configuration (canvas setup, text sizing, viewing distances), use the **hz-unity-meta-quest-ui** skill after TMP resources are imported.
