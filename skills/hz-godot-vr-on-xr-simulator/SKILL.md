---
name: hz-godot-vr-on-xr-simulator
license: Apache-2.0
description: "Builds Godot 4 OpenXR games for Meta VR and Horizon OS on Meta XR Simulator on Linux with software rendering. Installs Godot, starts from a VR template, playtests through Meta XR Operator, and shows the session in a browser. Use when building, running, testing, or showing a Godot VR game on XR Simulator. Requires hz-xr-simulator-linux-vm."
allowed-tools: Bash(metavr:*), Bash(bash:*), Bash(python3:*)
---

# Godot VR games on XR Simulator

You build a Godot 4 OpenXR game, run it on Meta XR Simulator (software Vulkan under Xvfb), look at
what the simulated view shows, play it with simulated head and controllers, and tell the user what
changed. The user watches and plays the same session from the Web XRSim browser page.

`S` below is this skill's directory and `V` the hz-xr-simulator-linux-vm skill's: after
`metavr skills install hz-godot-vr-on-xr-simulator hz-xr-simulator-linux-vm`,
`~/.agents/skills/hz-godot-vr-on-xr-simulator` and `~/.agents/skills/hz-xr-simulator-linux-vm`.

## 1. Setup (once per machine)

```bash
[ -f ~/.xrsim/env.sh ] || { bash $V/scripts/install_xrsim.sh && bash $V/scripts/setup_vm.sh; }
bash $S/scripts/install_godot.sh   # Godot 4.7.2 under ~/.local/share/xrsim, SHA512-checked
source ~/.xrsim/env.sh             # XR Simulator, XR Operator, Web XRSim, GODOT, PATH
bash $S/scripts/selftest.sh        # the test scene renders as expected (~1 min)
```

Show the user `~/.xrsim/selftest.jpg` when the self-test passes. User-managed files install under `$HOME`. On a VM, keep that directory on persistent storage.
Start each session with `source ~/.xrsim/env.sh` and `$S/scripts/run_on_xrsim.sh ensure`, which
restarts the game if the VM restart stopped it. Keep your game
under `~/workspace/`.

## 2. Start from the template

```bash
bash $S/scripts/new_project.sh ~/workspace/mygame
"$S/scripts/run_on_xrsim.sh" start ~/workspace/mygame --eye-scale 0.5
```

`start` imports the project on first run, launches Godot in the background with XR Simulator's Web
XRSim endpoint and the XR Operator layer, waits until frames flow, and prints the pid, log, MCP URL
(`http://127.0.0.1:8720/mcp`) and the page URL. It fails fast and prints the first Godot error
lines on script errors or OpenXR failures. Other subcommands: `restart` (reuses the last start
options and keeps the page link), `ensure` (restarts with the last options unless it is running),
`stop`, `status` (fps, frame size, memory, page URL), `logs [-n N] [-f] [--errors]`. Exit code 3
from `start` means the app runs but the web endpoint did not answer. The game runs detached from
your shell, at lower CPU priority (`--nice`, default 10) with frames capped (`--max-fps`, default
30), so the agent stays responsive; it uses about 550 MB.

`vr_starter` is a blank game to build on: a floor grid under a sky, Meta Quest controllers in both
hands (XR Simulator's own Touch and Touch Plus models, with buttons, trigger, and thumbstick
animated from input) with lasers, an empty world-space HUD, and `game.gd` with empty hooks you fill
in: `_on_game_start`, `_on_trigger_pressed(hand)`, `_on_trigger_released(hand)`,
`_on_button_pressed(hand, button)`, `_on_thumbstick(hand, value)`, `_on_tick(delta)`, plus helpers
`spawn_sphere`, `spawn_box`, `unshaded`, `set_hud`, `aim_hit`, `pulse`, `restart_game`, and
`log_event`. What you spawn goes under `World`. Details:
[references/godot-project.md](references/godot-project.md).

The controllers follow the head: whatever turns, tilts, or moves it (the page, `xrsim_web.py look`,
XR Operator), they keep their place in view, and their lasers cross about 3.4 m straight ahead, so
aim by turning the head. A controller pose set through XR Operator (`openxr_set_controller_pose`,
or `set_transform` on a controller in a playtest) holds until the head moves next.

## 3. Project rules

- Keep the template's `project.godot` settings: Mobile renderer,
  `rendering_device/driver.linuxbsd="vulkan"`, `fallback_to_opengl3=false`,
  `xr/openxr/enabled=true`, `xr/shaders/enabled=true`, `xr/openxr/startup_alert=false`,
  `xr/openxr/reference_space=1` (Stage). XR Simulator on Linux accepts only Vulkan apps.
- Keep `openxr_action_map.tres`. It binds `/interaction_profiles/meta/touch_plus_controller`;
  Godot's built-in default map does not, and then no controller input ever reaches the game.
- Never use `--headless` for XR runs (dummy renderer, OpenXR fails). `--headless` is only for
  `--import` and `--check-only`. Always launch through `run_on_xrsim.sh`.
- Avoid `class_name`, addons, and GDExtensions. If you add them, re-import after the edit:
  `"$GODOT" --headless --xr-mode off --path P --import`.
- Budget for 2 vCPUs and software rendering: about 3.5 fps at full Meta Quest 3 resolution, 12-13
  fps with `--eye-scale 0.5` (the launcher's default on 4 CPUs or fewer), about 15 fps with
  `--eye-scale 0.5 --device-profile "Meta Quest 2"`. Use unshaded materials (`shading_mode = 0`),
  no lights beyond the template's shadowless `ControllerLight` (it shades only the controller
  models; unshaded materials ignore it), no shadows, SSAO, SSR, glow, fog, or GPU particles, MSAA
  off, low-poly primitives, and keep it under ~100 visible objects.
