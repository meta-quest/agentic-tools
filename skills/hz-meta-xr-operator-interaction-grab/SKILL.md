---
name: hz-meta-xr-operator-interaction-grab
license: Apache-2.0
description: "Grabs and manipulates Interaction SDK grabbables in Unity with Meta XR Operator on Meta VR and Horizon OS: hand grab, distance grab, and hinged lids, doors, and drawers. Use when a test must pick up, move, open, or pull an interactable."
allowed-tools: Bash(metavr:*)
---

# Meta XR Operator Interaction Grab

How to grab and manipulate Meta XR Interaction SDK grabbables — covers close-range hand/controller grabs, distance grabs, and constrained interactables (lids, doors, drawers). See **hz-meta-xr-operator-grabbed-objects** for post-grab aiming, **hz-meta-xr-operator-coordinates** for coordinate conversion.

## Identifying Grabbables

**Identify by components, never by GameObject name.** Use Unity MCP to enumerate components:

| Component | Meaning |
|---|---|
| `HandGrabInteractable` / `GrabInteractable` | Close-range hand or controller grab (most common). |
| `DistanceHandGrabInteractable` | Adds distance-grab capability to the same interactable. |
| `Grabbable` | Base grab target the interactable drives. |
| `IMovementProvider` impl | How the object moves while held: `MoveFromTargetProvider` → relative-to-hand, `MoveAtSourceProvider` → manipulate-in-place, `MoveTowardsTargetProvider` → pull-to-hand snap. |

The interactor lives under the camera rig — find it by `ControllerDistanceGrabInteractor` (or `DistanceHandGrabInteractor` for hand tracking), not a hard-coded path. Its selection volume is a `SelectionFrustum` cone (~10–15° half-angle), so aim only needs to be approximately on-target. If component inspection isn't available, fall back to the empirical test below — and say so.

## Grab Sequence

### Controller grabs

Inspect which transform drives the interactor before choosing `pose_type`. Aim
is appropriate when the app uses that ray. The stock OVR-backed Unity ISDK controller grab
uses a grip-derived controller root plus a local offset; align the actual grab
point instead of the raw pose origin. Recent XR Operator layers move the other
pose with its existing offset when both poses are available. Do not command both
poses independently to the same coordinates.

1. Set the chosen controller pose so the inspected ray or grab point reaches the target. For predictable downstream math, prefer **identity orientation** (`[0,0,0,1]`) from in front of the target — this leaves source_rotation ≈ identity so subsequent translations move the target 1:1.
2. `set_controller_input(hand, Grip, 1)`. Hold across frames; an immediate `0` may be missed. The grab latches on the frame grip is processed, only if a grabbable is hovered.
3. Move or rotate the calibrated pose to manipulate.
4. `set_controller_input(hand, Grip, 0)` to release. Released objects often hover (no gravity in many sample scenes) — plan where to drop.
5. When the **last** grab and its checks are done, call `openxr_release_input_devices` while the app is still running with no `session_handle`, so it uses the active session (pass one only if you got it from `openxr_get_session_info` in this session: a stale handle is rejected and releases nothing), and check that it reports `success: true`. Letting go of Grip only drops the object; it does not hand the controllers back, so they stay frozen for the user until you release. Release even when the grab failed or you stop early. See **hz-meta-xr-operator** § Session Cleanup.

### Close-range grab (HandGrab / GrabInteractable)

Align the interactor's grab point with the target collider. For a
controller-root-driven grab, use grip and account for the local offset.

### Tracked-hand grabs

Use the hand interactor's configured grab point and select gesture, not the
controller Grip button. Start open, then use `openxr_hand_gesture` on that hand
with the gesture the interactor expects (`pinch` or a supported palm `grab`) and
calibrate its effector to the collider. Carry with `openxr_set_hand_pose`, which
moves the wrist without changing the held shape. Drop with
`openxr_hand_gesture` using `gesture="open"` on the same hand; confirm the app
released the object. When finished, return input with
`openxr_release_input_devices` as in the controller sequence. See
**hz-meta-xr-operator-hand-tracking** for setup and gesture parameters.

### Distance grab (DistanceHandGrabInteractable)

