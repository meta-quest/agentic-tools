# Reading Input for Hands

For scripts that read controller or hand input directly rather than through an interactable.

## Contents

- Choosing the API
- Pinch strength and pinch point
- Tracking and confidence
- Hysteresis and edges
- Finding the tracked hand
- Controller-to-hand patterns
- Engineering practice: one dual-mode input provider

## Choosing the API

- **Core SDK:** `OVRHand` gives the pinch state and strength per finger, finger confidence, and a pointer pose (`documentation/unity/unity-handtracking-interactions.md`). Through `OVRInput` alone a hand's index pinch is a 0/1 button with one position per hand — enough for a find-and-replace pinch, not for a continuous value; `documentation/unity/unity-ovrinput.md` covers the active controller and connection checks.
- **Interaction SDK:** `IHand` (`Oculus.Interaction.Input`) for joint poses, such as the point between the fingertips, or to share the hand source ISDK interactors use. Its members are in the API reference (`metavr docs search "IHand interface"`). Interactors carry a `HandRef` or a `ControllerRef`, and both expose `Handedness`.

## Pinch strength and pinch point

Read the runtime pinch strength, never fingertip distance. The pinch point is the midpoint of the thumb and index tips; `IHand.GetJointPose` returns world space. Keep the last good point when joints are unavailable; never fall back to `Vector3.zero`.

## Tracking and confidence

Gate before reading values. Ignore input while the hand is untracked, and once the loss outlasts a short, tunable grace period, treat it as a **cancel**, not a release: drop a held object without launching it and clear latched state. The grace period rides out brief occlusion.

```csharp
bool tracked = hand.IsConnected && hand.IsTrackedDataValid && hand.IsHighConfidence;
_untrackedTime = tracked ? 0f : _untrackedTime + Time.deltaTime;
if (!tracked)
{
    if (_untrackedTime > LossGraceSeconds) CancelActiveGesture();
    return;
}
```

The Core SDK equivalents are `OVRHand.IsTracked` and `OVRHand.IsDataHighConfidence`. Drive multi-step interactions with explicit states, so every cancel returns to idle.

## Hysteresis and edges

Use separate press and release thresholds and act on edges; a single threshold flickers.

```csharp
const float PressThreshold = 0.8f, ReleaseThreshold = 0.5f;
bool wasPressed = _pressed;
_pressed = wasPressed ? strength > ReleaseThreshold : strength >= PressThreshold;
bool pressedThisFrame = _pressed && !wasPressed;
bool releasedThisFrame = !_pressed && wasPressed;
```

## Finding the tracked hand

Prefer a serialized `HandRef` or an `[Interface(typeof(IHand))]` field. A full rig holds many `Hand` components — synthetic and filtered per-interactor hands, some reporting the other side, some throwing from `Handedness` before they initialize — so when discovering at runtime, pick the `Hand` on the same GameObject as an `IHandSkeletonProvider`, then read `Handedness` (guarded). Resolve lazily, cache, and retry only while unresolved.

## Controller-to-hand patterns

Map the intent, not the control: decide what each action means (select, grab, use, locomote, turn, manipulate, open a menu, cancel) and give it a natural hand binding alongside the controller binding. Prefer an ISDK interaction over custom code where one fits; each row names its docs page.

| Controller | Hand | ISDK |
|---|---|---|
| Trigger or grip to hold | Pinch or palm grab | `Grabbable` + `HandGrabInteractable` (`documentation/unity/unity-isdk-hand-grab-interaction.md`) |
| Button on a panel or object in reach | Index finger poke | `PokeInteractable` (`documentation/unity/unity-isdk-poke-interaction.md`) |
| Trigger to fire or use | Pinch, separate from grab | A pinch read gated as above |
| Button bound to an action (reload, ability, menu) | A designed gesture taught in-app, or a poke button on a hand menu | Hand pose detection (`documentation/unity/unity-isdk-detecting-poses.md`) |
| Ray at a distant target or panel | The hand ray, or look and pinch | Ray interaction; gaze Quick Actions (`references/gaze.md`) |
| Thumbstick to move a held object | Move the hand while grabbed | `Grabbable` + a transformer (`documentation/unity/unity-isdk-grabbable.md`) |
| Trigger hold and rotate | Grab with constrained rotation | `documentation/unity/unity-isdk-constrained-grab-interactions.md` |
| Two-button combo | Two-hand grab | `documentation/unity/unity-isdk-two-handed-grab-interaction.md` |
| Throw on release | Release the grab | `documentation/unity/unity-isdk-throwing-objects.md` |
| Analog trigger depth, or hold, pull back, and release | Pull distance from the pinch start | Custom script: see below |
| Thumbstick locomotion | Hand-ray teleport or microgestures | `references/stacks.md` |

A continuous value such as charge needs a hand-native source — clamped pull distance from the pinch start — because pinch or grip depth saturates and varies per user. When a release launches something the pinch holds, launch the held object once through the method the controller release already calls, so an overlapping controller release can't launch it again.

## Engineering practice: one dual-mode input provider

Route every gameplay input read through one provider that returns the same value whether the player uses a controller or a bare hand, instead of scattering `OVRHand` and `OVRInput` checks through gameplay code. A single raw read left behind compiles, works on controllers, and reads 0 with hands.

- Per hand, keyed by handedness. Expose what call sites need: an **analog value**, **pressed and released edges** (the hands equivalent of `GetDown` / `GetUp`), and the **active modality** so gameplay and prompts can branch. Cover grip and buttons where gameplay uses them.
- Resolve the source explicitly: latch whichever source (pinch or trigger) crosses the press threshold first and ignore the other until release; cancel if the latched source disappears. Share thresholds so both feel the same.
- Derive the edges from hysteresis, gate on hand validity, and reset on tracking loss.
- Bootstrap once (for example a persistent singleton created at load) with a defined init order.

```csharp
// Before: controller-only, reads 0 with hands
float trigger = OVRInput.Get(isLeft ? OVRInput.RawAxis1D.LIndexTrigger : OVRInput.RawAxis1D.RIndexTrigger);

// After: one call site for both modes
float trigger = HandInput.TriggerValue(isLeft);
```

Test switching controller → hands → controller mid-session so no action is stranded.
