# Multiplayer Building Blocks (NGO) on a Dedicated Server

Meta's multiplayer Building Blocks keep their networking code in the
read-only `com.meta.xr.sdk.core` package (`MultiplayerBlocks/NGO`). A search
of the project's own scripts for `StartHost` or `IsHost` finds nothing: the
host logic is inside the blocks. Behavior below was read from Core SDK 210;
check the package version in the project before relying on it.

## 1. What the blocks do before the change

| Block | Behavior |
|---|---|
| **Network Manager** | `NetworkManager` + `UnityTransport` on `127.0.0.1:7777`, listening on `127.0.0.1`, connection approval off, no player prefab |
| **Auto Matchmaking** | Anonymous Unity Services sign-in, Lobby quick-join, Relay join; if no lobby exists, creates a Relay allocation and a lobby and calls `StartHost`. The first player hosts; when the host leaves, the session ends |
| **Networked Avatar** | An in-scene spawner whose `OnNetworkSpawn` runs on every peer and asks the server to spawn an avatar owned by the caller |
| **Networked Grabbable** | Grabbing transfers ownership to the grabber (`ChangeOwnership`), and a client-authoritative transform moves the object |

The **Auto Matchmaking** block is the "host through a relay" topology.

## 2. Conversion

1. Delete the **Auto Matchmaking** block from the scene.
2. Remove `com.unity.services.multiplayer` from `Packages/manifest.json` if
   nothing else uses it (only Auto Matchmaking needs it).
3. On the **Network Manager** block: turn connection approval on, and
   register a `ConnectionApprovalCallback` on the server before
   `StartServer` (with approval on and no callback, every client is refused).
   The listen address is set at start-up by your own code.
4. Add your own start-up component to the scene: `StartServer()` on
   `0.0.0.0:<port>` under `UNITY_SERVER`, otherwise `StartClient()` to an
   address from matchmaking, an invite, or the command line.

Building Blocks are added from the Building Blocks window; their editor API is
internal. Script scene edits with ordinary `GameObject` and component
operations, then save the scene.

## 3. Server fixes

- **Avatar spawner on the server.** `OnNetworkSpawn` also runs on the server.
  Keep the server from asking for its own avatar. The spawner's switch
  (`loadAvatarWhenConnected` in Core 210) is a private serialized field; set
  it false on the server before `StartServer`, by reflection or on a scene
  copy, since the package is read-only.
- **Avatar entities on the server.** Each spawned avatar logs one
  `NullReferenceException` from inside the Avatar SDK on the server (no Linux
  native library). Avatars still replicate; treat it as expected noise.
- **Grabbable disappears when its holder leaves.** The grabber owns the
  object, and NGO destroys objects owned by a client that disconnects. On the
  server, set `NetworkObject.DontDestroyWithOwner = true` on every grabbable,
  so ownership returns to the server.
- **Physics now runs on the server.** Un-held grabbables are simulated by the
  server. The Networked Grabbable block's gravity variant creates its cube at
  the origin (inside the floor) with a **trigger** `BoxCollider`, gravity on
  and not kinematic, so on the server it falls forever. Set `isTrigger` false
  and move it above the floor; check its resting position in the server log.
- More expected server noise: missing-script warnings for the avatar's
  Avatar SDK components, three per avatar.

## 4. Desktop test clients

- **Avatars.** With no XR, `OVRManager.instance` is null and the avatar never
  follows the camera rig. To make a player move, move the client's own
  `AvatarBehaviourNGO` root (owner-authoritative) from a test driver.
- **Grab without hands.** Call `TransferOwnershipToLocalPlayer()` on the
  object's `TransferOwnershipNGO`, wait for `HasOwnership()`, then move it in
  a `LateUpdate` that runs after the block's `TransferOwnershipOnSelect`
  (`[DefaultExecutionOrder(1000)]`), which resets `isKinematic` every frame.
- A rejoined desktop client may log many Avatar SDK LOD
  `ArgumentOutOfRangeException`s. Networking is unaffected.

## 5. Check

- Two clients: each sees both avatars.
- One client grabs and moves a grabbable; the other sees it move.
- The grabbing client leaves: the grabbable stays, owned by the server, and
  rejoining clients see it.
