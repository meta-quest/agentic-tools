---
name: hz-xr-simulator-linux-vm
license: Apache-2.0
description: "Runs OpenXR apps for Meta VR and Horizon OS on Meta XR Simulator on Linux without a GPU or display. Installs with metavr, sets up lavapipe and Xvfb, and enables Meta XR Operator and the Web XRSim browser viewer. Use when running XR Simulator on a Linux host or VM. For Godot games, also use hz-godot-vr-on-xr-simulator."
allowed-tools: Bash(metavr:*), Bash(bash:*), Bash(python3:*)
---

# Meta XR Simulator on a Linux VM

Meta XR Simulator for Linux is an OpenXR runtime that simulates a Meta Quest 3 on an x86_64 Linux
machine (glibc 2.34 or later: Ubuntu 22.04+, Debian 12+). It renders offscreen, so it needs no
display, and with Mesa's software Vulkan (lavapipe) it needs no GPU. Apps must use Vulkan. The
runtime includes Web XRSim, which shows the running app in a browser and takes
input from it. Setup also wires in Meta XR Operator (step 2), an OpenXR layer that lets an agent
drive the app through its `openxr_*` MCP tools.

`S` below is this skill's directory: `~/.agents/skills/hz-xr-simulator-linux-vm` after
`metavr skills install hz-xr-simulator-linux-vm`.

## 1. Install XR Simulator

```bash
bash $S/scripts/install_xrsim.sh   # prints the install directory
```

It runs `metavr tools install xrsim`, or, with a metavr that cannot install it on Linux, downloads
the same public build and checks its SHA-256. Either way the files land in
`~/.local/share/metavr/tools/xrsim/opt/meta/xr-simulator`: no root needed. Rerunning it keeps an existing install;
`--force` reinstalls.

`--system` also installs the package system-wide with `sudo apt-get install`. That installs its
Ubuntu dependencies and registers XR Simulator as the system's OpenXR runtime, so any OpenXR app
finds it without `XR_RUNTIME_JSON`. Ephemeral VM images may discard a system install.

## 2. Install Meta XR Operator

The app needs the Meta XR Operator layer for an agent to drive it with the `openxr_*` MCP tools.
It ships separately from XR Simulator; one way to get it is metavr:

```bash
metavr tools install xroperator
```

`metavr tools update xroperator` updates it. Install or update it before step 3, which wires it
into apps, and rerun step 3 after each update. When metavr has no Linux build of it, step 3 uses
the copy the XR Simulator install carries, if any.

## 3. Set up the machine

```bash
bash $S/scripts/setup_vm.sh --verify
source ~/.xrsim/env.sh
```

`setup_vm.sh` (safe to rerun) writes everything under `$HOME`:

- Graphics: the system's Xvfb and lavapipe when installed, else the Ubuntu packages downloaded
  with `apt-get download` and unpacked under `~/.local/share/xrsim/sys` (no root). Xvfb runs
  `xkbcomp` from `/usr/bin`, so when the image has none, a three-line shim goes there with `sudo`.
- A runtime config without the simulator's desktop app, rendering offscreen.
- Meta XR Operator from metavr's install (step 2), else the copy the XR Simulator install carries,
  with a warning. Without either, setup warns and apps run without the layer.
- A stable Web XRSim token.
- `~/.xrsim/env.sh`: `XR_RUNTIME_JSON`, `XR_API_LAYER_PATH`, `XR_ENABLE_API_LAYERS`,
  `XRSIM_WEB_VIEWER=1`, `XRSIM_DIR` (the install), `XRSIM_WEB_PY` (the Web XRSim client), and the
  helpers `xrsim_display` (starts a private Xvfb and exports `DISPLAY`) and `xrsim_gfx_env` (the
  library paths for unpacked graphics packages).

It finds the installs itself; `--xrsim-dir DIR` and `--xr-operator-dir DIR` point it at others.

## 4. Run an OpenXR app

```bash
source ~/.xrsim/env.sh
xrsim_display
(xrsim_gfx_env; exec ./my_openxr_app)
```

- The app finds XR Simulator through `XR_RUNTIME_JSON`, and XR Operator through the two layer
  variables: its MCP server listens on `http://127.0.0.1:8720/mcp`, or on the port that the app's
  own `AGENTICXR_MCP_PORT` names, so give a second app its own port and connection.
- `XRSIM_WEB_VIEWER=1` turns on Web XRSim: the runtime serves the page on
  `http://127.0.0.1:8721/` and writes the link to `~/.xrsim/web_session.json`.
- Apply `xrsim_gfx_env` only in the app's own process: in an interactive shell its library paths
  would also redirect unrelated tools.
- Logs: `~/.config/MetaXR/MetaXrSimulator/logs/`. Settings in
  `~/.config/MetaXR/MetaXrSimulator/persistent_data.json` override the config.
- Budget for software rendering: 2 vCPUs draw a Quest 3 view at a few frames per second. Set
  `"eye_resolution_scale": 0.5` in `persistent_data.json` to render a quarter of the pixels.

## 5. Watch and drive the app with Web XRSim

```bash
W="python3 $XRSIM_WEB_PY"
$W status                    # versions, app, session state, frame stats, and the page link
$W frame -o view.jpg         # the composited left eye as a JPEG
$W look --yaw 20             # turn the head 20 degrees left; --pitch looks up
$W move --forward 0.5        # move the head, in meters
$W press trigger --hand right   # also grip, a, b, x, y, menu
$W note "Level 2 is ready"   # appears in the page's activity feed
$W events                    # the feed: notes, inputs, XR Operator tool calls, session changes
```

The page link carries the token after `#token=`. Open it in a browser on the same machine or
through an SSH tunnel to port 8721. The page opens in watch mode; "Take control" turns on mouse,
keyboard, gamepad, or touch input.

## 6. Restarting a VM

Keep the XR Simulator install and project files on persistent storage. After restarting the VM,
source `~/.xrsim/env.sh` and start the app again. Rerun `setup_vm.sh` if the environment file is
missing, system dependencies were discarded, or the simulator or XR Operator install changed.

## Troubleshooting

See [references/troubleshooting.md](references/troubleshooting.md).
