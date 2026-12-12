# Leaderboards API

- **Kotlin Package**: `horizon.platform.leaderboards`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-leaderboards
- **Minimum OS**: HzOS v83
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:leaderboards-kotlin`

## Contents
- [Overview](#overview)
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Important Notes](#important-notes)

## Overview

Operations on `Leaderboards` (typed signatures in [API Usage](#api-usage)):

1. `get()` -- info about a single leaderboard by name
2. `getEntries()` -- entries with filtering (all/friends/by user IDs) + start position
3. `getEntriesAfterRank()` -- a block of entries starting after a specific rank
4. `getEntriesByIds()` -- entries for specific user IDs
5. `writeEntry()` -- write a score entry
6. `writeEntryWithSupplementaryMetric()` -- write a score entry with a supplementary metric for tiebreakers

Leaderboard-integrated apps get Challenges for free.

> For setup, initialization, and common status codes, see [common-setup.md](common-setup.md).

## API Usage

Imports:

```kotlin
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.LeaderboardsException
import horizon.platform.leaderboards.models.Leaderboard
import horizon.platform.leaderboards.models.LeaderboardEntry
import horizon.platform.leaderboards.models.LeaderboardUpdateStatus
import horizon.platform.leaderboards.enums.LeaderboardFilterType
import horizon.platform.leaderboards.enums.LeaderboardStartAt
import horizon.platform.leaderboards.enums.LeaderboardsStatusCode
import horizon.core.android.common.pagination.PageFetchException
import horizon.core.android.common.pagination.ext.initialPage
```

The four read methods are paged: they take a `CoroutineScope` first and return `PagedResults<T>`. `limit` is entries per page (re-sent on every page fetch): bounded reads ("top N", "around me", a `getEntriesAfterRank()` window) take the first page only -- `initialPage()` then `getFetchedPages().flatMap { it.contents }` -- and the `collectAll()` helper from [common-setup.md](common-setup.md#paged-results) walks the whole result. Their fetch failures throw `PageFetchException` (cause = `LeaderboardsException`); the two write methods are suspend functions that throw `LeaderboardsException`. Wrap both in try/catch. Returned-object properties and enum values: see [Data Types](#data-types).

```kotlin
val leaderboards = Leaderboards()

// get(coroutineScope: CoroutineScope, leaderboardName: String): PagedResults<Leaderboard>
val info = leaderboards.get(scope, "my_leaderboard").collectAll()

// getEntries(coroutineScope: CoroutineScope, leaderboardName: String, limit: Int, filter: LeaderboardFilterType, startAt: LeaderboardStartAt): PagedResults<LeaderboardEntry>
// Top 10: first page only
val top = leaderboards.getEntries(scope, "my_leaderboard", 10, LeaderboardFilterType.None, LeaderboardStartAt.Top)
top.initialPage()
val entries = top.getFetchedPages().flatMap { it.contents }

// getEntriesAfterRank(coroutineScope: CoroutineScope, leaderboardName: String, limit: Int, afterRank: ULong): PagedResults<LeaderboardEntry> -- afterRank=50UL starts at rank 51
// Ranks 51-60: first page only
val after = leaderboards.getEntriesAfterRank(scope, "my_leaderboard", 10, 50UL)
after.initialPage()
val block = after.getFetchedPages().flatMap { it.contents }

// getEntriesByIds(coroutineScope: CoroutineScope, leaderboardName: String, limit: Int, startAt: LeaderboardStartAt, userIds: List<String>): PagedResults<LeaderboardEntry>
// Every listed user: collectAll() walks all pages of 10
val byId = leaderboards.getEntriesByIds(scope, "my_leaderboard", 10, LeaderboardStartAt.CenteredOnViewer, listOf("user_id_1", "user_id_2")).collectAll()

// writeEntry(leaderboardName: String, score: Long, extraData: ByteArray?, forceUpdate: Boolean?): LeaderboardUpdateStatus
val w = leaderboards.writeEntry("my_leaderboard", 1500L, null, null)

// writeEntryWithSupplementaryMetric(leaderboardName: String, score: Long, supplementaryMetric: Long, extraData: ByteArray?, forceUpdate: Boolean?): LeaderboardUpdateStatus
val ws = leaderboards.writeEntryWithSupplementaryMetric("my_leaderboard", 1500L, 300L, null, null)

// A paged read fails with PageFetchException; the package code is on its cause.
try {
    // Around me: first page only
    leaderboards.getEntries(scope, "my_leaderboard", 10, LeaderboardFilterType.None, LeaderboardStartAt.CenteredOnViewer).initialPage()
} catch (e: PageFetchException) {
    val cause = e.cause as? LeaderboardsException
    val code = cause?.code
    // HzOS v85 and earlier return 1005 for every Graph error; subcode 1891111 marks not ranked
    val notRankedOnV85 = code == LeaderboardsStatusCode.ProviderGraphApiError.value &&
        cause?.additionalProperties?.get("error_subcode") == 1891111
    if (code == 2002 || code == LeaderboardsStatusCode.UserNotRanked.value || notRankedOnV85) { /* not ranked yet */ }
}
```

## Data Types

### `Leaderboard` (from `get()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `apiName` | `String` | `""` | Unique API name that identifies this leaderboard |
| `destination` | `Destination?` | `null` | Optional deep link destination for the leaderboard |
| `id` | `String` | `""` | Generated GUID for this leaderboard |

