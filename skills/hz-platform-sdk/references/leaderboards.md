# Leaderboards API

- **Kotlin Package**: `horizon.platform.leaderboards`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-leaderboards
- **Minimum OS**: HzOS v83
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:leaderboards-kotlin`

## Overview

The Leaderboards API is part of the Horizon Platform SDK. It provides six operations for Meta VR Android applications:

1. **`get(coroutineScope, leaderboardName)`** -- Retrieve detailed information about a single leaderboard by name
2. **`getEntries(coroutineScope, leaderboardName, limit, filter, startAt)`** -- Retrieve leaderboard entries with filtering (all, friends, or by user IDs) and starting position options
3. **`getEntriesAfterRank(coroutineScope, leaderboardName, limit, afterRank)`** -- Retrieve a block of leaderboard entries starting after a specific rank
4. **`getEntriesByIds(coroutineScope, leaderboardName, limit, startAt, userIds)`** -- Retrieve leaderboard entries for specific user IDs
5. **`writeEntry(leaderboardName, score, extraData, forceUpdate)`** -- Write a score entry to a leaderboard
6. **`writeEntryWithSupplementaryMetric(leaderboardName, score, supplementaryMetric, extraData, forceUpdate)`** -- Write a score entry with a supplementary metric for tiebreaker scenarios

The four read operations return `PagedResults<T>`; `limit` is the number of entries per page. Read the first page with `initialPage()` and `getFetchedPages()`, or every page with `collectAll()`. A failed page fetch throws `PageFetchException` whose `cause` is the `LeaderboardsException`. The two write operations are plain `suspend` calls that throw `LeaderboardsException`.

Leaderboard-integrated apps get Challenges for free.

## Setup

For setup, initialization, common status codes, and the `collectAll()` paging helper, see [common-setup.md](common-setup.md).

## API Usage

#### Retrieve Leaderboard Information

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.models.Leaderboard
import kotlinx.coroutines.CoroutineScope

val leaderboards = Leaderboards()

suspend fun logLeaderboard(scope: CoroutineScope) {
  try {
    // collectAll() is the paging helper from common-setup.md
    val result: List<Leaderboard> = leaderboards.get(scope, "my_leaderboard").collectAll()

    for (leaderboard in result) {
        val apiName = leaderboard.apiName        // Unique API name string
        val id = leaderboard.id                   // Generated GUID
        val destination = leaderboard.destination // Optional deep link destination
    }

  } catch (e: PageFetchException) {
    // e.cause is the LeaderboardsException -- see Error Handling section
  }
}
```

**Parameters**:
- `coroutineScope: CoroutineScope` -- the scope the page fetches run in
- `leaderboardName: String` -- the API name of the leaderboard to retrieve

**Return type**: `PagedResults<Leaderboard>` -- the Leaderboard objects matching the name

#### Retrieve Leaderboard Entries

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.core.android.common.pagination.ext.initialPage
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.enums.LeaderboardFilterType
import horizon.platform.leaderboards.enums.LeaderboardStartAt
import horizon.platform.leaderboards.models.LeaderboardEntry
import kotlinx.coroutines.CoroutineScope

val leaderboards = Leaderboards()

