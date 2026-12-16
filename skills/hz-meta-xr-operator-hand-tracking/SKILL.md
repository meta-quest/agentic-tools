---
name: hz-meta-xr-operator-hand-tracking
license: Apache-2.0
description: "Drives the Meta XR Operator synthetic hand in Meta VR and Horizon OS apps via openxr_* MCP tools, in Unity/ISDK scenes or apps that read the OpenXR hand interaction profile (Godot, Unreal, native): poke, pinch, grab, fist, aim, gaze+pinch, microgestures, and custom gestures. Use when a test needs hand gestures instead of controllers, a hand shape that is not built in, or when switching between hands and controllers."
allowed-tools: Bash(metavr:*)
---

# Meta XR Operator Hand Tracking

`openxr_hand_gesture` / `openxr_set_hand_pose` inject a full-synthetic 26-joint hand you drive over MCP — no physical hand needed, on XR Simulator or Meta VR devices. For coordinate math see **hz-meta-xr-operator-coordinates**; for aiming a grabbed object (gun/tool) see **hz-meta-xr-operator-grabbed-objects**; for ISDK grabbables see **hz-meta-xr-operator-interaction-grab**.

## Required project setup

In a Unity project, hands and eye gaze each silently no-op unless two things are enabled: (1) the **`OVRCameraRig`** `OVRManager` inspector → **Quest Features** — **Hand Tracking Support** = *Controllers and Hands* (or *Hands Only*) for hands, **Eye Tracking Support** = *Supported* for gaze+pinch; (2) The matching **OpenXR interaction profile** in *Project Settings → XR Plug-in Management → OpenXR* — **Hand Interaction Profile** (+ **Hand Tracking**) for hands, **Eye Gaze Interaction** for gaze. A Godot, Unreal, or native app has no `OVRCameraRig`; it must enable the OpenXR extension it reads the hand or gaze through itself (for the hand interaction profile, see the next section).

## Apps that read the hand interaction profile

The synthetic hand also drives apps that read the hand through OpenXR `XR_EXT_hand_interaction` actions instead of hand joints, as Godot, Unreal, and many native apps do. The app must enable that extension and suggest bindings on `/interaction_profiles/ext/hand_interaction_ext`. While a hand is simulated, its actions read:

- `pinch_ext/value` and `aim_activate_ext/value`: the index pinch strength, the same value as the FB aim state, from the app's next `xrSyncActions`. A boolean action reads true while the hand pinches (strength 0.9 or more).
- `pinch_ext/ready_ext` and `aim_activate_ext/ready_ext`: true.
- `aim/pose`: the hand's aim ray (`aim_ray` in `openxr_get_hand_state`), valid and tracked. Apps that act on a pinch only while the aim pose is tracked, such as a UI ray, react to the synthetic pinch.
- `grip/pose`: the palm, oriented as the OpenXR grip pose.
- `grasp_ext`, `pinch_ext/pose`, and `poke_ext/pose` are not simulated; a pose space of these inputs reads as untracked.

For such an app, reading a pinch or ready action, or locating an aim or grip pose, counts as observing the hand, so `openxr_hand_gesture` and `openxr_set_hand_pose` complete. An app that also has a hand tracker for that hand is confirmed by its hand joint queries only. When the simulated hand ends without `open` (for example after `openxr_release_input_devices`), the actions report the change to the real hand's state, so the app sees the release.

A gesture's timeline runs on wall-clock time, and the app sees only the frames it renders: an app that stalls for longer than the hold (for example while `adb exec-out screencap` grabs a full-resolution frame) can miss the pinch even though the call completes, so keep screen captures out of short holds. When a synthetic hand reaches none of the app's hand interaction actions because of how the app syncs them, the layer logs a warning that starts with "The synthetic left hand reaches none" (or right) and names the reason.

## Mental model — pass a `target`, the layer solves the wrist

