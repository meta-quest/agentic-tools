# Users API

| Field | Value |
|-------|-------|
| **Kotlin Package** | `horizon.platform.users` |
| **Documentation** | https://developers.meta.com/vr/documentation/android-apps/ps-presence/#user-and-friends |
| **Minimum OS** | HzOS v79 for `get()`/`getAccessToken()`; v85 for the rest |
| **Maven Coordinate** | `com.meta.horizon.platform.sdk:users-kotlin` |

> For setup, initialization, and client instantiation, see [common-setup.md](common-setup.md).

## Overview

The Users API provides methods to access user information and perform identity verification on Meta VR Android applications. Key capabilities include:

1. **`get(userId)`** -- Retrieve a user by their app-scoped ID
2. **`getLoggedInUser()`** -- Get the currently signed-in user (available offline)
3. **`getLoggedInUserFriends(coroutineScope)`** -- Get the logged-in user's bidirectional followers (paged)
4. **`getAccessToken()`** -- Get an access token for REST API calls
5. **`getUserProof()`** -- Get a nonce for server-side user identity verification
6. **`getOrgScopedId(userId)`** -- Get an org-scoped ID for cross-app user identification
7. **`getBlockedUsers(coroutineScope)`** -- Get the users the logged-in user has blocked who are entitled to this app (paged)
8. **`getSdkAccounts()`** -- Get the SDK accounts that belong to the user
9. **`launchBlockFlow(userId)`** -- Show the system dialog that blocks a user
10. **`launchUnblockFlow(userId)`** -- Show the system dialog that unblocks a user
11. **`sendAuthUrl(authUrl)`** -- Get an `Intent` that, passed to `startActivityForResult`, asks the user to send a login URL to the Meta Horizon mobile app

## API Usage

### Get the Logged-In User

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

val users = Users()

try {
    val user = users.getLoggedInUser()

    val userId = user.id                // App-scoped user ID
    val oculusId = user.oculusId        // Oculus ID (alias)
    val displayName = user.displayName  // null from getLoggedInUser(); use get(user.id)
    val imageUrl = user.imageUrl        // Profile picture URL (may be null)

} catch (e: UsersException) {
    // Handle error -- see Error Handling section
}
```

**Return type**: `User` -- an immutable object containing user profile information.

**Note**: `getLoggedInUser()` only returns alias (Oculus ID), ID (app-scoped ID), and profile URL. It does not return presence information. For presence details, use the returned ID with `get(userId)`.

### Get a User by ID

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

val users = Users()

try {
    val user = users.get(userId)

    val displayName = user.displayName
    val presenceStatus = user.presenceStatus   // Online, Offline, or Unknown
    val presence = user.presence               // Human-readable presence string
    val destinationApiName = user.presenceDestinationApiName

} catch (e: UsersException) {
    // Handle error -- user may not exist or may be blocked
}
```

### Get the Logged-In User's Friends

`getLoggedInUserFriends(coroutineScope)` returns `PagedResults<User>`; collect it with the `collectAll()` helper from [common-setup.md](common-setup.md). A failed page fetch throws `PageFetchException` whose `cause` is the `UsersException`.

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.platform.users.Users
import horizon.platform.users.UsersException
import horizon.platform.users.models.User

val users = Users()

// Inside a coroutine; `scope` is the CoroutineScope that owns the paged fetches.
try {
    val friends: List<User> = users.getLoggedInUserFriends(scope).collectAll()

    friends.forEach { friend ->
        val name = friend.displayName ?: friend.oculusId
        val status = friend.presenceStatus
    }

} catch (e: PageFetchException) {
    val cause = e.cause as? UsersException
    // Handle error
}
```

### Get an Access Token

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

val users = Users()

try {
    val accessToken: String = users.getAccessToken()
    // Use accessToken for REST calls to graph.oculus.com

} catch (e: UsersException) {
    // Handle error
}
```

### Verify User Identity (User Proof)

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

val users = Users()

try {
    val proof = users.getUserProof()
    val nonce = proof.nonce

    // Send nonce + user ID to your backend for verification via:
    // https://graph.oculus.com/user_nonce_validate?nonce=NONCE&user_id=USER_ID&access_token=ACCESS_TOKEN

} catch (e: UsersException) {
    // Handle error
}
```

**Note**: The nonce is single-use. Once validated, it is invalidated.

### Get Org-Scoped ID

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

val users = Users()

try {
    val orgScoped = users.getOrgScopedId(userId)
    val orgScopedId = orgScoped.id  // Unique per organization, shared across apps

} catch (e: UsersException) {
    // Handle error
}
```