suspend fun logTopEntries(scope: CoroutineScope) {
  try {
    val results = leaderboards.getEntries(
        scope,                           // coroutine scope for page fetches
        "my_leaderboard",               // leaderboard name
        10,                              // limit (entries per page)
        LeaderboardFilterType.None,      // filter (None, Friends, or UserIds)
        LeaderboardStartAt.Top,          // start position
    )
    // First page only (up to 10 entries); use collectAll() to read every page
    results.initialPage()
    val entries: List<LeaderboardEntry> = results.getFetchedPages().flatMap { it.contents }

    for (entry in entries) {
        val rank = entry.rank                              // Position in leaderboard
        val score = entry.score                            // Raw score value
        val displayScore = entry.displayScore              // Formatted score string (nullable)
        val userName = entry.user.displayName               // User's display name (nullable)
        val userId = entry.user.id                          // User's unique ID
        val timestamp = entry.timestamp                     // When the entry was created
        val extraData = entry.extraData                     // Custom data (nullable ByteArray)
        val suppMetric = entry.supplementaryMetric?.metric  // Tiebreaker metric (nullable)
    }

  } catch (e: PageFetchException) {
    // e.cause is the LeaderboardsException -- see Error Handling section
  }
}
```

**Parameters**:
- `coroutineScope: CoroutineScope` -- the scope the page fetches run in
- `leaderboardName: String` -- the API name of the leaderboard
- `limit: Int` -- maximum number of entries per page
- `filter: LeaderboardFilterType` -- filter type (`None`, `Friends`, `UserIds`, `Unknown`)
- `startAt: LeaderboardStartAt` -- starting position (`Top`, `CenteredOnViewer`, `CenteredOnViewerOrTop`, `Unknown`)

**Return type**: `PagedResults<LeaderboardEntry>` -- the matching leaderboard entries

#### Retrieve Entries After a Specific Rank

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.core.android.common.pagination.ext.initialPage
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.models.LeaderboardEntry
import kotlinx.coroutines.CoroutineScope

val leaderboards = Leaderboards()

suspend fun logEntriesAfterRank50(scope: CoroutineScope) {
  try {
    // First page of 10 entries starting after rank 50 (ranks 51-60)
    val results = leaderboards.getEntriesAfterRank(
        scope,             // coroutine scope for page fetches
        "my_leaderboard",  // leaderboard name
        10,                // limit (entries per page)
        50UL,              // after rank (ULong)
    )
    results.initialPage()
    val entries: List<LeaderboardEntry> = results.getFetchedPages().flatMap { it.contents }

    for (entry in entries) {
        println("Rank ${entry.rank}: ${entry.user.displayName} - ${entry.score}")
    }

  } catch (e: PageFetchException) {
    // e.cause is the LeaderboardsException -- see Error Handling section
  }
}
```

**Parameters**:
- `coroutineScope: CoroutineScope` -- the scope the page fetches run in
- `leaderboardName: String` -- the API name of the leaderboard
- `limit: Int` -- maximum number of entries per page
- `afterRank: ULong` -- the rank after which to start (e.g., 10 returns entries starting at rank 11)

**Return type**: `PagedResults<LeaderboardEntry>` -- the entries after `afterRank`

#### Retrieve Entries by User IDs

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.enums.LeaderboardStartAt
import horizon.platform.leaderboards.models.LeaderboardEntry
import kotlinx.coroutines.CoroutineScope

val leaderboards = Leaderboards()

suspend fun logEntriesForUsers(scope: CoroutineScope) {
  try {
    val userIds = listOf("user_id_1", "user_id_2", "user_id_3")

    val entries: List<LeaderboardEntry> = leaderboards.getEntriesByIds(
        scope,                                      // coroutine scope for page fetches
        "my_leaderboard",                          // leaderboard name
        10,                                         // limit (entries per page)
        LeaderboardStartAt.CenteredOnViewer,        // start position
        userIds,                                    // user IDs to look up
    ).collectAll()

    for (entry in entries) {
        println("${entry.user.displayName}: Rank ${entry.rank}, Score ${entry.score}")
    }

  } catch (e: PageFetchException) {
    // e.cause is the LeaderboardsException -- see Error Handling section
  }
}
```

**Parameters**:
- `coroutineScope: CoroutineScope` -- the scope the page fetches run in
- `leaderboardName: String` -- the API name of the leaderboard
- `limit: Int` -- maximum number of entries per page
- `startAt: LeaderboardStartAt` -- starting position; if `CenteredOnViewer` or `CenteredOnViewerOrTop`, the current user's ID is automatically included
- `userIds: List<String>` -- list of user IDs to retrieve entries for

**Return type**: `PagedResults<LeaderboardEntry>` -- the entries for the given users

#### Write a Leaderboard Entry

```kotlin
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.LeaderboardsException
import horizon.platform.leaderboards.models.LeaderboardUpdateStatus

val leaderboards = Leaderboards()

