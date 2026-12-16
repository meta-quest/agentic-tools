# `metavr xrsim` — what `--help` does not tell you

`metavr xrsim readme` prints the group/command list straight from the binary and
`metavr xrsim --help` covers every flag. **Those are authoritative for spelling and
this file deliberately does not restate them** — a hand-copied flag table goes stale
silently, and a stale table is worse than no table because it gets trusted instead of
checked.

## Contents

- [Connection tier per group](#connection-tier-per-group)
- [Where the surface is irregular](#where-the-surface-is-irregular)
- [What the output means](#what-the-output-means)
- [Frontend shutdown scope](#frontend-shutdown-scope)
- [XR Operator backend port](#xr-operator-backend-port)
- [Multiple runtimes](#multiple-runtimes)
- [Log locations](#log-locations)
- [Older command spellings](#older-command-spellings)

What follows is only the parts the generated help cannot express: which tier a command
needs, where the surface is irregular enough to guess wrong, and what the output
actually means.

## Connection tier per group

| Tier | Commands | Needs |
|---|---|---|
| Local | `readme`, `runtime logs` | nothing running |
| Lifecycle | `app launch`/`quit`/`ensure-running` | nothing running — these *manage* the frontend |
| System | `runtime activate`/`deactivate` | Windows/macOS administrator rights and the frontend app, unless `xrsim readme` explicitly says these commands do not need the frontend running |
| Frontend | `runtime list`, `env set`/`list` | the frontend app, which the `meta-xr-simulator` package for Linux does not have |
| Runtime | `runtime ping`/`status`/`info`/`fps`, `device *`, `input *`, `layer *` | a connected XR app, and the frontend except on Linux |

On newer metavr versions `runtime ping`/`status`/`info` and `runtime list` still answer, with exit
0, when what they need is missing; see the first bullet of
[What the output means](#what-the-output-means).

Two sit higher than they look. `device list` and `device refresh-rates` read like static
catalogs but the accepted values come from the live runtime. `input sources` prints a
fixed list yet still needs a connection, because the `input` group opens one before it
dispatches.

One sits lower. No `app` subcommand requires a running frontend — the group is how you
start, stop and recover one, so it is the way out of the frontend-down error rather than
a casualty of it.

## Where the surface is irregular

These are the spots where a reasonable guess is wrong. Everything else follows from
`--help`.

| Shape | Commands | The trap |
|---|---|---|
| Positional, not a flag | `input follow <body\|head>`, `input compatibility-mode <on\|off>`, `layer toggle <id> <on\|off>` | `--mode`, `--active` and `--state` are all rejected here |
| `--active true\|false` | `input controller`, `input headset`, `input point-and-click` | takes a literal word, not a bare boolean flag — and `on`/`off` are not accepted, unlike the positional commands above |
| The value flag is named per command | `device set --name`, `device ipd --value`, `device refresh-rate --rate` | three different spellings for "the value" |
| `env set --id` | `env` | accepts a room ID *or* a display name, but the flag is `--id` either way; `--name` is rejected |

Validation errors list the legal values (`unsupported refresh rate 77 Hz; valid rates:
…`). Read the list out of the error rather than guessing a second time.

## What the output means

- **`runtime ping`, `status` and `info` may succeed without a runtime.** Newer metavr versions
  exit 0 with `state` (`not_running` or `no_app_connected`), `simulator_running`, `app_connected`
  and `start_command` instead of failing; older versions fail with `XR Simulator is not running…`
  or `…no app is connected…`. A runtime is attached only when the command exits 0 and reports it:
  `"message": "pong"` from `ping`, `"runtime_connected": true` from `info`, or
  `"state": "connected"` from `status` (older versions print no `state` field there). Newer versions also print `[]` from `runtime list` when the frontend is down.
- **`runtime status` is partially fault-tolerant.** It queries device, input and FPS
  independently and can exit 0 having failed one or two of them, reporting `device_error` /
  `input_error` / `fps_error` alongside whatever succeeded. It exits non-zero only when all three
  fail, so read the error fields to identify a failed section.
- **Device setters echo the request.** Without `--wait`, `device set`, `device ipd` and
  `device refresh-rate` print the value they sent, not one read back. With `--wait`, `device ipd`
  and `device refresh-rate` return once the runtime reports the new value, and `device set` returns
  once XR Simulator reports the new device as the one the app runs or the one saved for its next
  start. A running app keeps its old device, and `runtime status` reports it, until the app
  restarts. A build whose `metavr xrsim device set --help` does not say that a running app uses the
  device after it restarts is older: its `device set --wait` fails with `timed out waiting for
  device to become <device>` on every switch while an app runs, though the device was saved.
- **`layer list` and `layer toggle` use opposite polarities.** `layer list` reports `DISABLED` in
  tables and `disabled` in JSON; `layer toggle` reports `ENABLED` / `enabled`.
- **`app launch` / `app quit` report state, not just success.** Quit reports `pid` and `forced`
  alongside `was_running`, `killed`, and `confirmed_stopped`; read the fields, not only the exit
  code.
- **Only `--format json` is a stable contract.** Table columns are for humans and change
  freely.

## Frontend shutdown scope

Check `metavr xrsim app quit --help` first. On versions that list `--all`, `app quit` resolves the
MetaXRSimulator listening on `--port` and asks only that process to close. Use `--force` to
terminate that same process only after graceful shutdown fails. Use `--all` only with the user's
consent to stop every MetaXRSimulator on the host.

On older versions, including 1.8, `--all` is absent and `app quit` can stop every instance, with or
without `--force`. Ask the user before any quit, explicitly including other simulator and attached
Unity sessions in the request.

## XR Operator backend port

The in-app XR Operator layer serves on 8720 unless the app's own environment sets
`AGENTICXR_MCP_PORT`; from Meta XR Core SDK v210, a desktop layer that finds 8720 taken serves on
the first free port from 8722 to 8730 instead. `metavr xroperator status` prints the URL that
metavr's Operator tools reach. For an app on another port, run one `metavr mcp server` per app with
that port as `AGENTICXR_MCP_PORT`, once `metavr xroperator status` run with the same variable prints
that port (an older metavr ignores the variable and stays on 8720), or use
`metavr xroperator call <tool> --port <N>` where `xroperator call --help` lists `--port`. Otherwise,
or without metavr, give the standalone MCP proxy that app's base URL as its only argument, one proxy
per app, or call the app's `/mcp` endpoint over HTTP. Each connection reaches one app.

## Multiple runtimes

One frontend can host several runtimes. `runtime ping`, `device`, `input` and `layer`
follow the frontend's *current* endpoint, which is ambiguous once more than one is
attached. Enumerate with `runtime list`, then pin with the global `--runtime-addr`, which
also bypasses frontend discovery entirely — useful when the frontend is down but a
runtime is still alive.

## Log locations

Resolved without anything running, via `runtime logs` (add `--tail N` for content). The runtime
writes one log per app run. On macOS and Windows the frontend log, `metavr_frontend.log`, holds
the output of a frontend that `app launch` started.

| Platform | Runtime logs | Frontend log |
|---|---|---|
| macOS | `~/Library/Application Support/MetaXR/MetaXrSimulator/logs/` | `~/Library/Application Support/MetaXR/MetaXRSimulator/logs/`, the same folder on a case-insensitive volume |
| Windows | `%APPDATA%\MetaXR\MetaXrSimulator\logs\` | `%LOCALAPPDATA%\MetaXR\MetaXRSimulator\logs\` |
| Linux | `$XDG_CONFIG_HOME/MetaXR/MetaXrSimulator/logs/`, by default `~/.config/MetaXR/MetaXrSimulator/logs/` | `~/.local/share/MetaXRSimulator/Logs/MetaXRSimulator.log` when a frontend runs; the `meta-xr-simulator` package has none |

On Linux, a build whose `runtime logs` shows a runtime path under `~/.local/share` with
`exists: false` is older and looks in the wrong place; read the folder above directly.

## Older command spellings

A number of ungrouped spellings still parse (`status`, `ping`, `set-device`,
`toggle-layer`, …) and are hidden from `--help` so existing scripts keep working. Write
the grouped form in anything new: a hidden command has no help text, so the next reader
cannot discover its flags.
