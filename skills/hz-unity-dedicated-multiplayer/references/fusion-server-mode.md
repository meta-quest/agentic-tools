# Photon Fusion 2 in Server Mode

A Fusion dedicated server is a `NetworkRunner` started with
`GameMode.Server`. It connects to Photon Cloud in one region and registers a
session; clients start `GameMode.Client` with the same session name, Photon
matches them, and the runners then talk directly over UDP, or through a Photon
relay when a direct path fails. Matchmaking stays on Photon Cloud.

## 1. Start the server

```csharp
var runner = gameObject.AddComponent<NetworkRunner>();
await runner.StartGame(new StartGameArgs
{
    GameMode = GameMode.Server,
    SessionName = sessionName,             // unique per server, e.g. the server id
    Address = NetAddress.Any(port),        // bind every interface on the internal port
    SceneManager = gameObject.AddComponent<NetworkSceneManagerDefault>(),
});
```

- **Bind `0.0.0.0` (`NetAddress.Any`) or leave the address empty.** Binding
  `127.0.0.1` starts the server but forces every client through the relay;
  binding the public IP fails with `Failed to bind socket`, because a container
  does not own that address.
- Fusion finds its public address by itself. Set `CustomPublicAddress`
  (public IP and external port) only if a network needs it.
- Use a **fixed region** that clients also use, or clients get `GameNotFound`.
  App ID, App Version, and region must match between server and clients.

## 2. Build

- Build the **Dedicated Server** subtarget so `UNITY_SERVER` is defined, and
  detect the server with it at start-up.
- Use **IL2CPP** for the server and test clients unless a Mono build has been
  tested with RPCs: on Mono, Fusion RPCs have failed with
  `MethodAccessException ... CheckInvokeRpc`.
- Linux IL2CPP from Windows or macOS needs Unity's Linux toolchain package.

## 3. Host-mode code to change

| Host or Shared mode | Server mode |
|---|---|
| `GameMode.Host` / `GameMode.Shared` | `GameMode.Server` on the server, `GameMode.Client` on headsets |
| `runner.IsSharedModeMasterClient`, host checks | `runner.IsServer` |
| The host spawns its own player in `OnPlayerJoined` | Spawn only for joining clients; the server has no local player |
| State authority on clients (Shared mode) | State authority on the server; clients send input |
| Host migration callbacks | Delete |

## 4. Invites

Put the session name in group presence (match or lobby session ID). On a join
intent, start a `GameMode.Client` runner with that session name.

## 5. Check

- Two clients join one server and report a direct connection
  (`runner.CurrentConnectionType == Direct`). On a local Docker Desktop test,
  clients on the same machine may show `Relayed`; that is a loopback artifact.
- The server ends the match by shutting the runner down and exiting.

Sources: https://doc.photonengine.com/fusion/v2 and the `Fusion.Runtime.xml`
API docs shipped with Fusion.
