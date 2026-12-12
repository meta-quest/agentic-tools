# Interaction SDK

This reference covers the Interaction SDK (ISDK) for handling spatial input in Meta Spatial SDK applications, including grabbables, pointer events, controller input, hand tracking, and haptics.

## Overview

The Interaction SDK (ISDK) is a device-agnostic input handling layer that provides a unified API for interacting with spatial content. It abstracts over controllers, hand tracking, and other input modalities so that applications can support multiple input methods without writing separate logic for each.

To enable ISDK, add the interaction feature to your activity:

```kotlin
override fun registerFeatures(): List<SpatialFeature> {
  return listOf(VRFeature(this))
}
```

Add the ISDK alias to the project's version catalog, using the same Spatial SDK
version as the core modules and plugin:

```toml
# gradle/libs.versions.toml
[libraries]
meta-spatial-sdk-isdk = { module = "com.meta.spatial:meta-spatial-sdk-isdk", version.ref = "spatialsdk" }
```

Then add the alias to the app module:

```kotlin
dependencies {
  implementation(libs.meta.spatial.sdk.isdk)
}
```

Resolve the `spatialsdk` version from the latest stable release in the current
official template.

`VRFeature` uses Interaction SDK by default. Only select the simple controller
input system when the app intentionally opts out of Interaction SDK.

## Grabbables

Make any entity grabbable by adding the `Grabbable` component:

```kotlin
val model = Entity.create(
  Mesh(Uri.parse("apk:///models/cube.glb")),
  Transform(Pose(Vector3(0f, 1f, 1.5f))),
  Grabbable()
)
```

### Grab Constraints

Use `IsdkGrabConstraints` for transform locks and min/max bounds. This example
locks rotation; `scaleMinMax`, `verticalMinMax`, `depthMinMax`, and `lateralMinMax`
are `Vector2` ranges. With the legacy `Grabbable` component, set vertical
bounds with `minHeight` and `maxHeight`: the bridge copies them into
`verticalMinMax`, replacing any value set there. Do not infer per-axis lock
vectors from these fields:

```kotlin
val model = Entity.create(
  Mesh(Uri.parse("apk:///models/slider_handle.glb")),
  Transform(Pose(Vector3(0f, 1f, 1.5f))),
  Grabbable(),
  IsdkGrabConstraints(
    lockFlagsValue = IsdkGrabConstraints.LockFlags.ROTATION.value
  )
)
```

### Two-Hand Grab

Use direct ISDK movement for two-hand scaling and hand-driven rotation. The
legacy `Grabbable()` defaults to facing the user rather than rotating with the
hands, so do not attach it alongside this `IsdkGrabbable`:

```kotlin
val resizable = Entity.create(
  Mesh(Uri.parse("apk:///models/photo_frame.glb")),
  Transform(Pose(Vector3(0f, 1.2f, 2f))),
  Scale(), // Required for ISDK to write scale changes.
  IsdkGrabbable(movementType = IsdkGrabMovementType.Direct),
  IsdkGrabConstraints(maxGrabbers = 2, scaleMinMax = Vector2(0.5f, 3.0f))
)
```

`maxGrabbers` defaults to one. Set it to `2` to allow both hands to manipulate
the same entity.
Avoid scaling entities with Physics, whose simulation does not support it.

## Input Events

### Prefer ISDK observers

With the default `VRFeature` input system, use the ISDK-native observer API for
new pointer handling. Register for the interactable entity rather than waiting
for its `SceneObject`. This single-pointer example uses app-owned
`isBindingActive`, `onActivate`, and `onHoverChanged` callbacks:

```kotlin
import com.meta.spatial.isdk.IsdkSystem
import com.meta.spatial.runtime.PointerEventType
import com.meta.spatial.runtime.SemanticType

val isdkSystem = systemManager.findSystem<IsdkSystem>()
val observerHandle = isdkSystem.registerInteractableObserver(buttonEntity) { event ->
  if (!isBindingActive()) return@registerInteractableObserver

  val isSelect = event.semanticType == SemanticType.Select.id
  val isSelectOrGrab = isSelect || event.semanticType == SemanticType.Grab.id
  when {
    isSelectOrGrab && event.type == PointerEventType.Hover.id -> onHoverChanged(true)
    isSelectOrGrab && event.type == PointerEventType.Unhover.id -> onHoverChanged(false)
    isSelect && event.type == PointerEventType.Unselect.id -> onActivate()
    else -> Unit
  }
}
```

