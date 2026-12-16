# Netcode for GameObjects over Unity Transport on a Dedicated Server

## 1. Transport

Replace any room-based transport (Photon Realtime, Relay-only setups) on the
`NetworkManager` with `UnityTransport`, protocol UDP. Keep voice on its own
service if it used one: a Photon Voice package may depend on the Photon
Realtime library inside the old transport package, so check the voice
assembly's references before deleting that package.

```csharp
// Server: listen on every interface, on the port the orchestrator gives.
transport.SetConnectionData("0.0.0.0", port, "0.0.0.0");
NetworkManager.Singleton.StartServer();

// Client: connect to the server's public IP and external port.
transport.SetConnectionData(serverIp, serverPort);
NetworkManager.Singleton.StartClient();
```

Swap checklist:

1. On the `NetworkManager` object, remove the old transport component, add
   `UnityTransport`, and set it as `NetworkConfig.NetworkTransport` (in the
   Inspector, or in an editor script that saves the scene or prefab).
2. Turn `ConnectionApproval` on (section 3).
3. Remove the old room service's start-up code: lobby joins, room creation,
   relay allocations, region pings.
4. Add one start-up component: `StartServer()` under `UNITY_SERVER`,
   otherwise `StartClient()` to an address from matchmaking, an invite, or the
   command line.

An editor script for item 1, on a prefab (use `EditorSceneManager` for a
scene object). Remove the old transport by type name when its package stays
installed (voice), and first drop any `[RequireComponent(typeof(OldTransport))]`
from your scripts, or Unity refuses to remove it:

```csharp
var root = PrefabUtility.LoadPrefabContents(path);
try
{
    GameObjectUtility.RemoveMonoBehavioursWithMissingScript(root);
    foreach (var mb in root.GetComponents<MonoBehaviour>())
        if (mb != null && mb.GetType().Name == "PhotonRealtimeTransport")
            Object.DestroyImmediate(mb, true);
    var utp = root.GetComponent<UnityTransport>() ?? root.AddComponent<UnityTransport>();
    var nm = root.GetComponent<NetworkManager>();
    nm.NetworkConfig.NetworkTransport = utp;
    nm.NetworkConfig.ConnectionApproval = true;
    PrefabUtility.SaveAsPrefabAsset(root, path);
}
finally { PrefabUtility.UnloadPrefabContents(root); }
```

Fix any serialized field that pointed at the old transport too.

What replaces the room service's ideas:

| Before | After |
|---|---|
| Lobby or quick-join | A matchmaker returns a server address, or a server list |
| Room name | A server session ID that encodes the address (section 5) |
| Region pick or ping | The orchestrator places the server near the players; the matchmaker can group by latency |
| Room max players | Enforced in connection approval on the server |

- `UnityTransport` needs an IP address. Resolve a hostname first
  (`System.Net.Dns.GetHostAddressesAsync`, take the IPv4 address).
- A freshly started server may need a few seconds to load. Retry
  `StartClient` (for example 10 attempts, 2 s apart) instead of failing on the
  first timeout. Stop retrying when the server sent a disconnect reason.
- Assembly definitions that call `UnityTransport.SetConnectionData` must
  reference `Unity.Networking.Transport`, or the compiler reports
  `The type 'NetworkEndpoint' is defined in an assembly that is not referenced`.

## 2. Host assumptions to remove

| Host-era code | Dedicated server |
|---|---|
| `StartHost()` | `StartServer()` on the server build, `StartClient()` on every headset |
| Scene loads gated on `IsHost` or `IsClient` | Gate on `IsServer`. A dedicated server is a server but never a client |
| The host spawns its own player | No player on the server; each client asks for its spawn once the networked scene has synced (a `ServerRpc` with `RequireOwnership = false`) |
| Host-only buttons (Start, Restart, kick) | Show them to every player, or to an elected player, and route them to the server with a `ServerRpc` |
| Connection approval registered only on the host's self-approval | Subscribe `OnClientDisconnectCallback` at start-up, or slots are never freed |
| Host migration, fallback-host election, state save and resume | Delete. The server outlives every player |
| `IsMasterClient`-style flags | Always false, or replaced by a server-side role |
| Objects whose ownership moves to the player holding them (grabbables, carried balls) | Set `NetworkObject.DontDestroyWithOwner = true`. NGO destroys every object a disconnecting client owns, so the object vanishes for everyone when its holder leaves. With the flag, ownership returns to the server |
| Physics that only ran on the owner or host | The server now simulates un-held objects. Check in the server log that they come to rest where expected; colliders left as triggers fall through the floor |

