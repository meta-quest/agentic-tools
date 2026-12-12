# Porting Parity

The controller path already made pointing, grabbing, and clicking work. A hands port usually breaks because one link in that chain is missing on the hand side. For each item, inspect how the controller path worked end to end and reproduce the missing hand-side link instead of inventing a new mechanism.

**The examples are Meta XR Interaction SDK and Core SDK** components; for XR Interaction Toolkit, map them with `references/stacks.md`.

## Contents

- Grabbables
- Two-hand manipulation
- Handedness
- UI routing
- Reticle on top
- Affordances and feedback
- System gestures
- Held items
- Passthrough hands

## Grabbables

**Symptom:** the rig has hand grab interactors, but nothing can be picked up with hands.

Grab needs both halves. `HandGrabInteractor` / `DistanceHandGrabInteractor` on the rig select only objects that carry a **`HandGrabInteractable`**. Controller-era objects often carry only `GrabInteractable` / `DistanceGrabInteractable`, which hand interactors ignore.

**Fix:** give every object grabbed at runtime a `HandGrabInteractable` — on the prefab, or in code (`AddComponent<HandGrabInteractable>()`) when the set is only known at load. Wire it the way the controller interactable was wired, or it no-ops:

- Inject the object's `Grabbable` and `Rigidbody`, mirroring the controller interactable's injections (`InjectRigidbody`, `InjectOptionalPointableElement`).
- Supported grab types `All` gives palm and pinch. Check that filters, groups, and layer masks don't exclude it.
- Route select and unselect into the existing grab bookkeeping, and confirm release restores the previous state.
- Enable and disable it (`Enable()` / `Disable()`) with the game phase, wherever the controller interactable is toggled.
- Keep use or fire on a separate gesture from grab.

```csharp
// Illustrative; the object also needs a collider. Namespaces: Oculus.Interaction, .HandGrab, .Grab
var handGrab = go.AddComponent<HandGrabInteractable>();
handGrab.InjectRigidbody(rigidbody);
handGrab.InjectOptionalPointableElement(grabbable);
handGrab.InjectSupportedGrabTypes(GrabTypeFlags.All);
// Bookkeeping: handGrab.WhenStateChanged, or an InteractableUnityEventWrapper
// (InjectInteractableView, then WhenSelect / WhenUnselect).
```

Verify palm grab, pinch grab, release, and that controller grab still works.

## Two-hand manipulation

A one-hand grab path doesn't establish parity for an object players already rotate, scale, or stabilize with two controllers. During the audit, trace how the second selector joins the held object, which transformer or custom code consumes both selectors, and how releasing either selector returns to one-hand control. Check the runtime object's selection limit, filters, transformer wiring, and any `ControllerRef`-only source lookup; follow runtime setup as well as prefab/variant settings.

**Fix:** let hand-driven selectors reach the same manipulation lifecycle, with both hand grab paths wired to the object and a transformer or shared manipulation implementation that accepts their sources. Preserve the existing limits and one-to-two-to-one-hand transitions, rather than adding an unrelated scaling mechanic. Map XRI selection and transformer equivalents with `references/stacks.md`; confirm SDK component names against the installed version. Treat missing parity for existing gameplay as a required change, distinct from optional new two-hand support. When migrating, verify both release orders, tracking loss, and controller behaviour.

## Handedness

**Symptom:** grabbing or using an object works on controllers but throws a `NullReferenceException`, or acts for the wrong hand, with hands.

Controller-era code often asks the interactor's `ControllerRef` which hand it is, but hand interactors carry a `HandRef`. **Fix:** accept either — both expose `Handedness` — searching the same scope as the existing lookup (the interactor or its parents), or take it from the interactor's own hand or controller source. When neither is found, skip the hand-specific step instead of throwing. Verify each hand, and controllers.

## UI routing

**Symptom:** the hand ray or fingertip reaches a button and nothing hovers or clicks.

