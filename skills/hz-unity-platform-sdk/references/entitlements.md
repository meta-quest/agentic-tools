# Entitlements API

- **Unity Package**: com.meta.xr.sdk.platform
- **Documentation**: https://developers.meta.com/vr/documentation/unity/ps-entitlement-check/
- **Namespace**: Oculus.Platform

## Overview

1. Verify the user legitimately owns the app (anti-piracy check)
2. Strongly recommended by VRC.Quest.Security.1, not required for every Store app
3. Call within 10 seconds of app launch when implementing the check
4. Single API call: `Entitlements.GetIsViewerEntitled()`

> For setup, initialization, and common patterns, see [common-setup.md](common-setup.md).

## Why This Matters

| | |
|---|---|
| **Store guidance** | [VRC.Quest.Security.1](https://developers.meta.com/horizon/resources/vrc-quest-security-1/) strongly recommends a check. It is not mandatory for every submission. |
| **Anti-piracy** | Helps control access to app content for users who are not entitled. |
| **Startup timing** | Call the check within 10 seconds of app launch; this is not a deadline for its asynchronous response. |
| **Works offline** | The check does not require internet. The platform caches entitlement state locally. |
| **Single API call** | Only one method: `Entitlements.GetIsViewerEntitled()`. |

## API Usage

### Recommended: Standalone Bootstrap MonoBehaviour

Perform the check **in your first `MonoBehaviour.Awake()`** (or `Start`) when using it. The following samples choose to quit on failure; the current VRC also allows an error message or limited demo mode. Entitlement-dependent platform features must remain unavailable when entitlement is not confirmed.

```csharp
using Oculus.Platform;
using Oculus.Platform.Models;
using System;
using UnityEngine;

public class EntitlementGate : MonoBehaviour
{
    [SerializeField] private string appId = "YOUR_APP_ID";

    async void Awake()
    {
        // 1) Initialize the platform
        try
        {
            Message<PlatformInitialize> initMsg = await Core.AsyncInitialize(appId);
            if (initMsg.IsError)
            {
                Debug.LogError($"Platform init failed: {initMsg.GetError().Message}");
                FailEntitlement("Platform init failed");
                return;
            }
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            FailEntitlement("Platform init threw");
            return;
        }

        // 2) Call the entitlement check within 10s of launch
        try
        {
            Message msg = await Entitlements.GetIsViewerEntitled();
            if (msg.IsError)
            {
                Debug.LogError($"Entitlement check failed: {msg.GetError().Message}");
                FailEntitlement(msg.GetError().Message);
                return;
            }
            Debug.Log("User is entitled to this app.");
            // App is good to go -- load your real start scene here, or set a flag.
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            FailEntitlement("Entitlement check threw");
        }
    }

    private void FailEntitlement(string reason)
    {
        Debug.LogError($"Entitlement failure: {reason}. Quitting.");
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#else
        Application.Quit();
#endif
    }
}
```

Place this `EntitlementGate` on a GameObject in your **first loaded scene** (e.g., a "Boot" scene) so it runs before any gameplay code.

### Alternative: Callback Pattern

```csharp
void Start()
{
    Core.AsyncInitialize(appId).OnComplete(initMsg =>
    {
        if (initMsg.IsError) { FailEntitlement(initMsg.GetError().Message); return; }
        Entitlements.GetIsViewerEntitled().OnComplete(checkMsg =>
        {
            if (checkMsg.IsError) FailEntitlement(checkMsg.GetError().Message);
            else Debug.Log("Entitled");
        });
    });
}
```

### The 10-Second Rule

Call the entitlement check within 10 seconds of app launch when implementing it. The current VRC recommends this timing; the SDK call is asynchronous, so do not interpret it as a guarantee that the response finishes within 10 seconds. Use a lightweight bootstrap scene before loading heavy gameplay assets.

> **Never block the main thread waiting for entitlement.** Use `async/await` (or `OnComplete`) so the Unity update loop continues. Measure startup timing from app launch, not from entry into your check method.

### Failure Handling

If the check fails, do not let the user continue into the full app. Exit, show
an error screen that does not lead to normal app content, or enter a limited
demo mode, as described by the current VRC. Keep entitlement-dependent features
disabled unless the check succeeds.

The examples below choose `Application.Quit()`; it is not the only permitted outcome.

```csharp
private void FailEntitlement(string reason)
{
    PlayerPrefs.SetString("LastEntitlementError", reason);
    PlayerPrefs.Save();
    Application.Quit();
}
```

## Data Types

### API Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `Entitlements.GetIsViewerEntitled()` | `Request` | Returns a non-error result if the user is entitled to the current app |

> **Note**: `Request` (no generic type parameter) -- the result has no payload. Success is signaled by `IsError == false`. Failure is signaled by `IsError == true` and an error message in `GetError()`.

## Error Handling

| Mistake | Fix |
|---------|-----|
| Skipping the entitlement check | It is strongly recommended, not mandatory for every Store app. Check entitlement when relying on platform features that require an entitled user. |
| Performing the check after gameplay loads | Call from a lightweight bootstrap scene within 10 seconds of app launch, before heavy loading. |
| Assuming every failure requires quitting | An error screen or limited demo mode is also valid, but neither should allow access to the full app or entitlement-dependent features. |
| Calling `Entitlements.GetIsViewerEntitled` before `Core.AsyncInitialize` | Always init first, then check entitlement. |
| Blocking the main thread waiting for the check | Use `async/await` or `OnComplete`; launch timing does not require a synchronous response. |
| Forgetting to handle init errors | Keep entitlement-dependent features disabled and show the app's supported failure experience. |
| Hardcoding the App ID without verifying it matches the dashboard | A wrong App ID always fails entitlement, even for legitimate users. |
| Testing only in the Editor | The Editor uses a test user. Always verify on a real device with a real signed-in account before submission. |

## Examples

### Example 1: Minimal Entitlement Gate

```csharp
using Oculus.Platform;
using UnityEngine;

public class MinimalEntitlementGate : MonoBehaviour
{
    [SerializeField] private string appId = "YOUR_APP_ID";

    async void Awake()
    {
        var initMsg = await Core.AsyncInitialize(appId);
        if (initMsg.IsError) { Application.Quit(); return; }

        var checkMsg = await Entitlements.GetIsViewerEntitled();
        if (checkMsg.IsError) { Application.Quit(); return; }

        Debug.Log("Entitled -- loading game...");
        UnityEngine.SceneManagement.SceneManager.LoadScene("MainMenu");
    }
}
```

### Example 2: Entitlement with User Feedback

```csharp
using Oculus.Platform;
using Oculus.Platform.Models;
using System;
using UnityEngine;
using UnityEngine.UI;

public class EntitlementWithFeedback : MonoBehaviour
{
    [SerializeField] private string appId = "YOUR_APP_ID";
    [SerializeField] private Text statusText;

    async void Awake()
    {
        if (statusText != null) statusText.text = "Verifying...";

        try
        {
            var initMsg = await Core.AsyncInitialize(appId);
            if (initMsg.IsError)
            {
                ShowErrorAndQuit("Could not connect to platform services.");
                return;
            }

            var checkMsg = await Entitlements.GetIsViewerEntitled();
            if (checkMsg.IsError)
            {
                ShowErrorAndQuit("You are not entitled to this app. Please purchase it from the Meta Horizon Store.");
                return;
            }

            if (statusText != null) statusText.text = "Verified!";
            Invoke(nameof(LoadMainMenu), 0.5f);
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            ShowErrorAndQuit("An unexpected error occurred.");
        }
    }

    private void ShowErrorAndQuit(string message)
    {
        Debug.LogError(message);
        if (statusText != null) statusText.text = message;
        Invoke(nameof(QuitApp), 3f);
    }

    private void QuitApp()
    {
#if UNITY_EDITOR
        UnityEditor.EditorApplication.isPlaying = false;
#else
        Application.Quit();
#endif
    }

    private void LoadMainMenu()
    {
        UnityEngine.SceneManagement.SceneManager.LoadScene("MainMenu");
    }
}
```

## Important Notes

- **Recommended by the Store VRC**: Not mandatory for every app; entitlement-dependent features have separate access requirements.
- **Startup call timing**: Call within 10 seconds of launch using a lightweight bootstrap scene, without blocking for the asynchronous result.
- **Handle failure explicitly**: Exit, display an error, or offer limited demo mode; do not enable entitlement-dependent features on failure.
- **Works offline**: The platform caches entitlement state locally. No need to special-case offline scenarios.
- **Editor behavior**: The check runs against the configured Standalone Platform test user. Configure via **Meta > Platform > Edit Settings**.
- **Sideloaded debug builds**: The check runs against the signed-in Meta account. Developer accounts are entitled automatically.
- **Store builds**: The check runs against the user's purchase records. Cached, so works offline.
- [Virtual Reality Checks (VRC)](https://developers.meta.com/vr/resources/publish-quest-req/)
