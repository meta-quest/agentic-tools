# Godot project reference (XRSim, Godot 4.7.2)

## Contents

- [Scene tree the XR runtime needs](#scene-tree-the-xr-runtime-needs)
- [Controller models](#controller-models)
- [Input](#input)
- [Spawning and hit tests](#spawning-and-hit-tests)
- [Performance on a 2 vCPU VM](#performance-on-a-2-vcpu-vm)
- [Logs](#logs)

## Scene tree the XR runtime needs

```
Main (Node3D, game.gd)            get_viewport().use_xr = true in _ready()
  WorldEnvironment                background_mode = 1 (solid color); no glow/SSAO/fog
  ControllerLight                 shadowless DirectionalLight3D for the controller models
  XROrigin3D                      at the stage origin (floor)
    XRCamera3D                    tracked head; do not move it from code
    LeftHand  (XRController3D)    tracker = &"left_hand",  pose = &"aim"
    RightHand (XRController3D)    tracker = &"right_hand", pose = &"aim"
    LeftGrip, RightGrip           added in _ready(): pose = &"grip", with the controller model
  Floor                           200 m plane; _ready() draws a 1 m grid on it (GRID_SHADER)
  Hud                             world-space Label3D (set_hud), empty at start
  World                           what the game spawns (spawn_sphere, spawn_box); restart_game() clears it
```

Children of a controller follow its aim pose (-Z points where the controller
points). To move the player, move `XROrigin3D`, not the camera.

## Controller models

XRSim never draws controllers itself, on desktop either: it serves the device's
models through `XR_FB_render_model` and the app draws them. Godot has no API for
that extension without the Meta vendors plugin, so `new_project.sh` copies the
`.glb` models from `$XRSIM_DIR/models/controllers` into the project's
`controllers/` (which `.gdignore` keeps out of the import), and the game picks
one from `OpenXRSystemName`: Touch Plus for Quest 3 / 3S, Quest 2 controllers
for "Oculus Quest2", Touch Pro for "Meta Quest Pro".
`controller_model.gd` mounts the model at the grip pose (the extension's model
origin) and animates its bones from input with the Meta XR Core SDK's keyframe
convention. When a model is missing, the aim-pose box (`Body`) stays visible.

With Web XRSim on (the setup turns it on), XR Simulator's simulated controllers
follow the head from the first frame: whatever turns, tilts, or moves it, they
keep their place in view, held where XR Simulator holds its own (0.3 m to each
side of, 0.3 m below, and 0.5 m in front of the eyes), with their aim rays
crossing about 3.4 m straight ahead. A pose set through XR Operator holds until
the head moves next.

## Input

Godot exposes the actions from `openxr_action_map.tres` on each
`XRController3D`:

| Action                  | Type         | Touch controller input                      |
| ----------------------- | ------------ | ------------------------------------------- |
| `trigger`               | float        | trigger value                               |
| `trigger_click`         | bool         | trigger value > threshold                   |
| `grip` / `grip_click`   | float / bool | squeeze                                     |
| `primary`               | Vector2      | thumbstick                                  |
| `primary_click`         | bool         | thumbstick click                            |
| `ax_button`             | bool         | A (right) / X (left)                        |
| `by_button`             | bool         | B (right) / Y (left)                        |
| `menu_button`           | bool         | menu (left)                                 |
| `aim_pose`, `grip_pose` | pose         | use `pose = &"aim"` / `&"grip"` on the node |

Signals: `button_pressed(name)`, `button_released(name)`,
`input_float_changed(name, value)`, `input_vector2_changed(name, value)`,
`profile_changed(profile)`. Polling: `get_float("trigger")`,
`is_button_pressed("ax_button")`, `get_vector2("primary")`. Godot fires one
`button_released` per action when a profile binds; ignore releases you did not
see pressed (the template does).

The map binds `/interaction_profiles/oculus/touch_controller` and
`/interaction_profiles/meta/touch_plus_controller`. XRSim (Quest 3 profile) and
XR Operator's simulated controllers use Touch Plus. The recorded XR Operator compatibility checks were:

| Action map                    | OpenXR                                        | Controller input reaches Godot |
| ----------------------------- | --------------------------------------------- | ------------------------------ |
| Godot default (no Touch Plus) | 1.1                                           | no (profile stays `none`)      |
| Godot default                 | 1.0 (`xr/openxr/target_api_version="1.0.48"`) | no                             |
| template map (Touch Plus)     | 1.1 (default)                                 | yes                            |
| template map                  | 1.0                                           | yes                            |

To check at runtime: `XRServer.get_tracker("right_hand").profile`, or MCP
`openxr_get_active_interaction_profile`.

## Spawning and hit tests

Physics ray casts only see collision shapes, so spawn objects as
`StaticBody3D` + `CollisionShape3D` + `MeshInstance3D` under `World`
(`spawn_sphere`/`spawn_box` do this). `aim_hit(hand)` returns the
`intersect_ray` dictionary (`collider`, `position`, `normal`) or `{}`.

## Performance on a 2 vCPU VM

Measured with `run_on_xrsim.sh --cores 0,1` on a Linux host restricted to two CPU cores (Godot 4.7.2,
lavapipe, XR Operator layer; the Web XRSim endpoint was on for the Quest 3
rows):

| Scene            | Profile      | Eye scale | Frame     | fps  |
| ---------------- | ------------ | --------- | --------- | ---- |
| xrsim_test_scene | Meta Quest 3 | 1.0       | 1680x1760 | 3.5  |
| xrsim_test_scene | Meta Quest 3 | 0.5       | 840x880   | 11.7 |
| vr_starter       | Meta Quest 3 | 0.5       | 840x880   | 13.1 |
| xrsim_test_scene | Meta Quest 2 | 1.0       | 1440x1584 | 4.4  |
| xrsim_test_scene | Meta Quest 2 | 0.5       | 720x792   | 14.8 |

The cost is mostly XRSim compositing and reading back the eye images, not your
scene, so the eye scale matters far more than scene detail. Unpinned on a large
host the same scenes run at 24-36 fps. A head-pose change shows up in the frame
about 0.4 s (2 frames) later at 3.5 fps. The `eye_resolution_scale` key needs an
XRSim build that has it; older builds ignore it.

## Logs

`run_on_xrsim.sh logs` shows Godot output mixed with XRSim
(`[Meta XR Simulator ...]`) and XR Operator (`[MetaXROperator]`) lines. Godot
errors start with `ERROR:` or `SCRIPT ERROR:` and are followed by an `at:` line
with the file and line. XRSim's `[E]` lines about crashpad, logged-in user and
passthrough are normal on Linux.
