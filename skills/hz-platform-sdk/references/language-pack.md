# Language Pack API

- **Kotlin Package**: `horizon.platform.languagepack`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-language-packs
- **Minimum OS**: HzOS v85
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:language-pack-kotlin`

## Overview

The Language Pack API is part of the Horizon Platform SDK. It provides two operations for Meta VR Android applications:

1. **`getCurrent()`** -- Retrieve details about the currently installed language pack
2. **`setCurrent(tag)`** -- Set (download and install) a language pack by its BCP47 language tag

Setting a language pack that is not yet installed triggers a download. The SDK provides a companion API (`AssetFile.downloadUpdate()`, HzOS v201) to track download progress.

## Setup

For setup, initialization, and common status codes, see [common-setup.md](common-setup.md).

If you need download progress tracking, also add the Asset File package:

```kotlin
implementation("com.meta.horizon.platform.sdk:asset-file-kotlin:0.2.2")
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

    // Access language pack details
    val languageTag = result.language?.tag          // BCP47 tag, e.g. "en"
    val englishName = result.language?.englishName   // e.g. "English"
    val nativeName = result.language?.nativeName     // e.g. "English"
    val filePath = result.filepath                   // Local file path of the asset
    val assetId = result.assetId                     // Unique asset identifier

} catch (e: LanguagePackException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `AssetDetails` -- an immutable object containing asset metadata and language information.

**Key properties of `AssetDetails`**:
- `assetId: String` -- Unique identifier for the asset (default: `""`)
- `filepath: String` -- Local file path of the downloaded asset (default: `""`)
- `language: LanguagePackInfo?` -- Language metadata (may be `null`)
- `metadata: String?` -- Additional metadata (may be `null`)

**Key properties of `LanguagePackInfo`**:
- `englishName: String` -- Language name in English (e.g., "French")
- `nativeName: String` -- Language name in its native form (e.g., "Francais")
- `tag: String` -- BCP47 language tag (e.g., "fr")

#### Set the Current Language Pack

Use this to download and install a specific language pack by its BCP47 language tag.

```kotlin
import horizon.platform.languagepack.LanguagePack
import horizon.platform.languagepack.LanguagePackException
import horizon.platform.assetfile.models.AssetFileDownloadResult

val languagePack = LanguagePack()

try {
    val result: AssetFileDownloadResult = languagePack.setCurrent("fr")

    // Download initiated successfully
    val assetId = result.assetId    // Use this to track download progress
    val filePath = result.filepath  // File path where the asset will be stored

} catch (e: LanguagePackException) {
    // Handle error -- see Error Handling section
}
```

**Parameter**: `tag: String` -- A BCP47 language tag (e.g., `"en"`, `"fr"`, `"de"`, `"es"`, `"ja"`)
**Return type**: `AssetFileDownloadResult` -- contains the asset ID and file path for the initiated download

**Key properties of `AssetFileDownloadResult`**:
- `assetId: String` -- Unique identifier for the downloading asset (default: `""`)
- `filepath: String` -- Local file path where the asset will be stored (default: `""`)

#### Track Download Progress (Optional)

After calling `setCurrent()`, you can track the download progress using the Asset File API. `downloadUpdate()` only delivers events sent after collection starts and never completes, so bound the wait with `withTimeoutOrNull`. `completed` means downloaded, not installed: after a completion or a timeout, poll `statusById()` with a deadline until `downloadStatus` is `"installed"`. `setCurrent()` on an installed pack starts no download, so check that first.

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
        // Progress only: bound the wait, since the Flow never completes
        withTimeoutOrNull(5 * 60 * 1000L) {
            // downloadUpdate() emits updates for every asset download; keep only the asset ID from setCurrent()
            assetFile.downloadUpdate()
                .filter { it.assetId == assetId }
                .catch { e -> /* AssetFileException; log it */ }
                .firstOrNull { update: AssetFileDownloadUpdate ->
                    // bytesTotal is ULong, bytesTransferred is Long
                    val progressPercent =
                        if (update.bytesTotal > 0u) (update.bytesTransferred * 100 / update.bytesTotal.toLong()).toInt() else 0
                    // show progressPercent
                    update.completed
                }
        }
    }
    // completed means downloaded, not installed: after a completion or a timeout, poll under a deadline
    val installed = withTimeoutOrNull(30_000L) {
        while (assetFile.statusById(assetId).downloadStatus != "installed") delay(1000)
        true
    } ?: false
} catch (e: AssetFileException) {
    // Handle error
}
```

**Return type** of `downloadUpdate()`: `Flow<AssetFileDownloadUpdate>` -- a Kotlin Flow that emits download progress updates. Collection throws `AssetFileException` on an error message; an uncaught throw in `viewModelScope`/`lifecycleScope` crashes the app, so add `.catch { }` before the terminal operator (`collect`, `firstOrNull`).

**Key properties of `AssetFileDownloadUpdate`**:
- `assetId: String` -- ID of the asset this update belongs to
- `bytesTransferred: Long` -- Number of bytes downloaded so far
- `bytesTotal: ULong` -- Total number of bytes to download
- `completed: Boolean` -- Whether the download has finished (downloaded, not necessarily installed)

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
| `assetId` | `String` | `""` | ID of the asset this update belongs to |
| `bytesTransferred` | `Long` | `0` | Bytes downloaded so far |
| `bytesTotal` | `ULong` | `0` | Total bytes to download |
| `completed` | `Boolean` | `false` | Whether the download has finished (may not yet be installed) |

## Error Handling

Both `getCurrent()` and `setCurrent()` throw `LanguagePackException` (extends `HzPlatformSdkException`) on failure. Always wrap calls in try/catch.

### Status Codes

For common status codes, see [common-setup.md](common-setup.md).

#### Language Pack-Specific Status Codes

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `NotEntitled` | 2001 | The app is not entitled to access language packs | Verify the app's entitlement and language pack configuration |
| `LanguagePackNotSet` | 2002 | `getCurrent()` was called but no language pack has been set for this app | Call `setCurrent()` to set a language pack |
| `LanguagePackNotFound` | 2003 | The current language pack asset is missing, or no language pack asset exists for the tag passed to `setCurrent()` | Verify the tag matches a language pack configured for this app |
| `InstallationFailedOrInternalError` | 2004 | Starting the language pack download/installation failed, or an internal error occurred | Retry the operation |
| `StoreInstallationOrInvalidRequestError` | 2005 | The app cannot be found, or the request format is invalid | Verify the app is installed from the store and the request parameters are valid |

## Examples

### Example 1: Basic Language Check

Retrieve the current language pack and display its name.

```kotlin
import horizon.platform.languagepack.LanguagePack
import horizon.platform.languagepack.LanguagePackException

