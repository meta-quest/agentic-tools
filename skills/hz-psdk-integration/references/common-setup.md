# Common Setup and Shared Reference

This document covers setup steps, initialization code, and common status codes shared across all Horizon Platform SDK packages. Read this first before reading any specific API tool file.

## Step 1: Initial App Setup

If the developer has not yet integrated the Horizon Platform SDK, direct them to the setup guide:
- **Setup documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-setup-kotlin

This covers adding `mavenCentral()` to the project's repositories, configuring the Android project, and obtaining an app ID from the Meta Horizon Developer Dashboard.

## Step 2: Add the SDK Dependency

Every package uses the Maven group `com.meta.horizon.platform.sdk`. A package's artifact ID is its name in kebab-case followed by `-kotlin`, which differs from the unhyphenated **Kotlin Package** name: Group Presence is `horizon.platform.grouppresence` in code but `group-presence-kotlin` in Maven. Copy the coordinate from the **Maven Coordinate** line of the package's reference file instead of deriving it:

```kotlin
implementation("com.meta.horizon.platform.sdk:group-presence-kotlin:<version>")
```

The POM display name, `horizon-platform-sdk-<package-name>-kotlin`, is not the artifact ID. Do not use it in a Gradle dependency.

These references match the published release **0.2.2** (`com.meta.horizon.platform.sdk:*-kotlin:0.2.2`); use `0.2.2` as `<version>`.

Browse all available artifacts at: https://central.sonatype.com/search?namespace=com.meta.horizon.platform.sdk

Published artifacts resolve from Maven Central, so the project's repositories must include `mavenCentral()` (the setup guide in Step 1 adds it).

## Step 3: Initialize HorizonServiceConnection

Before calling any SDK API, connect to the platform service in your Activity's `onCreate`:

```kotlin
import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.lifecycle.lifecycleScope
import horizon.core.android.driver.coroutines.HorizonServiceConnection

class MainActivity : ComponentActivity() {
    private val APPLICATION_ID = "<your-app-id>"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)

        HorizonServiceConnection.connect(
            APPLICATION_ID,
            applicationContext,
            lifecycleScope,
        )
    }
}
```