Search for `StartHost`, `IsHost`, `IsClient`, `LocalClientId == 0`,
`ServerClientId`, migration, and fallback to find them. Search embedded
packages under `Packages/` too: Meta samples built on
`com.meta.multiplayer.netcode-photon` (Ultimate Glove Ball and others) keep
host start, the migration state machine and the fallback host in its
`NetworkLayer` and `NetworkSession`. Rewrite them in place and keep
`NetworkLayer`'s public events and methods so the game's UI code still
compiles.

## 3. Connection approval

Keep `ConnectionApproval` on, and register
`NetworkManager.ConnectionApprovalCallback` on the server before
`StartServer`: with approval on and no callback, every client is refused.
Approve on the server from the connection
payload (player or spectator, player ID), enforce player and spectator limits
there, and send a reason on refusal so the client stops retrying. Release the
slot in `OnClientDisconnectCallback`.

## 4. Player identity

Do not key players by `clientId` across reconnects: it changes. Use a stable
player ID from the payload (the Platform SDK user ID on Quest). When two
desktop test clients run on one machine they share `PlayerPrefs`; add a
command-line suffix to the stored ID for tests.

Desktop test clients have no Platform SDK user: the user name and ID are
empty, and an empty string written to a `FixedString` network variable can
break player setup. Read `-playerid` and `-name` from the command line in test
builds, with a fallback name.

## 5. Session IDs for invites

Group presence carries a lobby session ID and a match session ID. A friend who
accepts an invite or presses Join receives them in a join intent. Encode the
server address so the joiner can connect without another service:

```
<prefix>-<server id or ip>-<port>     e.g.  srv-203_0_113_7-30197
```

- Set presence after the client connects, with the destination, the session
  ID, and `IsJoinable` true. Meta requires all three for travel to a user.
- On a join intent (cold or warm start), parse the ID, resolve the address,
  leave the current session, and `StartClient` to the new server.
- Keep the party in the lobby session ID and the server in the match session
  ID when the game moves parties between matches; a game with one server per
  party can use the lobby session ID for both.
- Without presence (desktop tests), accept the address on the command line.

## 6. Voice

Voice services keyed by a room name keep working: name the voice room after
the server (for example `game-<server id>`), send it to each client when it
connects, and join it on the client. The server does not join voice.

## 7. Server lifetime

The server stops itself when the match is over: the last player left and a
grace period passed, or nobody joined at all. Then the process exits, so the
container stops and the orchestrator frees the slot.

```csharp
using System.Collections;
using Unity.Netcode;
using UnityEngine;

public class ServerLifetime : MonoBehaviour   // add only on the server
{
    public float emptySeconds = 30;      // after the last player leaves
    public float noPlayerSeconds = 600;  // nobody ever joined
    bool joined, stopping;
    float emptySince;

    void Start()
    {
        DontDestroyOnLoad(gameObject);
        emptySince = Time.realtimeSinceStartup;
        NetworkManager.Singleton.OnClientConnectedCallback += _ => joined = true;
        NetworkManager.Singleton.OnClientDisconnectCallback += _ =>
        {
            // The leaving client can still be listed during this callback.
            if (NetworkManager.Singleton.ConnectedClientsIds.Count <= 1)
                emptySince = Time.realtimeSinceStartup;
        };
    }

    void Update()
    {
        var nm = NetworkManager.Singleton;
        if (stopping || nm == null || !nm.IsServer || nm.ConnectedClientsIds.Count > 0) return;
        if (Time.realtimeSinceStartup - emptySince >= (joined ? emptySeconds : noPlayerSeconds))
            StartCoroutine(Stop(joined ? "match over: empty" : "nobody joined"));
    }

    IEnumerator Stop(string reason)
    {
        stopping = true;
        Debug.Log($"[Server] Stopping: {reason}");
        // If the orchestrator gives the server a stop endpoint, call it here.
        NetworkManager.Singleton.Shutdown();
        yield return new WaitUntil(() => !NetworkManager.Singleton.ShutdownInProgress);
        Debug.Log("[Server] Exiting process (code 0)");
        Application.Quit(0);
    }
}
```

Read the two timeouts from environment variables (for example
`SERVER_EMPTY_SECONDS` and `SERVER_NO_PLAYER_SECONDS`) so tests can shorten
them.
A game with a natural end (final score) can call `Stop` from there too.

## 8. Check

- Local container: the server logs its listen address; two clients connect to
  `127.0.0.1:<port>`; the server counts two connections; both players see
  each other move.
- One client closes cleanly: the server frees its slot at once. A killed
  client is dropped only after the transport's disconnect timeout (about 20 to
  30 s), so a quick rejoin can briefly show one extra connection.
