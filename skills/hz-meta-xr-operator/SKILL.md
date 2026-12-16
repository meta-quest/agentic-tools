---
name: hz-meta-xr-operator
license: Apache-2.0
description: "Drives Meta VR and Horizon OS XR apps from an agent via the Meta XR Operator OpenXR layer and openxr_* MCP tools: setup, head pose, controller input, runtime checks, and multiplayer runs with one connection per player. Use when an agent must play, test, or verify a running XR app, including a host and a client at once. Start here before the other hz-meta-xr-operator-* skills."
allowed-tools: Bash(metavr:*)
---

# Meta XR Operator Usage

Meta XR Operator is an OpenXR API Layer that gives AI agents the ability to perceive, understand, and manipulate VR/AR applications at runtime via MCP tools.

**Key constraint:** Meta XR Operator tools are ONLY available when the VR/XR application is actively running. Tools will return errors if the app is not active; the one exception is the `math_*` tools on a current metavr (below).

## Choosing the entry point

These skills name tools by their raw names (`openxr_get_head_pose`, `unity_get_world_pose`, tools the app registers). Reach them through whatever your host lists:

- **`metavr_xr_tools` and `metavr_xr_call` are listed** (metavr's MCP server): discover with `metavr_xr_tools action=list` (optional `category`: `openxr`, `math` or `app`), inspect one with `metavr_xr_tools action=describe tool=<raw>`, and call with `metavr_xr_call tool=<raw> arguments={...}`, where `arguments` is an object holding the tool's own arguments.
- **Otherwise** (1:1 tools: the Unity or standalone XR Operator MCP Server, or an older metavr) call the listed tool for the raw name: `<raw>` from the Unity or standalone server, `xr_<raw>` from an older metavr.
- **CLI**, in every Meta VR CLI build: `metavr xroperator call <raw> --args '{...}'` prints the result as JSON and exits 6 when no XR app answers. It targets an attached Meta VR device first: add `--device local` for an app on this computer, or, where `metavr xroperator call --help` lists it, `--port <N>` for one on another port.
- **Last resort**, raw HTTP to the app's `http://127.0.0.1:<port>/mcp`: POST `initialize`, keep its `Mcp-Session-Id` response header on every later request, POST `notifications/initialized`, then `tools/list` / `tools/call`, always with `Accept: application/json, text/event-stream`. Send `protocolVersion` `2025-06-18` in `initialize` (if the server rejects it, its error lists the versions it supports); `Session not initialized` means the `notifications/initialized` POST was skipped, so send it on the same session, and `Invalid JSON` usually means shell quoting broke the body, so send the body from a file (`curl --data-binary @file`).

A current metavr computes the `math_*` tools itself, so they work before an app runs; with an older metavr or the Unity or standalone server they need the app too.

**Refresh app tools after launch.** App tools (`unity_*`, the app's own, hardware-specific ones such as gaze) appear only after the app registers them. metavr: `metavr_xr_tools action=list refresh=true`. 1:1 tools (Unity, standalone or older metavr): the host re-lists when the server sends `tools/list_changed`; if tools you expect stay missing, restart the host's MCP server or use the CLI. `metavr xroperator detect` and every CLI call read the live app.

## Setup

Meta XR Operator is available as tools within an MCP server. If the tools are unavailable, prompt the user to do one of the following:

- If using Unity, follow steps within the Meta XR Core SDK's AI Tools Setup window to install the XR Operator MCP Server
- Download the standalone Meta XR Operator package from Meta Developer Center, which contains the XR Operator MCP Server
- Install the latest Meta VR CLI from the Meta Quest Developer Hub (MQDH) or the Meta Developer Center. metavr's own MCP server exposes the Meta XR Operator tools. Run `metavr xroperator status`, and if it shows XR Operator disabled, run `metavr xroperator enable`.

On older Meta VR CLI versions (v1.3.0 to v1.11), the Meta XR Operator package must also be installed as a separate metavr tool: run `metavr tools install xroperator`, then check `metavr xroperator status` and restart the agent's MCP server if the XR tools still aren't listed. Meta XR Operator is not available before v1.3.0.

`metavr xroperator disable` and `metavr xroperator enable` turn the XR tools off and on (older versions call this setting tool federation). `metavr mcp server --no-xr-operator` (`--no-federation` on older versions) also leaves the XR tools out when the server starts.

In Unity, prerequisites are the **Meta XR Core SDK** package and **Meta XR Simulator**; complete setup via the **Meta Project Setup Tool** / **Meta XR Settings** window and check Meta XR Operator's status in the toolbar under **Meta**. These skills ship in the Meta XR Core SDK at `Editor/MetaXROperator/Skills`.

## When to Use

Use Meta XR Operator to **interact with a running XR application at runtime**:

- **Iteration** — Launch the app, verify features, interact, then exit to make changes.
- **Debugging** — Reproduce and investigate runtime bugs by inspecting poses, scene state, and visuals.
- **Test Automation** — Programmatically verify features. See the **hz-meta-xr-operator-unity-test-mechanics** skill for more details.

The app can run in **Meta XR Simulator** or on a **physical device**. With Meta XR Simulator, no physical device or adb connection is needed. For a physical Meta Quest device, see **hz-meta-xr-operator-unity-meta-quest**.

## Multiplayer: One Connection per App

Every running app loads its own Meta XR Operator layer and serves its own MCP endpoint. To drive a host and a client, one agent holds a separate connection to each app; spawning a second agent does not create or select another app, and two connections to the same port drive the same app.

**Give each app its own port before its XR session starts.** The layer serves on `127.0.0.1:8720`, or on the port that the app's own process environment names in `AGENTICXR_MCP_PORT`. Set the variable where that app is launched, for example `AGENTICXR_MCP_PORT=8740` for the host and `8741` for the client (a pin outside 8720-8730 cannot be taken first by another app's fallback, below); setting it in another terminal does not change a running app, though a Unity Editor that is already open can set it in its own process before Play Mode (see **hz-meta-xr-operator-unity-cli-workflow**). Without the variable, a desktop layer from Meta XR Core SDK v210 or later that finds 8720 taken serves on the first free port from 8722 to 8730 and warns `MCP port 8720 is in use, ... Agents reach this app on port <N>`; an older one logs `Failed to start MCP Server`. The layer picks its port again each time the app starts XR (each Play in the Unity Editor), so unpinned ports follow the order in which the apps start, and a host and a client can trade ports after a Stop/Play: pin both ports when roles matter, and leave out 8721, the default port of Web XRSim. When one app already runs unpinned on 8720, pin only the app you add: the first app then finds 8720 free at every restart, and a pin that did not take shows up as a fallback port.

Confirm each port in that app's layer log: `MCP Server started successfully on port <N>`. The layer starts a log folder for each OpenXR instance, named with the time and ending with the app's process ID: `%LOCALAPPDATA%\meta-xr-operator\Logs\api_layer_<time>_<pid>\api_layer.log` on Windows, `~/Library/Logs/meta-xr-operator/` on macOS (a Unity Editor's log has the same lines there), and `~/.local/state/meta-xr-operator/logs/` on Linux (under `$XDG_STATE_HOME` when that is set). On Windows a Unity app first makes a short-lived OpenXR instance, so read that process's newest folder. If an app logs `Failed to start MCP Server`, the port its `AGENTICXR_MCP_PORT` names is taken, or every port the layer tries is, or its layer predates the variable (Meta XR Core SDK v205 and earlier); free a port or update Meta XR Operator before running two apps.

`metavr xroperator status` shows which app is on which port only in a Meta VR CLI whose `metavr xroperator call --help` lists `--port`: that one lists every app on this computer, with its port (`--json` prints them as `xr_apps`), and reaches one with `metavr xroperator detect --port <N>` or `metavr xroperator call <tool> --port <N>`. An older one checks only the app on 8720, or on the port `AGENTICXR_MCP_PORT` names in its own environment, and ignores `--json`. It names each app's process ID when the app's layer reports it, as layers later than Meta XR Core SDK v211 do (`process.id`, and the `mcp_server` port a connection reaches, in `openxr_get_instance_info`). With an older layer, two copies of one app look alike there, so match each port to its process with the layer log folder above, whose name ends with the process ID, and match the process to its project by its window title (on Windows, `Get-Process Unity | Select-Object Id, MainWindowTitle`).

**Open one connection per app.** With a metavr that honors `AGENTICXR_MCP_PORT` (check below), register one `metavr mcp server` per player under different server names, each with its app's port in `AGENTICXR_MCP_PORT`; each server reaches only that app, and both list the same tool names (use metavr's full path as `command` if it is not on the host's `PATH`):

```json
{
  "mcpServers": {
    "xr-host": { "command": "metavr", "args": ["mcp", "server"], "env": { "AGENTICXR_MCP_PORT": "8740" } },
    "xr-client": { "command": "metavr", "args": ["mcp", "server"], "env": { "AGENTICXR_MCP_PORT": "8741" } }
  }
}
```

Check that each server reaches its own port before you rely on it: run `metavr xroperator status` with the same variable in its environment (`AGENTICXR_MCP_PORT=8740 metavr xroperator status` in a POSIX shell, `$env:AGENTICXR_MCP_PORT=8740; metavr xroperator status` in PowerShell). Its `XR Application Server on this computer` line names the URL a server started that way reaches. If it still names port 8720, this metavr ignores the variable and both servers would drive the app on 8720: update metavr, or use one proxy per player as below. Once connected, confirm through each connection that it reaches its own app: layers later than Meta XR Core SDK v211 report the `mcp_server` port in `openxr_get_instance_info`; with older layers, compare each connection's head pose or capture.

Without metavr, or with a metavr that ignores the variable, register the standalone MCP proxy (`meta-xr-operator-mcp-proxy`) once per player the same way, with the app's base URL (`http://127.0.0.1:8740`, no `/mcp`) as its only argument; it does not read `AGENTICXR_MCP_PORT`. It is a stdio MCP server with no `--help`, so a copy started by hand waits on its input; `metavr xroperator status` prints the path of a proxy that `metavr tools install xroperator` installed. From the CLI, `--port <N>` reaches one app. Or call each app's `/mcp` endpoint over HTTP (see Choosing the entry point), keeping a separate `Mcp-Session-Id` per app. Over HTTP, send one call at a time to each device of an app (its head, a controller, a hand): the layer answers a call that overlaps another on the same device with `already in progress` (metavr queues calls per device instead), and a move with `duration_seconds` returns only when the move ends.

**Keep a binding per player** and act only through it: the role (host or client), the app's project path and process ID, its MCP base URL and connection, its XR Simulator runtime endpoint if you use `metavr xrsim` (see **hz-xr-simulator-control**), its session state, the game's own host/client and room state, and its log and evidence folder. A role is not a list position or launch order, and the session handle does not identify an app: two copies can report the same app name and the same numeric handle. `session_handle` selects a session inside the app a connection reaches; it never switches apps.

1. Launch each app with its own port and log (for Unity Editors, see **hz-meta-xr-operator-unity-cli-workflow**). Wait until each log shows the app's port.
2. Through each connection, call `openxr_get_session_info` (wait for `XR_SESSION_STATE_FOCUSED`) and `openxr_get_head_pose`, and list the tools. metavr lists the last known tools while its app is down, so only a successful tool call shows the app is there.
3. Host and join through the game's real input path, then read the game's room or peer state for both players before calling the run multiplayer. Networked apps often need backend credentials, such as matchmaking or platform app IDs; when they are empty and the game stays on a loading screen, ask the user for them. Patching the game's networking changes what you test, so do it only with the user's consent and report it. If each player reports that it hosts a room of one, they are in separate rooms: leave and re-enter through the game's own path, the host first and the client right after.
4. Check input isolation separately from replication. Moving the host's head must not move the client's own head, although the client may show the host's avatar moving. Capture each player's view through its own connection and label every capture with its role. When remote players do not render (for example, an avatar library the Editor lacks on this platform), confirm replication from scene data, game state, or logs instead.
5. After a Stop/Play or a restart, treat the app as new: read its port from its newest layer log (an unpinned app may have moved), reconnect, list its tools, read its session, rebuild its binding, and rejoin if the game's own state shows that player left. While the app restarts, calls fail: over HTTP the connection is refused and then the old session gets `Session not found`, so initialize a new one; through an MCP server they return `Server unavailable` until the server reconnects by itself, and the CLI exits with code 6. A restart drops the input you injected and gives the session a new handle; release with the new one. Never send a role's actions to whichever app still answers.
6. Release input on every app you drove, each through its own connection (see Session Cleanup), and report the result per role.

## Orientation & Navigation

- **Check for a scene-specific skill first.** Scenes sometimes ship their own skill in or near the scene's location. Before starting, take a brief moment to locate the scene and see if such a skill exists.
- **Start by orienting yourself.** Use `openxr_get_head_pose` + `openxr_capture_composited_image` to see where you are.
- **Use data before vision.** Query scene data (`unity_get_scene_root_objects`, `unity_get_children`, `unity_get_world_pose`) to understand layout via coordinates, then confirm visually with screenshots.
- **Don't guess positions** — always use `unity_get_world_pose` for both target and rig. Check positions relative to the camera rig, not world origin.
- **If you can't find something visually**, step back to get a wider field of view. If still not found after 2-3 screenshots, use data tools to get coordinates and navigate there directly.

For detailed coordinate math and controller positioning, see **hz-meta-xr-operator-coordinates**. For aiming grabbed objects (guns, tools), see **hz-meta-xr-operator-grabbed-objects**.

## Verification

- **Verify both via data AND visually.** Confirm results using coordinate/scene-data tools AND compositor screenshots.
- **Take screenshots after key interactions** to verify visual state matches expectations.
- **Check for visual artifacts** (aliasing, noise) by capturing screenshots from multiple angles.

## Input Simulation

XR Operator provides tools for AI agents to fully drive and inject simulated inputs for a variety of input methods without requiring physical devices, controllers, or hands.

- **Smooth movements:** Use the `duration_seconds` parameter on `openxr_set_head_pose` and `openxr_set_controller_pose` for realistic motion.
- **Controller input values:** Buttons are 0/1, Trigger/Grip are 0.0–1.0, Thumbstick is -1.0 to 1.0 on each axis.
- **Thumbstick axes:** each `openxr_set_controller_input` call sets one axis (`sub_component` `X` or `Y`), and the runtime then puts the other axis back to 0, so the stick holds only the last axis you set and cannot hold a diagonal. Drive one axis at a time; an `auto_release` of one axis also centers the other.
- **A head move carries the controllers.** `openxr_set_head_pose` moves the controllers you drive by the same movement, so whatever the app drives from a controller (a pointer, a paddle) moves too. Driving one controller (a pose or an input) takes over both; while you drive neither, the first head move leaves both inactive until you pose them. Set the controller poses again after a head move when their position matters; in a multiplayer isolation check, judge by the other player's state, not the mover's.
- **Hold inputs across frames** — setting an input to 1 and immediately to 0 may be missed by `Update()`.
- For information about simulating hand tracking and gaze, including custom hand gestures (hand presets), see the **hz-meta-xr-operator-hand-tracking** skill.

Note: **You drive simulated devices — nothing needs to be "active" first.** Every pose and input you set is injected into the app, which observes it exactly as if it came from real hardware. Invalid, untracked, or non-active inputs for controllers and hands might be normal on a fresh session - not errors. Just set a controller or hand pose, and the respective input should become active. Only if the app still doesn't respond *after* you drive input should you suspect project config; for a Unity project, see Input under Unity Gotchas in **hz-meta-xr-operator-unity-cli-workflow**.

## Session Cleanup

**Always release input ownership before ending an agent session or handing control back to the user.** After the last simulated input, while the XR app is still running, call `openxr_release_input_devices` with the same `session_handle` used for the interaction (omit it to use the current active session). Do this before the final response or stopping Play Mode, including when an interaction fails or you stop early. This applies to every agent backend, including Codex and Claude, in both Meta XR Simulator and on physical devices.

- This restores both controllers to the runtime's live user input and clears simulated controller and hand poses. Stopping tool calls, resetting a controller pose, or releasing a trigger/grip does **not** release input ownership; controllers can remain frozen or disappear.
- In current Meta XR Simulator releases, the headset comes back after a release but the simulator's own controllers stay inactive (not tracked) until the app restarts or the Editor enters Play Mode again, although `metavr xrsim runtime status` still reports them active. When a person takes over after you, tell them so; do not read the missing controllers as a failed release.
- Check that the tool reports `success: true` before claiming control has been returned. If release fails, retry after addressing the reported error; if it remains unavailable or fails, report that cleanup did not complete rather than claiming success.
- Do not inject further input after release unless starting another interaction; release again when that interaction ends. Releasing already-released devices is safe.
- With several apps, release on each one through its own connection; a release reaches only the app behind that connection.

## Common Pitfalls

- **Tools only work when the app is running** (except `math_*` on a current metavr). Connection errors mean the app may have stopped.
- **Agents sharing the default port drive the same app.** Give each app its own port and connection (see Multiplayer).
- **UI that follows the head keeps moving after you turn it.** Wait until the target's position stops changing before you aim, then correct the aim by where the app's ray actually ends on the target: on a small button or a tilted panel the ray can end a centimeter or two away from the point you aimed at.
- **A curved Interaction SDK panel is drawn away from its Canvas.** `unity_get_world_pose` and `unity_find_interactables` give the Canvas's own position, but the app draws that Canvas onto a curved mesh elsewhere, and its rays hit the mesh. Aim by where the app's ray or cursor ends, checked on a screenshot, not at the button's Canvas position.
- **Check a tool's result, not only the exit code.** On a layer from Meta XR Core SDK v210 or earlier, many rejected calls (a wrong argument, no session, a refused path) come back without `isError`, so `metavr xroperator call` exits 0; treat a result whose text starts with `Error:` as a failure. metavr checks top-level arguments against the tool's input schema and refuses unknown or mistyped ones, but an older metavr passes them on and the layer ignores unknown ones without an error, so take parameter names from the tool's description.
- **Saving a capture.** On Linux and macOS, `output_path` on `openxr_capture_composited_image` must be directly under `$XDG_RUNTIME_DIR/agentic_xr-captures` (`~/.cache/agentic_xr-captures` when that is unset) or under the absolute folder that `AGENTICXR_CAPTURE_OUTPUT_DIR` names in the app's environment. On Windows, a layer from Meta XR Core SDK v211 or earlier accepts it only directly under that variable's folder as the app's environment had it when the app started (a variable set later from inside an open Editor is ignored); a later layer saves directly under `%LOCALAPPDATA%\meta-xr-operator\Captures`, or under that variable's folder, read at each capture. Otherwise keep the inline image; lower `max_dimension` to keep a PNG inline, since a large one falls back to JPEG.
- **Coordinate systems matter.** OpenXR is right-handed (-Z forward). Unity is left-handed (Z forward). See the **hz-meta-xr-operator-coordinates** skill for conversion.
