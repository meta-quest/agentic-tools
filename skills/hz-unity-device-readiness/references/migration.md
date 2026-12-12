# Applying the Migration

Use after the audit, when asked to apply the changes. **This guide is for Meta XR Interaction SDK and Core SDK projects:** its steps and calls are ISDK and Core SDK. For XR Interaction Toolkit or a custom OpenXR rig, keep the order and use the equivalents in `references/stacks.md`.

Keep it **additive**: add the hand path beside the controller path, and regression-test controllers after each mechanic. Work file by file: read the relevant part once, plan every change to that file, then make them in one pass rather than many small edits.

## Contents

- 1. Preflight
- 2. Rig and settings
- 3. Input
- 4. Interactions
- 5. Feedback and affordances
- 6. Verify
- Common pitfalls

## 1. Preflight

- [ ] The stack is identified and named in the plan.
- [ ] You can reach hands mode: both hands tracked with valid confidence, hand ray and poke events observable, controllers set aside. If you can't (no device, simulator, or running Editor), still apply the changes, and report the runtime checks as skipped (`references/verification.md`).

## 2. Rig and settings

- [ ] Hand Tracking Support is Controllers and Hands, not Hands Only, during migration. Where the project adopts gaze, eye tracking is enabled and its permission requested at runtime. The Project Setup Tool's fixes cover most settings.
- [ ] Hand, poke, ray, and grab interactors are added with the Quick Actions, on the scene or prefab that owns the runtime rig; gaze interactors only where the project adopts gaze.

Use these public setup APIs instead of reading SDK internals (Quick Action wizards, templates, asmdef GUIDs, `InternalsVisibleTo`). Without a compiler, confirm all the names you take from this skill in one batched search of the installed packages before editing, not one feature at a time; if one is missing in that version, give the user the matching `GameObject > Interaction SDK` menu step instead of rebuilding it.

| Need | Call |
|---|---|
| Settings (editor) | `var config = OVRProjectConfig.CachedProjectConfig;` `config.handTrackingSupport = OVRProjectConfig.HandTrackingSupport.ControllersAndHands;` where look and pinch is used also `config.eyeTrackingSupport = OVRProjectConfig.FeatureSupport.Supported;` then `OVRProjectConfig.CommitProjectConfig(config);` |
| No interaction rig yet | `OVRQuickActionsAPI.AddOVRInteractionRig()` |
| A rig whose hands lack interactors | `QuickActionsAPI.AddHandInteractors(handObject)` on each `Hand` object: poke, grab, ray, distance grab, and teleport. Gaze is opt-in. |
| Look and pinch | `QuickActionsAPI.AddHandInteractors(handObject, QuickActionInteractorTypes.Gaze)` on each `Hand` object without a `GazeInteractor`, and at runtime `OVRPermissionsRequester.Request(new[] { OVRPermissionsRequester.Permission.EyeTracking });` |
| An object grabbed at edit time | `QuickActionsAPI.AddGrabInteraction(target)` or `AddDistanceGrabInteraction(target)` |
| A canvas | `AddPokeCanvasInteraction(canvasObject)` near; `AddRayCanvasInteraction(canvasObject)` or `AddGazeCanvasInteraction(canvasObject)` far. Each adds a `PointableCanvasModule` if missing. |
| A far object | `QuickActionsAPI.AddGazeInteraction(target)`, hand ray fallback on |

`QuickActionsAPI` is in namespace `Oculus.Interaction.Editor.QuickActions` (assembly `Oculus.Interaction.Editor`), `OVRQuickActionsAPI` in `Oculus.Interaction.OVR.Editor.QuickActions` (`Oculus.Interaction.OVR.Editor`), and `OVRProjectConfig` in `Oculus.VR.Editor`. Runtime ISDK types are in `Oculus.Interaction` and `Oculus.Interaction.OVR`; `OVRPermissionsRequester` and `OVRHand` are in `Oculus.VR`. Quick Actions take a `GameObject` (the canvas's, for canvases) and return the GameObjects they created. Without a running Editor, put the calls you need in one editor menu command for the user to run (an `Editor` folder or an Editor-only assembly), rather than hand-editing scene and prefab YAML. Objects spawned at runtime get their hand interactable in code (`references/porting-parity.md`). Let Unity generate `.meta` files for new scripts and assets when it next imports the project; write one yourself only when a scene or prefab you edit must reference the new asset by GUID.

## 3. Input

- [ ] Every gameplay input read is triaged, and gameplay reads go through one dual-mode provider, the recommended practice (`references/hand-input.md`). Haptics targets and debug hotkeys stay.
- [ ] Scripted hand reads use runtime pinch strength, gate on tracking, cancel on loss, and use hysteresis.
- [ ] A hand release that throws or launches something does it once, through the controller's release path.
- [ ] Multi-step interactions use explicit states, and every cancel returns to idle.

## 4. Interactions

- [ ] Every runtime grabbable has a wired `HandGrabInteractable`, and handedness lookups accept `HandRef` (`references/porting-parity.md`).
- [ ] Held items use hand grab poses authored for their shape (`documentation/unity/unity-isdk-creating-handgrab-poses.md`); distance grab where objects need reach.
- [ ] Near UI gets poke; far UI and objects get the hand ray, plus look and pinch where the project adopts gaze (`references/gaze.md`). The controller ray stays.
- [ ] Hand hits route to uGUI, and the hand reticle draws on top.
- [ ] Thumbstick rotation becomes direct or constrained hand rotation (`OneGrabRotateTransformer`); two-hand scaling uses the SDK's two-hand transformer; locomotion follows `references/stacks.md`.
- [ ] Custom gestures use hand pose detection and are taught in-app; system gestures are gated; passthrough hands follow the app's intent.

## 5. Feedback and affordances

- [ ] Prompts and glyphs are input-mode-aware at the data layer (`references/porting-parity.md`).
- [ ] Every interactable has hover, press, and release feedback, plus a visual or audio cue wherever haptics carried meaning.
- [ ] Grab volumes are generous (at least about 5 cm); interactions work one-handed first, with two hands as an enhancement; nothing needs uncomfortable simultaneous hand actions.
- [ ] Controller fallback detects the *active* source (for example `OVRInput.GetActiveController()`), telling a controller in use from one merely paired.
- [ ] Tested with different hand sizes and skin tones, and within the frame budget with hand tracking on. Offer an input-method setting where both modes are supported, and document interactions that differ between modes.
- [ ] The audit's field-of-view candidates are measured, and clipped ones moved inside the target view (`references/fov.md`).

## 6. Verify

Run the checks in `references/verification.md` with hands and with controllers, then report what passed and what was skipped. Without a runtime, check each finished batch of edits once, make one cross-file pass at the end (raw input reads left behind, members you renamed), and list the runtime checks as skipped. Use targeted searches rather than writing your own validators or parsers.

## Common pitfalls

| Pitfall | Fix |
|---|---|
| Swapping input APIs and expecting hands to work | Hands mode comes from project settings (`references/stacks.md`) |
| "Done" because it compiles or works on controllers | Verify at runtime in hands mode |
| Gaze set up but nothing responds | `GazeInteractor` on the runtime rig, the runtime permission, and on OpenXR the Eye Gaze Interaction Profile enabled (Project Settings > XR Plug-in Management > OpenXR; a Project Setup Tool rule flags it) |
| Forcing ISDK onto an XR Interaction Toolkit project | Migrate in the project's own stack |
| Requiring precise finger poses | Relaxed pose matching with generous tolerances |
| Hand release launches twice, or never | One latched source and one launch through the controller path |