try {
    val result: LeaderboardUpdateStatus = leaderboards.writeEntry(
        "my_leaderboard",  // leaderboard name
        1500L,             // score
        null,              // extra data (optional ByteArray)
        null,              // force update (optional Boolean)
    )

    val didUpdate = result.didUpdate                     // Whether the leaderboard was updated
    val challengeIds = result.updatedChallengeIds        // Updated challenge IDs (nullable)

} catch (e: LeaderboardsException) {
    // Handle error -- see Error Handling section
}
```

**Parameters**:
- `leaderboardName: String` -- the API name of the leaderboard
- `score: Long` -- the score to write
- `extraData: ByteArray?` -- optional 2KB custom data (e.g., game replay data)
- `forceUpdate: Boolean?` -- if `true`, always updates even if not the user's best score

**Return type**: `LeaderboardUpdateStatus` -- contains update status and affected challenge IDs

#### Write an Entry with Supplementary Metric

```kotlin
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.LeaderboardsException
import horizon.platform.leaderboards.models.LeaderboardUpdateStatus

val leaderboards = Leaderboards()

try {
    val result: LeaderboardUpdateStatus = leaderboards.writeEntryWithSupplementaryMetric(
        "my_leaderboard",  // leaderboard name
        1500L,             // score
        300L,              // supplementary metric (for tiebreakers)
        null,              // extra data (optional ByteArray)
        null,              // force update (optional Boolean)
    )

    if (result.didUpdate) {
        println("Score submitted successfully!")
    }

} catch (e: LeaderboardsException) {
    // Handle error -- see Error Handling section
}
```

**Parameters**:
- `leaderboardName: String` -- the API name of the leaderboard
- `score: Long` -- the score to write
- `supplementaryMetric: Long` -- supplemental data for tiebreaker scenarios
- `extraData: ByteArray?` -- optional 2KB custom data
- `forceUpdate: Boolean?` -- if `true`, always updates even if not the user's best score

**Return type**: `LeaderboardUpdateStatus` -- contains update status and affected challenge IDs

## Data Types

### `Leaderboard` Model (returned by `get()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `apiName` | `String` | `""` | Unique API name that identifies this leaderboard |
| `destination` | `Destination?` | `null` | Optional deep link destination for the leaderboard |
| `id` | `String` | `""` | Generated GUID for this leaderboard |

### `LeaderboardEntry` Model (returned by `getEntries()`, `getEntriesAfterRank()`, `getEntriesByIds()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `displayScore` | `String?` | `null` | Formatted score string for display |
| `extraData` | `ByteArray?` | `null` | 2KB custom data field (e.g., game replay) |
| `id` | `String?` | `null` | Unique identifier for this leaderboard entry |
| `rank` | `Int` | `0` | Rank position in the leaderboard |
| `score` | `Long` | `0` | Raw score value |
| `supplementaryMetric` | `SupplementaryMetric?` | `null` | Supplemental tiebreaker data |
| `timestamp` | `LocalDateTime` | -- | Timestamp when the entry was created |
| `user` | `User` | -- | The user who made this entry |

### `LeaderboardUpdateStatus` Model (returned by `writeEntry()`, `writeEntryWithSupplementaryMetric()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `didUpdate` | `Boolean` | `false` | Whether the leaderboard was updated |
| `updatedChallengeIds` | `List<String>?` | `null` | Challenge IDs that were updated as a result |

### `SupplementaryMetric` Model (nested in `LeaderboardEntry`)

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

`writeEntry()` and `writeEntryWithSupplementaryMetric()` throw `LeaderboardsException` (extends `HzPlatformSdkException`) on failure. The paged read methods throw `PageFetchException` with the `LeaderboardsException` as `cause`. Always wrap calls in try/catch.

### Status Codes

For common status codes, see [common-setup.md](common-setup.md).