Use the sequence for the active input modality and the ray or frustum the
project configures. For a cone selection volume, aim within that volume rather
than assuming it comes directly from the OpenXR aim pose.

### Constrained interactables (lids, doors, drawers)

Grab the movable surface, away from the hinge or pivot if it has one. While
holding, move the calibrated controller pose for a controller grab. For a
tracked-hand grab, use `openxr_set_hand_pose` to move the same hand's wrist
without changing the held gesture. Move roughly in the direction the object
should travel; the constraint guides the path. Reverse direction to close,
then release using the sequence for that input. If a small move has no effect,
check that you grabbed the movable part before retrying.

## The Three Movement Providers

- **`MoveFromTargetProvider` (relative-to-hand)** — target tracks controller 1:1. Rotating the controller pivots the target *around the controller*, so distant targets swing through wide arcs.
- **`MoveAtSourceProvider` (manipulate-in-place)** — target stays anchored at grab-time position. Rotating the controller rotates the target *around itself*. Translating the controller still translates the target (rotated by the original grab orientation).
- **Pull-to-hand snap (`MoveTowardsTargetProvider` and similar)** — target snaps to the controller on grab, then follows it.

### Identifying the provider empirically (when components aren't readable)

Translation alone does NOT distinguish relative-to-hand from manipulate-in-place. Procedure:

1. **Grab and check pose immediately.** Position jumped to controller → **pull-to-hand**. Position unchanged but rotation matches controller's grab orientation → **manipulate-in-place**. Nothing changed → ambiguous, do step 2.
2. **Rotate controller in place** (no translation) by ~90° yaw and re-query target pose. Position barely moves → manipulate-in-place. Position swings dramatically (~controller-to-target distance × √2) → relative-to-hand.

Visual fallback for duplicate-named objects (where `unity_get_world_pose` only resolves the first): pull-to-hand makes the target jump to the controller; relative-to-hand swings it off-screen on rotate; manipulate-in-place keeps it roughly in place.

## Placing a Target at a Destination

| Provider | Strategy |
|---|---|
| Pull-to-hand | Move the calibrated controller pose toward the destination; target follows within ~cm. |
| Relative-to-hand | `controller_target = destination − grab_offset` where `grab_offset = target_grab_pos − controller_grab_pos`. Keep orientation identity to avoid swing. |
| Manipulate-in-place | With identity-orientation grab: `controller_target = controller_grab_pos + (destination − target_grab_pos)`. Rotate that pose in place to rotate without moving. |

For orientation: pull-to-hand and relative-to-hand rotate with the controller (relative-to-hand swings at distance); manipulate-in-place is safest for precise in-place rotation.

## Common Pitfalls

1. **Assuming one pose fits every interactor** — inspect and calibrate the actual input transform.
2. **Pressing grip without aiming first** — the SelectionFrustum must be hovering a grabbable on the grip-press frame. Set the selected pose, take a screenshot (gives the engine a frame), then press grip.
3. **Not holding grip across frames** — `Grip=1` immediately followed by `Grip=0` is often missed.
4. **"Nothing happened, grab failed"** — relative-to-hand and close-range HandGrab produce *no visible change* until the controller moves. Don't release and retry; nudge the selected pose by ~0.1 m and re-query target pose. If it moved with you, the grab worked.
5. **Aim line passes through another grabbable** — the closer one wins. If a previously-grabbed (floating) object is between you and the target, approach from a different angle.
6. **Manipulate-in-place rotates target on grab** — non-identity grab orientation snaps the target to that orientation. Use identity to preserve original rotation.
7. **Translation-only provider test** — ambiguous between relative-to-hand and manipulate-in-place. Always do the rotation-only test.
8. **Duplicate-named root objects** — `unity_get_world_pose("Name")` returns only the first sibling. Use screenshots or instance-ID enumeration for the others.
9. **Debugging blind on hardware** — when a grab silently fails on a device, check `metavr log` right after the attempt; it often shows the app-side reason (missing interactor, disabled profile) that the layer can't see.
10. **Ending without releasing input** — `Grip=0` drops the object but leaves the controllers simulated and frozen for the user. Finish with `openxr_release_input_devices` (Grab Sequence step 5).
