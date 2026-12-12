# Abuse Report API

- **Unity Package**: com.meta.xr.sdk.platform
- **Documentation**: https://developers.meta.com/vr/resources/reporting-plugin/
- **Namespace**: Oculus.Platform

## Overview

The Abuse Report API is part of the Horizon Platform SDK Unity package. It provides operations for Meta VR Unity applications to handle the system Report button and show in-app reporting UI:

1. **`AbuseReport.SetReportButtonPressedNotificationCallback(cb)`** -- Subscribe to system report-button events
2. **`AbuseReport.ReportRequestHandled(response)`** -- Tell the platform whether you showed an in-app reporting flow

**Note:** Requires HzOS v85+ for the report-button-pressed callback.

> For setup, initialization, and common patterns, see [common-setup.md](common-setup.md).

## Prerequisites

1. **Register your app** at [developers.meta.com/horizon/manage](https://developers.meta.com/horizon/manage/)
2. **Have an in-app reporting UI** ready (or be willing to build one) -- the platform calls you, and you decide how to handle it
3. **HzOS v85+** is required for the report-button-pressed callback
4. **Required for UGC apps** -- apps with user-generated content must support reporting per the Quest VRC

## API Usage

### Register Notification Callback (Immediately After Init)

Subscribe to the report-button-pressed callback **right after init** so you don't miss any pending events.

```csharp
async void Start()
{
    var msg = await Core.AsyncInitialize(appId);
    if (msg.IsError) { Debug.LogError(msg.GetError().Message); return; }

    AbuseReport.SetReportButtonPressedNotificationCallback(OnReportButtonPressed);
}
```

### Handle the Report Button Event

```csharp
private async void OnReportButtonPressed(Message<string> msg)
{
    if (msg.IsError)
    {
        Debug.LogError($"Report-button event error: {msg.GetError().Message}");
        await AbuseReport.ReportRequestHandled(ReportRequestResponse.Unavailable);
        return;
    }

    string reportId = msg.Data;
    Debug.Log($"User tapped Report (reportId={reportId})");

    bool opened = TryOpenInAppReportingUI(reportId);
    var response = opened ? ReportRequestResponse.Handled : ReportRequestResponse.Unhandled;
    await AbuseReport.ReportRequestHandled(response);
}
```

### Respond with `ReportRequestHandled`

After successfully opening your UI (or deciding not to show it), acknowledge the launch immediately. The documented response window is less than three seconds; do not wait for the user to finish or dismiss the report. `TryOpenInAppReportingUI` and `ReportingDialog.Open` below are application-owned helpers that return after opening the flow, not after its completion:

| `ReportRequestResponse` | When to use |
|--------------------------|-------------|
| `Handled` | You successfully opened your in-app reporting UI; user completion is separate |
| `Unhandled` | You chose not to show the in-app UI (e.g., the report button was pressed in a context where reporting doesn't apply) |
| `Unavailable` | Your app doesn't have an in-app reporting flow at all -- falls back to system reporting |
| `Unknown` | Don't use; reserved |

**Always respond.** If you don't call `ReportRequestHandled`, the platform may show its own fallback UI on a delay.

## Data Types

### API Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `AbuseReport.SetReportButtonPressedNotificationCallback(cb)` | (void) | Subscribe to system report-button events |
| `AbuseReport.ReportRequestHandled(response)` | `Request` | Tell the platform whether you showed an in-app flow |

### `ReportRequestResponse` Enum

| Value | Description |
|-------|-------------|
| `Handled` | In-app reporting UI was successfully opened |
| `Unhandled` | App chose not to show the in-app UI |
| `Unavailable` | App doesn't have an in-app reporting flow -- system fallback |
| `Unknown` | Reserved; don't use |

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Subscribing late (after init + other async work) | Subscribe immediately after init so you don't miss the event. |
| Not calling `ReportRequestHandled` | Always respond. The platform shows fallback UI on a delay if you don't. |
| Always responding `Handled` regardless of what you did | Use `Handled` only after opening the UI, `Unhandled` if it was not opened, and `Unavailable` if your app has no in-app flow. A later user cancellation does not change the launch acknowledgement. |
| Calling Abuse Report APIs before init | Always check `Core.IsInitialized()`. |
| Treating the `reportId` as required | The reportId is a tracing handle -- surface it to your backend for support correlation, but don't make it user-visible. |
| Building a heavy reporting UI | Keep it lightweight: what's being reported, why, optional notes. The system already captured the screenshot. |
| Targeting older HzOS versions | Requires HzOS v85+. On older versions the callback never fires. |

## Examples

### Complete Abuse Report Manager

```csharp
using Oculus.Platform;
using Oculus.Platform.Models;
using System;
using System.Threading.Tasks;
using UnityEngine;

public class AbuseReportManager : MonoBehaviour
{
    [SerializeField] private string appId = "YOUR_APP_ID";
    [SerializeField] private GameObject reportingDialogPrefab;

    private bool isInitialized;
    private GameObject activeDialog;

    public event Action<string> ReportFlowRequested;

    async void Start()
    {
        var msg = await Core.AsyncInitialize(appId);
        if (msg.IsError) { Debug.LogError(msg.GetError().Message); return; }

        AbuseReport.SetReportButtonPressedNotificationCallback(OnReportButtonPressed);
        isInitialized = true;
    }

    private async void OnReportButtonPressed(Message<string> msg)
    {
        if (!isInitialized) return;
        if (msg.IsError)
        {
            await AbuseReport.ReportRequestHandled(ReportRequestResponse.Unavailable);
            return;
        }

        var response = ReportRequestResponse.Unavailable;
        try
        {
            if (reportingDialogPrefab != null)
                response = TryOpenReportingUI(msg.Data)
                    ? ReportRequestResponse.Handled
                    : ReportRequestResponse.Unhandled;
        }
        catch (Exception e)
        {
            Debug.LogException(e);
            if (activeDialog != null) Destroy(activeDialog);
            activeDialog = null;
            response = ReportRequestResponse.Unhandled;
        }

        var acknowledgement = await AbuseReport.ReportRequestHandled(response);
        if (acknowledgement.IsError)
            Debug.LogError(acknowledgement.GetError().Message);
        ReportFlowRequested?.Invoke(msg.Data);
    }

    private bool TryOpenReportingUI(string reportId)
    {
        if (activeDialog != null) Destroy(activeDialog);
        activeDialog = Instantiate(reportingDialogPrefab);
        var dialog = activeDialog.GetComponent<ReportingDialog>();
        if (dialog == null)
        {
            Destroy(activeDialog);
            activeDialog = null;
            return false;
        }
        dialog.Open(reportId, OnReportCompleted);
        return true;
    }

    private void OnReportCompleted(bool completed)
    {
        // Save or submit the user's report separately from launch acknowledgement.
    }
}
```

## Important Notes

1. **Subscribe immediately after init** -- the report-button event can arrive at any time. Late subscription means missed events.

2. **Always call `ReportRequestHandled`** -- with the most accurate response value. The platform uses this to decide whether to show its own fallback UI.

3. **VRC compliance** -- for apps with user-generated content, supporting in-app abuse reporting is essentially required. Skipping it can cause VRC review failures.

4. **Keep the UI lightweight** -- the system already captures a screenshot. Your dialog just needs: what's being reported, why, and optional notes.

5. **HzOS v85+ required** -- on older OS versions the callback never fires. No special fallback handling is needed; the system handles reporting independently on older versions.

## Useful Links

- [User Reporting Plugin](https://developers.meta.com/vr/resources/reporting-plugin/)
- [Virtual Reality Checks (VRC) -- Quest](https://developers.meta.com/vr/resources/publish-quest-req/)
- [Meta Horizon Developer Dashboard](https://developers.meta.com/horizon/manage/)