#### Leaderboards-Specific Status Codes

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `InvalidRequest` | 100 | The request was rejected as invalid (e.g., a bad parameter or user ID) | Verify the leaderboard name, limit, and user IDs |
| `UserNotRanked` | 12074 | The current user does not have a rank on the leaderboard | Use `LeaderboardStartAt.CenteredOnViewerOrTop` to fall back to top, or submit a score first |
| `LeaderboardNotConfigured` | 12075 | The leaderboard has not been configured for this application | Create and configure the leaderboard in the developer dashboard |

HzOS v202 and later return codes that SDK 0.2.2 has no constants for: 2002 for user not ranked, 2003 for leaderboard not configured and 2001 for an invalid user ID (v200 and v201 return the raw Graph codes 12074, 12075 and 100); through v205, `getEntriesByIds()` still returns 12074 and 12075, and `getEntriesAfterRank()` still returns 12075. Check both values, e.g. `code == 2002 || code == LeaderboardsStatusCode.UserNotRanked.value`. From v210 a read past the query-depth limit fails with 2005 (12127 before); start closer to the top or read by user ID. HzOS v85 and earlier return 1005 (`ProviderGraphApiError`) for all of them; the Graph `error_subcode`, which every build carries, still identifies user not ranked (1891111) and an invalid user ID (1891272), e.g. `(e.cause as? LeaderboardsException)?.additionalProperties?.get("error_subcode") == 1891111` on the `PageFetchException` a paged read throws. Leaderboard not configured carries no subcode, so on v85 and earlier it is a bare 1005 that cannot be told apart from other Graph errors.

## Examples

### Example 1: Display Top 10 Leaderboard

Retrieve and display the top 10 entries from a leaderboard.

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.core.android.common.pagination.ext.initialPage
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.enums.LeaderboardFilterType
import horizon.platform.leaderboards.enums.LeaderboardStartAt
import kotlinx.coroutines.CoroutineScope

suspend fun getTopScores(leaderboardName: String, scope: CoroutineScope): List<String> {
    val client = Leaderboards()
    return try {
        val results = client.getEntries(
            scope,
            leaderboardName,
            10,
            LeaderboardFilterType.None,
            LeaderboardStartAt.Top,
        )
        results.initialPage() // first page only: the top 10
        val entries = results.getFetchedPages().flatMap { it.contents }
        entries.map { entry ->
            "#${entry.rank} ${entry.user.displayName ?: "Unknown"}: ${entry.displayScore ?: entry.score.toString()}"
        }
    } catch (e: PageFetchException) {
        listOf("Error loading leaderboard: ${e.message}")
    }
}
```

### Example 2: Submit a Score with Error Handling

Write a score and handle common error cases including unconfigured leaderboards.

```kotlin
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.LeaderboardsException
import horizon.platform.leaderboards.enums.LeaderboardsStatusCode

sealed class ScoreSubmitResult {
    data class Success(val didUpdate: Boolean, val challengeIds: List<String>?) : ScoreSubmitResult()
    data class NotConfigured(val leaderboardName: String) : ScoreSubmitResult()
    data class Error(val message: String) : ScoreSubmitResult()
}

