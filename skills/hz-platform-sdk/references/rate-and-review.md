# Rate and Review API

- **Kotlin Package**: `horizon.platform.rateandreview`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-sdk-sample-rateandreview
- **Minimum OS**: HzOS v210
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:rate-and-review-kotlin`

## Overview

The Rate and Review API is part of the Horizon Platform SDK (v0.2.2 and later). Meta VR Android applications call **`rateAndReviewLauncher()`** to ask the Meta Horizon Store to open its rating and review dialog. The Store decides whether to open it, using criteria your app cannot read, and gives no reason when it declines.

Call the launcher directly. `canLaunchRateAndReview()` is deprecated in favor of `rateAndReviewLauncher()`; do not gate the launcher on it. When the platform declines to show the prompt, the launcher throws `RateAndReviewException` with status code 1002 (`ProviderFeatureNotEnabled`).

> **Setup**: For dependency installation, service connection initialization, and client instantiation, see [common-setup.md](common-setup.md).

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

### Status Codes

This package does not define any package-specific status codes beyond the common set. See [common-setup.md](common-setup.md) for the full common status codes table.

## Examples

### Example 1: Rate After Session

Prompt the user to rate the app after completing a meaningful session.

```kotlin
import horizon.platform.rateandreview.RateAndReview
import horizon.platform.rateandreview.RateAndReviewException

suspend fun promptRatingAfterSession(sessionCount: Int, minSessions: Int = 3) {
    // Only prompt after the user has completed enough sessions
    if (sessionCount < minSessions) return

    try {
        RateAndReview().rateAndReviewLauncher()
    } catch (e: RateAndReviewException) {
        // Includes 1002 when the platform declines to show the prompt.
        // Silently fail -- rating prompts should not interrupt the user experience
    }
}
```

### Example 2: Repository Pattern

Wrap the Rate and Review API in a repository for clean architecture.

```kotlin
import horizon.platform.rateandreview.RateAndReview
import horizon.platform.rateandreview.RateAndReviewException
import horizon.platform.rateandreview.enums.RateAndReviewStatusCode

sealed class RateReviewResult {
    data object Launched : RateReviewResult()
    data object Declined : RateReviewResult()
    data class Error(val message: String) : RateReviewResult()
}

class RateAndReviewRepository {
    private val client = RateAndReview()

    suspend fun launchRateAndReview(): RateReviewResult {
        return try {
            client.rateAndReviewLauncher()
            RateReviewResult.Launched
        } catch (e: RateAndReviewException) {
            if (e.code == RateAndReviewStatusCode.ProviderFeatureNotEnabled.value) {
                RateReviewResult.Declined
            } else {
                RateReviewResult.Error(e.message ?: "Failed to launch rating UI")
            }
        }
    }
}
```

### Example 3: MVVM Integration with ViewModel

```kotlin
import android.util.Log
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

data class RateAndReviewUiState(
    val isLoading: Boolean = false,
    val hasLaunched: Boolean = false,
)

class RateAndReviewViewModel(
    private val repository: RateAndReviewRepository = RateAndReviewRepository()
) : ViewModel() {
    private val _uiState = MutableStateFlow(RateAndReviewUiState())
    val uiState: StateFlow<RateAndReviewUiState> = _uiState

    fun launchRating() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true)
            _uiState.value = when (val result = repository.launchRateAndReview()) {
                RateReviewResult.Launched -> _uiState.value.copy(isLoading = false, hasLaunched = true)
                RateReviewResult.Declined -> _uiState.value.copy(isLoading = false)
                is RateReviewResult.Error -> {
                    // Still no prompt this time: log it instead of showing an error to the user
                    Log.w("RateAndReview", result.message)
                    _uiState.value.copy(isLoading = false)
                }
            }
        }
    }
}
```

## Choosing the Moment

Request the dialog at a natural transition point: the user completes a level, workout, tutorial, or creative session, reaches a milestone, or finishes a multiplayer session. Avoid app launch, active gameplay, and the moments after an error, a crash, or a failed purchase.

Pick the moment from where the user is in your app, not from how the user feels about it. Do not ask users whether they like your app and prompt only those who answer well, and do not offer rewards, currency, or content in exchange for a rating.

## Testing

A test user that your developer organization owns skips the Store's per-user criteria, so you can request the dialog repeatedly during development. The Store may still decline a request with 1002. Verify on a device that your trigger requests the dialog and that a declined request leaves your app usable.

## Important Notes

1. **Requires HzOS v210+** -- `rateAndReviewLauncher()` requires HzOS v210 or later. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.

2. **Call the launcher directly** -- don't gate `rateAndReviewLauncher()` on the deprecated `canLaunchRateAndReview()`. The platform may restrict prompts based on user history, rate limits, or other policies; when it declines, the launcher throws with status code 1002 (`ProviderFeatureNotEnabled`).

3. **`rateAndReviewLauncher()` requests a system UI** -- the Store decides whether to open its overlay. Your app does not control the UI or receive the rating result directly. The system handles the full rating and review flow.

4. **No return value from the launcher** -- `rateAndReviewLauncher()` returns `Unit`. You cannot determine what rating the user gave or whether they dismissed the dialog. Design your flow accordingly.

5. **No pagination, events, or sessions** -- this is a simple request/response API. Each call is independent and stateless. There are no Flow-based event streams or paginated results.
