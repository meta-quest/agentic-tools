# Interaction Stacks

How to identify the project's interaction stack, what each stack uses for hands and eyes, and the settings that turn them on.

## Contents

- Identify the stack
- Meta XR Interaction SDK and Core SDK
- XR Interaction Toolkit and custom OpenXR rigs
- Settings that turn hands and eyes on
- Movement

## Identify the stack

| Signal | Stack |
|---|---|
| `com.meta.xr.sdk.interaction*` or the All-in-One `com.meta.xr.sdk.all` in `Packages/manifest.json`; `HandGrabInteractable`, `PokeInteractable`, `RayInteractor` in scenes | Meta XR Interaction SDK (ISDK) |
| `com.meta.xr.sdk.core` without ISDK; `OVRCameraRig`, `OVRInput` | Meta XR Core SDK |
| `com.unity.xr.interaction.toolkit`; `XROrigin`, `XR*Interactor` | XR Interaction Toolkit (XRI) |
| `com.unity.xr.openxr` with neither | The project's own OpenXR rig |

Projects can mix stacks (for example ISDK grabs with XRI UI); recommend each change in the stack that owns that interaction.

## Meta XR Interaction SDK and Core SDK

- Build hand, poke, ray, grab, and gaze interactions with the **Interaction SDK Quick Actions**: the `GameObject > Interaction SDK` menu, or `QuickActionsAPI` / `OVRQuickActionsAPI` from an editor script. They add the interactors to the rig and the matching interactables to the object; components assembled by hand often miss injections. `hz-unity-meta-interaction-sdk` documents every Quick Action and what it builds.
- A Core SDK project installs the Meta XR Interaction SDK package first; the Quick Actions then add hand interactors to the existing `OVRCameraRig`.
- Type names vary by Interaction SDK version. Confirm the ones you use against the installed package in one batched search, and let the compiler resolve them where there is one. Docs: `documentation/unity/unity-isdk-interaction-sdk-overview.md`.

## XR Interaction Toolkit and custom OpenXR rigs

Don't make ISDK a requirement; stay in the project's stack:

- **Hand data:** Unity XR Hands (`com.unity.xr.hands`) with the OpenXR hand-tracking feature.
- **Hand interaction:** XRI's hand interaction setup, as in its Hands Interaction Demo sample (poke, near-far, and ray interactors driven by hands).
- **Gaze:** `XRGazeInteractor`, with `XRGazeAssistance` for ray-assisted selection, driven by the OpenXR eye gaze interaction profile.
- Offer ISDK on its Unity XR backend (`documentation/unity/unity-isdk-getting-started-unityxr.md`) as an option. `documentation/unity/unity-and-openxr-compatibility.md` lists the Meta features available through OpenXR.

Map each finding by intent. Triage, parity, affordances, and verification apply to every stack. Confirm names against the installed XRI version:

| ISDK | XR Interaction Toolkit |
|---|---|
| `HandGrabInteractable` | `XRGrabInteractable` already accepts hand-driven interactors; check they exist and their layer masks include it |
| `PokeInteractable` | `XRPokeInteractor` on each hand |
| `RayInteractor`, distance grab | `NearFarInteractor` (XRI 3) or `XRRayInteractor` on the hand aim pose |
| `PointableCanvasModule` | `XRUIInputModule` on the EventSystem, `TrackedDeviceGraphicRaycaster` on the canvas |
| `HandRef` / `ControllerRef` handedness | The interactor's `handedness` |
| `HandGrabPose` | A per-hand attach transform on the interactable |
| Two-hand transformers | `XRGrabInteractable` with multiple select and `XRGeneralGrabTransformer` |
| Pinch strength | The OpenXR hand interaction profile's pinch value, or XR Hands joints |

## Settings that turn hands and eyes on

Hands mode comes from project settings, not from which input API a script uses: switching from `OVRInput` to ISDK doesn't enable hands by itself.

| | Core SDK rig (`OVRManager`) | OpenXR rig |
|---|---|---|
| Hands | Hand Tracking Support: **Controllers and Hands** (`OVRProjectConfig.handTrackingSupport`). Flag projects set to controllers only; avoid Hands Only during migration. | Hand tracking feature and hand interaction profile |
| Eyes | Eye Tracking Support enabled | Eye gaze interaction profile |

- Eye tracking also needs the permission **requested at runtime**; the manifest entry alone isn't enough. Without it gaze silently does nothing, so keep the hand ray as the fallback for look and pinch UI.
- The Meta XR Project Setup Tool flags and fixes most of these settings, including the OpenXR Eye Gaze Interaction Profile.
- To track hands and controllers at the same time, enable `OVRManager.launchSimultaneousHandsControllersOnStartup` or call `OVRPlugin.SetSimultaneousHandsAndControllersEnabled(true)`. Treat it as best-effort: check `OVRPlugin.IsMultimodalHandsControllersSupported()` and the returned bool.
- `hz-unity-meta-core-sdk` covers these settings and Android manifest generation.

## Movement

Thumbstick locomotion and turning need a hand-native path: teleport by hand ray with a pinch to confirm, microgestures (`documentation/unity/unity-isdk-locomotion-microgestures.md`), or room scale where that is enough. Keep a comfortable turn option for seated and mobility-limited players; don't require physical turning.
