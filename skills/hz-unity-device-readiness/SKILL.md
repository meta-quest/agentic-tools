---
name: hz-unity-device-readiness
license: Apache-2.0
description: "Audits Unity projects for Meta VR Glasses readiness on Horizon OS: controller-only input (OVRInput, XR Interaction Toolkit) needing hand tracking, eye gaze opportunities, and head-locked UI a narrower FoV clips. Use when adding hand tracking, pinch gestures, or gaze to a Unity app, or porting a Meta Quest app to Meta VR Glasses."
---

# Device Readiness

Meta VR Glasses are controllerless and have a narrower field of view than Quest. Readiness covers three things: every interaction works with hand tracking, eye gaze where it would add something (the developer's choice), and important content stays visible in the narrower view. Most Quest projects were built controller-first, so find every controller dependency, work out what it is *for*, and map it to a hand interaction in the stack the project already uses. Keep controllers working: the goal is dual-mode, where hands alone can finish the whole experience.

**Docs over memory.** Take API names and design values from the Meta docs: `metavr docs search "<topic>"`, then `metavr docs fetch "<path>"`. Paths in this skill that start with `documentation/`, `design/`, or `essentials/` are those docs pages, not local files; without the CLI they are Markdown at `https://developers.meta.com/vr/llmstxt/<path>`. Start from `essentials/getting-started-with-hands-and-eyes.md`; the design rules are in `design/hands-best-practices.md` and `design/eyes-best-practices.md`. Related skills install with `metavr skills install <name>`, or `--all` for every Meta skill, including the Meta XR Operator set: `hz-unity-meta-interaction-sdk` (every Quick Action), `hz-unity-meta-core-sdk` (project settings), `hz-xr-simulator-control` (simulated headset).

## Audit or migrate

- **Audit** (the default, and what the Device Readiness Check asks for): scan, then write the report below. Don't modify the project. A request's execution budget takes precedence over coverage: honor its deadline, exploration-call and suggestion caps, and investigation cutoff. In a bounded read-only audit, don't run builds, tests, package installation, Unity, or other long-running commands; don't delegate work.
- **Migrate** (only when asked to apply changes): audit first, then read `references/migration.md`, `references/porting-parity.md`, and `references/hand-input.md` before editing — they carry the setup calls and SDK names, written for Interaction SDK and Core SDK projects — apply the fixes, measure the field-of-view candidates (`references/fov.md`), and prove the changes at runtime with `references/verification.md`.

## Step 0: Identify the interaction stack

Recommend changes in the stack the project already uses. Identify it once from `Packages/manifest.json`, the package lock/version information, and the active rig's references. An absent package entry doesn't rule out an SDK copied under `Assets`; use the rig or its setup script to resolve that ambiguity. Record the project-owned runtime roots and the installed or vendored SDK location for subsequent targeted reads; don't rediscover the stack for each finding. Mixed projects may use different stacks for grabs and UI.

| The project uses | Recommend |
|---|---|
| Meta XR Interaction SDK (`com.meta.xr.sdk.interaction*`, or the All-in-One `com.meta.xr.sdk.all`) | Extend ISDK, set up with the Interaction SDK Quick Actions. |
| Meta XR Core SDK (`OVRCameraRig`, `OVRInput`) without ISDK | Add ISDK and set it up with the Quick Actions (`GameObject > Interaction SDK`, or `QuickActionsAPI` from an editor script). |
| XR Interaction Toolkit, or its own OpenXR rig | Stay in that stack: XR Hands, XRI hand interaction, `XRGazeInteractor`. Offer ISDK only as an option. |

Name the stack in the report and phrase every recommendation in its components. Component names below are ISDK; `references/stacks.md` maps them to XR Interaction Toolkit and lists the settings that turn hands and eyes on.

## Step 1: Plan a bounded evidence pass

Run the audit yourself. Before searching, allocate the request's remaining exploration calls across discovery, evidence, and references. For a 20-call request, one allocation is 2 stack/configuration calls, 3 discovery batches, 8 grouped evidence reads, and 3 reference/installed-SDK reads, leaving 4 calls for unresolved dependencies. This is a ceiling, not a target: count every exploration tool invocation, including individual calls in a batch, and stop at the investigation cutoff even if calls remain. Check elapsed time alongside useful reads, then leave the report-writing time intact.

**Discover once, then narrow.** Search the project-owned runtime roots identified in Step 0, not all of `Assets` and `Packages` repeatedly. Use the workspace's bounded search tool; avoid recursive traversal of a large or virtual checkout. Batch related patterns and limit matches with file paths and line context. Exclude unrelated SDK samples, editor code, and generated code from gameplay discovery, but read a specific SDK implementation when a runtime dependency leads there. If output is truncated, narrow by the returned paths or owning subsystem, rather than repeating a broader search.

| Discovery batch | Signals to combine | What to retain |
|---|---|---|
| Input and interaction lifecycle | `OVRInput`, XRI input actions, legacy `Input.Get*`, `ControllerRef`, `HandRef`, grab/select/release callbacks, tracking and haptics | The gameplay consumer, its shared input provider, grab bookkeeping, and menu/pause entry points; not just API occurrences |
| Player-facing affordances | Case-insensitive controller words (trigger, grip, thumbstick, A/B/X/Y button prompts), glyph references, `TMP_Text` assignments, localization keys | Prompt producers and their text/glyph data in scripts, localization tables, `.asset`, `.prefab`, and `.unity` files |
| Rig, object and UI wiring | Hand/controller interactors and interactables, two-hand selection/transformers, pointer modules, gaze, canvas render mode, camera/center-eye attachment | The main rig/scene plus the object, menu, and canvas dependencies reached by the first two batches |

**Read related callsites together.** Group hits by mechanic and read the caller, shared provider, state transition, and target setup in one bounded batch. Triage raw controller reads: gameplay input needs a hand path; haptics can stay but need equivalent cues; debug hotkeys aren't gameplay blockers. Reserve evidence reads for each applicable interaction family instead of spending them all on raw input hits. In particular, check grabbing and two-hand manipulation, menu summon as well as menu clicks, and runtime text/glyph producers even when hand components already exist. Open `references/porting-parity.md` once for these related issues and `references/hand-input.md` only when direct input needs it.

**Trace the runtime dependency, not every prefab.** Follow the actual path from input or select event to gameplay effect and from scene/rig to the object it uses. For serialized components, resolve script GUIDs through their `.meta` files, follow referenced prefabs and base-prefab/variant overrides, and inspect active components, sources, masks, and event wiring. For game-spawned objects, follow the factory/load path and runtime component additions, injections, enable/disable, and select/unselect subscriptions. An unused sample prefab or a hand interactor on the rig doesn't prove that gameplay objects accept hands. Read the installed SDK's matching component or interface when selection compatibility or an API name is unclear; reuse that evidence across related findings instead of broadly searching the SDK.

When a helper or hint points to parallel gameplay implementations, use reserved dependency reads to inspect each implicated implementation's action path and its callers or prefab/scene wiring. Neither the helper nor a duplicate filename establishes which path is live; trace reachability and mark any unresolved variant explicitly.

Keep a compact evidence ledger by issue class: the inspected runtime path and files, confirmed gap or existing hand path, and what remains uninspected. Group duplicate symptoms at their shared cause. Stop with the high-confidence findings already established when either budget binds; list unresolved dependencies as coverage limits, not invented findings. Static inspection is not runtime verification.

## Step 2: Check each issue class

Report every class that applies. Adding hand interactors is necessary but not sufficient: the controller path already made pointing, grabbing, and clicking work, so for each interaction find the link the hand side is missing.

| Issue | Look for | Fix |
|---|---|---|
| Controller input | `OVRInput`, XRI controller actions, or legacy `Input` driving gameplay | A hand input beside each controller read, best kept in one shared provider (`references/hand-input.md`) |
| Use or fire | A trigger or button that fires, shoots, or uses a held item | Pinch, separate from grab, acting on the intended target (`references/hand-input.md`) |
| Grabbables | Objects with only `GrabInteractable` / `DistanceGrabInteractable`, which hand grab interactors can't select, even when the rig has them | Add a wired `HandGrabInteractable` to each; both halves must exist (`references/porting-parity.md`) |
| Handedness | The acting hand resolved through `ControllerRef` only — throws with hands | Accept `HandRef` too (`references/porting-parity.md`) |
| UI clicks | Hand ray or poke with no pointer-routing module (`PointableCanvasModule`); near panels with no poke | Match the controller path's routing; poke for near UI, keeping the ray (`references/porting-parity.md`) |
| Reticle | Hand cursor behind the UI, often an `OVROverlay` layer | Fix the layer, not the material (`references/porting-parity.md`) |
| Far targets | A controller ray at distant objects or panels | The hand ray; where the project has a gameplay use for gaze, suggest look and pinch too (`references/gaze.md`) |
| Affordances | Controller words and glyphs in prompts, tutorials, hints, and localization tables | Choose wording and glyphs by the active input mode at the data layer: modality-specific localization keys and glyph assets, refreshed when the input mode changes, not strings rewritten in place (`references/porting-parity.md`) |
| Haptics | Vibration as the only feedback | Keep the call; add a visual or audio cue |
| Menus and system gestures | Pause or menu summon only on a controller button, an unreachable hand-side entry point, or a palm-up gesture with a loose pose test | Provide a hand-native summon path as well as hand clicks; gate gestures against pinching/gripping, require a deliberate pose held briefly, then cool down (`references/porting-parity.md`) |
| Held items | Hide or drop logic keyed to controller tracking; a grip offset tuned to the controller pose, so the hand floats off or clips through the item | Check hand tracking too, with loss cancelling the hold; author hand grab poses that fit the item's shape rather than hiding the hand (`references/porting-parity.md`) |
| Passthrough hands | Opaque hand mesh over the real hands in mixed reality | Configure the hand visual for hands mode (`references/porting-parity.md`) |
| Tracking loss | Hand reads without a tracked and confidence gate, or loss treated as release | Gate, and cancel once loss outlasts a short grace period (`references/hand-input.md`) |
| Movement | Thumbstick locomotion and turning | Hand-ray teleport or microgestures (`references/stacks.md`) |
| Manipulation | Two-hand selection/transformer wiring or custom manipulation code that accepts controllers only, including thumbstick rotation or button scaling | Preserve the existing one-to-two-hand selection, direct rotation/scaling, and release behaviour with hand-driven selectors in the project's stack (`references/porting-parity.md`) |
| Field of view | Head-locked UI (screen-space canvases, UI under the camera or center eye), and cues placed off to the side that players are meant to notice | List them as candidates; measure and move them only when migrating (`references/fov.md`) |

Project settings — hand tracking support and, where gaze is adopted, eye tracking support and the OpenXR Eye Gaze Interaction Profile — are covered by the Meta XR Project Setup Tool's rules; point to them instead of repeating their findings. The eye tracking permission is requested at runtime, not set, so check that request wherever gaze is used.

**Gaze opportunities** are suggestions, not issues, but always report them. Look for gameplay where knowing where the player looks would add something — characters that notice attention, choosing among many targets, inspecting objects, aim assist. Where the project has such a use, suggest eye gaze for it, and look and pinch for its UI and far targets, since both run on the same eye tracking permission. Note with the suggestion that the player must grant that permission at runtime, separately from hand tracking. If the project has no such use and UI is the only candidate, the hand ray is enough: mention look and pinch as an option without recommending it. The developer decides (`references/gaze.md`).

## Step 3: Prioritize

- **High** — core gameplay on controller APIs (grab, shoot), and anything that blocks the core experience with hands, such as a required menu hands can't click or an invisible reticle.
- **Medium** — secondary interactions (thumbstick scrolling, ray UI navigation).
- **Low** — improvements to code that already works with hands (hover feedback, audio cues, optional new two-hand support), and gaze suggestions. Existing two-hand gameplay that loses parity is a required change; prioritize it by the mechanic it blocks, not by the number of hands.

ISDK components being present and raw controller reads absent don't make a project hand-ready: objects can still be un-grabbable, UI deaf to hand clicks, the reticle hidden. Call it hand-ready only after the runtime checks in `references/verification.md` pass.

## Output format

1. **Project summary** — type of project, core mechanics, interaction stack.
2. **Readiness score** — the share of applicable Step 2 rows that already pass; score behaviour, not component presence. State the inspected scope and unknown rows; don't count uninspected paths as passing or imply a static audit proved runtime readiness.
3. **Required changes** — prioritized; for each, what was found (files, classes), what to change, the pattern or Quick Action in the project's stack, and complexity (Low / Medium / High). For each consumer, explicitly name its replacement mechanism; a shared-provider cross-reference can link the design, but cannot replace stating what this consumer will read or invoke instead.
4. **Affordance and feedback updates** — controller wording and glyphs to replace, and haptics that need a visual or audio equivalent.
5. **Field of view** — head-locked UI and peripheral cues to measure, unmeasured.
6. **Gaze opportunities** — gameplay that gaze would improve; where there is any, suggest gaze for it and look and pinch for UI and far targets, with the permission it needs. The developer decides.
7. **Quick wins** — easy, high-impact changes.
8. **Migration risks**.

## References

Open a reference only when a finding needs it. To migrate an ISDK or Core SDK project, read `migration.md`, `porting-parity.md`, and `hand-input.md`; open another only for an issue it owns.

| Read | When |
|---|---|
| `references/stacks.md` | The project isn't plain ISDK, or you need the settings for hands, eyes, or simultaneous hands and controllers |
| `references/porting-parity.md` | Grabbables, two-hand manipulation, handedness, UI routing, reticle, affordances, menu summon and system gestures, held items, passthrough hands (ISDK examples) |
| `references/hand-input.md` | A script reads input directly: pinch, tracking loss, edges, controller-to-hand patterns, a shared dual-mode provider |
| `references/gaze.md` | Eye gaze: look and pinch on UI and objects, gaze in gameplay |
| `references/migration.md` | You are applying the changes (ISDK and Core SDK steps) |
| `references/verification.md` | Proving a change works: hands mode, XR Simulator, Meta XR Operator, acceptance checklist |
| `references/fov.md` | Field of view: the audit's quick scan, and measuring when migrating |
