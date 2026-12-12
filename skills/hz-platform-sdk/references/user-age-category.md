# User Age Category API

| Field | Value |
|-------|-------|
| **Kotlin Package** | `horizon.platform.useragecategory` |
| **Documentation** | https://developers.meta.com/vr/documentation/android-apps/ps-get-age-category-api |
| **Minimum OS** | HzOS v81 |
| **Maven Coordinate** | `com.meta.horizon.platform.sdk:user-age-category-kotlin` |

> For setup, initialization, and client instantiation, see [common-setup.md](common-setup.md).

## Overview

The User Age Category API provides one operation for Meta VR Android applications:

- **`get()`** -- Retrieve the current user's age category from their Meta account

`UserAgeCategory` has no public `report()`; do not call it.

## API Usage

### Retrieve the User's Age Category

```kotlin
import horizon.platform.useragecategory.UserAgeCategory
import horizon.platform.useragecategory.UserAgeCategoryException
import horizon.platform.useragecategory.enums.AccountAgeCategory
import horizon.platform.useragecategory.models.UserAccountAgeCategory

val userAgeCategory = UserAgeCategory()

try {
    val result: UserAccountAgeCategory = userAgeCategory.get()

    when (result.ageCategory) {
        AccountAgeCategory.Ch -> {
            // Child: ages 10-12 (or applicable age in user's region)
        }
        AccountAgeCategory.Tn -> {
            // Teen: ages 13-17 (or applicable age in user's region)
        }
        AccountAgeCategory.Ad -> {
            // Adult: ages 18+ (or applicable age in user's region)
        }
        AccountAgeCategory.Unknown -> {
            // Age category could not be determined
            // Treat conservatively -- apply the most restrictive content policy
        }
    }
} catch (e: UserAgeCategoryException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `UserAccountAgeCategory` -- an immutable object with:
- `ageCategory: AccountAgeCategory` -- defaults to `AccountAgeCategory.Unknown`

**Available since**: SDK v0.1.3 (HzOS v81)

## Data Types

### `AccountAgeCategory` Enum (returned by `get()`)

Three-tier classification from Meta's account data:

| Value | Code | Age Range | Description |
|-------|------|-----------|-------------|
| `Unknown` | 0 | N/A | Age category could not be determined |
| `Ch` | 1 | 10-12 | Child (or applicable age in user's region) |
| `Tn` | 2 | 13-17 | Teenager (or applicable age in user's region) |
| `Ad` | 3 | 18+ | Adult (or applicable age in user's region) |

### `UserAccountAgeCategory` Model

Immutable model returned by `get()`:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `ageCategory` | `AccountAgeCategory` | `AccountAgeCategory.Unknown` | The user's age category |

## Error Handling

`get()` throws `UserAgeCategoryException` (extends `HzPlatformSdkException`) on failure. Always wrap calls in try/catch.

SDK 0.2.2's `UserAgeCategoryStatusCode` holds only the common codes ([common-setup.md](common-setup.md)). Without the User Age Group approval in Data Use Checkup, `get()` fails. The status code is not specific to the missing approval and varies by OS build (2001 on HzOS v203 and later, raw Graph code 10 on v200 through v202, and 1005 (`ProviderGraphApiError`) on v85 and earlier), so don't branch on it; check the app's Data Use Checkup approvals instead.

## Examples

### Example 1: Basic Age-Gating

Retrieve the user's age category and restrict content accordingly.

```kotlin
import horizon.platform.useragecategory.UserAgeCategory
import horizon.platform.useragecategory.UserAgeCategoryException
import horizon.platform.useragecategory.enums.AccountAgeCategory

suspend fun shouldShowMatureContent(): Boolean {
    val client = UserAgeCategory()
    return try {
        val result = client.get()
        result.ageCategory == AccountAgeCategory.Ad
    } catch (e: UserAgeCategoryException) {
        // On error, default to restricting content
        false
    }
}
```

### Example 2: Repository Pattern with Sealed Result

Wrap the API in a repository for clean architecture.

```kotlin
import horizon.platform.useragecategory.UserAgeCategory
import horizon.platform.useragecategory.enums.AccountAgeCategory

sealed class AgeCategoryResult {
    data class Success(val data: String) : AgeCategoryResult()
    data class Error(val message: String) : AgeCategoryResult()
}

class UserAgeCategoryRepository {
    private val client = UserAgeCategory()

    suspend fun get(): AgeCategoryResult {
        return try {
            val result = client.get()
            val label = when (result.ageCategory) {
                AccountAgeCategory.Ch -> "Child"
                AccountAgeCategory.Tn -> "Teenager"
                AccountAgeCategory.Ad -> "Adult"
                AccountAgeCategory.Unknown -> "Unknown"
            }
            AgeCategoryResult.Success(label)
        } catch (e: Exception) {
            AgeCategoryResult.Error(e.message ?: "Unknown error")
        }
    }
}
```

### Example 3: Full MVVM Integration with ViewModel

```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

data class AgeCategoryUiState(
    val ageCategory: String = "",
    val isLoading: Boolean = false,
    val error: String? = null,
)

class AgeCategoryViewModel(
    private val repository: UserAgeCategoryRepository = UserAgeCategoryRepository()
) : ViewModel() {
    private val _uiState = MutableStateFlow(AgeCategoryUiState())
    val uiState: StateFlow<AgeCategoryUiState> = _uiState

    fun fetchAgeCategory() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, error = null)
            when (val result = repository.get()) {
                is AgeCategoryResult.Success -> {
                    _uiState.value = _uiState.value.copy(
                        ageCategory = result.data,
                        isLoading = false,
                    )
                }
                is AgeCategoryResult.Error -> {
                    _uiState.value = _uiState.value.copy(
                        isLoading = false,
                        error = result.message,
                    )
                }
            }
        }
    }
}
```

## Important Notes

1. **Age ranges are region-dependent** -- the exact age boundaries for Child, Teen, and Adult may vary based on the user's region. Do not hardcode specific age thresholds in your app logic.

2. **Handle `Unknown` conservatively** -- if `get()` returns `AccountAgeCategory.Unknown`, apply the most restrictive content policy appropriate for your app.

3. **No pagination, events, or sessions** -- this is a simple request/response API. Each call is independent and stateless.

4. **Data Use Checkup (DUC)** -- `get()` throws `UserAgeCategoryException` without the User Age Group grant (codes under Error Handling). Request it at `https://developers.meta.com/horizon/manage/applications/<APP_ID>/data-use-checkup/`. See [Complete data use checkup](https://developers.meta.com/vr/resources/publish-data-use/) for the review process.
