# Application API

- **Kotlin Package**: `horizon.platform.application`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-platform-sdk-application
- **Minimum OS**: HzOS v79 for `getVersion()`/`launchOtherApp()`; v85 for the download/install APIs
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:application-kotlin`

> For setup, initialization, and common status codes, see [common-setup.md](common-setup.md).

## Overview

The Application API is part of the Horizon Platform SDK. It provides operations for Meta VR Android applications to manage and interact with applications on the platform:

1. **`getVersion()`** -- Retrieve version information for the currently installed app and the latest available update
2. **`launchOtherApp(appId, deeplinkOptions)`** -- Launch another application or navigate to its store page
3. **`startAppDownload()`** -- Start downloading the app update
4. **`checkAppDownloadProgress()`** -- Check the progress of an ongoing app download
5. **`cancelAppDownload()`** -- Cancel an app download that is in progress
6. **`installAppUpdateAndRelaunch(deeplinkOptions)`** -- Install a previously downloaded update and relaunch the app

The typical self-update flow is: `getVersion()` to check for updates, `startAppDownload()` to download (it suspends until the download finishes) while a concurrent coroutine polls `checkAppDownloadProgress()`, and `installAppUpdateAndRelaunch()` to apply the update.

## API Usage

#### Get Version Information

Retrieve the current and latest version information for the app:

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.models.ApplicationVersion

val application = Application()

try {
    val version: ApplicationVersion = application.getVersion()

    // Current installed version
    val currentCode = version.currentCode       // e.g., 12
    val currentName = version.currentName       // e.g., "1.2.0"

    // Latest available version
    val latestCode = version.latestCode         // e.g., 15
    val latestName = version.latestName         // e.g., "1.5.0"
    val size = version.size                     // e.g., "524288000" (bytes), nullable
    val releaseDate = version.releaseDate       // Seconds since epoch, nullable

    val updateAvailable = latestCode > currentCode

} catch (e: ApplicationException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `ApplicationVersion` -- an immutable object containing version metadata for the current install and the latest release.

#### Launch Another Application

Launch a different application in the user's library. If the user does not have that application installed, they will be taken to that app's page in the store:

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.options.ApplicationOptions

val application = Application()

try {
    // Basic launch
    val result: String = application.launchOtherApp("<target-app-id>")

    // Launch with deeplink options
    val options = ApplicationOptions.builder()
        .withDeeplinkMessage("join-game-123")
        .withDestinationApiName("multiplayer_lobby")
        .withLobbySessionId("lobby-456")
        .withMatchSessionId("match-789")
        .build()
    val resultWithOptions: String = application.launchOtherApp("<target-app-id>", options)

} catch (e: ApplicationException) {
    // Handle error -- see Error Handling section
}
```

**Parameters**:
- `appId: String` -- The unique ID of the app to launch
- `deeplinkOptions: ApplicationOptions?` -- Optional deeplink configuration (default: `null`)

**Return type**: `String` -- result of the launch operation

#### Start App Download

Start downloading the latest app update. `startAppDownload()` suspends until the download finishes; poll progress from a concurrent coroutine (see Example 2):

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.models.AppDownloadResult

val application = Application()

