# Containerize the Server Build

## 1. Dockerfile

```dockerfile
FROM ubuntu:22.04
ARG DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y ca-certificates && \
    update-ca-certificates && apt-get clean
COPY Builds/Server/ /app/
RUN chmod +x /app/Server
WORKDIR /app
# exec: the server is PID 1 and receives SIGTERM when the orchestrator stops it.
CMD ["/bin/bash", "-c", "exec /app/Server -batchmode -nographics -logFile - $SERVER_ARGS"]
```

- **Never print the environment** at start-up (`env`, `printenv`): orchestrators
  inject per-deployment secrets such as self-stop tokens.
- `-logFile -` sends the player log to stdout, so `docker logs` and the
  orchestrator's log view show it.
- `ca-certificates` lets the server call HTTPS APIs (self-stop, backend).
- Build for `linux/amd64`: `docker build --platform linux/amd64 -t game-server:<tag> .`
- Tag every image with a unique build ID (for example a UTC timestamp), never
  `latest`.

## 2. .dockerignore

The build context is the project root; without this, Docker sends the whole
Unity project.

```
*
!Builds/Server/**
Builds/Server/*_DoNotShip
```

## 3. Ports

Declare the game port as **UDP** (Unity Transport and Fusion both use UDP).
Read the port from an environment variable the orchestrator sets, with a
default for local runs, and listen on `0.0.0.0`.

## 4. Local run

```bash
docker run -p 7777:7777/udp -e GAME_PORT=7777 game-server:<tag>
```

Check the log for the listen line and the first scene, then connect two
clients to `127.0.0.1:7777`. Stop the container when done.

## 5. Size

A Unity Linux server for a Quest game is typically a few hundred MB. Exclude
`*_BurstDebugInformation_DoNotShip` and test data; keep the build folder flat.
