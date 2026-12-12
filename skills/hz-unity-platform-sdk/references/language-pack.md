# Language Pack API

- **Unity Package**: `com.meta.xr.sdk.platform`
- **Documentation**: https://developers.meta.com/vr/documentation/unity/ps-language-packs/
- **Namespace**: `Oculus.Platform`

## Overview

The Language Pack API is part of the Horizon Platform SDK. It lets you ship per-locale assets (translated text, localized audio, captions) separately from your main APK, keeping install size small and letting users download only the languages they need. It provides two operations:

1. **`LanguagePack.GetCurrent()`** -- Get the currently installed/selected language pack and its install path
2. **`LanguagePack.SetCurrent(tag)`** -- Set the active language; auto-downloads the pack if not yet installed

Language packs are a special kind of Asset File (`AssetType` `language_pack`) -- progress events flow through `AssetFile.SetDownloadUpdateNotificationCallback`.

> For setup, initialization, and common patterns, see [common-setup.md](common-setup.md).

## Prerequisites

1. **Configure language packs** in the Developer Dashboard. Each pack is tagged with a BCP-47 locale (e.g., `en-US`, `fr-FR`, `ja-JP`) and uploads its asset payload.
2. **Subscribe to download updates immediately after init** -- language pack downloads emit progress through the shared Asset File callback.

## API Usage

#### Subscribe to Download Updates

Language pack downloads emit progress through the shared Asset File callback. Subscribe immediately after init.

```csharp
async void Start()
{
    var msg = await Core.AsyncInitialize(appId);
    if (msg.IsError) return;

    // Subscribe before triggering any language change
    AssetFile.SetDownloadUpdateNotificationCallback(OnLanguagePackDownloadUpdate);
    isInitialized = true;
}

private void OnLanguagePackDownloadUpdate(Message<AssetFileDownloadUpdate> msg)
{
    if (msg.IsError) return;
    var u = msg.Data;
    Debug.Log($"Language pack {u.AssetId}: {u.BytesTransferred}/{u.BytesTotal}");
}
```

#### Get Current Language Pack

```csharp
public async Task<string> GetCurrentLanguageTag()
{
    if (!Core.IsInitialized()) return null;

    var msg = await LanguagePack.GetCurrent();
    if (msg.IsError) return null;

    AssetDetails details = msg.Data;
    string tag = details.LanguageOptional?.Tag;
    Debug.Log($"Current language: {tag} (path: {details.Filepath})");
    return tag;
}
```

**Return type**: `Request<AssetDetails>`

#### Switch Language (with Auto-Download)

`SetCurrent` sets the user's preferred language and, if the pack isn't installed yet, kicks off a download automatically.

```csharp
using Oculus.Platform;
using Oculus.Platform.Models;
using System;
using System.Threading;
using System.Threading.Tasks;

public static class LanguagePackInstall
{
    public static async Task<string> SwitchAsync(string tag, CancellationToken cancellationToken)
    {
        if (!Core.IsInitialized()) return null;
        using var deadline = CancellationTokenSource.CreateLinkedTokenSource(cancellationToken);
        deadline.CancelAfter(TimeSpan.FromMinutes(2));
        var token = deadline.Token;
        token.ThrowIfCancellationRequested();

        var setRequest = LanguagePack.SetCurrent(tag);
        if (setRequest == null) return null;
        var setMsg = await ReceiveAsync(setRequest, token);
        if (setMsg.IsError)
        {
            UnityEngine.Debug.LogError($"LanguagePack.SetCurrent: {setMsg.GetError().Message}");
            return null;
        }
        if (setMsg.Data == null) return null;
        ulong assetId = setMsg.Data.AssetId;

        while (true)
        {
            token.ThrowIfCancellationRequested();
            var statusRequest = AssetFile.StatusById(assetId);
            if (statusRequest == null) return null;
            var statusMsg = await ReceiveAsync(statusRequest, token);
            token.ThrowIfCancellationRequested();
            if (statusMsg.IsError)
            {
                UnityEngine.Debug.LogError($"AssetFile.StatusById: {statusMsg.GetError().Message}");
                return null;
            }
            if (statusMsg.Data == null) return null;
            if (statusMsg.Data.DownloadStatus == "installed")
                return statusMsg.Data.Filepath;
            await Task.Delay(1000, token);
        }
    }

    private static async Task<Message<T>> ReceiveAsync<T>(Request<T> request, CancellationToken token)
    {
        var completion = new TaskCompletionSource<Message<T>>();
        using (token.Register(() => completion.TrySetCanceled()))
        {
            request.OnComplete(message => completion.TrySetResult(message));
            return await completion.Task;
        }
    }
}
```