- Keep `controller_model.gd` and `controllers/` (with its `.gdignore`): the game loads the models
  at runtime. The log line `XRSIM_TEST controller_model` says which model loaded for each hand.
- Print machine-readable events as `XRSIM_TEST <kind> <json>` (`log_event` does this) so you can
  check behavior from the log instead of from pixels.
- Quit on the `session_stopping` signal (the template does) so `stop` is clean and fast.

## 4. The loop

1. Edit `game.gd` and `main.tscn`. Parse-check before running:
   `"$GODOT" --headless --xr-mode off --path ~/workspace/mygame --check-only --script res://game.gd`
2. `"$S/scripts/run_on_xrsim.sh" restart`
3. Play it with a scripted playtest through XR Operator, not one command per turn:
   `python3 "$S/scripts/playtest.py" run ~/workspace/mygame/playtests/smoke.json`
   - Steps use IWER's MCP verbs and devices (`headset`, `controller-left`, `controller-right`):
     `set_transform`, `look_at`, `animate_to`, `select`, `set_gamepad_state`, `capture_canvas`,
     `get_transform`, `get_session_status`, plus `wait`, `expect` (a new game-log line matching a
     regex, such as `XRSIM_TEST input .*trigger_click`), and `note`.
     `python3 "$S/scripts/playtest.py" --help` has
     the fields; the template's `playtests/smoke.json` is an example.
   - The runner warms up the simulated controllers, holds presses for at least two frames, saves
     frames to `~/.xrsim/playtest/<name>.jpg`, and writes `summary.json`. Exit code 0 means every
     step and expectation passed.
   - Add a playtest per feature and rerun all of them after every change.
4. Look at the frames it saved and check what the user would see. The frame is the LEFT eye:
   straight ahead is at about 62% of the width, not the center.
5. For one quick action, call XR Operator directly (MCP, or
   `python3 "$S/scripts/xr_operator_mcp.py" call <tool> '<json args>'`): `openxr_set_head_pose`,
   `openxr_set_controller_input`
   (`{"hand":"right","component":"Trigger","value":1,"auto_release":true,"hold_duration":0.6}`),
   `openxr_get_head_pose`, `openxr_capture_composited_image`. Hold presses for at least two frames,
   and warm up the controllers first (one no-op `"value":0`, wait 1-2 s): a cold press is usually
   lost. Wait about 1 s after an input before capturing, or you see the old view.
6. Tell the user what changed and how to try it:
   `python3 "$XRSIM_WEB_PY" note "Added a ball; pull the trigger to throw it"` (shows in the
   browser activity feed).
7. Repeat. Keep each change small.

## 5. How the user watches and plays

- Browser on the same machine, or over an SSH tunnel: the page URL from `start` or `status`, or
  `python3 "$XRSIM_WEB_PY" status`. "Take control" captures the mouse; WASD move, R/F up and
  down, left click or Space = trigger, right click = grip, 1/2 = A/B, 0 = reset.
- The link has the token in `#token=`. `restart` keeps the same token, so an open page reconnects.

## 6. Two games at once

A multiplayer test runs a second game next to the first and drives each through its own XR
Operator connection on its own port (`AGENTICXR_MCP_PORT`, below), as the Multiplayer section of
**hz-meta-xr-operator** describes. The launcher and `~/.xrsim/env.sh` set up one game, and a second game left on the
defaults takes over the first one's Web XRSim page and socket. Run every command for the second
game (`start`, `restart`, `ensure`, `stop`, `status`, `logs`, playtests) in a shell with its own
settings: the launcher saves only its command-line options, not these variables.

```bash
C=~/.xrsim/run-client
export XRSIM_RUN_DIR=$C AGENTICXR_MCP_PORT=8740 XRSIM_FRAME_SHM_NAME=/xrsim_frame_client \
  XRSIM_WEB_SESSION_FILE=$C/web_session.json XRSIM_WEB_UNIX_SOCKET=$C/web.sock
```

- Web XRSim serves on 8721, or on a free port the OS picks when 8721 is taken, so the second
  game's page has its own port (its `status` and session file name it). Do not give an XR Operator
  8721.
- `playtest.py` and `xr_operator_mcp.py` reach the game at `XR_OPERATOR_MCP_URL` (a base URL such
  as `http://127.0.0.1:8740`), else at `AGENTICXR_MCP_PORT`, else 8720. Give each game's
  `playtest.py run` its own `--out`.
- `stop` asks the game on `AGENTICXR_MCP_PORT` to end its session, so a `stop` for the second game
  without its settings ends the first one.
- Check that each game's `status`, page, and capture show that game before playing. The games
  still share the VM's CPUs and the XR Simulator config, so both runtimes use the same RPC port:
  do not use `metavr xrsim --runtime-addr` with that port while both run.

## 7. Troubleshooting

See [references/troubleshooting.md](references/troubleshooting.md). Fast checks:
`run_on_xrsim.sh status` (is it running, fps, page), `run_on_xrsim.sh logs --errors`,
`python3 "$XRSIM_WEB_PY" status`, and `xr_operator_mcp.py call openxr_get_session_info '{}'`.

## Test scene

`$S/assets/xrsim_test_scene` is a fixed room with known colors and objects (RedCube 45 degrees
right, BlueSphere ahead-left, GreenCone left, YellowCylinder behind, "XRSIM TEST" on the front
wall) for checking that the stack shows the right picture. `scene_facts.json` lists the facts;
`check_frame.py --image f.jpg --yaw <deg>` checks a frame against them, and `selftest.sh` runs it.