### Block and Unblock Flows

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

val users = Users()

try {
    val result = users.launchBlockFlow(userId)
    when {
        result.didBlock -> { /* The user is now blocked */ }
        result.didCancel -> { /* The viewer dismissed the dialog, or it timed out */ }
    }

} catch (e: UsersException) {
    // 2001 (LaunchDeeplinkIntentError) if the dialog could not be launched or its result could not be read
}
```

`launchUnblockFlow(userId)` works the same way and returns `LaunchUnblockFlowResult` (`didUnblock`, `didCancel`).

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
| `presenceStatus` | `UserPresenceStatus?` | `null` | Current presence status (Online, Offline, Unknown) |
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

### `SdkAccount` Model (returned by `getSdkAccounts()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `accountType` | `SdkAccountType` | `Unknown` | Type of account |
| `userId` | `String` | — | App-scoped user ID of the account |

### `LaunchBlockFlowResult` / `LaunchUnblockFlowResult` Models

| Property | Type | Description |
|----------|------|-------------|
| `didBlock` / `didUnblock` | `Boolean` | Whether the viewer blocked or unblocked the user |
| `didCancel` | `Boolean` | Whether the viewer canceled the dialog |

### Enums

#### `UserPresenceStatus`

| Value | Code | Description |
|-------|------|-------------|
| `Unknown` | 0 | Presence status is unknown |
| `Online` | 1 | User is currently online |
| `Offline` | 2 | User is currently offline |

#### `SdkAccountType`

`Unknown` (0), `Oculus` (1), `FacebookGameroom` (2).

## Error Handling

Request/response methods throw `UsersException` (extends `HzPlatformSdkException`) on failure. The paged methods (`getLoggedInUserFriends()`, `getBlockedUsers()`) throw `PageFetchException` with the `UsersException` as its `cause`. Always wrap calls in try/catch. Compare `e.code` with `UsersStatusCode.<Name>.value` (`horizon.platform.users.enums.UsersStatusCode`), or with the number for a code SDK 0.2.2 has no constant for.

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

### Example 1: Basic User Profile Retrieval

Retrieve the logged-in user and display their profile information.

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

suspend fun getLoggedInUserProfile(): Map<String, String> {
    val users = Users()
    return try {
        val user = users.getLoggedInUser()
        mapOf(
            "id" to user.id,
            "name" to (user.displayName ?: user.oculusId ?: "Unknown"),
            "imageUrl" to (user.imageUrl ?: ""),
        )
    } catch (e: UsersException) {
        mapOf("error" to (e.message ?: "Failed to get user"))
    }
}
```

### Example 2: Friends List with Presence

Retrieve the user's friends and show who is currently online.

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.platform.users.Users
import horizon.platform.users.enums.UserPresenceStatus
import kotlinx.coroutines.CoroutineScope

data class FriendInfo(
    val id: String,
    val name: String,
    val isOnline: Boolean,
    val currentActivity: String?,
)

suspend fun getOnlineFriends(scope: CoroutineScope): List<FriendInfo> {
    val users = Users()
    return try {
        val friends = users.getLoggedInUserFriends(scope).collectAll()
        friends.map { friend ->
            FriendInfo(
                id = friend.id,
                name = friend.displayName ?: friend.oculusId ?: "Unknown",
                isOnline = friend.presenceStatus == UserPresenceStatus.Online,
                currentActivity = friend.presence,
            )
        }
    } catch (e: PageFetchException) {
        emptyList()
    }
}
```

### Example 3: Server-Side User Verification

Use user proof to verify identity on your backend server.

```kotlin
import horizon.platform.users.Users
import horizon.platform.users.UsersException

sealed class VerificationResult {
    data class Success(val userId: String, val nonce: String) : VerificationResult()
    data class Error(val message: String) : VerificationResult()
}

suspend fun getUserVerificationData(): VerificationResult {
    val users = Users()
    return try {
        val loggedInUser = users.getLoggedInUser()
        val proof = users.getUserProof()
        VerificationResult.Success(
            userId = loggedInUser.id,
            nonce = proof.nonce,
        )
        // Send userId and nonce to your backend to verify via:
        // GET https://graph.oculus.com/user_nonce_validate?nonce=NONCE&user_id=USER_ID&access_token=ACCESS_TOKEN
    } catch (e: UsersException) {
        VerificationResult.Error(e.message ?: "Verification failed")
    }
}
```

