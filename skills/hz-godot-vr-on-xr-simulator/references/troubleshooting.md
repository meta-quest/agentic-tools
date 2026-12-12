# Troubleshooting Godot on XR Simulator

Start with `run_on_xrsim.sh logs --errors` (Godot errors with their `at:` lines) and
`run_on_xrsim.sh status`. For problems with XR Simulator itself, the VM, or the browser viewer, see the
hz-xr-simulator-linux-vm skill.

| Symptom (log line or behavior) | Cause | Fix |
| --- | --- | --- |
| `SCRIPT ERROR: Parse Error: ...` then `Failed to load script` | GDScript error; `start` stops the app | Fix the file and line in the `at:` line. Check before restarting with `--check-only --script res://game.gd`. |
| `Cannot infer the type of "x" variable` | `:=` on an untyped value such as `$Node.position` | Declare the type: `var x: Vector3 = ...` |
| `OpenXR: Failed to enumerate ...`, `OpenXR was requested but failed to start`, `XRSIM_TEST openxr_failed` | `XR_RUNTIME_JSON` missing or wrong | `source ~/.xrsim/env.sh`; if the file is missing, set up XR Simulator again. |
| `OpenXR: Failed to create session [ XR_ERROR_GRAPHICS_REQUIREMENTS_CALL_MISSING ]` | Godot ran with `--headless` (dummy renderer) | Launch with `run_on_xrsim.sh`, never `--headless`. |
| `X11 Display is not available` | No usable `DISPLAY` | `run_on_xrsim.sh` starts its own Xvfb when `DISPLAY` is unusable; or run `xrsim_display` from `~/.xrsim/env.sh`. |
| `127.0.0.1:8720 is in use` | Another app, often another game with XR Operator, holds this game's XR Operator port | `run_on_xrsim.sh stop` (same `--run-dir`), stop the other app, or run this game with its own settings (SKILL.md, "Two games at once"). |
| `start` exits 3: endpoint did not answer | The runtime's Web XRSim endpoint failed to bind | MCP still works. Check `logs` for `Web XRSim` errors; use `--no-web` to skip the wait. |
| Startup takes ~30 s, then no input | A `persistent_data.json` with `frontend_addr` | The launcher writes a fresh one per run under `<run-dir>/config`; do not set `XDG_CONFIG_HOME` yourself. |
| Controller presses do nothing; profile `none` | `openxr_action_map.tres` missing or without `meta/touch_plus_controller` | Copy the template's map. Check `openxr_get_active_interaction_profile` and the game's `profile` log lines. |
| A press shows in the XR Operator log but not in the game | Press shorter than a frame, or the first controller command (controllers re-bind for 1-2 frames) | Send a no-op controller command first; hold presses for at least two frames (0.6 s at 3-4 fps). |
| Black or empty frame right after start | Shaders still compiling on the CPU | Wait a few seconds and grab again. |
| Frame shows the sky color only | No `XRCamera3D` under `XROrigin3D`, `use_xr` not set, or objects behind the player | Compare with the template's scene tree; the player faces -Z. |
| Your change is not visible | App not restarted, or a stale import cache for an asset | `run_on_xrsim.sh restart`; for assets `rm -rf P/.godot` and restart (re-imports). |
| Controllers are boxes | The project has no `controllers/` models | Create projects with `new_project.sh`, which copies XR Simulator's models. |
| fps below 3 | Too many pixels or expensive materials | `--eye-scale 0.5`, unshaded materials, fewer objects, `--device-profile "Meta Quest 2"`. |