**Universal prerequisites:**
- HzPlatformService must be installed and running on the device
- Kotlin: the Kotlin SDK 0.2.2 artifacts are compiled with Kotlin 2.1, so a project still on Kotlin 1.9 fails to compile against them. Move the Kotlin Gradle plugin to 2.1 before the first build.
- Kotlin SDK 0.2.2 has no entitlement-check API. Store apps still need an entitlement check (https://developers.meta.com/vr/documentation/android-apps/ps-requirements); the documented path without a client API is the server-to-server `verify_entitlement` call (https://developers.meta.com/vr/documentation/android-apps/ps-entitlement-check/#server-apis). When migrating from the OVR SDK, do not drop an existing entitlement check until its replacement is in place. Any call can fail with status code 3 (`EntitlementFailure`).

## Step 4: Instantiate the Client

Each package provides a lightweight client class; create it only after `HorizonServiceConnection.connect()` has run -- the constructor reads `HorizonServiceConnection.instance` and throws `HzPlatformNotInitializedException` (a `RuntimeException`) otherwise:

```kotlin
val client = <ClientClass>()
```

For example: `val achievements = Achievements()`, `val iap = Iap()`, `val users = Users()`.

## Paged Results

Paged methods (for example `Leaderboards.getEntries()`, `Achievements.getAllDefinitions()`, `Users.getLoggedInUserFriends()`) are not `suspend`: they take a `CoroutineScope` as the first argument and return `PagedResults<T>`. Use this helper to fetch every page; the reference files call it instead of redefining it. A `limit` argument (e.g. on `Leaderboards.getEntries()`) is entries per page, re-sent on every page fetch: bounded reads ("top 10") take the first page only -- `results.initialPage()` then `results.getFetchedPages().flatMap { it.contents }` -- while `collectAll()` walks the whole result.

```kotlin
import horizon.core.android.common.pagination.PagedResults
import horizon.core.android.common.pagination.ext.initialPage
import horizon.core.android.common.pagination.ext.nextPage

// Fetches every page. Failures throw PageFetchException (cause = the package exception).
suspend fun <T> PagedResults<T>.collectAll(): List<T> {
    initialPage()
    val items = mutableListOf<T>()
    while (true) {
        items += getFetchedPages().flatMap { it.contents }
        if (!hasNextPage()) break
        nextPage()
    }
    return items
}
```

A paged fetch failure throws `horizon.core.android.common.pagination.PageFetchException`, not the package exception, so `catch (e: LeaderboardsException)` around a paged call catches nothing. Catch `PageFetchException` and read the package code from its cause: `(e.cause as? LeaderboardsException)?.code`.

## Common Status Codes

All SDK packages share these common status codes. When an API call fails, the exception's `code` will be one of these, or a package-specific code documented in each tool file.

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `Success` | 0 | Operation completed successfully | N/A (no exception thrown) |
| `InternalError` | 1 | Internal error | Retry or show generic error |
| `NotInitialized` | 2 | Platform not initialized | Call `HorizonServiceConnection.connect()` first |
| `EntitlementFailure` | 3 | Entitlement check failed | Verify app ID and entitlement |
| `RateLimitExceeded` | 4 | Rate limit exceeded | Back off and retry |
| `Forbidden` | 5 | Feature disabled for user | Feature not available for this user |
| `NetworkUnavailable` | 6 | No network connection | Prompt user to check connectivity; handle 18 the same way |
| (no SDK 0.2.2 constant) | 18 | Device offline or backend unreachable, from an API that calls the backend (HzOS v208 and later; on v207 and earlier, Graph-backed APIs return 1005 for the same failure) | Compare `e.code == 18` and handle it like 6: prompt the user to check connectivity, then retry |
| `ProviderUnknownError` | 1001 | Unknown provider error | Retry or contact support |
| `ProviderFeatureNotEnabled` | 1002 | Feature disabled | Feature unavailable for this app or device; treat as unavailable, don't retry |
| `ProviderOperationNotSupported` | 1003 | The installed provider does not handle this request name or version. Not the old-OS code: an OS without the API returns 1 instead (see Minimum OS version handling) | Not retryable on this build: treat the feature as unavailable on this device |
| `ProviderInitializationFailed` | 1004 | Provider init failed | Check HzPlatformService installation |
| `ProviderGraphApiError` | 1005 | Graph API error | Not always transient: HzOS v85 and earlier return it for every Graph error. Read Graph's `error_subcode` from `additionalProperties` (on a paged call, the cause's) before retrying; a missing Data Use Checkup approval is one cause, and a retry won't fix it |
| `ProviderGraphApiMalformed` | 1007 | Graph error without a readable code, from an API that calls Graph: the body was not JSON or had no `error` object or `code` (HzOS v206 and later; v205 and earlier return 1005) | SDK 0.2.2 has no constant, so compare `e.code == 1007`. Back off and retry |
| `ProviderServiceUnavailable` | 1008 | A service the call depends on is temporarily unavailable: the provider is still starting (HzOS v209 and later) or stopping (v210 and later), or, from v210, Asset File and Language Pack cannot reach the device's app manager | SDK 0.2.2 has no constant, so compare `e.code == 1008`. Retry after a short backoff |

## Common Important Notes

1. **Suspend functions require coroutine scope** -- most SDK methods are `suspend` functions and must be called from a coroutine scope (e.g., `viewModelScope.launch {}`, `lifecycleScope.launch {}`). Do not call them from the main thread without a coroutine.

2. **HzPlatformService must be running** -- the SDK communicates via IPC to the platform service on the device. Ensure it is installed and connected before making API calls.

3. **Network required** -- most operations need the network to reach backend servers. Treat both 6 (`NetworkUnavailable`) and 18 as offline: from HzOS v208, an API that cannot reach its backend fails with 18, which SDK 0.2.2 has no constant for, and on v207 and earlier Graph-backed APIs report the same failure as 1005.

4. **Minimum OS version handling** -- a call that the device's OS has no provider for fails with 1 (`InternalError`), not 1003. Some calls reach devices before their listed minimum OS (for example, some Users calls on HzOS v83), where they can succeed or fail with another code, such as 1002. Neither code identifies an old OS, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on a status code.

5. **Exception hierarchy** -- each package defines its own exception class (e.g., `AchievementsException`, `IapException`) that extends `HzPlatformSdkException`; read the status code from `e.code`. Always wrap API calls in try/catch. Paged calls throw `PageFetchException` instead (see [Paged Results](#paged-results)).
