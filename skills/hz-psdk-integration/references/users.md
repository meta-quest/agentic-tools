# Users API

| Field | Value |
|-------|-------|
| **Kotlin Package** | `horizon.platform.users` |
| **Documentation** | https://developers.meta.com/vr/documentation/android-apps/ps-presence/#user-and-friends |
| **Minimum OS** | HzOS v79 for `get()` / `getAccessToken()`; v85 for the rest |
| **Maven Coordinate** | `com.meta.horizon.platform.sdk:users-kotlin` |

> For setup, initialization, and client instantiation, see [common-setup.md](common-setup.md).

## Contents
- [Overview](#overview)
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Examples](#examples)
- [Important Notes](#important-notes)

## Overview

- **`get(userId)`** -- Retrieve a user by their app-scoped ID
- **`getLoggedInUser()`** -- Get the currently signed-in user (available offline)
- **`getLoggedInUserFriends(coroutineScope)`** -- Get the logged-in user's bidirectional followers (paged: returns `PagedResults<User>`)
- **`getBlockedUsers(coroutineScope)`** -- Get the users the logged-in user has blocked (paged: returns `PagedResults<BlockedUser>`)
- **`getAccessToken()`** -- Get an access token for REST API calls
- **`getUserProof()`** -- Get a nonce for server-side user identity verification
- **`getOrgScopedId(userId)`** -- Get an org-scoped ID for cross-app user identification

## API Usage

### Get the Logged-In User

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

val users = Users()

try {
    val user = users.getLoggedInUser()
    // user.id (app-scoped), user.oculusId (alias), user.imageUrl
    // user.displayName is null from getLoggedInUser(); use get(user.id)
} catch (e: UsersException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `User` -- immutable. `getLoggedInUser()` returns only alias (Oculus ID), app-scoped ID, and profile URL -- no presence. For presence, use the returned ID with `get(userId)`.

### Get a User by ID

```kotlin
val users = Users()

try {
    val user = users.get(userId)
    // user.presenceStatus (Online/Offline/Unknown), user.presence (human-readable),
    // user.presenceDestinationApiName, user.displayName
} catch (e: UsersException) {
    // Handle error -- user may not exist or may be blocked
}
```

### Get the Logged-In User's Friends

Paged: takes a `CoroutineScope` and returns `PagedResults<User>`; fetch every page with the `collectAll()` helper from [common-setup.md](common-setup.md#paged-results). A fetch failure throws `PageFetchException` (cause = `UsersException`).

```kotlin
import horizon.core.android.common.pagination.PageFetchException

val users = Users()

try {
    val friends: List<User> = users.getLoggedInUserFriends(scope).collectAll()

    friends.forEach { friend ->
        val name = friend.displayName ?: friend.oculusId
        val status = friend.presenceStatus
    }

} catch (e: PageFetchException) {
    val code = (e.cause as? UsersException)?.code
}
```

### Access Token, User Proof, Org-Scoped ID

All wrap in `try { ... } catch (e: UsersException) { ... }` as above.

```kotlin
val users = Users()
// Access token for REST calls to graph.oculus.com
val accessToken: String = users.getAccessToken()
// Single-use nonce for server-side verification (invalidated once validated). Verify via:
// https://graph.oculus.com/user_nonce_validate?nonce=NONCE&user_id=USER_ID&access_token=ACCESS_TOKEN
val nonce: String = users.getUserProof().nonce
// Org-scoped ID: unique per Developer Center organization, shared across that org's apps
val orgScopedId: String = users.getOrgScopedId(userId).id
```

## Data Types

### `User` Model

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `displayName` | `String?` | `null` | Non-unique displayable name chosen by the user |
| `id` | `String` | `""` | Unique app-scoped user ID |
| `imageUrl` | `String?` | `null` | URL of the user's profile picture |
| `oculusId` | `String?` | `null` | Unique Oculus ID used across developer dashboard |
| `presence` | `String?` | `null` | Human-readable description of current activity |
| `presenceDeeplinkMessage` | `String?` | `null` | Parseable deeplink message for app navigation |
| `presenceDestinationApiName` | `String?` | `null` | API name of the user's current destination |
| `presenceLobbySessionId` | `String?` | `null` | Current lobby session ID |
| `presenceMatchSessionId` | `String?` | `null` | Current match session ID |
| `presenceStatus` | `UserPresenceStatus?` | `null` | Current presence status (`Online`, `Offline`, `Unknown`) |
| `smallImageUrl` | `String?` | `null` | URL of a smaller profile picture |

### `UserProof` Model

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `nonce` | `String` | `""` | Single-use nonce for server-side identity verification |

### `OrgScopedID` Model

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `id` | `String` | `""` | User ID unique per Developer Center organization |

### `BlockedUser` Model (yielded by `getBlockedUsers()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `id` | `String` | — | App-scoped ID of the blocked user |

### `UserPresenceStatus` Enum

| Value | Code | Description |
|-------|------|-------------|
| `Unknown` | 0 | Presence status is unknown |
| `Online` | 1 | User is currently online |
| `Offline` | 2 | User is currently offline |

## Error Handling

All suspend methods throw `UsersException` (extends `HzPlatformSdkException`) on failure; read the status code from `e.code`. The paged `getLoggedInUserFriends()` and `getBlockedUsers()` throw `PageFetchException` with the `UsersException` as its cause. Always wrap calls in try/catch. Compare `e.code` with `UsersStatusCode.<Name>.value` (`horizon.platform.users.enums.UsersStatusCode`), or with the number for a code SDK 0.2.2 has no constant for.

### Users-Specific Status Codes

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `LaunchDeeplinkIntentError` | 2001 | Launching the block or unblock dialog failed (the required activity was not found or the intent failed to start), or its result could not be read | Verify the flow is available on the device; retry |
| `QueryFailedError` | 2002 | Content provider query failed while retrieving user data | Retry; may be a database error or permission issue |
| `CursorNotFoundError` | 2003 | Content provider returned a null cursor | Content provider may be unavailable or query parameters invalid |
| `JsonParseError` | 2004 | Failed to parse JSON data during user operations | Retry; data may be malformed or a serialization issue occurred |
| `InvalidUrl` | 2005 | Provided URL is invalid or not a valid HTTPS URL | Verify the URL passed to `sendAuthUrl()` is a valid HTTPS URL |
| `UserAccessTokenNotAvailable` | 2006 | User access token is null or empty | Re-authenticate the user or check session state |

HzOS v202 and later can also return 2008 when `get()` or `getOrgScopedId()` cannot read the user (v202-v205 only with Graph `error_subcode` 33), and v209 and later return 2009 from `getSdkAccounts()`, `getLoggedInUserFriends()` and `getBlockedUsers()` for a permission failure. Note 5 covers older builds. SDK 0.2.2 has no constants for them.

For common status codes, see [common-setup.md](common-setup.md).

## Examples

### Example: Online Friends

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.enums.UserPresenceStatus
import horizon.platform.users.models.User
import horizon.core.android.common.pagination.PageFetchException
import kotlinx.coroutines.CoroutineScope

suspend fun getOnlineFriends(scope: CoroutineScope): List<User> {
    val users = Users()
    return try {
        users.getLoggedInUserFriends(scope).collectAll()
            .filter { it.presenceStatus == UserPresenceStatus.Online }
    } catch (e: PageFetchException) {
        emptyList()
    }
}
```

For server-side verification, combine `getLoggedInUser().id` with `getUserProof().nonce` and validate on your backend via the `user_nonce_validate` Graph endpoint (see the User Proof block above).

## Important Notes

1. **User IDs are app-scoped** -- unique per application. Use `getOrgScopedId()` to identify users across apps within the same Developer Center organization.
2. **`getLoggedInUser()` has limited data** -- only alias (Oculus ID), app-scoped ID, and profile URL; no presence. Use the returned ID with `get(userId)` for presence.
3. **`getLoggedInUser()` is available offline** -- works without network connectivity, unlike most other methods.
4. **User proof nonces are single-use** -- request a new nonce from `getUserProof()` per verification attempt.
5. **Data Use Checkup (DUC)** -- a missing grant fails in two ways, neither obvious. Without `user_profile`, `get()` and `getLoggedInUser()` **succeed and return wrong data** (alias empty, profile URLs empty or omitted, and `get()` omits the display name, which `getLoggedInUser()` never returns); without `user_id`, `getLoggedInUser()` returns the ID `"0"` or, on some devices, throws `UsersException` with code 2002 (`QueryFailedError`), while `get()` and `getOrgScopedId()` throw `UsersException` (2008 from v206, and on v202-v205 only with Graph `error_subcode` 33; raw 100 otherwise and on v200 and v201; 1005 on v85 and earlier). `getSdkAccounts()` throws `UsersException` on a missing grant, and the paged `getLoggedInUserFriends()` and `getBlockedUsers()` fail with `PageFetchException` (code on its cause). For these three the status code alone is unreliable across OS versions -- v200 through v208 return raw 10 and v85 and earlier 1005, and the same code can mean other permission failures -- so check the app's Data Use Checkup approvals rather than branching on the code. Request approvals on the app's Data Use Checkup page at `https://developers.meta.com/horizon/manage/applications/<APP_ID>/data-use-checkup/`; requirements and review: [Complete data use checkup](https://developers.meta.com/vr/resources/publish-data-use/).
6. **Requires HzOS v79+ for `get()` / `getAccessToken()`, v85+ for the rest** -- a call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.