suspend fun getCurrentLanguageName(): String {
    val client = LanguagePack()
    return try {
        val result = client.getCurrent()
        result.language?.englishName ?: "Unknown"
    } catch (e: LanguagePackException) {
        "Error: ${e.message}"
    }
}
```

### Example 2: Language Switching with Error Handling

Switch to a new language pack and handle common error cases.

```kotlin
import horizon.platform.languagepack.LanguagePack
import horizon.platform.languagepack.LanguagePackException
import horizon.platform.languagepack.enums.LanguagePackStatusCode

sealed class LanguageSwitchResult {
    data class Success(val assetId: String) : LanguageSwitchResult()
    data class NotEntitled(val message: String) : LanguageSwitchResult()
    data class NotAvailable(val tag: String) : LanguageSwitchResult()
    data class Error(val message: String) : LanguageSwitchResult()
}

suspend fun switchLanguage(tag: String): LanguageSwitchResult {
    val client = LanguagePack()
    return try {
        val result = client.setCurrent(tag)
        LanguageSwitchResult.Success(result.assetId)
    } catch (e: LanguagePackException) {
        when (e.code) {
            LanguagePackStatusCode.NotEntitled.value ->
                LanguageSwitchResult.NotEntitled("App is not entitled to language packs")
            LanguagePackStatusCode.LanguagePackNotFound.value ->
                LanguageSwitchResult.NotAvailable(tag)
            else ->
                LanguageSwitchResult.Error(e.message ?: "Unknown error")
        }
    }
}
```

### Example 3: Repository Pattern with Download Tracking

Wrap the Language Pack and Asset File APIs in a repository for clean architecture.

```kotlin
import horizon.platform.languagepack.LanguagePack
import horizon.platform.assetfile.AssetFile
import horizon.platform.assetfile.AssetFileException
import horizon.platform.assetfile.models.AssetDetails
import horizon.platform.assetfile.models.AssetFileDownloadResult
import horizon.platform.assetfile.models.AssetFileDownloadUpdate
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.catch
import kotlinx.coroutines.flow.filter
import kotlinx.coroutines.withTimeoutOrNull

