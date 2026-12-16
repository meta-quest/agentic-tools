# Verify with Two Clients

A dedicated-server change is verified when, on one deployed server:

1. Two clients join and see each other move (on desktop test builds: each
   client logs the other player's position changing).
2. One client leaves and rejoins; the other keeps playing.
3. Both leave and the server stops itself.

Capture the server log and every client's log for each run.

## 1. Pick the clients

| Clients | When |
|---|---|
| Two Quest headsets | Final check, invites and group presence |
| One Quest + Meta XR Simulator | One headset available |
| Two XR Simulator instances | No headset; see **hz-xr-simulator-install-and-configure** |
| Two desktop test builds | Fast loop on networking only, no XR |

Desktop test builds run flat when no headset is attached. Give each instance
its own player ID (two copies on one PC share `PlayerPrefs`), and accept the
server address on the command line, for example `-connect <ip>:<port>`, so a
test needs no menus. A flag that presses Quick Match at start-up exercises the
matchmaking path the same way.

Batchmode clients cannot press buttons, so give test builds a small driver
read from the command line, calling the game's own Leave and Join code:

| Flag | Effect |
|---|---|
| `-connect <ip>:<port>` | Join this server at start-up |
| `-playerid <id>`, `-name <name>` | Stand-in for the Platform SDK user |
| `-leaveAfter <s>` | Leave through the game's Leave path after `s` seconds |
| `-rejoinAfter <s>` | Join the same server again `s` seconds after leaving |
| `-quitAfter <s>` | Leave and quit `s` seconds after (re)joining |
| `-walk` | Move this player's own networked root in a circle |
| `-startGameAfter <s>` | Press a former host-only button (Start) through its `ServerRpc` |

Desktop builds have no XR, so rigs and avatars that follow the headset
(`OVRManager.instance` is null) stay at the origin. For `-walk`, move the
client's own owner-authoritative player or avatar root directly. Skip voice
start-up on batchmode clients.

Have the driver log, every few seconds, the players this client sees (and
the owner and position of any shared object), so "see each other" can be
checked from logs:

```bash
Client.exe -batchmode -nographics -logFile a.log -connect 127.0.0.1:7777 -playerid test-A -name A -quitAfter 120
Client.exe -batchmode -nographics -logFile b.log -connect 127.0.0.1:7777 -playerid test-B -name B -leaveAfter 30 -rejoinAfter 10 -quitAfter 40
```

Give the server short self-stop timeouts for the test run.

## 2. Quest client checklist

- The Android build connects out to the server's IP and UDP port; test on the
  network the players will use (some guest Wi-Fi blocks UDP).
- Install and launch with **hz-unity-build-deploy**; read logs with metavr:

```bash
metavr device list
metavr log -t Unity -n 500
```

  See **hz-vr-debug** for log filters and screenshots.
- Group presence and invites need the Platform SDK initialized with your App
  ID and an entitled user. Verify invites on two headsets signed in to two
  accounts that are friends.

## 3. Driving both apps from an agent

Each running app serves its own Meta XR Operator endpoint. Give each its own
port and keep one connection per player; see **hz-meta-xr-operator**
(Multiplayer section). Read each player's game state, not only the server's
count, before calling a run multiplayer.

## 4. What to read in the logs

| Where | Look for |
|---|---|
| Server | Listen address and port; one connection line per client; no game exceptions; the self-stop or exit line after the last player leaves |
| Client | The address it connected to; the arena or match scene loading; no repeated connection retries |

Expected noise on the server: missing-script warnings for packages excluded
from Linux, and `DllNotFoundException` for avatar or spatial-audio native
libraries with no Linux build.

## 5. Leave and rejoin

Close a client cleanly from the game's own Leave path first. Killing the
process works too, but the server only drops it after the transport timeout
(about 20 to 30 s), so the count can show one extra player for that long.

## 6. Clean up

Stop every server you started for testing, and confirm none is left running
in the orchestrator.