This application helper has a two-minute deadline, one-second status interval, cancellation and error paths. On a `null` result, callers show a failure state and retain the previous localized content; SDK errors are logged with `GetError().Message`. It throws `OperationCanceledException` on cancellation or timeout; the caller keeps the old localized content and handles that outcome. Cancel when the picker closes, and serialize language changes so an older install cannot replace a newer selection. Cancellation stops waiting; it does not cancel the platform's install session.

**Parameters**: `tag: string` -- BCP-47 locale tag (e.g., `"fr-FR"`)

**Return type**: `Request<AssetFileDownloadResult>`

> **Wait for installation**: `SetCurrent` success starts the install flow and identifies the asset; it is not installation completion. Download callbacks report transfer progress, and `Completed` is not sufficient. Load only after `AssetFile.StatusById(assetId)` returns `DownloadStatus == "installed"`.

#### Load Localized Assets at Runtime

After the helper above confirms `installed`, load your strings/audio/textures from the filepath returned by that status response. The loader below returns `false` if no installed path is available or the strings file is missing; the caller can show a failure state without replacing the prior strings. Cancellation still propagates to the caller.

```csharp
public class LocalizationLoader : MonoBehaviour
{
    private Dictionary<string, string> strings = new();
    private readonly System.Threading.SemaphoreSlim languageChangeGate = new(1, 1);

    public async Task<bool> LoadStringsForLanguage(string bcp47Tag, System.Threading.CancellationToken cancellationToken)
    {
        await languageChangeGate.WaitAsync(cancellationToken);
        try
        {
            string root = await LanguagePackInstall.SwitchAsync(bcp47Tag, cancellationToken);
            if (string.IsNullOrEmpty(root)) return false;
            string stringsPath = System.IO.Path.Combine(root, "strings.json");
            if (!System.IO.File.Exists(stringsPath)) return false;

            string json = System.IO.File.ReadAllText(stringsPath);
            strings = JsonUtility.FromJson<StringTable>(json).ToDictionary();
            return true;
        }
        finally
        {
            languageChangeGate.Release();
        }
    }

    public string T(string key) => strings.TryGetValue(key, out var v) ? v : key;
}
```

## Complete Language Pack Manager

Use one language-change owner per app. This manager and the loader above are alternative owners, not independent concurrent controllers. Route all switches through the chosen owner; its cancellation-aware gate stays held through installation and the asset update or `LanguageChanged` event.

```csharp
using Oculus.Platform;
using Oculus.Platform.Models;
using System;
using System.Threading.Tasks;
using UnityEngine;

public class LanguagePackManager : MonoBehaviour
{
    [SerializeField] private string appId = "YOUR_APP_ID";

    public event Action<string, long, ulong> DownloadProgress; // (lang or null, transferred, total)
    public event Action<string, string> LanguageChanged;       // (lang, filepath)

    private bool isInitialized;
    private readonly System.Threading.SemaphoreSlim languageChangeGate = new(1, 1);

    async void Start()
    {
        var msg = await Core.AsyncInitialize(appId);
        if (msg.IsError) { Debug.LogError(msg.GetError().Message); return; }

        AssetFile.SetDownloadUpdateNotificationCallback(OnDownloadUpdate);
        isInitialized = true;
    }

    private void OnDownloadUpdate(Message<AssetFileDownloadUpdate> msg)
    {
        if (msg.IsError) return;
        var u = msg.Data;
        DownloadProgress?.Invoke(null, u.BytesTransferred, u.BytesTotal);
    }

    public async Task<AssetDetails> GetCurrentAsync()
    {
        if (!isInitialized) return null;
        var msg = await LanguagePack.GetCurrent();
        return msg.IsError ? null : msg.Data;
    }

    public async Task<string> SetLanguageAsync(string bcp47Tag, System.Threading.CancellationToken cancellationToken)
    {
        if (!isInitialized) return null;
        await languageChangeGate.WaitAsync(cancellationToken);
        try
        {
            string filepath = await LanguagePackInstall.SwitchAsync(bcp47Tag, cancellationToken);
            if (string.IsNullOrEmpty(filepath)) return null;
            LanguageChanged?.Invoke(bcp47Tag, filepath);
            return filepath;
        }
        finally
        {
            languageChangeGate.Release();
        }
    }
}
```