try {
    val result: AppDownloadResult = application.startAppDownload()

    val installResult = result.appInstallResult  // AppInstallResult enum
    val timestamp = result.timestamp             // Completion time in ms

} catch (e: ApplicationException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `AppDownloadResult` -- contains the install result status and completion timestamp.

#### Check App Download Progress

Track the progress of an ongoing download:

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.models.AppDownloadProgressResult

val application = Application()

try {
    val progress: AppDownloadProgressResult = application.checkAppDownloadProgress()

    val totalBytes = progress.downloadBytes       // Total bytes to download
    val downloadedBytes = progress.downloadedBytes // Bytes downloaded so far
    val status = progress.statusCode              // AppStatus enum

    val progressPercent = if (totalBytes > 0) {
        (downloadedBytes * 100 / totalBytes).toInt()
    } else {
        0
    }

} catch (e: ApplicationException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `AppDownloadProgressResult` -- contains byte counts and the current download status.

#### Cancel App Download

Cancel a download that is currently in progress:

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.models.AppDownloadResult

val application = Application()

try {
    val result: AppDownloadResult = application.cancelAppDownload()

    val installResult = result.appInstallResult
    val timestamp = result.timestamp

} catch (e: ApplicationException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `AppDownloadResult` -- contains the cancellation result and timestamp.

#### Install App Update and Relaunch

Install a previously downloaded update. The app will exit automatically during installation and relaunch when complete:

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.options.ApplicationOptions
import horizon.platform.application.models.AppDownloadResult

val application = Application()

try {
    // Install without deeplink options
    val result: AppDownloadResult = application.installAppUpdateAndRelaunch()

    // Install with deeplink options for relaunch
    val options = ApplicationOptions.builder()
        .withDeeplinkMessage("updated-successfully")
        .withDestinationApiName("home")
        .build()
    val resultWithOptions: AppDownloadResult = application.installAppUpdateAndRelaunch(options)

} catch (e: ApplicationException) {
    // Handle error -- see Error Handling section
}
```

**Parameters**:
- `deeplinkOptions: ApplicationOptions?` -- Optional configuration for the relaunch after update (default: `null`)

**Return type**: `AppDownloadResult` -- contains the installation result and timestamp. Note that the app will exit during installation.

## Data Types

### `ApplicationVersion` Model (returned by `getVersion()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `currentCode` | `Int` | `0` | Version code of the currently installed app |
| `currentName` | `String` | `""` | Version name of the currently installed app |
| `latestCode` | `Int` | `0` | Version code of the latest available update |
| `latestName` | `String` | `""` | Version name of the latest available update |
| `releaseDate` | `Long?` | `null` | Seconds since epoch when the latest update was released |
| `size` | `String?` | `null` | Size of the latest update in bytes |

### `AppDownloadResult` Model (returned by `startAppDownload()`, `cancelAppDownload()`, `installAppUpdateAndRelaunch()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `appInstallResult` | `AppInstallResult` | `Unknown` | Result of the install/download/cancel operation |
| `timestamp` | `Long` | `0` | Timestamp in milliseconds when the operation finished |

### `AppDownloadProgressResult` Model (returned by `checkAppDownloadProgress()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `downloadBytes` | `Long` | `0` | Total number of bytes to download |
| `downloadedBytes` | `Long` | `0` | Number of bytes already downloaded |
| `statusCode` | `AppStatus` | `Unknown` | Current download/install status |

### `ApplicationOptions` Model (used for deeplink configuration)

Built with `ApplicationOptions.builder()`, one `withX(...)` per property, then `build()`; it has no public constructor.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `deeplinkMessage` | `String` | `""` | Message passed to the launched app |
| `destinationApiName` | `String` | `""` | Intended destination in the launched app |
| `lobbySessionId` | `String` | `""` | Lobby session ID for grouping users together |
| `matchSessionId` | `String` | `""` | Instance of the destination for the user |
| `roomId` | `String?` | `null` | (Deprecated) Room ID for the launched app |

### `AppStatus` Enum

| Value | Code | Description |
|-------|------|-------------|
| `Unknown` | 0 | Status is unknown |
| `Entitled` | 1 | User has entitlement but app is not installed |
| `DownloadQueued` | 2 | Download is queued, waiting for prior downloads |
| `Downloading` | 3 | App is currently being downloaded |
| `Installing` | 4 | App is currently being installed |
| `Installed` | 5 | App is installed and ready to use |
| `Uninstalling` | 6 | App is being uninstalled |
| `InstallQueued` | 7 | Installation is queued, waiting for prior installs |

### `AppInstallResult` Enum

| Value | Code | Description |
|-------|------|-------------|
| `Unknown` | 0 | Unknown result |
| `LowStorage` | 1 | Failed due to low storage |
| `NetworkError` | 2 | Failed due to a network error |
| `DuplicateRequest` | 3 | Another install request is already in progress |
| `InstallerError` | 4 | Internal installer error |
| `UserCancelled` | 5 | User cancelled the operation |
| `AuthorizationError` | 6 | User authorization error |
| `Success` | 7 | Operation succeeded |
| `NoNewBinariesAvailable` | 8 | App is already up to date |

## Error Handling

All API methods throw `ApplicationException` (extends `HzPlatformSdkException`) on failure. Always wrap calls in try/catch, and read the status code from `e.code` (compare with `ApplicationStatusCode.<Name>.value`, or with the number for a code SDK 0.2.2 has no constant for).

### Application-Specific Status Codes

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `MissingLaunchParameters` | 2001 | Required launch parameters are missing or invalid | Verify app ID is non-empty and parameters are correct |
| `DeeplinkOptionsError` | 2002 | Deeplink option validation failed | Check that deeplink options are properly formatted |
| `CurrentAppBlocked` | 2003 | Current app is blocked from launching other apps | Policy restriction; contact support |
| `TargetAppBlocked` | 2004 | Target app is on the receiving app blocklist | Target app cannot be launched due to policy |
| `ApplabNotAllowed` | 2005 | AppLab app launches are not permitted | Device configuration does not allow AppLab launches |
| `TargetAppNotFoundOrInstalled` | 2006 | Target app not found or not installed | Verify the target app ID is correct |
| `FailToLaunch` | 2007 | Launch activity failed | Verify the target app is properly installed |
| `GetVersionFailed` | 2009 | Version retrieval failed | Internal error; retry the operation |
| `GetInstalledApplicationsFailed` | 2010 | Retrieving installed applications failed (package manager error) | Internal error; retry the operation |
| `PackageNotFound` | 2012 | No active download for the package | Ensure `startAppDownload()` was called first |
| `CancelAppDownloadFailed` | 2013 | Download cancellation failed | No active download to cancel or cancellation error |
| `UnknownError` | 2014 | Unexpected error during download/install/launch | Retry or show generic error |
| `LowStorage` | 2015 | Insufficient storage space | Prompt user to free storage |
| `InstallTimeout` | 2016 | Installation timed out | Retry the installation |
| `UserCancelled` | 2017 | User cancelled the download or installation | No action needed; user-initiated |
| `DuplicateRequest` | 2018 | Duplicate download or install request | A request is already in progress; wait for it |
| `NetworkError` | 2019 | Network issue prevented download | Prompt user to check connectivity and retry |
| `AuthorizationError` | 2020 | Authorization error during download/install (not signed in, not entitled, or a bad entitlement state on the device); also returned when a downloaded file fails the installer's verification, such as a checksum mismatch | Check the user is signed in and owns the app; if so, retry |
| `NoNewBinariesAvailable` | 2021 | No new binaries available for installation | App is already up to date |
| `InstalledAppSignatureMismatch` | 2022 | The installed copy is signed with a different certificate from the Store build, for example a debug-signed sideload or a modified build | Uninstall the installed copy and reinstall from the Store |
| `IoError` | 2023 | I/O error during download or installation | Retry; check device storage health |

For common status codes, see [common-setup.md](common-setup.md).

## Examples

### Example 1: Check for Updates

Retrieve version information and determine if an update is available.

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException

data class UpdateInfo(
    val currentVersion: String,
    val latestVersion: String,
    val updateAvailable: Boolean,
    val updateSizeBytes: String?,
)

suspend fun checkForUpdates(): UpdateInfo {
    val application = Application()
    return try {
        val version = application.getVersion()
        UpdateInfo(
            currentVersion = version.currentName,
            latestVersion = version.latestName,
            updateAvailable = version.latestCode > version.currentCode,
            updateSizeBytes = version.size,
        )
    } catch (e: ApplicationException) {
        throw e
    }
}
```

### Example 2: Full Self-Update Flow with Progress Polling

Download and install an app update with periodic progress checks.

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.enums.AppInstallResult
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

// Throws ApplicationException if getVersion(), startAppDownload() or the install call fails
suspend fun performSelfUpdate(onProgress: (Int) -> Unit): Boolean {
    val application = Application()

    // Step 1: Check if update is available
    val version = application.getVersion()
    if (version.latestCode <= version.currentCode) {
        return false // Already up to date
    }

    // Step 2: startAppDownload() suspends until the download finishes, so poll progress concurrently
    return coroutineScope {
        val poller = launch {
            while (isActive) {
                try { application.checkAppDownloadProgress() } catch (e: ApplicationException) { null }?.let { p ->
                    if (p.downloadBytes > 0) onProgress((p.downloadedBytes * 100 / p.downloadBytes).toInt())
                }
                delay(1000)
            }
        }
        val result = try { application.startAppDownload() } finally { poller.cancel() }

        // Step 3: Install and relaunch (app will exit automatically)
        if (result.appInstallResult == AppInstallResult.Success) {
            application.installAppUpdateAndRelaunch()
            true
        } else {
            false
        }
    }
}
```

### Example 3: Launch Another App with Deeplink

Launch a multiplayer game session in another app with deeplink parameters.

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.enums.ApplicationStatusCode
import horizon.platform.application.options.ApplicationOptions

sealed class OtherAppLaunchResult {
    data class Success(val result: String) : OtherAppLaunchResult()
    data class AppBlocked(val reason: String) : OtherAppLaunchResult()
    data class NotFound(val appId: String) : OtherAppLaunchResult()
    data class Error(val message: String) : OtherAppLaunchResult()
}

suspend fun launchMultiplayerSession(
    targetAppId: String,
    lobbyId: String,
    matchId: String,
    message: String,
): OtherAppLaunchResult {
    val application = Application()
    val options = ApplicationOptions.builder()
        .withDeeplinkMessage(message)
        .withLobbySessionId(lobbyId)
        .withMatchSessionId(matchId)
        .build()

    return try {
        val result = application.launchOtherApp(targetAppId, options)
        OtherAppLaunchResult.Success(result)
    } catch (e: ApplicationException) {
        when {
            e.code == ApplicationStatusCode.CurrentAppBlocked.value ->
                OtherAppLaunchResult.AppBlocked("Your app is blocked from launching other apps")
            e.code == ApplicationStatusCode.TargetAppBlocked.value ->
                OtherAppLaunchResult.AppBlocked("Target app is blocked")
            e.code == ApplicationStatusCode.TargetAppNotFoundOrInstalled.value ->
                OtherAppLaunchResult.NotFound(targetAppId)
            e.code == ApplicationStatusCode.FailToLaunch.value ->
                OtherAppLaunchResult.Error("Failed to launch the target app")
            else ->
                OtherAppLaunchResult.Error(e.message ?: "Unknown error")
        }
    }
}
```

### Example 4: MVVM Update Manager ViewModel

```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.enums.AppInstallResult
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

data class UpdateUiState(
    val currentVersion: String = "",
    val latestVersion: String = "",
    val updateAvailable: Boolean = false,
    val isDownloading: Boolean = false,
    val downloadProgress: Int = -1,  // -1 = no active download, 0-100 = progress
    val error: String? = null,
)

class UpdateManagerViewModel : ViewModel() {
    private val application = Application()
    private val _uiState = MutableStateFlow(UpdateUiState())
    val uiState: StateFlow<UpdateUiState> = _uiState

    fun checkForUpdate() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(error = null)
            try {
                val version = application.getVersion()
                _uiState.value = _uiState.value.copy(
                    currentVersion = version.currentName,
                    latestVersion = version.latestName,
                    updateAvailable = version.latestCode > version.currentCode,
                )
            } catch (e: ApplicationException) {
                _uiState.value = _uiState.value.copy(error = e.message)
            }
        }
    }

    fun startUpdate() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(
                isDownloading = true,
                downloadProgress = 0,
                error = null,
            )

            try {
                // startAppDownload() suspends until the download finishes; poll progress concurrently
                val result = coroutineScope {
                    val poller = launch {
                        while (isActive) {
                            try { application.checkAppDownloadProgress() } catch (e: ApplicationException) { null }?.let { p ->
                                if (p.downloadBytes > 0) {
                                    _uiState.value = _uiState.value.copy(
                                        downloadProgress = (p.downloadedBytes * 100 / p.downloadBytes).toInt(),
                                    )
                                }
                            }
                            delay(1000)
                        }
                    }
                    try { application.startAppDownload() } finally { poller.cancel() }
                }

                if (result.appInstallResult == AppInstallResult.Success) {
                    // Install and relaunch (app will exit automatically)
                    application.installAppUpdateAndRelaunch()
                } else {
                    _uiState.value = _uiState.value.copy(
                        isDownloading = false,
                        downloadProgress = -1,
                        error = "Download did not complete: ${result.appInstallResult}",
                    )
                }

            } catch (e: ApplicationException) {
                _uiState.value = _uiState.value.copy(
                    isDownloading = false,
                    downloadProgress = -1,
                    error = e.message,
                )
            }
        }
    }

    fun cancelUpdate() {
        viewModelScope.launch {
            try {
                application.cancelAppDownload()
                _uiState.value = _uiState.value.copy(
                    isDownloading = false,
                    downloadProgress = -1,
                )
            } catch (e: ApplicationException) {
                _uiState.value = _uiState.value.copy(error = e.message)
            }
        }
    }
}
```

### Example 5: Cancelling a Download with Retry Logic

Cancel an in-progress download and handle edge cases.

```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.enums.ApplicationStatusCode
import kotlinx.coroutines.delay