suspend fun submitScore(leaderboardName: String, score: Long, forceUpdate: Boolean = false): ScoreSubmitResult {
    val client = Leaderboards()
    return try {
        val result = client.writeEntry(
            leaderboardName,
            score,
            null,
            if (forceUpdate) true else null,
        )
        ScoreSubmitResult.Success(result.didUpdate, result.updatedChallengeIds)
    } catch (e: LeaderboardsException) {
        when {
            e.code == 2003 || e.code == LeaderboardsStatusCode.LeaderboardNotConfigured.value ->
                ScoreSubmitResult.NotConfigured(leaderboardName)
            else ->
                ScoreSubmitResult.Error(e.message ?: "Unknown error")
        }
    }
}
```

### Example 3: Friends-Only Leaderboard Centered on Viewer

Retrieve friend scores centered around the current user's position.

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.core.android.common.pagination.ext.initialPage
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.LeaderboardsException
import horizon.platform.leaderboards.enums.LeaderboardFilterType
import horizon.platform.leaderboards.enums.LeaderboardStartAt
import horizon.platform.leaderboards.enums.LeaderboardsStatusCode
import horizon.platform.leaderboards.models.LeaderboardEntry
import kotlinx.coroutines.CoroutineScope

suspend fun getFriendScoresAroundMe(leaderboardName: String, scope: CoroutineScope): List<LeaderboardEntry> {
    val client = Leaderboards()

    // First page (up to 20 entries) of the friends leaderboard
    suspend fun firstPage(startAt: LeaderboardStartAt): List<LeaderboardEntry> {
        val results = client.getEntries(scope, leaderboardName, 20, LeaderboardFilterType.Friends, startAt)
        results.initialPage()
        return results.getFetchedPages().flatMap { it.contents }
    }

    return try {
        firstPage(LeaderboardStartAt.CenteredOnViewer)
    } catch (e: PageFetchException) {
        val cause = e.cause as? LeaderboardsException
        val code = cause?.code
        // HzOS v85 and earlier return 1005 for every Graph error; subcode 1891111 marks not ranked
        val notRankedOnV85 = code == LeaderboardsStatusCode.ProviderGraphApiError.value &&
            cause?.additionalProperties?.get("error_subcode") == 1891111
        when {
            code == 2002 || code == LeaderboardsStatusCode.UserNotRanked.value || notRankedOnV85 -> {
                // User not ranked -- fall back to top of friends leaderboard
                try {
                    firstPage(LeaderboardStartAt.Top)
                } catch (fallbackError: PageFetchException) {
                    emptyList()
                }
            }
            else -> emptyList()
        }
    }
}
```

### Example 4: Paginated Leaderboard Loading

Load leaderboard entries one page at a time from the `PagedResults` returned by `getEntriesAfterRank()`.

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.core.android.common.pagination.PagedResults
import horizon.core.android.common.pagination.ext.initialPage
import horizon.core.android.common.pagination.ext.nextPage
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.models.LeaderboardEntry
import kotlinx.coroutines.CoroutineScope

class LeaderboardPager(
    private val leaderboardName: String,
    private val scope: CoroutineScope,
    private val pageSize: Int = 25,
) {
    private val client = Leaderboards()
    private var results: PagedResults<LeaderboardEntry>? = null
    private val allEntries = mutableListOf<LeaderboardEntry>()

    // Returns the next page of up to pageSize entries, or an empty list when there are no more.
    suspend fun loadNextPage(): List<LeaderboardEntry> {
        return try {
            val current = results
            val paged: PagedResults<LeaderboardEntry>
            if (current == null) {
                paged = client.getEntriesAfterRank(scope, leaderboardName, pageSize, 0UL)
                paged.initialPage()
                results = paged // keep only after the first page loads, so a failure retries
            } else {
                if (!current.nextPage()) return emptyList()
                paged = current
            }
            val entries = paged.getFetchedPages().flatMap { it.contents }
            allEntries.addAll(entries)
            entries
        } catch (e: PageFetchException) {
            emptyList()
        }
    }

    fun getAllLoaded(): List<LeaderboardEntry> = allEntries.toList()

    fun reset() {
        results = null
        allEntries.clear()
    }
}
```

### Example 5: Full MVVM Integration with ViewModel

```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import horizon.core.android.common.pagination.PageFetchException
import horizon.core.android.common.pagination.ext.initialPage
import horizon.platform.leaderboards.Leaderboards
import horizon.platform.leaderboards.LeaderboardsException
import horizon.platform.leaderboards.enums.LeaderboardFilterType
import horizon.platform.leaderboards.enums.LeaderboardStartAt
import horizon.platform.leaderboards.models.LeaderboardEntry
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

data class LeaderboardUiState(
    val entries: List<LeaderboardEntry> = emptyList(),
    val isLoading: Boolean = false,
    val error: String? = null,
    val lastSubmitSuccess: Boolean? = null,
)