### Example 4: Full MVVM Integration with ViewModel

```kotlin
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import horizon.core.android.common.pagination.PageFetchException
import horizon.platform.users.Users
import horizon.platform.users.UsersException
import horizon.platform.users.enums.UserPresenceStatus
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.launch

data class UserProfileUiState(
    val userId: String = "",
    val displayName: String = "",
    val imageUrl: String = "",
    val friends: List<FriendItem> = emptyList(),
    val isLoading: Boolean = false,
    val error: String? = null,
)

data class FriendItem(
    val id: String,
    val name: String,
    val isOnline: Boolean,
)

class UserProfileViewModel : ViewModel() {
    private val users = Users()
    private val _uiState = MutableStateFlow(UserProfileUiState())
    val uiState: StateFlow<UserProfileUiState> = _uiState

    fun loadUserProfile() {
        viewModelScope.launch {
            _uiState.value = _uiState.value.copy(isLoading = true, error = null)
            try {
                val user = users.getLoggedInUser()
                _uiState.value = _uiState.value.copy(
                    userId = user.id,
                    displayName = user.displayName ?: user.oculusId ?: "Unknown",
                    imageUrl = user.imageUrl ?: "",
                )
            } catch (e: UsersException) {
                _uiState.value = _uiState.value.copy(error = e.message)
            }

            try {
                val friends = users.getLoggedInUserFriends(viewModelScope).collectAll()
                _uiState.value = _uiState.value.copy(
                    friends = friends.map { friend ->
                        FriendItem(
                            id = friend.id,
                            name = friend.displayName ?: friend.oculusId ?: "Unknown",
                            isOnline = friend.presenceStatus == UserPresenceStatus.Online,
                        )
                    },
                )
            } catch (e: PageFetchException) {
                // Friends list failed but profile may still be valid
            }

            _uiState.value = _uiState.value.copy(isLoading = false)
        }
    }
}
```

## Important Notes

1. **User IDs are app-scoped** -- each user has a unique ID per application. The same person will have different IDs in different apps. Use `getOrgScopedId()` to identify users across apps within the same Developer Center organization.

2. **`getLoggedInUser()` has limited data** -- it only returns the alias (Oculus ID), app-scoped ID, and profile URL. It does not return presence information. To get presence details, use the returned ID with `get(userId)`.

3. **`getLoggedInUser()` is available offline** -- unlike most other methods, this call works without network connectivity.

4. **User proof nonces are single-use** -- the nonce returned by `getUserProof()` can only be validated once against the Graph API endpoint. After validation, it is invalidated. Request a new nonce for each verification attempt.

5. **Data Use Checkup (DUC)** -- a missing grant fails in two ways, neither obvious. Without `user_profile`, `get()` and `getLoggedInUser()` **succeed and return wrong data** (alias empty, profile URLs empty or omitted, and `get()` omits the display name, which `getLoggedInUser()` never returns); without `user_id`, `getLoggedInUser()` returns the ID `"0"` or, on some devices, throws `UsersException` with code 2002 (`QueryFailedError`), while `get()` and `getOrgScopedId()` throw `UsersException` (2008 from v206, and on v202-v205 only with Graph `error_subcode` 33; raw 100 otherwise and on v200 and v201; 1005 on v85 and earlier). `getSdkAccounts()` throws `UsersException` on a missing grant, and the paged `getLoggedInUserFriends()` and `getBlockedUsers()` fail with `PageFetchException` (code on its cause). For these three the status code alone is unreliable across OS versions -- v200 through v208 return raw 10 and v85 and earlier 1005, and the same code can mean other permission failures -- so check the app's Data Use Checkup approvals rather than branching on the code. Request approvals on the app's Data Use Checkup page at `https://developers.meta.com/horizon/manage/applications/<APP_ID>/data-use-checkup/`; requirements and review: [Complete data use checkup](https://developers.meta.com/vr/resources/publish-data-use/).

6. **Requires HzOS v79+ or v85+** -- `get()` and `getAccessToken()` require HzOS v79 or later; every other Users method requires HzOS v85 or later. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.

7. **Paged methods** -- `getLoggedInUserFriends()` and `getBlockedUsers()` are paged (`PagedResults`); the rest are request/response.