Ray and poke hits become uGUI events only through a pointer-routing module — ISDK's `PointableCanvasModule` on the EventSystem — with the canvas set up to receive it. The controller path had its own routing. Confirm the hand path has the module and that no legacy input module fights it. Keep the controller ray: poke serves near UI, and look and pinch (`references/gaze.md`) plus the hand ray serve far UI.

## Reticle on top

**Symptom:** the hand cursor draws behind the UI.

Diagnose the render path before changing anything:

1. **Is the UI an `OVROverlay` compositor layer?** Quest projects often render crisp UI with an overlay camera into a texture on an `OVROverlay` quad that the OS composites over the whole eye buffer. Then no material, render queue, or sorting order can put a cursor on top. Put the hand reticle on the layer the overlay camera captures — the controller reticle's layer.
2. **Plain world-space uGUI:** copy the working controller cursor's camera, layer, material, and sort settings. The usual gap is a hand cursor left on the stock shader and the `Default` layer.
3. **No controller cursor to copy:** use an on-top cursor material (`ZTest Always`, a high `renderQueue`), plus a `sortingOrder` above the canvas where it applies. Sorting depends on the canvas render mode, camera stack, and render pipeline, so confirm it on screen.

The editor and the simulator may not reproduce the compositor path, so list it for a headset check.

## Affordances and feedback

Prompts, tutorials, hints, and glyphs that say "Trigger", "Grip", "press A/B/X/Y", or "thumbstick" leave a hands-only player stuck. Make them input-mode-aware at the data layer: modality-specific localization keys and glyph assets, refreshed on locale *and* input-mode change, applied centrally (a shared base or decorator) because prompts come in families. Text that scripts set at runtime on `TMP_Text` counts too. Rewriting strings in place breaks other locales and glyph-only prompts; use it only as a last resort.

Haptics calls no-op with hands. Keep them, and add a visual or audio cue wherever the haptic carried meaning. When feedback goes through a shared haptics manager, expose its semantic feedback signal there (add one callback if none exists) so an audio or visual cue can respond in hands mode, rather than patching each call site. Keep hover, press, and release feedback on every interactable.

## System gestures

First trace menu reachability: the input that summons it, the open/close or pause/resume handler, and the UI it exposes. A menu that hands can click after a controller opens it still lacks a hands-only path. Check any existing hand gesture's subscription and activation conditions; don't recommend a new summon gesture merely because the raw button search missed that path. If summon is controller-only, add an intentional hand-native entry point in the existing stack and retain the controller binding.

**Symptom:** a palm-up "pause" or "open menu" gesture fires during normal play; hands are always in view.

Gate it with a small state machine: ignore hands that are pinching or gripping, require valid tracking confidence, a deliberate pose (for example palm toward the head, near head height) and a short hold, then a cooldown. Reset on tracking loss and keep a kill-switch. Treat the thresholds as tunable defaults. ISDK's `TransformRecognizerActiveState` with `TransformFeature.PalmTowardsFace` can implement the pose test declaratively; the gating above still applies. Test that it does **not** fire while grabbing, aiming, firing, during occlusion, or on tracking reacquisition.

## Held items

**Symptom:** a grabbed tool sits rotated or floating in the tracked hand, or the hand clips through it.

Code that drops or hides a held item when a controller disconnects or loses tracking needs a hands-mode equivalent: check the hand's tracking, with the same grace period and cancel semantics (`references/hand-input.md`). The attach offset was tuned to the controller pose. Author an ISDK hand grab pose for each held item so the fingers wrap its shape and the hold looks right, rather than hiding the hand or patching a raw offset; the pose fixes selection and alignment together (`documentation/unity/unity-isdk-creating-handgrab-poses.md`, or `documentation/unity/unity-isdk-create-handgrab-poses-mac.md` on a Mac).

## Passthrough hands

**Symptom (mixed reality):** an opaque synthetic hand mesh covers the player's real hands.

Confirm the intent first; some apps render virtual hands on purpose. To show the real hands, configure the hand visual for hands mode at its source (hide the mesh, or show a tracked outline). Disable the `SkinnedMeshRenderer` in `LateUpdate` only if the rig re-enables it every tracked frame. This is only verifiable on a headset, because a simulator has no passthrough.
