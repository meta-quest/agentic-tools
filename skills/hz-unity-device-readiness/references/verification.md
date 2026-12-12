# Verifying Changes

"Compiles clean" and "works on controllers" prove nothing about hands. Verify at runtime, in hands mode, by driving the real interaction.

## Contents

- Get into hands mode
- Rules
- Tools
- Acceptance checklist

## Get into hands mode

Hand tracking enabled (Controllers and Hands), both hands tracked with valid confidence, and controllers set aside so hands are the active source. If you can't reach that state, say the verification was skipped rather than assuming it passed.

## Rules

- **Drive the real interaction** — the hand input a player would use — not the controller path or code that only compiles.
- **Observe the specific effect on the specific target** — its identity or state change — not an indirect proxy such as a counter moving or an object disappearing.
- **"Input fired" isn't "action succeeded."** A firing state toggling isn't a projectile hitting or a button clicking.
- **Use normally game-spawned objects**, not force-spawned ones.
- **Inspect the running scene**, not just the scene file: which components are active and invoked, and which interactors exist at runtime.
- **Verify the release, not just the grab.** A held object must let go, and whatever the release triggers (a throw, a launch, a score) must happen once. Repeat with a controller.
- **Verify gaze where the project uses it**, with eye tracking on and, where gaze is an enhancement, with it unavailable or the permission denied.
- **Leave the headset for last.** Complete what the simulator and Meta XR Operator can prove on your own; list what only a headset shows — `OVROverlay` compositing, passthrough — for the user to check.

## Tools

- **Meta XR Simulator** — a simulated headset with simulated hands and controllers. Install it with `metavr tools install xrsim` and drive it with `metavr xrsim` (see `hz-xr-simulator-control`). Test look and pinch with `documentation/unity/xrsim-look-and-pinch.md`.
- **Meta XR Operator** — lets an agent drive a running app on the simulator or a device: head pose, controllers, and a synthetic hand (poke, pinch, grab, aim, gaze and pinch) that feeds the same pinch value and joint poses as a real hand. Install it with `metavr tools install xroperator` when `metavr tools list` offers it. Discover its setup and runtime controls with `metavr xroperator --help`, and use any XR Operator interaction skills exposed by your installed skill catalog. Read the hand state back to confirm the pose reached the app before trusting a result.
- **A headset** — optional, and it needs the user: for what the simulator can't reproduce.

## Acceptance checklist

A mechanic is done only when every applicable row passes at runtime:

- [ ] Works with **both hands** and in **both modes** (hands and controllers).
- [ ] Exercised in **every scene and state** where it appears.
- [ ] UI: every control the controller could press can be hovered, pressed, and clicked with the project's hand interactions, with the reticle on top.
- [ ] Grab: grabbing and releasing work on a game-spawned object, and existing grab bookkeeping still runs.
- [ ] Use or fire affects the **specific intended target**.
- [ ] System gestures fire on the deliberate pose and **not** during grab, aim, fire, or occlusion.
- [ ] (Mixed reality) Passthrough shows the real hands as intended — headset check.

Report the runtime result as passed rows ÷ applicable rows, beside the audit's readiness score, never counting component presence.
