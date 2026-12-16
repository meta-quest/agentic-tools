# Worked Example: Deploy on Edgegap

One way to run the server image from this skill: [Edgegap](https://edgegap.com)
orchestrates one container per match near the players and removes it when the
process stops. This is the path used for the open-source dedicated-server fork
of Meta's Ultimate Glove Ball sample:
https://github.com/edgegap/netcode-game-sample-unity-ngo-ultimate-glove-ball.
Its `CHANGES.md` lists every file changed, with the reason.

Facts below come from https://docs.edgegap.com. Check them there before
relying on them.

## 1. Build and upload with the Unity plugin

Add the Edgegap Unity plugin and, for matchmaking, the Edgegap Unity SDK to
`Packages/manifest.json`:

```json
"com.edgegap.unity-servers-plugin": "https://github.com/edgegap/buildtool-unity-plugin.git",
"com.edgegap.unity-sdk": "https://github.com/edgegap/sdk-unity-sessions-matchmaker-server-browser.git"
```

In **Tools > Edgegap Server Hosting**: **Sign in with Edgegap**, then **Build
server** (Linux Dedicated Server, output `Builds/EdgegapServer/ServerBuild`),
**Containerize with Docker**, and **Upload image and Create app version**. The
plugin's Dockerfile runs the server as the container's main process.

App version: port **7777**, protocol **UDP**, named `gameport`. Set a maximum
duration for test versions so a forgotten server stops on its own.

## 2. Injected variables the server reads

Edgegap injects these into every deployment (with a port named `gameport`):

| Variable | Use |
|---|---|
| `ARBITRIUM_PORT_GAMEPORT_INTERNAL` | Port to listen on inside the container (7777) |
| `ARBITRIUM_PORT_GAMEPORT_EXTERNAL` | Random external port clients connect to |
| `ARBITRIUM_PUBLIC_IP` | Public IP clients connect to |
| `ARBITRIUM_REQUEST_ID` | Deployment ID; the URL is `{ARBITRIUM_REQUEST_ID}.pr.edgegap.net` |
| `ARBITRIUM_DELETE_URL`, `ARBITRIUM_DELETE_TOKEN` | Self-stop: `DELETE` the URL with the token in the `Authorization` header |

Listen on `0.0.0.0` and `ARBITRIUM_PORT_GAMEPORT_INTERNAL`. When the arena is
empty after the last player leaves (for example 30 s), or when the match ends,
call the self-stop URL and exit. Never log the delete token.

## 3. Direct deploy for a first test

Deploy the version near your own IP from the dashboard or the plugin's
**Deploy to cloud**, wait for **Ready**, then connect two clients to
`<public ip>:<external port>`. Unity Transport needs the IP, not the URL.
Close both clients and confirm the deployment stops itself.

## 4. Matchmaker for Quick Match

1. Write a matchmaker configuration with your application name and version.
   The Ultimate Glove Ball fork's `matchmaker-config.json` has two profiles:
   `quick` (2 to 6 players) and `private` (1 player; friends join by invite).
2. On the Matchmaker dashboard page, **Create Matchmaker**, upload the file,
   **Create and Start**. Copy the **API URL** and **Auth Token**.
3. Clients create a ticket with the profile, wait for the assignment, and
   connect to the assigned IP and port. The Edgegap Unity SDK wraps this.
4. Pass the URL and token to test clients on the command line rather than
   committing them to a public repository.

## 5. Invites

Put the deployment ID and external port in group presence (for example
`edgegap-<request id>-<port>`). The joining client resolves
`<request id>.pr.edgegap.net` to an IP and connects on that port.

## 6. Clean up

Stop every test deployment you started, and delete test app versions you no
longer need.