Every gesture is positioned by the wrist, but the point that acts on the world (the effector) is offset from it. `openxr_hand_gesture` takes an optional **`target` [x,y,z]** (in `base_space`) and solves the wrist so the effector lands on the target:

- **grab / fist** → palm at target
- **poke** → index tip at target
- **pinch** → thumb–index midpoint at target (`middle_pinch` / `ring_pinch` / `pinky_pinch`: that fingertip and the thumb)
- **aim** → the hand ray passes through target
- **custom presets** → whatever their `target` data says (see Custom gestures)

With `target` set the grasp HOLDS by default (so grab/pinch can carry an object); tune timing with `approach_seconds` / `close_seconds` / `hold_seconds` / `release_seconds`. Omit `wrist_orientation` and poke/pinch face the target head-on while grab/fist use a top-down palm. Use `openxr_set_hand_pose` to move the wrist while preserving the current shape — a grabbing hand keeps holding as it moves.

## Concurrent calls

- Head, eye gaze, and each side's hand/controller are separate devices, so calls on different devices (e.g. both hands) can run at the same time.
- Calls on the same device run one at a time: the MCP server (metavr or the proxy) queues them in order, and a client calling the layer directly gets "another input gesture is already in progress on the <device>".
- `openxr_gaze_and_pinch` uses eye gaze and its hand (right by default), and `openxr_release_input_devices` uses every device, so they queue against calls on any of those devices.
- `openxr_hand_gesture` / `openxr_set_hand_pose` block until the morph completes.
- Touch controller tools, the eye-gaze tools (`openxr_set_eye_gaze_pose`, `openxr_gaze_and_pinch`) and `openxr_hand_microgesture` need different input modes and are not queued against each other unless they share a hand: if both are in flight, one fails with "input mode is ... and in use by ..."; retry it once the other finishes.
- `openxr_hand_microgesture` shares the hands input mode with the other hand's microgesture, so left and right microgestures run at the same time.

## Response fields & oracles

