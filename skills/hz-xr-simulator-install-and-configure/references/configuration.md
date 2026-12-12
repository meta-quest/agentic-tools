# XR Simulator Configuration

## Contents

- [Environment setup](#environment-setup)
- [Input mapping](#input-mapping)
- [JSON configuration file](#json-configuration-file)
- [Multi-instance configuration](#multi-instance-configuration)

## Environment Setup

Where the simulator frontend is available, use **Choose environment** to load a
synthetic room. Scene data and synthetic passthrough come from that environment
on supported profiles. Changing environments disconnects OpenXR clients; start
your app again afterward. The Linux `meta-xr-simulator` package has no frontend
and does not support that selection workflow.

## Input Mapping

These are the runtime's default keyboard bindings; users can remap them. The
active input mode determines whether an input moves the headset, drives a
controller, or selects a hand gesture. Use the simulator's Inputs panel to
check the active mode and which hand or controller is selected.

### Head Movement

| Action | Default keys |
|---|---|
| Move forward/back/left/right | W / S / A / D |
| Move up/down | R / F |
| Rotate horizontally/vertically | Arrow keys, or hold the right mouse button and move the mouse |
| Tilt left/right | Q / E |

The runtime saves the movement speed as `movement_speed` in `persistent_data.json`.

### Controller Input

| Action | Default keys |
|---|---|
| Thumbstick up/down/left/right | Y / H / G / J |
| Thumbstick click | I |
| A/X and B/Y | B and N |
| Menu | M |
| Index trigger / hand trigger | T / U |
| Reset controller poses | Space |

### Hand Poses

In hand mode, the defaults are Num1 for the default pose, Num2 for poke, Num3
for pinch, and Num4 for grab.

Key remapping uses `keybindings.json` in the same app-data directory as `persistent_data.json`.

## JSON Configuration File

The **runtime core configuration** defaults to `config/sim_core_configuration.json`
next to the runtime library. For an OpenXR app you launch directly, set
`META_XRSIM_CONFIG_JSON` to the absolute path of a different core configuration
before launch. Start from the file shipped with that runtime and keep its
referenced assets resolvable relative to the config.

When the Meta XR Core SDK activates the simulator in the Unity Editor, it
replaces the Editor's `META_XRSIM_CONFIG_JSON` with the installed simulator's
`config/sim_core_configuration.json` (`config/sim_core_configuration_ci.json`
in batch mode). Setting the variable before starting the Editor does not
select a custom file for this activation path.

Synthetic rooms are selected separately from core JSON; see Environment Setup above.

The simulator saves **persistent runtime settings** in a separate file:

- **Windows**: the Roaming AppData known folder (normally `%APPDATA%`), then
  `MetaXR\MetaXrSimulator\persistent_data.json`.
- **macOS**: `~/Library/Application Support/MetaXR/MetaXrSimulator/persistent_data.json`.
- **Linux**: `$XDG_CONFIG_HOME/MetaXR/MetaXrSimulator/persistent_data.json`.
  The runtime uses `~/.config` only when `XDG_CONFIG_HOME` is unset. If the
  variable is set to an empty string, `MetaXR/MetaXrSimulator/persistent_data.json`
  is relative to the app's working directory.

The runtime applies `persistent_data.json` on top of the selected core file:
saved values win for keys present in both. For example, a saved `rpc.port`
overrides the core file's `rpc.port` and sets the runtime's RPC port, not the
frontend port.

## Multi-Instance Configuration

For multiplayer tests with apps you launch directly, set `META_XRSIM_CONFIG_JSON`
separately for each app. This selects each app's core file; it does not isolate
persistent settings. A shared saved `rpc.port` takes precedence over different
port values in the per-process core files. For endpoint selection when several
apps share a frontend, see the `hz-xr-simulator-control` skill.
