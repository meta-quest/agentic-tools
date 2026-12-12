# User Age Category API

| Field | Value |
|-------|-------|
| **Kotlin Package** | `horizon.platform.useragecategory` |
| **Documentation** | https://developers.meta.com/vr/documentation/android-apps/ps-get-age-category-api |
| **Minimum OS** | HzOS v81 |
| **Maven Coordinate** | `com.meta.horizon.platform.sdk:user-age-category-kotlin` |

> For setup, initialization, and client instantiation, see [common-setup.md](common-setup.md).

## Contents
- [Overview](#overview)
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Examples](#examples)
- [Important Notes](#important-notes)

## Overview

One operation:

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
        AccountAgeCategory.Ch -> { /* Child: ages 10-12 (or applicable age in region) */ }
        AccountAgeCategory.Tn -> { /* Teen: ages 13-17 (or applicable age in region) */ }
        AccountAgeCategory.Ad -> { /* Adult: ages 18+ (or applicable age in region) */ }
        AccountAgeCategory.Unknown -> {
            // Could not be determined -- treat conservatively (most restrictive policy)
        }
    }
} catch (e: UserAgeCategoryException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `UserAccountAgeCategory` -- immutable, with `ageCategory: AccountAgeCategory` (defaults to `AccountAgeCategory.Unknown`).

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

SDK 0.2.2's `UserAgeCategoryStatusCode` holds only the common codes ([common-setup.md](common-setup.md)). Without the User Age Group approval in Data Use Checkup ([data-use-checkup.md](data-use-checkup.md)), `get()` fails. The status code is not specific to the missing approval and varies by OS build (2001 on HzOS v203 and later, raw Graph code 10 on v200 through v202, and 1005 (`ProviderGraphApiError`) on v85 and earlier), so don't branch on it; check the app's Data Use Checkup approvals instead.

## Examples

### Example 1: Basic Age-Gating

```kotlin
import horizon.platform.useragecategory.UserAgeCategory
import horizon.platform.useragecategory.UserAgeCategoryException
import horizon.platform.useragecategory.enums.AccountAgeCategory

suspend fun shouldShowMatureContent(): Boolean {
    val client = UserAgeCategory()
    return try {
        client.get().ageCategory == AccountAgeCategory.Ad
    } catch (e: UserAgeCategoryException) {
        false  // On error, default to restricting content
    }
}
```

## Important Notes

1. **Age ranges are region-dependent** -- exact age boundaries for Child, Teen, and Adult may vary by region. Do not hardcode age thresholds in app logic.

2. **Handle `Unknown` conservatively** -- if `get()` returns `AccountAgeCategory.Unknown`, apply the most restrictive content policy appropriate for your app.
