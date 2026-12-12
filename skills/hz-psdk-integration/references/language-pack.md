# Language Pack API

- **Kotlin Package**: `horizon.platform.languagepack`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-language-packs
- **Minimum OS**: HzOS v85
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:language-pack-kotlin`

- [Overview](#overview)
- [Setup](#setup)
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Important Notes](#important-notes)

## Overview

The Language Pack API provides two operations for Meta VR Android apps:

1. **`getCurrent()`** -- Retrieve details about the currently installed language pack
2. **`setCurrent(tag)`** -- Set (download and install) a language pack by its BCP47 language tag

Setting a language pack that is not yet installed triggers a download. The SDK provides a companion API (`AssetFile.downloadUpdate()`, HzOS v201) to track download progress in real time.

## Setup

For setup, initialization, and common status codes, see [common-setup.md](common-setup.md).

If you need download progress tracking, also add the Asset File package:

```kotlin
implementation("com.meta.horizon.platform.sdk:asset-file-kotlin:<version>")
```

## API Usage

#### Retrieve the Current Language Pack

```kotlin
import horizon.platform.languagepack.LanguagePack
import horizon.platform.languagepack.LanguagePackException
import horizon.platform.assetfile.models.AssetDetails

val languagePack = LanguagePack()

try {
    val result: AssetDetails = languagePack.getCurrent()

    val languageTag = result.language?.tag          // BCP47 tag, e.g. "en"
    val englishName = result.language?.englishName  // e.g. "English"
    val nativeName = result.language?.nativeName    // e.g. "English"
    val filePath = result.filepath                  // Local file path
    val assetId = result.assetId                    // Unique asset identifier
} catch (e: LanguagePackException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `AssetDetails` -- an immutable object containing asset metadata and language information.

#### Set the Current Language Pack

Download and install a specific language pack by its BCP47 language tag.

```kotlin
import horizon.platform.languagepack.LanguagePack
import horizon.platform.languagepack.LanguagePackException
import horizon.platform.assetfile.models.AssetFileDownloadResult

val languagePack = LanguagePack()

try {
    val result: AssetFileDownloadResult = languagePack.setCurrent("fr")

    val assetId = result.assetId    // Use this to track download progress
    val filePath = result.filepath  // File path where the asset will be stored
} catch (e: LanguagePackException) {
    // Handle error -- see Error Handling section
}
```

**Parameter**: `tag: String` -- A BCP47 language tag (e.g., `"en"`, `"fr"`, `"de"`, `"es"`, `"ja"`)
**Return type**: `AssetFileDownloadResult` -- contains the asset ID and file path for the initiated download

#### Track Download Progress (Optional)

After calling `setCurrent()`, track the download progress using the Asset File API. The Flow throws `AssetFileException` out of `collect`; `.catch { }` keeps an error from crashing the collecting scope. `downloadUpdate()` only delivers events sent after collection starts and never completes, so bound the progress wait with `withTimeoutOrNull`. `completed` means downloaded, not installed: after a seen completion or a timeout, poll `statusById(assetId)` under a deadline until `downloadStatus` is `"installed"`. `setCurrent()` on an installed pack starts no download, so check that first.

```kotlin
import horizon.platform.assetfile.AssetFile
import horizon.platform.assetfile.AssetFileException
import horizon.platform.assetfile.models.AssetFileDownloadUpdate
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.flow.firstOrNull
import kotlinx.coroutines.withTimeoutOrNull

val assetFile = AssetFile()

try {
    // setCurrent() starts no download for an installed pack, and downloadUpdate() misses events sent before collection starts
    if (assetFile.statusById(assetId).downloadStatus != "installed") {
        // Progress only: this wait ends at the first completed update or the timeout
        withTimeoutOrNull(5 * 60 * 1000L) {
            // downloadUpdate() takes no argument and emits for all downloads; keep the asset ID from setCurrent()
            assetFile.downloadUpdate()
                .filter { it.assetId == assetId }
                .catch { e -> /* AssetFileException; log it */ }
                .firstOrNull { update: AssetFileDownloadUpdate ->
                    val progressPercent =
                        if (update.bytesTotal > 0u) (update.bytesTransferred * 100 / update.bytesTotal.toLong()).toInt() else 0
                    // show progressPercent
                    update.completed
                }
        }
    }
    // completed means downloaded, not installed: after a completion or a timeout, poll for install under a deadline
    val installed = withTimeoutOrNull(30_000L) {
        while (assetFile.statusById(assetId).downloadStatus != "installed") delay(1000)
        true
    } ?: false
} catch (e: AssetFileException) {
    // Handle error
}
```

**Return type**: `Flow<AssetFileDownloadUpdate>` -- a Kotlin Flow that emits download progress updates

## Data Types

### `AssetDetails` Model (returned by `getCurrent()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `assetId` | `String` | `""` | Unique identifier for the asset |
| `filepath` | `String` | `""` | Local file path of the downloaded asset |
| `language` | `LanguagePackInfo?` | `null` | Language metadata (name, tag) |
| `metadata` | `String?` | `null` | Additional metadata |

### `LanguagePackInfo` Model (nested in `AssetDetails`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `englishName` | `String` | `""` | Language name in English (e.g., "French") |
| `nativeName` | `String` | `""` | Language name in native form (e.g., "Francais") |
| `tag` | `String` | `""` | BCP47 language tag (e.g., "fr") |

### `AssetFileDownloadResult` Model (returned by `setCurrent()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `assetId` | `String` | `""` | Unique identifier for the downloading asset |
| `filepath` | `String` | `""` | Local file path where asset will be stored |

### `AssetFileDownloadUpdate` Model (emitted by download tracking Flow)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `assetId` | `String` | `""` | Asset this update is for; filter on it |
| `bytesTransferred` | `Long` | `0` | Bytes downloaded so far |
| `bytesTotal` | `ULong` | `0` | Total bytes to download |
| `completed` | `Boolean` | `false` | Whether the download has finished |

## Error Handling

Both `getCurrent()` and `setCurrent()` throw `LanguagePackException` (extends `HzPlatformSdkException`) on failure. Always wrap calls in try/catch. Compare `e.code` with `LanguagePackStatusCode.<Name>.value` (`horizon.platform.languagepack.enums.LanguagePackStatusCode`), or with the number for a code SDK 0.2.2 has no constant for.

For common status codes, see [common-setup.md](common-setup.md).

#### Language Pack-Specific Status Codes

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `NotEntitled` | 2001 | The app is not entitled to access language packs | Verify the app's entitlement |
| `LanguagePackNotSet` | 2002 | `getCurrent()` was called but no language pack has been set for this app | Call `setCurrent()` to set a language pack |
| `LanguagePackNotFound` | 2003 | No language pack asset exists for the current or requested language tag | Verify the tag matches a language pack uploaded for this app |
| `InstallationFailedOrInternalError` | 2004 | Starting the download/installation failed, or an internal error occurred | Retry the operation |
| `StoreInstallationOrInvalidRequestError` | 2005 | The app cannot be found, or the request format is invalid | Verify the app is installed from the store and the request parameters are valid |

## Important Notes

1. **Requires HzOS v85+** -- both `getCurrent()` and `setCurrent()` require HzOS v85 or later. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.

2. **`setCurrent()` triggers a download unless the pack is already installed** -- it returns immediately with an `AssetFileDownloadResult`; the download continues in the background. Use `AssetFile.downloadUpdate()` to track progress, bounded with `withTimeoutOrNull`, then poll `statusById(assetId)` with a deadline until `downloadStatus` is `"installed"`.

3. **BCP47 language tags** -- the `tag` parameter for `setCurrent()` must be a BCP47 language tag. A tag with no matching language pack asset returns status code 2003 (`LanguagePackNotFound`).

4. **Handle status code 2002 on first use** -- if no language pack has been set, `getCurrent()` throws with 2002 (`LanguagePackNotSet`), expected on first launch. Call `setCurrent()` first.

5. **Cross-package dependency for download tracking** -- requires the Asset File SDK (`com.meta.horizon.platform.sdk:asset-file-kotlin`) in addition to the Language Pack SDK. `AssetFile.downloadUpdate()` (returns a `Flow<AssetFileDownloadUpdate>`) and `AssetFile.statusById()` require HzOS v201+, later than this package's v85.
