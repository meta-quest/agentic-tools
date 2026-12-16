---
name: hz-xr-simulator-control
license: Apache-2.0
description: "Drives a running Meta XR Simulator with `metavr xrsim` for Meta VR and Horizon OS (input, layers, runtime state) and picks between xrsim, ssim, capture, and tapedeck. Use when work targets a simulated device, xrsim fails to connect, or for Meta XR Operator issues in a simulator session. To install, use hz-xr-simulator-install-and-configure."
allowed-tools: Bash(metavr:*)
---

# XR Simulator Control

`metavr` is overwhelmingly a **physical Meta VR device** CLI: `device`, `app`, `capture`, `input`,
`log`, `files` and `ui` all talk to a device over ADB. `xrsim` is one group among them and drives a
**simulated** device instead. Choosing the wrong group is the most common failure here, and it
is quiet: `metavr device list` prints `No devices connected` and exits 0, so the wrong answer
looks healthier than the right one.

This skill drives a simulator that already exists. Installing one, or wiring it into a project,
belongs to `hz-xr-simulator-install-and-configure`.

## Which Command Group

| The goal concerns | Use | Not |
|---|---|---|
| The simulated device model, IPD, refresh rate | `metavr xrsim device …` | `metavr device …` (physical, ADB) |
| The simulator frontend process | `metavr xrsim app …` | `metavr app …` (APKs on a device) |
| Simulated hands and controllers | `metavr xrsim input …` | `metavr input …` (keyevents to hardware) |
| The simulator's synthetic room | `metavr xrsim env …` | — |
| Compositor layers, simulated frame rate | `metavr xrsim layer` / `xrsim runtime fps` | — |
| The simulator's own logs | `metavr xrsim runtime logs` | `metavr log` / `metavr adb logcat` (device logcat) |
| Recording and replaying an app's OpenXR calls on a real device | `metavr tapedeck` | `metavr xrsim` (no call-stream capture) |
| The SpatialSim emulator | `metavr ssim` | `metavr xrsim` (a **different** simulator) |

Read the `Use` column as the right tool for that goal and `Not` as the one you might reach for by
mistake. The last two rows are in this table because they are the mistakes, not because they are
this skill's job.

Three are worth stating outright, because a plausible command exists on both sides:

- **"Record an OpenXR session"** means `tapedeck`, which captures and replays an app's OpenXR call
  stream on a physical device. To record what the simulator shows, ask the user to record the
  simulator window with their screen recorder.
- **"The simulator"** is ambiguous inside this binary. `ssim` is the SpatialSim emulator, `xrsim`
  is the Meta XR Simulator.
- **`device`, `app` and `input` exist both at the top level and under `xrsim`**, so the same verb
  means different things depending on the group. `capture` does not: there is no `xrsim capture`.

## Command Prerequisites

Once you are inside `xrsim`, what a command needs decides which error you get.

