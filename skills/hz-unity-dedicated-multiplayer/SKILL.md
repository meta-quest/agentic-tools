---
name: hz-unity-dedicated-multiplayer
license: Apache-2.0
description: >-
  Moves a Unity multiplayer game for Meta VR and Horizon OS from a player host
  (listen server, host migration, Photon rooms) to authoritative dedicated
  servers: topology choice, headless Linux server build, Netcode for
  GameObjects over Unity Transport (including Meta's multiplayer Building
  Blocks) or Photon Fusion server mode, container
  image, deployment, invites through group presence, and a two-client check on
  device or XR Simulator. Use when a Quest game should not depend on a headset
  hosting, when host migration or host advantage is a problem, or when a
  Unity Linux Dedicated Server build of an XR project fails.
allowed-tools: Bash(metavr:*), Bash(npx:*), Bash(unity:*), Bash(docker:*)
---

# Unity Dedicated Servers for Meta Quest Multiplayer

Run each match of a Unity Meta Quest game on a headless Linux server built
from the same project, instead of on one player's headset. The server owns the
game state, so no player hosts, host migration goes away, and the match
survives any player leaving.

Done means two real clients (Quest, XR Simulator, or desktop test builds)
played on one deployed server, a client left and rejoined, and the server
stopped itself when the match ended. A successful build is not done.

## When to Use This Skill

- A Unity Quest game uses a listen server or host/client (NGO `StartHost`,
  Photon Realtime rooms, Fusion Host or Shared mode) and should move to
  dedicated servers.
- Host migration is fragile, or players with a weak headset or network ruin
  matches for everyone.
- A Linux Dedicated Server build of an XR project fails (OpenXR, native
  plugins, Platform SDK, avatars).
- Friends must join the same server from an invite or a Join button.

Not covered: Unreal, Spatial SDK, or WebXR games; server-side Platform SDK
calls (user verification on the server).

## Prerequisites

1. Unity with **Linux Build Support (Mono)** and **Linux Dedicated Server Build
   Support** modules, plus Android for the Quest client. Use the Unity version
   the Meta XR SDK in the project requires; check with **hz-quest-verify-first**.
2. Docker, to run the server image locally.
3. A container registry and an orchestrator that can start one server per
   match with a UDP port mapping (Step 5 has a worked example).
4. Close the Unity Editor before batchmode builds, or use the open Editor (see
   **hz-unity-build-deploy**).

## Workflow

Work one layer at a time and check each before the next: topology → server
build → netcode → local container → deployment → device test.

### Step 1 — Decide the topology

Read `references/decide-topology.md`. Default to dedicated servers for
competitive or physics-heavy games; keep host/client only for small co-op
where a host leaving may end the session. Record the choice and the reason.

### Step 2 — Make the project build a headless server

Read `references/unity-server-build.md`. Build the **Dedicated Server**
subtarget for Linux x64 (`UNITY_SERVER` is defined). Expect and fix, in this
order: XR loaders that refuse Linux, native plugin collisions, client-only
singletons that are null on the server, and native libraries with no Linux
build (avatars, spatial audio).

Check: the server starts in a Linux container and loads the first networked
scene. It logs that it listens on `0.0.0.0:<port>` once the netcode step is
done (Photon games have no listen address before Step 3).

### Step 3 — Wire the netcode for a dedicated server

- Netcode for GameObjects: `references/ngo-utp-dedicated.md`.
- Meta multiplayer Building Blocks (NGO variant): also
  `references/building-blocks-ngo.md`. The host and relay code lives inside
  the blocks, not in your scripts.
- Photon Fusion 2: `references/fusion-server-mode.md`.

Remove every host assumption: the server is not a player, `IsHost` is false,
host-only UI and scene loading move to the server, host migration code goes.

Add the server lifetime (`ngo-utp-dedicated.md` §7): the server exits when
the match empties or nobody joins.

Check: two clients connect to `127.0.0.1:<port>` on the local container and
see each other.

### Step 4 — Containerize

Read `references/containerize.md`. Ship only the server build, run it as the
container's main process so it receives the stop signal, and never print the
environment at startup.

### Step 5 — Deploy one server per match

Pick an orchestrator that starts a server near the players on demand and
removes it when the process exits. The server reads its listen port from the
environment, stops itself when the match is empty, and exits with a
non-restarting policy.

Worked example: `references/deploy-edgegap.md` deploys this skill's output on
Edgegap, with its matchmaker for Quick Match.

Check: a client joins the deployed server by its public address and port.

### Step 6 — Invites and Join through group presence

Clients find their server from matchmaking, or from a friend's group presence.
Put a session ID that encodes the server address in the presence, and resolve
it on the joining side (`references/ngo-utp-dedicated.md` §5). For travel to a
user to work, Meta requires `IsJoinable` true, a lobby session ID, and a
destination API name; join intents arrive through
`GroupPresence.SetJoinIntentReceivedNotificationCallback` on cold and warm
starts. Verify current behavior with **hz-quest-verify-first** before relying
on it.

### Step 7 — Verify on device

Read `references/verify-on-device.md`. Two clients join one server, one
leaves and rejoins, the server stops when empty. Use a Quest with **metavr**
logs, the XR Simulator, or desktop test builds; capture logs from the server
and every client.

## Common Failures

| Symptom | Cause | Fix |
|---|---|---|
| `OpenXR Build Failed` / "only standalone targets supported are Windows x64 and OSX" on a Linux build | Standalone XR loaders also apply to Linux | Remove the loaders for the server build only (`unity-server-build.md` §2) |
| `Plugin 'x.so' is used from several locations` | 32-bit and 64-bit copies both enabled for Linux x64 | Untick Linux x64 on the 32-bit copy |
| `script class layout is incompatible between the editor and the player` | Switched target in one session, or the Server subtarget persisted from the last build | Start Unity per build with `-buildTarget <target>` **and** `-standaloneBuildSubtarget Server\|Player` |
| `NullReferenceException` in `Awake`/`Start` on the server only | Audio, UI, icon or input singletons exist only in client scenes | Guard them, or skip the code under `UNITY_SERVER` |
| `DllNotFoundException` for avatar or audio native libs | No Linux build of that library | Expected on the server; keep its components from running there |
| Second desktop client replaces the first | Both read the same player ID from PlayerPrefs | Add a per-instance suffix for local tests |
| Rejoined player appears twice for ~20 s | A killed client is only dropped after the transport timeout | Expected; close clients cleanly when testing leave |
| Clients connect but the scene never loads | Scene loading gated on `IsClient` or `IsHost` | Gate on `IsServer` |
| A grabbed or carried object vanishes when its holder leaves | NGO destroys objects owned by a disconnecting client | `DontDestroyWithOwner = true` on the server |
| Desktop client waits forever or starts XR | Windows build still has the OpenXR loader | Remove Standalone loaders for test client builds (`unity-server-build.md` §2) |

## Related Skills

- **hz-quest-verify-first** — check Meta SDK, presence and store facts.
- **hz-unity-build-deploy** — batchmode builds and installing the Quest client.
- **hz-unity-platform-sdk** — group presence, invites, and destinations.
- **hz-meta-xr-operator** — drive two running apps, one connection per player.
- **hz-xr-simulator-install-and-configure** — test without a headset.
- **hz-vr-debug** — device logs with metavr.
