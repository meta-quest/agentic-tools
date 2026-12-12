# Rate and Review API

| Field | Value |
|-------|-------|
| **Kotlin Package** | `horizon.platform.rateandreview` |
| **Documentation** | https://developers.meta.com/vr/documentation/android-apps/ps-sdk-sample-rateandreview |
| **Minimum OS** | HzOS v210 |
| **Maven Coordinate** | `com.meta.horizon.platform.sdk:rate-and-review-kotlin` |

> For setup, initialization, and client instantiation, see [common-setup.md](common-setup.md).

## Contents
- [Overview](#overview)
- [API Usage](#api-usage)
- [Error Handling](#error-handling)
- [Examples](#examples)
- [Choosing the Moment](#choosing-the-moment)
- [Testing](#testing)
- [Important Notes](#important-notes)

## Overview

One operation, available from SDK v0.2.2: **`rateAndReviewLauncher()`** -- ask the Meta Horizon Store to open its rating and review dialog. The Store decides whether to open it, using criteria your app cannot read, and gives no reason when it declines.

Call the launcher directly. `canLaunchRateAndReview()` is deprecated in favor of `rateAndReviewLauncher()`; do not gate the launcher on it.

## API Usage

#### Launch the Rating and Review UI

```kotlin
import android.util.Log
import horizon.platform.rateandreview.RateAndReview
import horizon.platform.rateandreview.RateAndReviewException
import horizon.platform.rateandreview.enums.RateAndReviewStatusCode

val rateAndReview = RateAndReview()

try {
    rateAndReview.rateAndReviewLauncher()
    // The platform accepted the request; you don't learn whether the dialog appeared or the user rated the app
} catch (e: RateAndReviewException) {
    if (e.code != RateAndReviewStatusCode.ProviderFeatureNotEnabled.value) {
        // Not a decline (for example, offline), but still no prompt this time
        Log.w("RateAndReview", "Rating and review request failed: ${e.code}", e)
    }
    // Either way, continue without the prompt: no retry and no error UI
}
```

**Return type**: `Unit` (Void). Success means the Store accepted the request for processing; it does not confirm that the dialog appeared.

## Error Handling

`rateAndReviewLauncher()` throws `RateAndReviewException` (extends `HzPlatformSdkException`) on failure. Always wrap calls in try/catch, and compare `e.code` with `RateAndReviewStatusCode.<Name>.value` (`horizon.platform.rateandreview.enums.RateAndReviewStatusCode`), or with the number for a code SDK 0.2.2 has no constant for. `ProviderFeatureNotEnabled` (1002) means the platform declined to show the prompt; continue without it. For this API, treat every other code the same way rather than following the common table's per-code advice: log it, let the user continue, show no error UI, and wait for a later qualifying moment instead of calling the launcher again.

This package defines no package-specific status codes beyond the common set. See [common-setup.md](common-setup.md) for the full common status codes table.

## Examples

### Example 1: Rating Prompt with Result

```kotlin
import horizon.platform.rateandreview.RateAndReview
import horizon.platform.rateandreview.RateAndReviewException
import horizon.platform.rateandreview.enums.RateAndReviewStatusCode

sealed class RateAndReviewResult {
    data object Launched : RateAndReviewResult()
    data object Declined : RateAndReviewResult()
    data class Error(val message: String) : RateAndReviewResult()
}

suspend fun promptForRating(): RateAndReviewResult {
    val client = RateAndReview()
    return try {
        client.rateAndReviewLauncher()
        RateAndReviewResult.Launched
    } catch (e: RateAndReviewException) {
        if (e.code == RateAndReviewStatusCode.ProviderFeatureNotEnabled.value) {
            RateAndReviewResult.Declined
        } else {
            RateAndReviewResult.Error(e.message ?: "Unknown error")
        }
    }
}
```

### Example 2: Rate After Session

Prompt after a meaningful session.

```kotlin
import horizon.platform.rateandreview.RateAndReview
import horizon.platform.rateandreview.RateAndReviewException

suspend fun promptRatingAfterSession(sessionCount: Int, minSessions: Int = 3) {
    if (sessionCount < minSessions) return

    try {
        RateAndReview().rateAndReviewLauncher()
    } catch (e: RateAndReviewException) {
        // Includes 1002 when the platform declines; rating prompts should not interrupt the user experience
    }
}
```

## Choosing the Moment

Request the dialog at a natural transition point: the user completes a level, workout, tutorial, or creative session, reaches a milestone, or finishes a multiplayer session. Avoid app launch, active gameplay, and the moments after an error, a crash, or a failed purchase.

Pick the moment from where the user is in your app, not from how the user feels about it. Do not ask users whether they like your app and prompt only those who answer well, and do not offer rewards, currency, or content in exchange for a rating.

## Testing

A test user that your developer organization owns skips the Store's per-user criteria, so you can request the dialog repeatedly during development. The Store may still decline a request with 1002. Verify on a device that your trigger requests the dialog and that a declined request leaves your app usable.

## Important Notes

1. **Requires HzOS v210+** -- a call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.

2. **Call the launcher directly** -- don't gate it on the deprecated `canLaunchRateAndReview()`. The platform may restrict prompts based on user history, rate limits, or other policies; when it declines, the launcher throws with 1002 (`ProviderFeatureNotEnabled`).

3. **`rateAndReviewLauncher()` requests a system UI** -- the Store decides whether to open its overlay. Your app does not control the UI or receive the rating result directly.

4. **No return value from the launcher** -- `rateAndReviewLauncher()` returns `Unit`; you cannot determine the rating given or whether the user dismissed the dialog.