`event.type` is the event phase; `event.semanticType` is the intent. To match
ISDK's compatibility callbacks, treat `Select` with `SemanticType.Select` as
click-down and `Unselect` with that same intent as click-up. `Hover` and `Unhover`
with `SemanticType.Select` or `SemanticType.Grab` start and stop hover. A grab
release or `Cancel` is not a click; if you track a press, clear it on `Cancel`
without activating.

The observer is keyed by entity ID, not by `SceneObject`. It stays registered
when a `Mesh` update replaces the `SceneObject` on the same entity. If you
replace the entity itself, register on the new entity. Keep the returned handle
and call `isdkSystem.unregisterInteractableObserver(observerHandle)` when the
owner is disposed.

### Legacy SceneObject listeners

`InputListener` is a callback interface on `SceneObject`, not an ECS component.
Use it for existing listener-based code or when ISDK is not enabled. Under ISDK,
`onPointerEvent` and its click/hover callbacks are a compatibility path.

```kotlin
fun attachButtonInput(
  sceneObject: SceneObject,
  isBindingActive: () -> Boolean,
  onActivate: () -> Unit,
  onHoverChanged: (Boolean) -> Unit,
): Long = sceneObject.addInputListener(object : InputListener {
  override fun onClick(receiver: SceneObject, hitInfo: HitInfo, sourceOfInput: Entity) {
    if (isBindingActive()) onActivate()
  }

  override fun onHoverStart(receiver: SceneObject, sourceOfInput: Entity) {
    if (isBindingActive()) onHoverChanged(true)
  }

  override fun onHoverStop(receiver: SceneObject, sourceOfInput: Entity) {
    if (isBindingActive()) onHoverChanged(false)
  }
})
```

Get the current object with `systemManager.findSystem<SceneObjectSystem>()`
and `getSceneObject(entity)?.thenAccept { ... }`. If a mesh swap replaces the
object, mark the old binding inactive and clear its hover state immediately
with `onHoverChanged(false)`; the old object might not send `onHoverStop`.
Remove the old listener with `removeInputListener(handle)` on the old object.
Look up the replacement after its new future is registered, then attach once it
completes. Keep the receiver and handle together; ignore late results from
superseded lookups or after owner disposal, and remove the current listener when
the owner is disposed.

For both APIs, serialize registration and cleanup on the SDK thread outside
input dispatch. If a callback closes its own UI, mark that binding disposed
immediately so `isBindingActive()` returns false before any queued work runs.
Callbacks must check this per-binding state before acting: a disposed or
superseded binding can still receive events until removal. Queue SDK removal
on the same thread after dispatch returns. Removing inline can throw
`ConcurrentModificationException` on SDK versions that iterate the live
listener or observer list.

Mesh ray hits use `Mesh.hittable` (default `MeshCollision.LineTest`); a separate
`Collider` is not required for the pointer-only button above. For touch-grabbing
a grabbable entity, prefer a toolkit shape such as
`Box(min = Vector3(-0.05f, -0.05f, -0.05f), max = Vector3(0.05f, 0.05f, 0.05f))`,
which the bridge maps to an ISDK grab volume. Set `max` above `min` on each
axis; the default corners are both zero. A raw `IsdkBoxCollider` needs an
`IsdkGrabbable` on the entity (including one created from `Grabbable`) or a
resolving `IsdkGrabProxy`.
A mesh alone does not provide touch-grabbing, and grab volumes do not configure
physics collision.

## Pointer Types

ISDK supports multiple pointer modalities:

### Ray Pointer

The default interaction mode. A ray extends from the controller or hand and intersects with colliders in the scene. Best for interacting with distant objects and panels.

### Direct Touch

Near-field interaction where the user's finger or controller tip directly contacts an entity. Useful for buttons, sliders, and close-range interactions.

### Near-Field Interaction

A proximity-based interaction zone around the hand or controller. Entities within the zone can be grabbed or manipulated without precise aiming.

## Controller Input

In the owning activity, get the registered system with
`systemManager.findSystem<PlayerBodyAttachmentSystem>()` and pass it to the
polling system. Do not construct a separate attachment system or cache a hand
entity. Read the current hand on each `execute()` because `AvatarBody` can
point to a different entity when the user switches between controllers and
tracked hands. This example polls the right side only (`ButtonA` / `ButtonB`).
With tracked hands, a right index pinch sets `ButtonA` and a right ring pinch
sets `ButtonB`, so they can invoke these same callbacks. Use ISDK pointer
callbacks instead when the action is tied to interacting with a target:

