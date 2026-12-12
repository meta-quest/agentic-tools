# Verifying an ISDK setup

## Contents

- [Persist before testing](#persist-before-testing)
- [Static checks are not runtime proof](#static-checks-are-not-runtime-proof)
- [Play Mode loop](#play-mode-loop)
- [Confirm XR actually initialized](#confirm-xr-actually-initialized)
- [Assertions and environment failures](#assertions-and-environment-failures)
- [Confirm the wiring, not just the absence of errors](#confirm-the-wiring-not-just-the-absence-of-errors)
- [Exercise the result](#exercise-the-result)
- [Report evidence honestly](#report-evidence-honestly)

## Persist before testing

Save every modified scene before entering Play Mode. For an untitled scene, choose a deliberate
non-conflicting `Assets/... .unity` path; do not rely on `SaveScene(scene)` to choose one.
Check the save result, save generated prefab/settings assets, and reopen the intended scene or
use a fresh Editor to inspect the persisted state. Do not discard unrelated dirty scenes.

If you created temporary project Editor scripts, remove only your own one-shot files and let
compilation finish before verification. Prefer external `script run` files from the outset.
Do not enter Play Mode with compile errors or while a domain reload is still pending.

## Static checks are not runtime proof

ISDK validates its wiring in `Start()` through `AssertUtils.AssertField`. A scene whose
Inspector looks correct - every component present, every visible field filled - can still throw
on entering Play Mode, because the fields ISDK asserts are often private serialized references
that no edit-time component listing surfaces. **Never report an interaction setup as working on
the basis of component presence alone.** Enter Play Mode and read the console.

Verify the saved scene's camera/interaction rig, interactable components, serialized references,
geometry and matching interactor types. `PointableElement` is assigned in `Awake()`, so on an
asset or an edit-time object whose `Awake()` has not run, inspect its serialized backing field:

```csharp
var property = new UnityEditor.SerializedObject(interactable).FindProperty("_pointableElement");
if (property == null || property.objectReferenceValue == null)
    throw new System.InvalidOperationException("Missing serialized pointable element");
```

For a prefab, also confirm referenced objects belong to that prefab, not to an open scene.
A component inventory or successful C# compilation does **not** establish that grabs work.

## Play Mode loop

With a live Editor, run `unity --proxy-disable --format json list` for its command catalog (or
inspect the connected MCP tool list). `command --help` describes CLI options, not the catalog.
Quote grouped names as one argument; use command-scoped `--project-path` after `command`.
The loop needs four capabilities — **clear console**, **enter Play Mode**, **read console logs as
JSON** (errors and exceptions included), **exit Play Mode** — plus an **Editor status** read.

1. Inspect and record compile errors, then clear the console or establish a log baseline.
2. Enter Play Mode and confirm the Editor actually transitioned to playing: the status read must
   report Play Mode as playing. A command's success response alone does not prove startup
   completed.
3. Allow startup and read logs after initialization. Check **errors and exceptions**, including
   assertions; don't read only warnings or a truncated subset that omits errors.
4. Verify active XR state and matching interactors; then exercise the requested interactions.
5. Exit Play Mode and read any teardown errors separately from startup/interaction failures.

**The bar is zero errors and zero exceptions.** Every error or exception must be fixed, or
triaged under the conditions below and reported; an untriaged one fails the run. Warnings are
usually fine.

Entering Play Mode triggers a domain reload, which may temporarily disconnect the bridge; a
command issued immediately afterwards can fail with a transport error. Reconnect and read status
before re-issuing a read or retrying a state-changing command. A timeout or transport error has
an unknown outcome, not proof that Play Mode or scene edits never happened.

## Confirm XR actually initialized

For XR Simulator, Android OpenXR settings alone are insufficient. The Editor needs the
**Standalone** OpenXR loader and initialization settings, plus a running compatible simulator.
In Play Mode inspect `UnityEngine.XR.Management.XRGeneralSettings.Instance.Manager.activeLoader`
with null checks, the running XR display subsystem, and available tracked input.

- `activeLoader == null`, no running XR display, or invalid input means runtime verification is
  **blocked/failed**, even if the console is silent.
- Report the observed runtime. Do not describe a device-less, loader-less Play Mode session as
  an XR Simulator test.
- A tracked hand can be checked through the live ISDK `Hand.IsConnected` and
  `Hand.IsTrackedDataValid`. Inactive objects and fixed global component counts do not prove
  the required modality is active. Run this **in Play Mode**:

```csharp
foreach (var h in Object.FindObjectsByType<Oculus.Interaction.Input.Hand>(
             FindObjectsInactive.Include, FindObjectsSortMode.None)
         .Where(h => h.GetType() == typeof(Oculus.Interaction.Input.Hand)))
    Debug.Log($"{h.Handedness} connected={h.IsConnected} valid={h.IsTrackedDataValid}");
```

With XR Simulator running you should see `connected=True valid=True` for a tracked hand.
`False` everywhere with no active loader or runtime means hand-tracking verification is blocked,
not that the scene is defective.

## Assertions and environment failures

| Message | Meaning / next check |
|---|---|
| `At GameObject X, component Y. Required Z reference is missing.` | A serialized reference was never wired. The message names the component and field - fix that exact field. |
| `AssertionException ... OVRCameraRigRef.GetHandCached` | No `OVRHand` under the rig's hand anchor while `_requireOvrHands` is true. Add `OVRHandPrefab` under `Left/RightHandAnchor` with matching handedness, or prefer `AddOVRInteractionRig()`, which handles it. |
| `LocomotionTurnerInteractor ... Transformer reference is missing` | Teleport interactors installed without locomotion wiring. Either wire `_transformer` or omit `QuickActionInteractorTypes.Teleport`. |
| `Could not execute <Name>Wizard` (edit time) | The wizard could not run - usually the wrong target, or every interactor type it would add is already present. Inspect the result before retrying. |
| `Hand Skeleton Version in OVRManager must be set to ...` | `OVRRuntimeSettings.HandSkeletonVersion` disagrees with the installed SDK's `ISDK_OPENXR_HAND` compile flag. |
| `[MetaXRFeature]: ErrorFormFactorUnavailable xrGetSystem` | The selected runtime did not provide the requested XR system/form factor (no device or XR Simulator attached, or loader misconfigured). Diagnose runtime/loader/simulator setup; runtime verification did not pass. |

Do not blanket-dismiss OpenXR errors, unsupported interaction-profile bindings, or teardown
messages as benign. Classify them by phase and impact and report what remains unresolved. These
are known noise **only under the stated condition**:

- `[OVRPlugin] [xrDestroySession] ...` / `has undestroyed spaces` - session teardown; benign only
  when it appears during Play Mode exit, not during startup or interaction.
- `[OVRPlugin] [xrSuggestInteractionProfileBindings] Unsupported path: .../proximity_fb` - a
  binding this runtime does not expose; benign only when no requested interaction depends on that
  binding.
- `This project uses Input Manager, which is marked for deprecation.` - a warning, not by itself
  an ISDK wiring defect.

## Confirm the wiring, not just the absence of errors

A silent console only proves nothing threw. Assert the pairing explicitly **in Play Mode**, where
`Awake()` has run:

```csharp
// Interactables resolve to the object's Grabbable (live scene objects only; for assets use the
// serialized-field check above).
foreach (var i in Object.FindObjectsByType<HandGrabInteractable>(
             FindObjectsInactive.Include, FindObjectsSortMode.None))
    Debug.Log($"{i.gameObject.name} -> {i.PointableElement}");   // must not be null

// The rig actually carries interactors to reach them with
Debug.Log(Object.FindObjectsByType<HandGrabInteractor>(
    FindObjectsInactive.Include, FindObjectsSortMode.None).Length);
Debug.Log(Object.FindObjectsByType<DistanceHandGrabInteractor>(
    FindObjectsInactive.Include, FindObjectsSortMode.None).Length);
Debug.Log(Object.FindObjectsByType<GrabInteractor>(
    FindObjectsInactive.Include, FindObjectsSortMode.None).Length);
```

For the stock `OVRComprehensiveInteractionRig` expect 4 / 4 / 2. For any other rig, expect at
least one **active** interactor of each requested type per hand or controller in use; a count
including inactive objects is not proof the modality is live.

## Exercise the result

A clean startup is necessary but not sufficient. Test near hand grab and distance grab (and
other requested modalities) against the authored targets; inspect hover/select, movement and
release behavior. Some defects produce no log line at all - watch the Game view or captured
frames, not just the console:

- **The view drifts downward.** The rig's locomotor has falling enabled and the scene has no
  ground collider. Follow the Smooth Locomotion guidance linked from
  [SKILL.md](../SKILL.md#references).
- **An object sits where you dropped it when you expected it to return** (or vice versa) - check
  for an `ISDK_SnapZone` and its `SnapInteractor._timeOut`.
- **A grab registers on the wrong volume** - a child collider joined the target's Rigidbody as a
  compound collider. Parenting independently grabbable objects changes hierarchy/physics
  behavior.
- A required runtime interactor or tracked input modality is absent.

For grabs that hover but never select, consult
[Grab Interaction Troubleshooting](https://developers.meta.com/vr/documentation/unity/unity-isdk-hand-grab-troubleshooting).

## Report evidence honestly

Separate **saved-scene checks**, **compilation**, **Play Mode startup/console**, **actual simulated
interaction**, and **device testing**. Name the checks you ran and their result. If you could not
run one, say why and leave it unverified. Do not claim a later build will prove your
current result, or that component names prove a Quick Action executed.

Play Mode startup does not prove interaction feel, reachability or comfort. For that, run in the
Meta XR Simulator (`hz-xr-simulator-install-and-configure`) or deploy to a device (`hz-vr-debug`).
XR Simulator and real-device checks are separate evidence. On a device, install the built APK with
`metavr app install <apk>` and stream `metavr adb logcat --follow --tag Unity` while exercising
each requested interaction. Do not claim device verification when only Editor or simulator checks
ran.