- `openxr_hand_gesture` returns **`edge_produced`** — `false` + a `hint` means a no-op morph (re-issuing the same shape on an engaged hand produces no open→gesture edge, so an edge-triggered ISDK select won't fire; release with `gesture="open"` first).
- `openxr_get_hand_state` reports each hand's override, delivered generation, nearest **`shape`**, and aim ray — the primary way to confirm a pose actually reached the app and to diagnose a hand stuck in a sticky gesture.
- Prefer data deltas over eyeballing captures: an object snapping/tracking the hand, `unity_get_toggle_state` flipping, or a target `unity_get_world_pose` returning "not found".

## Gesture recipes

- **POKE** (button press): hover the index tip ~8 cm above the surface, then `openxr_set_hand_pose` to push ~2 cm through it — ISDK poke needs the fingertip to cross the surface downward, not teleport onto it.
- **GRAB / PINCH-GRAB**: `openxr_hand_gesture(grab, target=…)` (palm, larger objects) or `(pinch, target=…)` (small objects); the open→close morph at the target is the edge-trigger. Carry with `openxr_set_hand_pose`; release with `gesture="open"`.
- **AIM (hand ray)**: `openxr_hand_gesture(aim, target=…)` fits the ray through the target (read it from `openxr_get_hand_state`); capture once so the hover settles, then `pinch` → `open` — ray-select fires on release, so the release is required. Pass no `target` or `wrist_*` to the `pinch`/`open` (a `pinch` `target` solves a grasp *at* that point). The app's UI pointer is the wrist-rooted aim ray, which pinching does not move, so a full pinch is fine; verify with `aim_ray` plus a capture or state check (e.g. `unity_get_toggle_state`).

To aim a **held object** (e.g. a gun) at a world target, calibrate the muzzle offset once, then drive `openxr_set_hand_pose(wrist_orientation=…)` and fire with `openxr_hand_gesture(pinch)` — see **hz-meta-xr-operator-grabbed-objects**.

## Custom gestures (hand presets)

Every `gesture` name is a **hand preset**: a wrist-local finger shape plus optional `target` data. Built-ins: `open` (alias `neutral`), `aim`, `pinch`, `poke`, `grab`, `fist`, `middle_pinch`, `ring_pinch`, `pinky_pinch`. Add your own while the app runs (no layer rebuild, no restart) and use them anywhere a gesture name is accepted, including the keyframe `preset` of `openxr_animate_hand_pose_joints`.

- **List**: `openxr_list_hand_presets` shows every preset with its `source` (`builtin` / `file` / `runtime`), `target` behavior, the preset `search_directories`, and `diagnostics` for any file or preset that failed to load; after fixing a file, pass `reload: true` to rescan and see the new diagnostics. Add `name` + `include_joints: true` to get one preset as an editable entry with explicit joints.
- **Register**: `openxr_register_hand_preset(preset=…)` takes explicit `joints` (26 wrist-local joints per hand; give one hand and the other is mirrored) or a **recipe**: a `base` preset plus `ops`. `persist: true` also saves it to the per-user preset directory so later sessions load it.
- **Capture**: shape a hand (with gestures, or the user's own tracked hand), then `openxr_capture_hand_preset(name=…, hand="right"|"left"|"both")`. `source` defaults to `auto`, which captures the synthetic hand while the layer is injecting one; pass `source: "tracked"` to capture the user's own hand. By default the capture is scaled to the built-in hand's size (`normalize_scale`); `scale` in the response reports the factor.
- **Files**: a `.json` preset file (`{"schemaVersion": 1, "presets": [ … ]}`) dropped into one of the `search_directories` is picked up by the next hand tool call.

A recipe is the quickest new shape. `move_toward` curls joints onto another joint (bones re-aim, so fingers bend); `blend` mixes in another preset, optionally only some joints:

```json
{"name": "three_finger_pinch", "base": "open",
 "ops": [{"op": "move_toward", "joints": ["INDEX_PROXIMAL", "INDEX_INTERMEDIATE", "INDEX_DISTAL", "INDEX_TIP"],
          "toward": "THUMB_TIP", "weights": [0.25, 0.55, 0.8, 1.0]},
         {"op": "move_toward", "joints": ["MIDDLE_PROXIMAL", "MIDDLE_INTERMEDIATE", "MIDDLE_DISTAL", "MIDDLE_TIP"],
          "toward": "THUMB_TIP", "weights": [0.25, 0.55, 0.8, 0.9]}],
 "target": {"effector": {"type": "midpoint", "joints": ["THUMB_TIP", "INDEX_TIP", "MIDDLE_TIP"]}}}
{"name": "fist_thumb_out", "base": "fist",
 "ops": [{"op": "blend", "with": "open", "t": 1.0,
          "joints": ["THUMB_METACARPAL", "THUMB_PROXIMAL", "THUMB_DISTAL", "THUMB_TIP"]}]}
```

- **Target behavior**: a recipe without `target` keeps its base's (a recipe on `poke` still presses with the index tip; one on `open` rejects `target`, so give it a `target` such as `{"mode": "effector"}`). Explicit joints and captures derive it per hand: the midpoint of a fingertip touching the thumb, else the palm.
- **Pinch signals follow the shape**: each finger's FB aim pinch strength comes from its tip-to-thumb-tip distance (1.0 at 2 cm or less, 0 at 6 cm, pinching bit at 0.9), so apps that read pinch state (OVRPlugin, ISDK) react to a custom pinch as to a real one. Index pinch is ISDK's select; use a middle, ring, or pinky pinch for a gesture that must not select.
- **Hold-to-trigger app gestures**: hold the shape long enough. For example, the Immersive Debugger toggles on a ring pinch held for 1 s: `openxr_hand_gesture(ring_pinch, auto_release=true, hold_duration=1.5)`.
- Names are 1–64 characters of `a-z`, `0-9`, `_`, `-`, starting with a letter or digit. Built-in names and aliases (such as `neutral`) are reserved; registering an existing custom name replaces it.

## Gaze + pinch (eye tracking)

Eye-tracked select/manipulate — aim the gaze ray, pinch to act. Requires the **Eye Gaze Interaction** profile enabled (see Switching); if it's off or the device does not support it, gaze+pinch silently no-ops or is unavailable — use the hand ray (**AIM** recipe above) instead. Aim by **direction from the eye**: `dir = target − CenterEyeAnchor`, `math_build_quat([dir.x, dir.y, −dir.z])`, passed as the gaze orientation in the scene's `base_space` (gaze is independent of head orientation).

- **Select** (buttons/toggles): either `openxr_gaze_and_pinch` (atomic; `keep_gaze=true` to verify the reticle landed) or `openxr_set_eye_gaze_pose` then `openxr_hand_gesture(pinch)` — equivalent; gaze aims, pinch selects on release. **Precision matters**: the gaze must land on the *specific* interactable (a near-miss — e.g. the panel instead of its play button — selects nothing); confirm with `unity_get_toggle_state` or the gaze-hover highlight.
- **Distance-grab** (move an object from afar): gaze at the object, then a **sticky** `openxr_hand_gesture(pinch, auto_release=false)` grabs it; `openxr_set_hand_pose` then drags it 1:1 with the wrist; `gesture="open"` releases. The hand can be anywhere — gaze picks the target, hand motion moves it.

## Microgestures (thumb swipes and taps)

`openxr_hand_microgesture` (`hand`, `gesture` = `swipe_left` | `swipe_right` | `swipe_forward` | `swipe_backward` | `tap_thumb`, `hold_duration` in (0, 10] s, default 0.2) curls the synthetic hand into a side fist and fires one `XR_META_hand_tracking_microgestures` event. `thumb_tap` is accepted as an alias; the response reports `tap_thumb`. `hold_duration` is the minimum time the microgesture input stays on before it is released (never less than two frames after the press, and at least the ~0.2 s (tap) to ~0.3 s (swipe) the thumb takes to return, so a smaller value doesn't make the call faster); the app sees exactly one gesture per call, whatever `hold_duration` is. It is listed only when the app enabled hand tracking, the hand interaction profile, conformance automation **and** microgestures (in Unity the Meta XR feature requests microgestures; hand tracking support on the `OVRCameraRig` must include hands). If it is missing, `openxr_get_hand_state`'s `extensions` shows which of the four is off.

- The thumb animates (lift, contact, slide, then for a swipe a lifted follow-through in the swipe direction, return; `swipe_forward` on the left hand, already at the end of its reach, just lifts off). Directions are as the user sees the thumb-up side fist: `swipe_left` / `swipe_right` move the thumb to the user's left / right (right hand: toward the palm / the back of the hand; mirrored on the left hand), `swipe_forward` away from the user and `swipe_backward` toward the user. The input turns on at the end of the stroke, about 0.2 s (tap) to 0.4 s (swipe) into the call, and a swipe's 0.26 s return outlasts the default `hold_duration`, so each call takes about 0.2 s (tap) to 0.45 s (swipe) longer. While the thumb moves, `openxr_get_hand_state` shows `matches_preset: false`, and `nearest_preset` can briefly read `grab` while the thumb is lifted; after the call `fist` / `true`. The app's reaction is still the only oracle for whether the gesture fired. It is short-lived (the Core SDK `HandMicrogestures` sample highlights for ~1 s), so capture or check app state right after the call.
- The hand stays in the side fist; `openxr_hand_gesture(open)` relaxes it and other gestures work as usual afterwards. A later call skips the curl (`curl_skipped: true`) only if it passes no wrist and the hand is still the synthetic side fist.
- A successful call switches **both** hands to the hand interaction profile (`conformance_automation_mode: "hands"`, or `"gaze_and_hands"` while an eye gaze is active): simulated controllers stop until a controller tool switches back, and the microgesture side keeps its synthetic hand, so its controller pose stays hidden until `openxr_release_input_devices` or an `openxr_set_controller_pose` on that hand. This also holds if the call fails after the switch; a failed switch is rolled back.
- Without wrist params the call keeps the hand's current wrist (palm down by default; a hand not placed yet starts at the first-placement pose). ISDK microgesture locomotion only engages with the thumb up (palm facing in), as the scene's tutorial hand shows: pass `wrist_orientation` (and `wrist_position`; `base_space` defaults to `local_floor`) on the first microgesture for each hand and again after anything that moves or clears that wrist (`openxr_set_hand_pose`, `openxr_hand_gesture` with a `target` or wrist, `openxr_set_controller_pose` or `openxr_gaze_and_pinch` without `keep_gaze` on that hand, `openxr_release_input_devices`), rolled ~75° about the view axis (right hand clockwise as seen by the user, left counter-clockwise). Validated in XR Simulator with the default head pose (local_floor): right `wrist_position=[0.2,1.45,-0.45]`, `wrist_orientation=[0.4375,-0.177,-0.637,0.6094]`; left `[-0.2,1.45,-0.45]`, `[0.4141,0.1521,0.6324,0.6368]`; recompute if the user has turned. Then the first `tap_thumb` only opens the locomotion gate; after that, swipes snap-turn (left/right) or step (forward/backward) and `tap_thumb` teleports.
- If an error reports `gesture_delivered: false`, or has no `gesture_delivered` (`validation` and `busy` errors), no microgesture was sent: a `validation` error is deterministic (bad parameters, or the session is closing), so fix the input instead of repeating the call; otherwise retry (after the conflicting call returns, for `busy`). If it reports `gesture_delivered: true`, the app may have seen the gesture: don't retry; if the app still sees it held, call `openxr_release_input_devices`. `cleanup.hand` says what happened to the hand (a hand you placed may be left curled).

## Switching between controllers and hands

Injecting a synthetic hand is delivered **per hand** and does not hang, even while a controller is present — you don't need to tear down controllers just to make a hand work, and one controller + one hand can be driven at once. **To switch a session's modality (controllers → hands or back), inject the new modality on _both_ hands** — apps commonly pick which modality is "active" by priority, so leaving one side on the old input can keep the whole app in the old mode. You do **not** need `openxr_release_input_devices` to switch (that only hands control back to the physical user; do it once, at the end — see Return input to the user). Which modality actually drives the app's UI/grabs is decided by the **app**, not the layer:

- **Override BOTH hands when two controllers are held** — the layer only suppresses the controller for a hand you actually simulate, so a controller you leave in place keeps that side in controller mode.
- `openxr_hand_microgesture` switches both hands to the hand interaction profile; in a mixed controller + hand test, call a controller tool again afterwards for the controller side (see Microgestures).
- Confirm the bound profile with `openxr_get_active_interaction_profile`; a modality silently no-ops if its OpenXR interaction profile is disabled in project settings (no Hand Interaction Profile → no hand ray; no Eye Gaze Interaction → no gaze+pinch).

## Return input to the user

When the last gesture and its checks are done, call `openxr_release_input_devices` while the app is still running with no `session_handle`, so it uses the active session (pass one only if you got it from `openxr_get_session_info` in this session: a stale handle is rejected and releases nothing), and check that it reports `success: true`. `gesture="open"` only relaxes the synthetic hand; it does not hand the hands or controllers back, so the user's input stays overridden until you release. Release even when a gesture failed or you stop early. See **hz-meta-xr-operator** § Session Cleanup.

## Meta VR devices vs XR Simulator

- On Meta VR devices, `openxr_set_head_pose` is unavailable (you can't reframe the camera) — aim from the real `openxr_get_head_pose` and verify via transform/toggle deltas, not by centering a capture.
- When running on hardware, sanity-check the attached device first (`metavr device list`) — hand-tracking availability and eye-gaze support vary by device, and the layer can't inject what the device doesn't expose.