sealed class LanguagePackResult<out T> {
    data class Success<T>(val data: T) : LanguagePackResult<T>()
    data class Error(val message: String) : LanguagePackResult<Nothing>()
}

class LanguagePackRepository {
    private val languagePack = LanguagePack()
    private val assetFile = AssetFile()

    suspend fun getCurrent(): LanguagePackResult<AssetDetails> {
        return try {
            val result = languagePack.getCurrent()
            LanguagePackResult.Success(result)
        } catch (e: Exception) {
            LanguagePackResult.Error(e.message ?: "Failed to get current language pack")
        }
    }

    suspend fun setCurrent(tag: String): LanguagePackResult<AssetFileDownloadResult> {
        return try {
            val result = languagePack.setCurrent(tag)
            LanguagePackResult.Success(result)
        } catch (e: Exception) {
            LanguagePackResult.Error(e.message ?: "Failed to set language pack")
        }
    }

    suspend fun isInstalled(assetId: String): Boolean =
        try {
            assetFile.statusById(assetId).downloadStatus == "installed"
        } catch (e: AssetFileException) {
            false
        }

    // completed means downloaded, not installed: poll under a deadline after a completion or a timeout
    suspend fun awaitInstalled(assetId: String, timeoutMillis: Long = 30_000L): Boolean =
        withTimeoutOrNull(timeoutMillis) {
            while (!isInstalled(assetId)) delay(1000)
            true
        } ?: false

    // Building a cold Flow throws nothing; errors surface during collection, so catch them in the chain
    fun trackDownload(assetId: String): Flow<AssetFileDownloadUpdate> =
        assetFile.downloadUpdate().filter { it.assetId == assetId }.catch { }
}
```

### Example 4: Full MVVM Integration with ViewModel and Download Progress

```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.firstOrNull
import kotlinx.coroutines.launch
import kotlinx.coroutines.withTimeoutOrNull

data class LanguagePackUiState(
    val currentLanguage: String = "",
    val currentTag: String = "",
    val isLoading: Boolean = false,
    val downloadProgress: Int = -1,  // -1 = no active download, 0-100 = progress
    val error: String? = null,
)