suspend fun cancelDownloadWithRetry(maxRetries: Int = 3): Boolean {
    val application = Application()
    var attempt = 0

    while (attempt < maxRetries) {
        try {
            val result = application.cancelAppDownload()
            return true // Successfully cancelled
        } catch (e: ApplicationException) {
            when {
                e.code == ApplicationStatusCode.PackageNotFound.value -> {
                    // PackageNotFound -- no active download to cancel
                    return true
                }
                e.code == ApplicationStatusCode.CancelAppDownloadFailed.value -> {
                    // CancelAppDownloadFailed -- retry
                    attempt++
                    if (attempt < maxRetries) {
                        delay(1000L * attempt)
                    }
                }
                else -> throw e
            }
        }
    }
    return false
}
```

## Important Notes

1. **`installAppUpdateAndRelaunch()` exits the app** -- once the install begins, the application will exit automatically. After installation completes, the app relaunches with any deeplink options provided. Save any necessary state before calling this method.

2. **`checkAppDownloadProgress()` reads a cached status** -- it is not a completion signal: with no download in progress it throws status code 2012 (`PackageNotFound`) on older OS builds or returns `AppStatus.Unknown` with zero byte counts on newer ones. Use `startAppDownload()`'s result to detect completion.

3. **`checkAppDownloadProgress()` is a polling API** -- unlike event-based APIs, you need to call this method repeatedly to track download progress. Use a delay between polls (e.g., 1 second) to avoid excessive API calls.

4. **`getVersion()` and `launchOtherApp()` are available from HzOS v79** -- download and install APIs (`startAppDownload`, `cancelAppDownload`, `checkAppDownloadProgress`, `installAppUpdateAndRelaunch`) require HzOS v85. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.

5. **`launchOtherApp()` navigates to the store if not installed** -- if the target app is not installed on the user's device, the user will be taken to that app's page in the Meta Horizon Store rather than receiving an error.

6. **ApplicationOptions for deeplinks** -- both `launchOtherApp()` and `installAppUpdateAndRelaunch()` accept optional `ApplicationOptions` for deeplink configuration. The launched or relaunched app can retrieve these values through the Application Lifecycle API's `LaunchDetails`.
