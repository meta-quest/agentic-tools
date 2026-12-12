# Abuse Report API

- **Kotlin Package**: `horizon.platform.abusereport`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-sdk-sample-abusereport
- **Minimum OS**: HzOS v201
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:abuse-report-kotlin`

## Overview

The Abuse Report API is part of the Horizon Platform SDK. It provides one operation and one event for Meta VR Android applications:

1. **`reportButtonPressed()`** -- Listen for the event when a user taps the report button in the system panel
2. **`reportRequestHandled(response: ReportRequestResponse)`** -- Tell the platform whether your app is showing its in-app reporting flow for that request

> For setup, initialization, and client instantiation, see [common-setup.md](common-setup.md).

## API Usage

#### Listen for Report Button Press Events

Subscribe to the event fired when a user taps the report button in the system panel (after pressing the Oculus button).

```kotlin
import horizon.platform.abusereport.AbuseReport
import kotlinx.coroutines.flow.catch

val abuseReport = AbuseReport()

abuseReport.reportButtonPressed()
    .catch { e -> /* AbuseReportException; log it */ }
    .collect { reportId: String ->
        // The user pressed the report button
        // reportId contains the ID of the filed report
        // Launch your in-app reporting flow here
    }
```

**Return type**: `Flow<String>` -- a Kotlin Flow that emits the report ID when the report button is pressed

#### Respond to a Report Request

```kotlin
import horizon.platform.abusereport.AbuseReportException
import horizon.platform.abusereport.enums.ReportRequestResponse

try {
    abuseReport.reportRequestHandled(ReportRequestResponse.Handled)
} catch (e: AbuseReportException) {
    // Handle error -- see Error Handling section
}
```

`suspend fun reportRequestHandled(response: ReportRequestResponse)`; returns `Unit`.

| `ReportRequestResponse` | Value | Meaning |
|---|---|---|
| `Unknown` | 0 | Unknown |
| `Handled` | 1 | The app handled the request (shows its in-app reporting flow) |
| `Unhandled` | 2 | The app did not handle the request (chooses to ignore it) |
| `Unavailable` | 3 | The app's in-app reporting flow is unavailable or does not exist |

## Error Handling

`reportRequestHandled()` throws `AbuseReportException` (extends `HzPlatformSdkException`) on failure; wrap it in try/catch. The `reportButtonPressed()` Flow throws `AbuseReportException` out of `collect`; an uncaught throw in `viewModelScope` / `lifecycleScope` crashes the app, so add `.catch { }` before `collect`.

For common status codes, see [common-setup.md](common-setup.md).

## Examples

### Example 1: Listening for Report Button Events

Set up a listener for the system report button.

```kotlin
import horizon.platform.abusereport.AbuseReport
import horizon.platform.abusereport.AbuseReportException
import horizon.platform.abusereport.enums.ReportRequestResponse
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.launch

fun setupReportButtonListener(scope: CoroutineScope) {
    val client = AbuseReport()

    scope.launch {
        client.reportButtonPressed()
            .catch { e -> /* AbuseReportException; log it */ }
            .collect { reportId ->
                // User pressed the report button in the system panel
                // Show your in-app reporting UI, then tell the platform it was handled
                showInAppReportingUI(reportId)
                try {
                    client.reportRequestHandled(ReportRequestResponse.Handled)
                } catch (e: AbuseReportException) {
                    // Log; the reporting UI is already showing
                }
            }
    }
}

private fun showInAppReportingUI(reportId: String) {
    // Your in-app reporting UI implementation
}
```

## Important Notes

1. **`reportButtonPressed()` returns a Flow** -- it emits events when the user taps the report button in the system panel. Collect this Flow in a lifecycle-aware scope to avoid leaks, with `.catch { }` before `collect`.

2. **Requires HzOS v201+** -- both operations require HzOS v201 or later. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.