```kotlin
class ControllerInputSystem(
  private val playerBody: PlayerBodyAttachmentSystem,
  private val onPrimaryHeld: () -> Unit,
  private val onSecondaryPressed: () -> Unit,
) : SystemBase() {
  override fun execute() {
    val rightHand = playerBody.tryGetLocalPlayerAvatarBody()?.rightHand ?: return
    val controller = rightHand.tryGetComponent<Controller>() ?: return
    if (!controller.isActive) return
    if (controller.isDown(ButtonBits.ButtonA)) onPrimaryHeld()
    if (controller.isPressed(ButtonBits.ButtonB)) onSecondaryPressed()
  }
}
```

`Controller.buttonState` and `changedButtons` are integer bitfields.
`isDown`, `isPressed`, and `isReleased` accept `com.meta.spatial.runtime.ButtonBits`
masks. `ControllerButton` is a separate event enum, not a `ButtonBits` mask.
`Controller` does not expose `getTriggerValue`, `getGripValue`, or
`getThumbstickValue` in the checked 0.11 API.

## Hand Tracking

Use ISDK pointer callbacks for hand interactions. The input entity's `Controller`
component reports index pinches through `ButtonBits.ButtonX` (left) and
`ButtonBits.ButtonA` (right). Do not assume generic `getHand`, `getJointPose`, or
`getPinchStrength` helpers exist on `SystemBase`. Verify raw joint and analog APIs
against the selected released SDK before implementing a custom gesture detector.

## Haptics

Trigger haptics through `SpatialInterface`, not the `Controller` component.
Pass the activity's `spatial` interface to application helpers explicitly.
`duration` is a `Long` in nanoseconds: 50ms is `50_000_000L`:

```kotlin
class HapticFeedback(private val spatial: SpatialInterface) {
  fun playHapticClick(hand: Hand) {
    spatial.applyHapticFeedback(hand, 0.5f, 50_000_000L, 160f)
  }

  fun playHapticBuzz(hand: Hand) {
    spatial.applyHapticFeedback(hand, 0.8f, 200_000_000L, 320f)
  }
}
```

Select `Hand.LEFT` or `Hand.RIGHT`. Amplitude is 0–1 and frequency is in Hz;
convert seconds to nanoseconds exactly once before calling the SDK.

### Haptic Guidelines

- Use short, subtle haptics for confirmations (button press, hover enter)
- Use stronger haptics for important actions (grab, collision, error)
- Avoid continuous haptics for extended periods
- Different frequencies convey different sensations (low = rumble, high = buzz)

## Panels with ISDK

Panels automatically receive touch and pointer input from ISDK. Standard Android touch events are translated from spatial pointer interactions.

### Grabbable Panels

Make panels grabbable so users can reposition them:

```kotlin
val panelEntity = Entity.create(
  Panel(panelRegistrationId = R.id.movable_panel),
  Transform(Pose(Vector3(0f, 1.2f, 2f))),
  Visible(true),
)
panelEntity.setComponent(Grabbable())
```

### Touch Limiting

Control which interactions a panel responds to:

Configure panel input through the `PanelInputOptions` passed by the typed
registration's `UIPanelSettings`. Do not use the removed `layoutParams`,
`SpatialPanelLayoutParams`, or `PanelInteractionMode` examples from older SDK
releases.

## Best Practices

- **Support both controllers and hands**: test your interactions with both input modalities. Use ISDK abstractions rather than checking specific device types.
- **Provide visual feedback**: highlight objects on hover, animate on select, show grab affordances. Users need spatial feedback to understand what is interactive.
- **Use large interaction targets**: minimum 4 cm for touch targets, minimum 2 cm for ray-based targets. Small targets are difficult to interact with in spatial environments.
- **Configure hit geometry for the interaction**: use `Mesh.hittable` for mesh ray hits and a supported grab volume for touch-grabbable entities. Do not require a separate generic `Collider` for every entity.
- **Handle input gracefully**: always check for null or missing input data. Hand tracking may lose visibility, controllers may disconnect.
- **Prefer ray interaction for distant objects**: direct touch requires reaching, which causes fatigue over time. Use ray pointers for objects beyond arm's reach.