| Tier | Commands | Needs |
|---|---|---|
| Local | `readme`, `runtime logs` | nothing running |
| Lifecycle | `app launch`/`quit`/`ensure-running` | nothing running — these *manage* the frontend |
| System | `runtime activate`/`deactivate` | Windows/macOS administrator rights; see [Activating the Runtime](#activating-the-runtime) for frontend requirements |
| Frontend | `runtime list`, `env set`/`list` | the frontend app, which the `meta-xr-simulator` package for Linux does not have |
| Runtime | `runtime ping`/`status`/`info`/`fps`, `device *`, `input *`, `layer *` | a connected XR app, and the frontend except on Linux |

`runtime ping`, `status` and `info` answer *whether* a runtime is attached, so newer metavr versions
report a down frontend or a missing app instead of failing; see
[Reading Liveness Answers](#reading-liveness-answers). The rest of the runtime tier still fails.

`device list` and `device refresh-rates` read like static catalogs but come from the live runtime.
`input sources` prints a fixed list yet still needs a connection, because the `input` group opens
one before it dispatches.

Two that a reasonable guess gets wrong in the other direction:

- **The `app` group is how you fix a down frontend, not something blocked by one.** `app launch`
  and `app ensure-running` start it if it is absent. Follow
  [Safe Frontend Shutdown](#safe-frontend-shutdown) before `app quit`. Treating
  lifecycle commands as frontend-tier rules out the recovery.

Each error names exactly one hop, so do not retry blindly. Newer metavr versions report the first
two rows from `runtime ping`/`status`/`info` as a `state` with exit 0 instead of an error.

| Message | What broke | Fix |
|---|---|---|
| `XR Simulator is not running…` | nothing listening on the frontend port | `metavr xrsim app launch`, or pass `--port` |
| `XR Simulator is running but no app is connected…` | frontend up, no OpenXR app attached | launch the app under test |
| `Runtime at <addr> is no longer responding…` | the attached app died, or it restarted its XR session and its runtime moved to a new endpoint | if the app still runs, read its new endpoint from its XR Simulator log; otherwise restart it. The stale endpoint clears itself |
| `Meta XR Simulator is not installed in a registered system or MQDH location` | the frontend binary was never found | an install problem — see `hz-xr-simulator-install-and-configure` |
| `sudo: a terminal is required…`, `XR Simulator … needs administrator rights…`, or `failed to run XR Simulator … script` with `Operation not permitted` | `runtime activate`/`deactivate` needs administrator rights or the sandbox blocks `sudo` | do not retry. On macOS, for `activate` and an app you start yourself, start the app with `XR_RUNTIME_JSON` instead; otherwise ask the user to rerun whichever command failed once in their own terminal; see [Activating the Runtime](#activating-the-runtime) |
| `Meta XR Simulator for Linux is not installed` | `runtime activate` on Linux found no XR Simulator for Linux | `metavr tools install xrsim` |
| `XR Simulator for Linux is never the system OpenXR runtime…` | an older metavr on Linux, which cannot activate | start the app with `XR_RUNTIME_JSON` set to the path the error prints; when it prints none, `metavr tools install xrsim` installs XR Simulator and prints it |
| `timed out waiting for device to become <device>` | for 5 seconds, `device set --wait` saw the device neither running nor saved for the app's next start: another client saved a different device, or reading the device kept failing, as when the app quit. Older metavr builds fail this way on every switch while an app runs, though the device was saved (see [Two Things That Bite](#two-things-that-bite)) | check the app with `runtime status`. If no app is connected, start the app again and check its device with `runtime status`. If it runs, run `device set --wait` once more; if that times out too, or the build is older, do not retry: restart the app, then check its device with `runtime status` |
| `The running XR Simulator is too old…`, `… failed: the running XR Simulator is too old for this command…`, or `GetActivationInfo failed…may not support this RPC` | the frontend predates the RPC the command needs | `metavr tools update xrsim`, then restart it |
| `… failed: XR Simulator refused the connection because it did not look local…` | the frontend's local-only check refused metavr's connection | run metavr on the same computer as XR Simulator, with no VPN or proxy intercepting connections to 127.0.0.1 |
| `…did not become reachable on port <port>…` | the frontend never answered on its port | if the message says a MetaXRSimulator process is already running: when the user has a simulator on another port, retry with `--port <that port>`; otherwise follow [Safe Frontend Shutdown](#safe-frontend-shutdown), then relaunch once. If no process was running, read `runtime logs` and run `app ensure-running` once. If either path fails the same way, stop and report the log tail |

**Check liveness before asking for runtime data.** On older metavr versions a refused connection
returns `XR Simulator is not running` immediately; newer versions answer `runtime ping`, `status`
and `info` with exit 0 and a `state` of `not_running` or `no_app_connected` instead (see
[Reading Liveness Answers](#reading-liveness-answers)). `--timeout` is the total connection
budget rather than a fresh budget for every retry. `runtime ping` reports which hop is missing,
and `runtime status` is only useful once a runtime is attached.

So diagnose in tier order — cheapest first, stopping at the first failure or not-attached answer
(a non-zero exit, or exit 0 with a `state` of `not_running` or `no_app_connected`). `[]` from `runtime list` is not a stop: run
`runtime ping` next, which tells a down frontend from a missing app:

```bash
metavr xrsim runtime logs                             # local: paths resolve with nothing running
metavr xrsim runtime list --format json --timeout 2   # how many runtimes?
metavr xrsim runtime ping --format json               # attached? see Reading Liveness Answers
metavr xrsim runtime status --format json             # only once a runtime is attached
```

`runtime logs` goes first precisely because it is the one that still answers when everything else
is down: when `runtime list` fails or prints `[]` with `XR Simulator is not running` on stderr, or
`runtime ping` reports `state: not_running`, the log paths are what say *why* the frontend will not come up,
and the `XR Simulator is not running` row above cannot tell you that.

`runtime list` returning `[]` means no app is connected. On older metavr versions it also proves
the frontend is up, because a down frontend fails the command; newer versions print `[]` for a down
frontend too, with `XR Simulator is not running` on stderr, so read `runtime ping` to tell the two
apart. More than one entry is its own trap: the runtime-tier groups follow the frontend's *current*
endpoint, so pin one with `--runtime-addr` rather than guessing which answered.

### Reading Liveness Answers

Treat a runtime as attached only when the command exits 0 **and** its JSON says so. Do not rely on
the exit code alone: older metavr versions fail when nothing is attached, and newer ones exit 0 and
report the state.

| Command (`--format json`) | Attached | Not attached |
|---|---|---|
| `runtime ping` | exit 0 and `"message": "pong"` | non-zero exit with `XR Simulator is not running…` or `…no app is connected…`, or exit 0 with a `state` of `not_running` or `no_app_connected` |
| `runtime info` | exit 0 and `"runtime_connected": true` | same as `ping` |
| `runtime status` | exit 0 and `"state": "connected"` (newer metavr) or no `state` field (older) | same as `ping` |

`state` is `not_running` (frontend down: run the `start_command` it prints, such as
`metavr xrsim app launch`) or `no_app_connected` (frontend up: launch the app under test); an
attached `runtime status` on newer metavr says `connected`.
`simulator_running` and `app_connected` say the same as booleans. `runtime status` checks its
`device`, `input` and `fps` sections separately: a section left `null` with `device_error`,
`input_error` or `fps_error` set is a degraded but attached runtime, not a missing one (`status`
exits non-zero only when all three fail). When polling for an app to attach, wait for `pong`, not
for exit 0, and poll only while the answer is `no_app_connected` after launching the app;
`not_running` means run the `start_command` first. That wait is the one exception to the rule
below: after launching the app, re-poll `runtime ping` a few seconds apart for up to a minute
while it answers `no_app_connected` (older metavr: a non-zero exit with `…no app is connected…`);
if it still does, treat that as one failure.

The `meta-xr-simulator` package for Linux has no frontend, so there `runtime list` says `XR
Simulator is not running`. Skip it: once the app runs, `runtime status` reaches its runtime
directly when metavr finds the package (installed by apt or by `metavr tools install xrsim`), at
`127.0.0.1:50051`, where the package's default configuration serves it. Otherwise, or if `runtime
status` also says `XR Simulator is not running` while the app runs, pass `--runtime-addr` with the
first address in the `SimRpc server started on <address>` line of the app's runtime log (`metavr
xrsim runtime logs` gives the log's path). When the configuration sets a port, the line can name two,
as in `SimRpc server started on 127.0.0.1:50052 and [::1]:50052`; take the first. That port is
`rpc.port` from `$XDG_CONFIG_HOME/MetaXR/MetaXrSimulator/persistent_data.json` (by default under
`~/.config`), as in `{"rpc": {"port": 50052}}`, when that file sets one.

**Change state before checking again.** After a frontend-tier or runtime-tier failure, do one of
these first: run `app ensure-running`, launch the app under test, or ask the user. An exit-0 answer
with a `state` of `not_running` or `no_app_connected` counts as a failure here. The timed wait for a just-launched app above is
the one exception, in either CLI form. Never repeat `runtime list`, `runtime ping` or
`runtime status` without a state change in between. Stop after two identical failures and report
the message.

## Activating the Runtime

An OpenXR app loads XR Simulator only while XR Simulator is the active OpenXR runtime, or when the
app is started with `XR_RUNTIME_JSON` set to XR Simulator's runtime manifest. Activation lasts until
`runtime deactivate`. When it is needed, run it in this order:

Launch the frontend before activation. Skip this launch only when
`metavr xrsim readme` explicitly says that `runtime activate` and
`runtime deactivate` do not need the frontend running. If the readme does
not state that exception, the frontend is required:

```bash
metavr xrsim app launch
```

Activate the runtime once:

```bash
metavr xrsim runtime activate   # on macOS, not for an app you start yourself (see below)
```

After activation succeeds, ensure the frontend is running with
`metavr xrsim app ensure-running`, then start the XR app in the Editor or as a
desktop build and check that its runtime is listed:

```bash
metavr xrsim runtime list --format json
```

On Linux the `meta-xr-simulator` package has no frontend: skip `app launch` and
`app ensure-running`, and check the app with `metavr xrsim runtime status` instead of
`runtime list`.

On macOS and Windows, activation and deactivation need administrator rights: a UAC prompt on
Windows, and on macOS a `sudo` password that only a person at a terminal can type. When either
fails for that reason, do not retry it or run `sudo` yourself. For `activate` on macOS and an app
you start yourself, use `XR_RUNTIME_JSON` instead, as below. Otherwise, ask the user to rerun the
failed command once in their own terminal, or the `sudo sh '…'` command the error prints. The
`metavr_run` MCP tool runs activation only on Linux and refuses it elsewhere for the same reason.

- **macOS:** an agent cannot type the `sudo` password activation needs, so:
  - **An app you start yourself** (a desktop build, `hello_xr`, a test binary): do not run
    `runtime activate`. Start the app with `XR_RUNTIME_JSON` set to the installed copy's runtime
    manifest, `Contents/Resources/MetaXRSimulator/meta_openxr_simulator.json` inside the app
    `metavr tools info xrsim` shows as `Install Path`, by default
    `/Applications/MetaXRSimulator.app/Contents/Resources/MetaXRSimulator/meta_openxr_simulator.json`.
    Quote the path: a copy under `~/Library/Application Support` has a space in it. The variable
    needs no administrator rights and applies to that process alone, which connects to the frontend
    like any other app:

    ```bash
    metavr tools info xrsim                   # Install Path: the app, by default /Applications/MetaXRSimulator.app
    metavr xrsim app launch
    XR_RUNTIME_JSON='<Install Path>/Contents/Resources/MetaXRSimulator/meta_openxr_simulator.json' ./my_openxr_app &
    metavr xrsim runtime list --format json   # the app's runtime should be listed; stop the app when done
    ```

    Only a process started with the variable sees it: an app that is already running, such as a
    Unity Editor the user opened, does not.
  - **An app the user starts:** in the Unity Editor, enabling Meta XR Simulator through the Meta XR
    SDK, as `hz-xr-simulator-install-and-configure` describes, sets `XR_RUNTIME_JSON` inside the
    Editor, with no administrator rights. Anything else the user starts, such as the Unreal Editor
    or a build they launch, needs XR Simulator active: run `metavr xrsim runtime activate` once, and
    if it fails for lack of administrator rights, ask the user to run it in their own terminal.
  - When XR Simulator already is (or, for `deactivate`, is not) the active runtime, nothing runs
    and nothing asks (`changed: false`). Without a terminal, as in an agent's shell, a switch that
    needs the password fails at once with the `sudo sh '…'` command to run.
- **Linux:** no root and no prompt. `activate` makes XR Simulator the current user's OpenXR runtime
  by linking `$XDG_CONFIG_HOME/openxr/1/active_runtime.json`, by default
  `~/.config/openxr/1/active_runtime.json`, to the installed XR Simulator for Linux, and
  `deactivate` puts back what that file selected before. The switch persists: apps the user starts
  that would otherwise run on SteamVR or Monado load XR Simulator, unless started with
  `XR_RUNTIME_JSON`. So when you start the app yourself, prefer `XR_RUNTIME_JSON` for that process
  alone, set to `xrsim/meta_openxr_simulator.json` under the package's folder: `/opt/meta/xr-simulator`
  for the `meta-xr-simulator` package, or the copy `metavr tools install xrsim` unpacked, by default
  `~/.local/share/metavr/tools/xrsim/opt/meta/xr-simulator`. `metavr xrsim app launch` reports the
  folder it finds as `linux_package`. When you do activate,
  tell the user, and deactivate when you are done. The `meta-xr-simulator` package registers XR
  Simulator as a system-wide runtime, so apps can still get it after `deactivate`; the output's
  `warning` then says so, and choosing another runtime is the user's call
  (`sudo update-alternatives --config openxr1-active-runtime`, or their own
  `active_runtime.json`).

A build whose `metavr xrsim readme` does not say that on Linux they switch the runtime for the
current user is older and cannot activate on Linux: start the app with `XR_RUNTIME_JSON` set
instead, as `hz-xr-simulator-linux-vm` describes.

## Safe Frontend Shutdown

Check `metavr xrsim app quit --help` first. On versions that list `--all`, scope routine shutdown
to the frontend's port. The default sends a close request so a live OpenXR session can tear down
cleanly.

On older versions, including 1.8, `--all` is absent and `app quit` can stop every instance, with or
without `--force`. Ask the user before any quit, explicitly including other simulator and attached
Unity sessions in the request.

These examples require a version whose help lists `--all`:

```bash
metavr xrsim --port 33794 app quit
```

Only after graceful close fails:

```bash
metavr xrsim --port 33794 app quit --force
```

Only after the user consents to stopping every simulator session:

```bash
metavr xrsim app quit --all
```

On versions with scoped shutdown, the quit report names the `pid` and whether the operation was
`forced`, alongside `was_running`, `killed`, and `confirmed_stopped`. For `--all`, the table renders
`all` in the PID column; the JSON payload omits the internal scope marker.

## Two Things That Bite

1. **A new device reaches a running app only when the app restarts.** XR Simulator gives an app its
   device when the app creates its OpenXR instance, so after `device set` a running app keeps the
   old one, and `runtime status` reports it, until it restarts: in the Unity Editor, exit and
   re-enter Play mode; restart Unreal Editor; restart any other app. With `--wait`, `device set`
   returns once XR Simulator reports the new device as the one the app runs or the one saved for
   its next start, and fails after 5 seconds when it reports neither or reading the device keeps
   failing (see the error table). A build
   whose `metavr xrsim device set --help` does not say that a running app uses the device after it
   restarts is older: its `--wait` fails on every switch while an app runs, though the device was
   saved. With `--wait`, `device ipd` and `device refresh-rate` return once the runtime reports the
   new value.
2. **`runtime status` can exit 0 after a section fails.** It queries device, input and FPS
   separately and fails only when all three fail, so check `device_error` / `input_error` /
   `fps_error`, not just the exit code.

## Several Apps at Once

Each XR app loads its own runtime, and several apps can share one frontend, as the host and
client of a multiplayer test do. Each runtime serves its own RPC endpoint unless the apps share an
XR Simulator configuration that fixes the RPC port (`rpc.port`): then both runtimes listen on that
one port and a `--runtime-addr` with it can reach either app, so drive and capture each app
through its own Meta XR Operator connection instead (see hz-godot-vr-on-xr-simulator).
Runtime-tier commands follow the frontend's current endpoint, so pin each one to the app you mean:

```bash
metavr xrsim --port 33794 runtime list --format json
metavr xrsim --runtime-addr "$HOST_RUNTIME" runtime status --format json
```

Match endpoints to apps through each app's own XR Simulator log: its file name carries the app's
process ID, and it records the endpoint (`SimRpc server started on …`). A Stop/Play or an in-place
XR restart starts a new runtime in the same process and logs another such line, so read the endpoint
again after one. The Meta XR Operator URL, the app's name, and the order of `runtime list` do not
identify a runtime. `--runtime-addr` belongs on runtime-tier commands; `runtime list`, `env`, and
`app` talk to the frontend. To capture one app,
use that app's Meta XR Operator connection.

## Meta XR Operator Preconditions

Meta XR Operator drives the app under test through an OpenXR API layer inside the app, and must be
enabled in metavr. Before calling its tools, run `metavr xroperator status` once; if XR Operator is
disabled, run `metavr xroperator enable`. On Meta VR CLI v1.11 and earlier, also run
`metavr tools install xroperator`, then restart the agent's MCP server if the XR tools still aren't
listed.

The status server line checks only the app on port 8720 (or the port in `AGENTICXR_MCP_PORT` in
metavr's environment, on CLI versions that support it). Apps on other ports show `inactive`.

| Message | Fix |
|---|---|
| `unrecognized subcommand 'xroperator'` | update metavr (`metavr update`, or `npm update -g metavr` for npm), then run `metavr xroperator status` again |
| `Meta XR Operator MCP proxy is not installed` | `metavr tools install xroperator` (installs the XR Operator package). If the XR tools still aren't listed, restart the agent's MCP server |
| status shows XR Operator `disabled` or tool federation `disabled` | `metavr xroperator enable`. If the XR tools still aren't listed, restart the agent's MCP server |
| `Agentic XR detect failed (is the XR app running with the layer?)`, or status shows the server `inactive` | the app under test must include the Meta XR Operator layer and be running with an active XR session (see below) |

- **Unity:** with Meta XR Core SDK v207 or later, click **Activate XR Operator** in the **AI Tools**
  panel and fix the **Meta XR Operator** rules in the Project Setup Tool. Enter Play mode with
  XR Simulator active.
- **Other OpenXR apps:** use the standalone Meta XR Operator distribution. For its setup steps, run
  `metavr docs search "Meta XR Operator standalone"`.

For physical-device setup, run `metavr docs search "Meta XR Operator on device"`.

If the server is still `inactive` after these steps and no app serves on another port, ask the user
to start the app rather than polling `status` again.

metavr's Meta XR Operator tools reach the app at the URL that `metavr xroperator status` prints.
Another app, such as a second player started with its own `AGENTICXR_MCP_PORT` or moved to the first
free port from 8722 because 8720 was taken, needs its own connection: with a metavr that honors
`AGENTICXR_MCP_PORT`, run one `metavr mcp server` per app with that app's port as
`AGENTICXR_MCP_PORT` in its environment. Check that first: `metavr xroperator status` run with the
same variable (`AGENTICXR_MCP_PORT=8722 metavr xroperator status`, or in PowerShell
`$env:AGENTICXR_MCP_PORT=8722; metavr xroperator status`) prints the URL such a server reaches, and
an older metavr still prints port 8720, so both servers would drive the app on 8720. Where
`metavr xroperator status` lists every app with its port (a newer Meta VR CLI; it also shows each
app's process ID when the app's layer reports it), `metavr xroperator call <tool> --port <N>`
reaches one. Without metavr, or with one that ignores the variable, register the standalone MCP
proxy (`meta-xr-operator-mcp-proxy`; `metavr xroperator status` prints the path of an installed one)
once per app with that app's base URL as its only argument, such as `http://127.0.0.1:8722`, or call
the app's `/mcp` endpoint over HTTP. Two connections to one port drive the same app. Leave 8721 to
Web XRSim, whose default port it is.

For everything else — exact flags, output shapes — `metavr xrsim readme`
and `metavr xrsim --help` are authoritative and always current. Ask the binary rather than guessing.

## References

- [`references/commands.md`](references/commands.md) — tier per group, the irregular corners of the surface, what the output means
- GitHub: `https://github.com/meta-quest/agentic-tools/tree/main/skills/hz-xr-simulator-control`
- `hz-xr-simulator-install-and-configure` — installing the simulator and configuring it into a project
- `hz-vr-debug` — debugging against a physical device
