# Application API

- **Kotlin Package**: `horizon.platform.application`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-platform-sdk-application
- **Minimum OS**: HzOS v79 for `getVersion()` / `launchOtherApp()`; v85 for the download/install APIs
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:application-kotlin`

> For setup, initialization, and common status codes, see [common-setup.md](common-setup.md).

## Contents
- [Overview](#overview)
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Important Notes](#important-notes)

## Overview

Operations for Meta VR Android apps to manage and interact with platform apps (methods under [API Usage](#api-usage)).

Typical self-update flow: `getVersion()` → `startAppDownload()` (poll `checkAppDownloadProgress()` from a concurrent coroutine while it runs) → `installAppUpdateAndRelaunch()`.

All methods are on `Application()` and throw `ApplicationException`. Package paths: `Application`, `ApplicationException` in `horizon.platform.application`; `ApplicationVersion`, `AppDownloadResult`, `AppDownloadProgressResult` in `.models`; `ApplicationOptions` in `.options`; `AppInstallResult`, `AppStatus`, `ApplicationStatusCode` in `.enums`.

## API Usage

Return-type properties: see [Data Types](#data-types).

#### Get Version Information
```kotlin
val version: ApplicationVersion = Application().getVersion()
val updateAvailable = version.latestCode > version.currentCode
```

#### Launch Another Application
Launches an app; if not installed, opens its store page.
```kotlin
val options = ApplicationOptions.builder()
    .withDeeplinkMessage("join-game-123")
    .withDestinationApiName("multiplayer_lobby")
    .withLobbySessionId("lobby-456")
    .withMatchSessionId("match-789")
    .build()
val result: String = Application().launchOtherApp("<target-app-id>", options)
// deeplinkOptions is optional: launchOtherApp("<target-app-id>") also works
```
Params: `appId: String`, `deeplinkOptions: ApplicationOptions?` = `null`. Returns `String`.

#### Start / Cancel App Download
```kotlin
val result: AppDownloadResult = Application().startAppDownload()
// val cancelled: AppDownloadResult = Application().cancelAppDownload()
```
Both return `AppDownloadResult` (`.appInstallResult`, `.timestamp`). `startAppDownload()` suspends until the download finishes; poll progress from a concurrent coroutine.

#### Check App Download Progress
Polling API -- call repeatedly with a delay, from a coroutine running alongside `startAppDownload()`.
```kotlin
import horizon.platform.application.Application
import horizon.platform.application.ApplicationException
import horizon.platform.application.enums.AppInstallResult
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch

val application = Application()
// onProgress(percent: Int): your UI callback
coroutineScope {
    val poller = launch {
        while (isActive) {
            try { application.checkAppDownloadProgress() } catch (e: ApplicationException) { null }?.let { p ->
                if (p.downloadBytes > 0) onProgress((p.downloadedBytes * 100 / p.downloadBytes).toInt())
                // p.statusCode: AppStatus enum
            }
            delay(1000)
        }
    }
    val r = try { application.startAppDownload() } finally { poller.cancel() }
    if (r.appInstallResult == AppInstallResult.Success) application.installAppUpdateAndRelaunch()
}
```

#### Install App Update and Relaunch
Installs a downloaded update; app exits during install, then relaunches (Note 1).
```kotlin
val result: AppDownloadResult = Application().installAppUpdateAndRelaunch()
// Optional deeplink options for the relaunch:
val result2 = Application().installAppUpdateAndRelaunch(
    ApplicationOptions.builder().withDestinationApiName("home").build())
