# Eyes: Gaze

Eye gaze tells the app where the player is looking. With a pinch it selects UI and objects (look and pinch); on its own it can drive gameplay, such as characters that react to attention or targeting among many objects. Whether to adopt it is the developer's choice; it needs an eye tracking permission, which the player grants at runtime. This file covers setup, with most detail on look and pinch.

## Contents

- Set up with Quick Actions
- Look and pinch: traps after setup
- Design values
- Gameplay use
- XR Interaction Toolkit

## Set up with Quick Actions

With ISDK, use the gaze Quick Actions (`documentation/unity/unity-isdk-gaze-ui-quick-action.md`; components in `documentation/unity/unity-isdk-gaze-interaction.md`) rather than assembling components:

- **UI:** `GameObject > Interaction SDK > Add Gaze Interaction to Canvas` (`QuickActionsAPI.AddGazeCanvasInteraction`) on each world-space root canvas that holds controls, with the ray fallback left on.
- **Objects:** `Add Gaze Grab Interaction` (`QuickActionsAPI.AddGazeInteraction`).
- **The rig needs a `GazeInteractor` per hand.** Gaze is opt-in and not part of `QuickActionInteractorTypes.All`, and a gaze interactable with no gaze interactor is inert and logs nothing. When the rig lives in another scene or spawns at runtime, add it there (`QuickActionsAPI.AddHandInteractors(hand, QuickActionInteractorTypes.Gaze)`).
- Enable eye tracking for the stack and request the permission at runtime (`references/stacks.md`).

## Look and pinch: traps after setup

- **Gaze and the hand ray compete.** The ray fallback tags its target `ISDK_Gaze_Fallback` and filters the hand ray interactors so the ray reaches it only while gaze is unavailable. It configures only the rig in the open scene, so set the filter up wherever the runtime rig comes from. An untagged ray interactable left on the canvas still lets the ray win — remove or tag it. Don't switch the hand ray off entirely under gaze; that breaks content only the ray can reach.
- **Only canvases with controls.** A gaze-targetable canvas catches the gaze cone whether or not it holds anything to press, so a decorative label in front of a menu swallows every look. Convert root canvases that contain selectables; nested canvases need their own (`addToChildCanvases`).
- **One EventSystem.** The canvas Quick Action adds an EventSystem with `PointableCanvasModule` when the open scene has none. In projects that load scenes additively under a bootstrap scene, remove the duplicate.
- **Custom hover scripts** that only recognize ray interactors keep clicking under gaze but lose their hover cues. Handle gaze pointers on enter and exit, and don't assume a controller exists for feedback.

## Design values

Take target size, hover timing, and cursor rules from the Meta docs — `metavr docs fetch "design/eyes-best-practices.md"` and `metavr docs fetch "design/gaze_specs.md"` — not invented values. Targets need a minimum visual angle: grow invisible hit areas rather than visuals, capped so neighbours don't overlap. Gaze hover feedback is slower and subtler than ray hover.

## Gameplay use

Read the interaction gaze pose, the same source ISDK targeting uses; per-eye gaze data for avatars is smoothed and lags too much for targeting. Decide early whether gaze is an enhancement or core to the design: an enhancement needs the experience to work without eye tracking, while a core mechanic should say that eye tracking is required. For gameplay patterns, see `design/eyes-best-practices.md`.

## XR Interaction Toolkit

The equivalent is `XRGazeInteractor`, with `XRGazeAssistance` for ray-assisted selection, driven by the OpenXR eye gaze interaction profile. The same design rules and traps apply.