### `LeaderboardEntry` (from `getEntries()`, `getEntriesAfterRank()`, `getEntriesByIds()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `displayScore` | `String?` | `null` | Formatted score string for display |
| `extraData` | `ByteArray?` | `null` | 2KB custom data field (e.g., game replay) |
| `id` | `String?` | `null` | Unique identifier for this leaderboard entry |
| `rank` | `Int` | `0` | Rank position in the leaderboard |
| `score` | `Long` | `0` | Raw score value |
| `supplementaryMetric` | `SupplementaryMetric?` | `null` | Supplemental tiebreaker data |
| `timestamp` | `LocalDateTime` | -- | Timestamp when the entry was created |
| `user` | `User` | -- | The user who made this entry (`user.displayName` nullable, `user.id` = ID) |

### `LeaderboardUpdateStatus` (from `writeEntry()`, `writeEntryWithSupplementaryMetric()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `didUpdate` | `Boolean` | `false` | Whether the leaderboard was updated |
| `updatedChallengeIds` | `List<String>?` | `null` | Challenge IDs that were updated as a result |

### `SupplementaryMetric` (nested in `LeaderboardEntry`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `id` | `String` | `""` | ID of the leaderboard this metric belongs to |
| `metric` | `Long` | `0` | The tiebreaker metric value |

### `LeaderboardFilterType` Enum

| Value | Integer | Description |
|-------|---------|-------------|
| `None` | 0 | No filter; returns all entries |
| `Friends` | 1 | Filter to bidirectional followers only |
| `Unknown` | 2 | Unknown filter type |
| `UserIds` | 3 | Filter to specific user IDs |

### `LeaderboardStartAt` Enum

| Value | Integer | Description |
|-------|---------|-------------|
| `Top` | 0 | Start at the top of the leaderboard |
| `CenteredOnViewer` | 1 | Center on the current user's position |
| `CenteredOnViewerOrTop` | 2 | Center on the current user, or top if user is not ranked |
| `Unknown` | 3 | Unknown start position |

## Error Handling

`LeaderboardsException` extends `HzPlatformSdkException`; read the status code from `e.code` (on a paged read, from `(e.cause as? LeaderboardsException)?.code` inside `catch (e: PageFetchException)`). For common status codes, see [common-setup.md](common-setup.md).

#### Leaderboards-Specific Status Codes

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `InvalidRequest` | 100 | The API received an invalid or unsupported request | Verify the leaderboard name and arguments |
| `UserNotRanked` | 12074 | The current user does not have a rank on the leaderboard | Use `CenteredOnViewerOrTop` to fall back to top, or submit a score first |
| `LeaderboardNotConfigured` | 12075 | The leaderboard has not been configured for this application | Configure the leaderboard in the developer dashboard |

HzOS v202 and later return codes that SDK 0.2.2 has no constants for: 2002 for user not ranked, 2003 for leaderboard not configured and 2001 for an invalid user ID (v200 and v201 return the raw Graph codes 12074, 12075 and 100); through v205, `getEntriesByIds()` still returns 12074 and 12075, and `getEntriesAfterRank()` still returns 12075. Check both values, e.g. `code == 2002 || code == LeaderboardsStatusCode.UserNotRanked.value`. From v210 a read past the query-depth limit fails with 2005 (12127 before); start closer to the top or read by user ID. HzOS v85 and earlier return 1005 (`ProviderGraphApiError`) for all of them; the Graph `error_subcode`, which every build carries, still identifies user not ranked (1891111) and an invalid user ID (1891272), e.g. `(e.cause as? LeaderboardsException)?.additionalProperties?.get("error_subcode") == 1891111` on the `PageFetchException` a paged read throws. Leaderboard not configured carries no subcode, so on v85 and earlier it is a bare 1005 that cannot be told apart from other Graph errors.

## Important Notes

1. **OS** -- requires HzOS v83+; a call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.
2. **Names are API names** -- `leaderboardName` must match the case-sensitive API name in the Developer Dashboard, not the display name.
3. **Best score by default** -- `writeEntry()` updates only if the score beats the user's best, unless `forceUpdate = true`.
4. **Supplementary metrics** -- tiebreakers via `writeEntryWithSupplementaryMetric()`; returned in `LeaderboardEntry.supplementaryMetric`.
5. **`getEntriesByIds()` auto-includes viewer** -- when `startAt` is `CenteredOnViewer`/`CenteredOnViewerOrTop`, the current user's ID is added even if absent from `userIds`.
6. **Challenges** -- automatic for leaderboard-integrated apps; `writeEntry()` / `writeEntryWithSupplementaryMetric()` return `updatedChallengeIds` for affected challenges.
7. **Paged reads, no event streams** -- the read methods return `PagedResults`; `limit` is entries per page, so bounded reads take the first page and `collectAll()` walks the whole result. Use `getEntriesAfterRank()` to start a read at a specific rank.