```
Param: `deeplinkOptions: ApplicationOptions?` = `null`. Returns `AppDownloadResult`.

## Data Types

### `ApplicationVersion`

| Property | Type | Default | Description |
|---|---|---|---|
| `currentCode` | `Int` | `0` | Installed version code |
| `currentName` | `String` | `""` | Installed version name |
| `latestCode` | `Int` | `0` | Latest version code |
| `latestName` | `String` | `""` | Latest version name |
| `releaseDate` | `Long?` | `null` | Release (sec since epoch) |
| `size` | `String?` | `null` | Update size (bytes) |

### `AppDownloadResult`

| Property | Type | Default | Description |
|---|---|---|---|
| `appInstallResult` | `AppInstallResult` | `Unknown` | Operation result |
| `timestamp` | `Long` | `0` | Finished time (ms) |

### `AppDownloadProgressResult`

| Property | Type | Default | Description |
|---|---|---|---|
| `downloadBytes` | `Long` | `0` | Total bytes |
| `downloadedBytes` | `Long` | `0` | Bytes downloaded |
| `statusCode` | `AppStatus` | `Unknown` | Download/install status |

### `ApplicationOptions`

Built with `ApplicationOptions.builder()`, one `withX(...)` per property, then `build()`; it has no public constructor.

| Property | Type | Default | Description |
|---|---|---|---|
| `deeplinkMessage` | `String` | `""` | Message to app |
| `destinationApiName` | `String` | `""` | Intended destination |
| `lobbySessionId` | `String` | `""` | Lobby session ID |
| `matchSessionId` | `String` | `""` | Destination instance |
| `roomId` | `String?` | `null` | (Deprecated) Room ID |

### `AppStatus`

| Value | Code | Description |
|---|---|---|
| `Unknown` | 0 | Unknown |
| `Entitled` | 1 | Entitled, not installed |
| `DownloadQueued` | 2 | Download queued |
| `Downloading` | 3 | Downloading |
| `Installing` | 4 | Installing |
| `Installed` | 5 | Installed, ready |
| `Uninstalling` | 6 | Uninstalling |
| `InstallQueued` | 7 | Install queued |

### `AppInstallResult`

| Value | Code | Description |
|---|---|---|
| `Unknown` | 0 | Unknown |
| `LowStorage` | 1 | Low storage |
| `NetworkError` | 2 | Network error |
| `DuplicateRequest` | 3 | Install running |
| `InstallerError` | 4 | Installer error |
| `UserCancelled` | 5 | User cancelled |
| `AuthorizationError` | 6 | Auth error |
| `Success` | 7 | Succeeded |
| `NoNewBinariesAvailable` | 8 | Up to date |

## Error Handling

All methods throw `ApplicationException` (extends `HzPlatformSdkException`). Wrap in try/catch. Match app-specific codes against `e.code` (e.g., `e.code == ApplicationStatusCode.FailToLaunch.value`).

### Application-Specific Status Codes

| Status Code | Value | Meaning & action |
|---|---|---|
| `MissingLaunchParameters` | 2001 | Params missing/invalid; verify app ID |
| `DeeplinkOptionsError` | 2002 | Deeplink validation failed |
| `CurrentAppBlocked` | 2003 | Current app blocked (policy) |
| `TargetAppBlocked` | 2004 | Target on receiving blocklist |
| `ApplabNotAllowed` | 2005 | AppLab launch blocked by config |
| `TargetAppNotFoundOrInstalled` | 2006 | Target not found/installed |
| `FailToLaunch` | 2007 | Launch failed; verify target installed |
| `GetVersionFailed` | 2009 | Version fetch failed; retry |
| `GetInstalledApplicationsFailed` | 2010 | Installed-apps query failed (package manager error) |
| `PackageNotFound` | 2012 | No active download; call `startAppDownload()` first |
| `CancelAppDownloadFailed` | 2013 | Cancel failed; no active download |
| `UnknownError` | 2014 | Unexpected error; retry |
| `LowStorage` | 2015 | Low storage; free space |
| `InstallTimeout` | 2016 | Install timed out; retry |
| `UserCancelled` | 2017 | User cancelled |
| `DuplicateRequest` | 2018 | Duplicate; wait for in-progress |
| `NetworkError` | 2019 | Network issue; retry |
| `AuthorizationError` | 2020 | Auth or entitlement error, or a downloaded file failed the installer's verification; check sign-in and ownership, then retry |
| `NoNewBinariesAvailable` | 2021 | No new binaries; up to date |
| `InstalledAppSignatureMismatch` | 2022 | Installed copy is signed with a different certificate from the Store build (e.g. a debug-signed sideload); reinstall from the Store |
| `IoError` | 2023 | I/O error; retry |

For common status codes, see [common-setup.md](common-setup.md).

## Important Notes

1. **`installAppUpdateAndRelaunch()` exits the app** -- it exits once install begins, then relaunches with any deeplink options. Save state first.
2. **`startAppDownload()` suspends until the download finishes** -- poll progress from a concurrent coroutine. `checkAppDownloadProgress()` is not a completion signal: with no download in progress it throws status code 2012 (`PackageNotFound`) on older OS builds or returns `AppStatus.Unknown` with zero byte counts on newer ones. Use `startAppDownload()`'s result to detect completion.
3. **OS gating** -- `getVersion()` and `launchOtherApp()` need HzOS v79; download/install APIs need v85. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.
4. **`ApplicationOptions` for deeplinks** -- both `launchOtherApp()` and `installAppUpdateAndRelaunch()` accept optional `ApplicationOptions`; the launched app reads these via the Application Lifecycle API's `LaunchDetails`.
