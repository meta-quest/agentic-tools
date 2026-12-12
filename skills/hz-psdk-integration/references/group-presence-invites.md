# Group Presence API -- Invites, Panels & Events

- **Kotlin Package**: `horizon.platform.grouppresence`
- Companion to [group-presence.md](group-presence.md) -- invite and error-dialog APIs + 2 Flow events. Status codes: [group-presence-errors.md](group-presence-errors.md).

## Contents
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Important Notes](#important-notes)

## API Usage

All suspend methods throw `GroupPresenceException`; wrap in try/catch. `getInvitableUsers()` and `getSentInvites()` are paged: they take a `CoroutineScope` first, return `PagedResults`, and are read with the `collectAll()` helper from [common-setup.md](common-setup.md#paged-results). Their fetch failures throw `PageFetchException` (cause = `GroupPresenceException`).

#### Get Invitable Users

Returns users drawn from bidirectional followers and recently met users.

```kotlin
import horizon.core.android.common.pagination.PageFetchException
import horizon.platform.grouppresence.GroupPresenceException
import horizon.platform.grouppresence.options.InviteOptions
import horizon.platform.users.models.User

val options = InviteOptions.builder()
    .withSuggestedUsers(listOf("user-id-1", "user-id-2"))
    .build()
try {
    // scope: a CoroutineScope such as viewModelScope
    val invitableUsers: List<User> = groupPresence.getInvitableUsers(scope, options).collectAll()
    for (user in invitableUsers) {
        val userId = user.id
        val displayName = user.displayName
        val presenceStatus = user.presenceStatus
    }
} catch (e: PageFetchException) {
    val code = (e.cause as? GroupPresenceException)?.code
}
```

#### Send Invites

```kotlin
import horizon.platform.grouppresence.models.SendInvitesResult

val result: SendInvitesResult = groupPresence.sendInvites(
    listOf("user-id-1", "user-id-2", "user-id-3")
)
for (invite in result.invites) {
    val inviteId = invite.id
    val recipient = invite.recipient
}
```

#### Launch Invite Panel

```kotlin
import horizon.platform.grouppresence.options.InviteOptions
import horizon.platform.grouppresence.models.InvitePanelResultInfo

val result: InvitePanelResultInfo =
    groupPresence.launchInvitePanel(
        InviteOptions.builder().withSuggestedUsers(listOf("user-id-1")).build()
    )
if (result.invitesSent) { /* sent */ }
```

#### Get Sent Invites

```kotlin
import horizon.platform.grouppresence.models.ApplicationInvite

// Paged; wrap in try/catch (e: PageFetchException) as in Get Invitable Users
val sentInvites: List<ApplicationInvite> = groupPresence.getSentInvites(scope).collectAll()
for (invite in sentInvites) {
    val inviteId = invite.id
    val destination = invite.destination
    val recipient = invite.recipient
    val isActive = invite.isActive
    val lobbySessionId = invite.lobbySessionId
    val matchSessionId = invite.matchSessionId
}
```

#### Launch Multiplayer Error Dialog

```kotlin
import horizon.platform.grouppresence.options.MultiplayerErrorOptions
import horizon.platform.grouppresence.enums.MultiplayerErrorErrorKey

groupPresence.launchMultiplayerErrorDialog(
    MultiplayerErrorOptions.builder()
        .withErrorKey(MultiplayerErrorErrorKey.GroupFull)
        .build()
)
```

#### Listen for Join Intent Events

Event Flows throw `GroupPresenceException` out of `collect`; `.catch { }` keeps an error from crashing the collecting scope.

```kotlin
import horizon.platform.grouppresence.models.GroupPresenceJoinIntent
import kotlinx.coroutines.flow.catch

groupPresence.joinIntentReceived()
    .catch { e -> /* GroupPresenceException; log it */ }
    .collect { intent: GroupPresenceJoinIntent ->
        val destination = intent.destinationApiName
        val lobbySession = intent.lobbySessionId
        val matchSession = intent.matchSessionId
        val deeplink = intent.deeplinkMessage
        // Navigate user to the requested destination/session
    }
```

#### Listen for Invitations Sent Events

```kotlin
import horizon.platform.grouppresence.models.LaunchInvitePanelFlowResult
import kotlinx.coroutines.flow.catch

groupPresence.invitationsSent()
    .catch { e -> /* GroupPresenceException; log it */ }
    .collect { result: LaunchInvitePanelFlowResult ->
        val invitedUsers: List<User> = result.invitedUsers
        for (user in invitedUsers) { val userId = user.id }
    }
```

## Data Types

The option types (`InviteOptions`, `MultiplayerErrorOptions`) are built with `XOptions.builder()`, one `withX(...)` per property, then `build()`; they have no public constructor.

### `InviteOptions` (for `getInvitableUsers()`, `launchInvitePanel()`)

| Property | Type | Default | Description |
|---|---|---|---|
| `suggestedUsers` | `List<String>` | `[]` | Suggested invitable user IDs |

### `MultiplayerErrorOptions` (for `launchMultiplayerErrorDialog()`)

| Property | Type | Default | Description |
|---|---|---|---|
| `errorKey` | `MultiplayerErrorErrorKey` | `Unknown` | Error message to display |

### `MultiplayerErrorErrorKey` Enum

| Value | Integer | Description |
|---|---|---|
| `Unknown` | 0 | Unknown error |
| `DestinationUnavailable` | 1 | Destination unavailable |
| `DlcRequired` | 2 | DLC required |
| `General` | 3 | General error |
| `GroupFull` | 4 | Group/session full |
| `InviterNotJoinable` | 5 | Inviter not joinable |
| `LevelNotHighEnough` | 6 | Level too low |
| `LevelNotUnlocked` | 7 | Level not unlocked |
| `NetworkTimeout` | 8 | Network timeout |
| `NoLongerAvailable` | 9 | No longer available |
| `UpdateRequired` | 10 | Update required |
| `TutorialRequired` | 11 | Tutorial required first |

### `ApplicationInvite` (from `getSentInvites()`, `SendInvitesResult`)

| Property | Type | Default | Description |
|---|---|---|---|
| `id` | `String` | `""` | Unique invite identifier |
| `destination` | `Destination?` | `null` | Invited destination |
| `recipient` | `User?` | `null` | Recipient user info |
| `isActive` | `Boolean?` | `null` | Still active? |
| `lobbySessionId` | `String?` | `null` | Invited lobby session |
| `matchSessionId` | `String?` | `null` | Invited match session |

### `GroupPresenceJoinIntent` (from `joinIntentReceived()`)

| Property | Type | Default | Description |
|---|---|---|---|
| `destinationApiName` | `String?` | `null` | Destination to join |
| `lobbySessionId` | `String?` | `null` | Lobby session to join |
| `matchSessionId` | `String?` | `null` | Match session to join |
| `deeplinkMessage` | `String?` | `null` | Opaque deeplink navigation data |

### `InvitePanelResultInfo` (from `launchInvitePanel()`)

| Property | Type | Default | Description |
|---|---|---|---|
| `invitesSent` | `Boolean` | `false` | Any invitations sent? |

### `LaunchInvitePanelFlowResult` (from `invitationsSent()`)

| Property | Type | Default | Description |
|---|---|---|---|
| `invitedUsers` | `List<User>` | `[]` | Users sent an invitation |

### `SendInvitesResult` (from `sendInvites()`)

| Property | Type | Default | Description |
|---|---|---|---|
| `invites` | `List<ApplicationInvite>` | `[]` | Invites successfully sent |

### `User`

From `getInvitableUsers()` + invite events; Users package `com.meta.horizon.platform.sdk:users-kotlin`. **Fields: see [users.md](users.md).**

## Important Notes

1. **Event methods return `Flow`** -- collect `joinIntentReceived()` / `invitationsSent()` in a coroutine scope; they throw `GroupPresenceException` out of `collect`, so add `.catch { }` (an uncaught throw in `viewModelScope` / `lifecycleScope` crashes the app).
2. **Respond to join intents immediately** -- on a `joinIntentReceived()` event, navigate the user to the destination as fast as possible.
3. **`launchInvitePanel()` preferred over `sendInvites()`** -- system panel gives better UX (visual roster); use `sendInvites()` only for programmatic control.
4. **`lobbySessionId` required for invites** -- the user must have `lobbySessionId` set and `isJoinable = true` for invites to work.
5. **Cross-package `User` dependency** -- `User` comes from the Users SDK package `com.meta.horizon.platform.sdk:users-kotlin`; add it to access User properties.