class LanguagePackViewModel(
    private val repository: LanguagePackRepository = LanguagePackRepository()
) : ViewModel() {
    private val _uiState = MutableStateFlow(LanguagePackUiState())
    val uiState: StateFlow<LanguagePackUiState> = _uiState

    fun fetchCurrentLanguage() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, error = null)
            when (val result = repository.getCurrent()) {
                is LanguagePackResult.Success -> {
                    _uiState.value = _uiState.value.copy(
                        currentLanguage = result.data.language?.englishName ?: "Unknown",
                        currentTag = result.data.language?.tag ?: "",
                        isLoading = false,
                    )
                }
                is LanguagePackResult.Error -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        error = result.message,
                    )
                }
            }
        }
    }

    fun setLanguage(tag: String) {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(
                isLoading = true,
                error = null,
                downloadProgress = 0,
            )

            when (val result = repository.setCurrent(tag)) {
                is LanguagePackResult.Success -> {
                    // setCurrent() starts no download for an installed pack, and downloadUpdate() misses events sent before collection starts
                    val id = result.data.assetId
                    if (!repository.isInstalled(id)) {
                        withTimeoutOrNull(5 * 60 * 1000L) {
                            // firstOrNull is null if trackDownload()'s .catch { } ended the Flow on an error
                            repository.trackDownload(id).firstOrNull { update ->
                                val progress = if (update.bytesTotal > 0u) {
                                    (update.bytesTransferred * 100 / update.bytesTotal.toLong()).toInt()
                                } else {
                                    0
                                }
                                _uiState.value = _uiState.value.copy(
                                    downloadProgress = progress,
                                    isLoading = !update.completed,
                                )
                                update.completed
                            }
                        }
                    }
                    val installed = repository.awaitInstalled(id)
                    _uiState.value = _uiState.value.copy(
                        downloadProgress = -1,
                        isLoading = false,
                        error = if (installed) null else "Language pack is not installed yet",
                    )
                    // fetchCurrentLanguage() clears error, so refresh only once the pack is installed
                    if (installed) fetchCurrentLanguage()
                }
                is LanguagePackResult.Error -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        downloadProgress = -1,
                        error = result.message,
                    )
                }
            }
        }
    }
}
```

### Example 5: Handling "No Language Pack Set" Gracefully

When no language pack has been set yet, `getCurrent()` throws status code 2002 (`LanguagePackNotSet`). Handle this to provide a setup flow.

```kotlin
import horizon.platform.languagepack.LanguagePack
import horizon.platform.languagepack.LanguagePackException
import horizon.platform.languagepack.enums.LanguagePackStatusCode

suspend fun getOrSetDefaultLanguage(): String {
    val client = LanguagePack()
    return try {
        val current = client.getCurrent()
        current.language?.tag ?: "en"
    } catch (e: LanguagePackException) {
        if (e.code == LanguagePackStatusCode.LanguagePackNotSet.value) {
            // No language pack set -- install English as default
            try {
                client.setCurrent("en")
                "en"
            } catch (setError: LanguagePackException) {
                throw setError
            }
        } else {
            throw e
        }
    }
}
```

## Important Notes

1. **Requires HzOS v85+** -- both `getCurrent()` and `setCurrent()` require HzOS v85 or later. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.

2. **`setCurrent()` triggers a download unless the pack is already installed** -- for a pack that is not yet installed, `setCurrent()` initiates a file download. The method returns immediately with an `AssetFileDownloadResult`, but the actual download continues in the background. Use `AssetFile.downloadUpdate()` to track progress if needed. For a pack that is already installed it starts no download, so check `AssetFile.statusById()` first.

3. **BCP47 language tags** -- the `tag` parameter for `setCurrent()` must be a valid BCP47 language tag (e.g., `"en"`, `"fr"`, `"de"`, `"ja"`, `"es"`). A tag with no matching language pack asset returns status code 2003 (`LanguagePackNotFound`).

4. **Handle status code 2002 on first use** -- if no language pack has been set for the app, `getCurrent()` throws with status code 2002 (`LanguagePackNotSet`). This is expected on first launch. Call `setCurrent()` to install a language pack before calling `getCurrent()`.

5. **Cross-package dependency for download tracking** -- tracking download progress requires the Asset File SDK (`com.meta.horizon.platform.sdk:asset-file-kotlin`) in addition to the Language Pack SDK, and `AssetFile.downloadUpdate()` and `AssetFile.statusById()` require HzOS v201. `downloadUpdate()` returns a `Flow<AssetFileDownloadUpdate>` that emits progress updates and throws `AssetFileException` out of `collect`; add `.catch { }` before collecting.

6. **No pagination, events, or sessions** -- this is a simple request/response API. Each call is independent and stateless. Download progress tracking is the only stateful interaction, and it uses a separate `AssetFile` client.