class LeaderboardViewModel(
    private val leaderboardName: String = "my_leaderboard",
) : ViewModel() {
    private val client = Leaderboards()
    private val _uiState = MutableStateFlow(LeaderboardUiState())
    val uiState: StateFlow<LeaderboardUiState> = _uiState

    fun loadEntries(
        filter: LeaderboardFilterType = LeaderboardFilterType.None,
        startAt: LeaderboardStartAt = LeaderboardStartAt.Top,
        limit: Int = 25,
    ) {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, error = null)
            try {
                val results = client.getEntries(viewModelScope, leaderboardName, limit, filter, startAt)
                results.initialPage() // first page: up to `limit` entries
                val entries = results.getFetchedPages().flatMap { it.contents }
                _uiState.value = _uiState.value.copy(
                    entries = entries,
                    isLoading = false,
                )
            } catch (e: PageFetchException) {
                _uiState.value = _uiState.value.copy(
                    isLoading = false,
                    error = e.message ?: "Failed to load leaderboard",
                )
            }
        }
    }

    fun submitScore(score: Long, forceUpdate: Boolean = false) {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, error = null)
            try {
                val result = client.writeEntry(
                    leaderboardName,
                    score,
                    null,
                    if (forceUpdate) true else null,
                )
                _uiState.value = _uiState.value.copy(
                    isLoading = false,
                    lastSubmitSuccess = result.didUpdate,
                )
                // Refresh the leaderboard after submitting
                loadEntries()
            } catch (e: LeaderboardsException) {
                _uiState.value = _uiState.value.copy(
                    isLoading = false,
                    lastSubmitSuccess = false,
                    error = e.message ?: "Failed to submit score",
                )
            }
        }
    }
}
```

## Important Notes

1. **Requires HzOS v83+** -- all Leaderboards API methods require HzOS v83 or later. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.

2. **Leaderboard names are API names** -- the `leaderboardName` parameter must match the API name configured in the Meta Developer Dashboard. This is a case-sensitive string identifier, not the display name.

3. **`writeEntry()` respects best score by default** -- unless `forceUpdate` is set to `true`, the score is only updated if it is better than the user's current best score. Set `forceUpdate = true` to always overwrite regardless of whether the new score is better.

4. **Supplementary metrics are for tiebreakers** -- use `writeEntryWithSupplementaryMetric()` when you need a secondary value to break ties between users with the same primary score. The supplementary metric is stored alongside the entry and returned in `LeaderboardEntry.supplementaryMetric`.

5. **Extra data is limited to 2KB** -- the `extraData` parameter accepts an optional `ByteArray` up to 2KB in size. Use it for game replays, additional context, or any metadata associated with the entry.

6. **Handle user not ranked (2002, or 12074 `UserNotRanked`)** -- with `LeaderboardStartAt.CenteredOnViewer`, a user with no entry on the leaderboard gets a `PageFetchException` whose cause has code 2002 on HzOS v202 and later (v206 for `getEntriesByIds()`), 12074 on v200 and later builds before that, and 1005 on v85 and earlier. Example 3 checks 2002, 12074 and a 1005 carrying Graph `error_subcode` 1891111, the subcode every build sends for not ranked. Use `CenteredOnViewerOrTop` to gracefully fall back to the top of the leaderboard, or handle the error and prompt the user to submit a score first.

7. **`getEntriesByIds()` auto-includes viewer** -- when `startAt` is `CenteredOnViewer` or `CenteredOnViewerOrTop`, the current user's ID is automatically added to the query, even if not explicitly included in the `userIds` list.

8. **Challenges integration is automatic** -- leaderboard-integrated apps get Challenges for free. When a score is written via `writeEntry()` or `writeEntryWithSupplementaryMetric()`, the response includes `updatedChallengeIds` listing any challenges that were affected by the score submission.

9. **No event streams or sessions** -- each call is independent. The read methods return `PagedResults`: page through one result with `nextPage()` (see Example 4) or read every page with `collectAll()`.

10. **Data Use Checkup (DUC)** -- Leaderboards need no grant themselves, but the users in returned entries need User ID and User Profile: without them, IDs come back as `"0"` and names are empty or omitted. Request grants at `https://developers.meta.com/horizon/manage/applications/<APP_ID>/data-use-checkup/`. See [Complete data use checkup](https://developers.meta.com/vr/resources/publish-data-use/) for the review process.
