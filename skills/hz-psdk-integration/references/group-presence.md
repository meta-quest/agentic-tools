# Group Presence API

- **Kotlin Package**: `horizon.platform.grouppresence`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-platform-sdk-group-presence
- **Minimum OS**: HzOS v79 for `set()`, `clear()`, `setIsJoinable()`, `getInvitableUsers()` and `joinIntentReceived()`; v201 for `getDestinations()`; v85 for the rest
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:group-presence-kotlin`

> **Related:** invite, panel and dialog APIs → [group-presence-invites.md](group-presence-invites.md); status codes → [group-presence-errors.md](group-presence-errors.md).
> For setup, initialization, and common status codes, see [common-setup.md](common-setup.md).

## Contents
- [Overview](#overview)
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Important Notes](#important-notes)

## Overview

Operations for Meta VR Android apps to manage multiplayer presence, invitations, and social interactions:

1. **`set(options)`** -- Set all group presence parameters at once (recommended)
2. **`clear()`** -- Clear the current group presence
3. **`setIsJoinable(isJoinable)`** -- Set whether the user is joinable
4. **`getInvitableUsers(coroutineScope, options)`** -- Get users who can be invited to the current lobby (paged: returns `PagedResults<User>`)
5. **`getSentInvites(coroutineScope)`** -- Get invites previously sent by the user (paged: returns `PagedResults<ApplicationInvite>`)
6. **`sendInvites(userIds)`** -- Send invites to specific users
7. **`launchInvitePanel(options)`** -- Launch the system invite dialog
8. **`launchMultiplayerErrorDialog(options)`** -- Launch a predefined error dialog
9. **`getDestinations(coroutineScope)`** -- List the app's destinations (paged: returns `PagedResults<Destination>`; HzOS v201)

**Events (Flow-based):**
1. **`joinIntentReceived()`** -- Emitted when a user chooses to join a destination/lobby/match
2. **`invitationsSent()`** -- Emitted when the user finishes sending invitations from the invite panel

The invite, panel and dialog methods (`getInvitableUsers()` through `launchMultiplayerErrorDialog()`) and both events are documented in [group-presence-invites.md](group-presence-invites.md); this file covers core presence (`set()`, `clear()`, `setIsJoinable()`).

Currently supported only for immersive mode; non-immersive (2D panel) apps are not yet supported.

## API Usage

All suspend methods throw `GroupPresenceException`; wrap in try/catch. Package paths: options in `horizon.platform.grouppresence.options.*`, models in `horizon.platform.grouppresence.models.*`, enums in `horizon.platform.grouppresence.enums.*`. `User` comes from `horizon.platform.users.models.User`.

#### Set Group Presence (recommended) / Clear

`set()` configures all parameters in a single call, avoiding inconsistent state. See `GroupPresenceOptions` under Data Types.

```kotlin
import horizon.platform.grouppresence.GroupPresence
import horizon.platform.grouppresence.GroupPresenceException
import horizon.platform.grouppresence.options.GroupPresenceOptions

val groupPresence = GroupPresence()

try {
    groupPresence.set(
        GroupPresenceOptions.builder()
            .withDestinationApiName("my_battle_arena")
            .withLobbySessionId("lobby-abc-123")
            .withMatchSessionId("match-xyz-789")
            .withIsJoinable(true)
            .withDeeplinkMessageOverride("{\"level\":5,\"mode\":\"ranked\"}")
            .build()
    )
} catch (e: GroupPresenceException) { /* see Error Handling */ }

try {
    groupPresence.clear()
} catch (e: GroupPresenceException) { /* see Error Handling */ }
```

#### Change joinability only

`setIsJoinable()` is the one individual setter that is not deprecated; `setDestination()`, `setLobbySession()`, `setMatchSession()` and `setDeeplinkMessageOverride()` are deprecated in favor of `set(GroupPresenceOptions)`.

```kotlin
try {
    groupPresence.setIsJoinable(false)
} catch (e: GroupPresenceException) { /* see Error Handling */ }
```

## Data Types

### `GroupPresenceOptions` (passed to `set()`)

Built with `GroupPresenceOptions.builder()`, one `withX(...)` per property, then `build()`; it has no public constructor.

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `destinationApiName` | `String` | `""` | Unique API name of the in-app destination |
| `lobbySessionId` | `String` | `""` | Session ID for the user's lobby/squad/party |
| `matchSessionId` | `String` | `""` | Session ID for the specific match/game instance |
| `isJoinable` | `Boolean` | `false` | Whether other users can join this user |
| `deeplinkMessageOverride` | `String` | `""` | Custom deeplink data to override destination default |

## Error Handling

All suspend methods throw `GroupPresenceException` (extends `HzPlatformSdkException`) on failure. Always wrap suspend calls in try/catch. Event methods (`joinIntentReceived()`, `invitationsSent()`) return `Flow` and throw `GroupPresenceException` out of `collect`; an uncaught throw in `viewModelScope` / `lifecycleScope` crashes the app, so add `.catch { }` (`kotlinx.coroutines.flow.catch`) before `collect` or wrap the collection in try/catch. A try/catch around the call that builds the Flow catches nothing.

**Status codes:** see [group-presence-errors.md](group-presence-errors.md) (Group Presence-specific codes 2001-2205). For common codes, see [common-setup.md](common-setup.md).

## Important Notes

1. **Use `set()` to update presence** -- `set()` updates all parameters atomically. `setDestination()`, `setLobbySession()`, `setMatchSession()` and `setDeeplinkMessageOverride()` are deprecated in favor of `set()`; use `setIsJoinable()` only to change joinability on its own.
2. **Clear presence when leaving** -- always call `clear()` on exiting a multiplayer session or the app; stale presence confuses other users.
3. **`matchSessionId` vs `lobbySessionId`** -- lobby session IDs represent close groups (squad/party) where users can see/hear each other; match session IDs represent broader game instances (map, round). Same-lobby users appear in the roster; users sharing only a match session appear in "Recently Played With."
4. **Immersive apps only** -- currently supported only for immersive VR apps; 2D panel apps are not yet supported.
5. **OS version requirements** -- `set()`, `clear()`, `setIsJoinable()`, `getInvitableUsers()` and `joinIntentReceived()` require HzOS v79+; invite panel, error dialog, `sendInvites()`, `getSentInvites()` and `invitationsSent()` require HzOS v85+. `getDestinations()` requires HzOS v201+. A call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.
6. **No rejoin dialog or roster panel** -- `launchRejoinDialog()` is deprecated with no replacement, so don't build a rejoin prompt on it. `launchRosterPanel()` is deprecated in favor of `launchInvitePanel()`.

_Invite- and event-specific notes are in [group-presence-invites.md](group-presence-invites.md)._