## Data Types

### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `LanguagePack.GetCurrent()` | `Request<AssetDetails>` | Currently installed/selected language pack |
| `LanguagePack.SetCurrent(tag)` | `Request<AssetFileDownloadResult>` | Set active language; auto-downloads if not installed |

### Models

| Type | Key Fields |
|------|------------|
| `AssetDetails` | `LanguageOptional` (`LanguagePackInfo` with the BCP-47 `Tag`; may be null), `Filepath` (local path), `DownloadStatus`, `AssetType` (= `language_pack`) |
| `AssetFileDownloadResult` | `AssetId`, `Filepath` |

### Common BCP-47 Tags

| Tag | Language |
|-----|----------|
| `en-US` | English (US) |
| `en-GB` | English (UK) |
| `fr-FR` | French (France) |
| `de-DE` | German |
| `es-ES` | Spanish (Spain) |
| `es-419` | Spanish (Latin America) |
| `ja-JP` | Japanese |
| `ko-KR` | Korean |
| `zh-Hans-CN` | Chinese (Simplified) |
| `pt-BR` | Portuguese (Brazil) |

Use only the tags you've configured language packs for in the Dashboard.

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Assuming every BCP-47 tag needs a region | Use the configured tag exactly. Language-only tags such as `de` are valid; an uploaded `de.lang` pack uses `de`, without the `.lang` suffix. |
| Subscribing to download updates *after* `SetCurrent` | Subscribe to `AssetFile.SetDownloadUpdateNotificationCallback` immediately after init so you don't miss early progress events. |
| Hardcoding `Filepath` | For the install flow, read `Filepath` from the `AssetFile.StatusById` response that reports `installed`. Do not load from the `SetCurrent` response; paths can change across reinstalls. |
| Calling `SetCurrent` with a tag you don't have a pack for | Will fail. Verify the language is configured in the Dashboard. |
| Trying to manage language packs via the regular Asset File API | Use `LanguagePack.SetCurrent` -- it knows how to coordinate "active language" state with the system locale. |
| Falling back silently when the user's preferred language isn't available | Show an explicit picker; let the user choose from supported languages. |

## Important Notes

1. **Subscribe to `AssetFile.SetDownloadUpdateNotificationCallback` immediately after init** -- language pack downloads emit through this shared callback. Don't subscribe after calling `SetCurrent` or you'll miss early progress events.

2. **Use the configured BCP-47 tag**, with or without a region (for example, `de` or `fr-FR`). Omit the `.lang` filename suffix and validate against the packs you've configured before calling `SetCurrent`.

3. **`SetCurrent` auto-downloads if needed**, but its success is not a ready-to-load signal. Show progress while the bounded status loop waits for `installed`, then reload from the status response's `Filepath`. Keep previous assets on failure, timeout or cancellation.

4. **Inside the language pack `Filepath`**, organize assets by your own convention (e.g., `strings.json`, `audio/voiceover.wav`, `textures/`). Read at runtime via standard Unity APIs.

5. **Language packs share the Asset File lifecycle** -- see the Asset File reference for additional download management details.

## Useful Links

- [Meta VR Language Packs Documentation (Unity)](https://developers.meta.com/vr/documentation/unity/ps-language-packs/)
- [Meta Horizon Developer Dashboard](https://developers.meta.com/horizon/manage/)
- [Platform SDK Overview](https://developers.meta.com/vr/documentation/unity/ps-platform-intro/)
