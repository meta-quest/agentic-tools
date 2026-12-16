# Input Adaptation for 2D Apps on Horizon OS

## How Touch Input Maps to Meta VR

On Horizon OS, there is no physical touchscreen. Instead, input is provided via:

1. **Controller pointer** (ray-casting from the controller to the panel)
2. **Hand tracking** (pinch gestures in the air)
3. **Bluetooth keyboard and mouse**
4. **Bluetooth gamepad**
5. **Look and Pinch** (look at a target and pinch to select; the default input on Meta VR Glasses)

The system translates these inputs into standard Android `MotionEvent` and `KeyEvent` objects, so most touch-based code works without modification. However, the interaction model is fundamentally different and requires attention.

## Controller Input Mapping

| Controller Action | Android Event | Equivalent Touch Gesture |
|---|---|---|
| Point at panel | `ACTION_HOVER_ENTER`, `ACTION_HOVER_MOVE` | Hover (no touch equivalent) |
| Trigger press | `ACTION_DOWN` | Tap down |
| Trigger release | `ACTION_UP` | Tap up |
| Trigger press + move | `ACTION_MOVE` | Drag |
| Thumbstick up/down | `ACTION_SCROLL` (`AXIS_VSCROLL`) | Vertical swipe / fling |
| Thumbstick left/right | `ACTION_SCROLL` (`AXIS_HSCROLL`) | Horizontal swipe / fling |
| B or Y button | `KEYCODE_BACK` | System back |

## Hover States

Unlike mobile, Meta VR users **hover** over UI elements before clicking with a controller or hand ray. Hover feedback must only decorate: under Look and Pinch the app receives no hover events, so a menu, tooltip, or control that appears only on hover never appears. Standard Material components already provide useful hover and focus indications. For custom Compose components, connect an interaction source to an indication:

```kotlin
@Composable
fun HoverAwareSurface(content: @Composable () -> Unit) {
    val interactions = remember { MutableInteractionSource() }
    Box(
        Modifier
            .hoverable(interactions)
            .indication(interactions, LocalIndication.current)
    ) {
        content()
    }
}
```

```kotlin
// Android Views -- hover listener
button.setOnHoverListener { view, event ->
    when (event.action) {
        MotionEvent.ACTION_HOVER_ENTER -> {
            view.background = hoverDrawable
            true
        }
        MotionEvent.ACTION_HOVER_EXIT -> {
            view.background = defaultDrawable
            true
        }
        else -> false
    }
}
```

## Click and Tap

The controller trigger maps to a standard tap. Use normal Android `onClick` APIs and avoid raw touch-coordinate processing that assumes a finger-sized contact area.

## Scrolling

Thumbstick scrolling generates standard scroll events. `RecyclerView`, `ScrollView`, `LazyColumn`, and `LazyRow` handle this automatically. Custom scroll implementations must handle `MotionEvent.ACTION_SCROLL`:

```kotlin
// Custom scroll handling (if needed)
view.setOnGenericMotionListener { _, event ->
    if (event.action == MotionEvent.ACTION_SCROLL) {
        val scrollX = event.getAxisValue(MotionEvent.AXIS_HSCROLL)
        val scrollY = event.getAxisValue(MotionEvent.AXIS_VSCROLL)
        handleScroll(scrollX, scrollY)
        true
    } else {
        false
    }
}
```

For hand tracking, users perform a pinch-and-drag gesture to scroll. This is translated into the same scroll events.

Thumbstick events come from one controller at a time, and only while its ray hovers your panel. A `KEYCODE_DPAD_*` key listener never receives them.

## Text Input

The system keyboard appears automatically when a standard `EditText` or Compose `TextField` receives focus:

```kotlin
// Standard EditText -- keyboard works automatically
<EditText
    android:id="@+id/searchField"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:hint="Search..."
    android:inputType="text" />

// Compose TextField -- keyboard works automatically
@Composable
fun SearchField() {
    var text by remember { mutableStateOf("") }
    TextField(
        value = text,
        onValueChange = { text = it },
        label = { Text("Search") },
        singleLine = true
    )
}
```

Custom input fields that do not use `InputConnection` properly will not trigger the system keyboard. Always use standard text input components or implement `InputConnection` correctly.

## Keyboard and Mouse Support

Meta VR devices support Bluetooth keyboards and mice. These generate standard `KeyEvent` and `MotionEvent` objects:

```kotlin
// Handle keyboard shortcuts
override fun onKeyDown(keyCode: Int, event: KeyEvent): Boolean {
    if (event.isCtrlPressed) {
        return when (keyCode) {
            KeyEvent.KEYCODE_C -> { copyToClipboard(); true }
            KeyEvent.KEYCODE_V -> { pasteFromClipboard(); true }
            KeyEvent.KEYCODE_Z -> { undo(); true }
            else -> super.onKeyDown(keyCode, event)
        }
    }
    return super.onKeyDown(keyCode, event)
}
```

Mouse input works like controller pointer input (hover + click). Right-click generates a context menu event if the app supports it.

## Gamepad Support

For games and media apps, Meta VR devices support Bluetooth gamepads. Use the standard Android gamepad API:

```kotlin
override fun onGenericMotionEvent(event: MotionEvent): Boolean {
    if (event.source and InputDevice.SOURCE_JOYSTICK == InputDevice.SOURCE_JOYSTICK) {
        val x = event.getAxisValue(MotionEvent.AXIS_X)
        val y = event.getAxisValue(MotionEvent.AXIS_Y)
        handleJoystickInput(x, y)
        return true
    }
    return super.onGenericMotionEvent(event)
}
```

## Back Navigation

The B and Y buttons act as Android Back, but hands have no Back gesture and many users don't know the buttons. Show an on-screen back control wherever back navigation matters.

## Look and Pinch

On Meta VR Glasses, Look and Pinch is the default input: the user looks at a target and pinches to select. Horizon OS infers what is interactive from the view hierarchy and accessibility semantics, draws the hover highlight itself, and sends standard touch events on pinch. **The app receives no hover events and no gaze data.**

Make every interactive element discoverable to the system:

| Need | Android Views | Jetpack Compose | React Native |
|---|---|---|---|
| Mark an element interactive | `setOnClickListener`, or `Checkable` | `Modifier.clickable`, `combinedClickable`, `toggleable` | `Pressable` with `onPress` |
| Custom-drawn control | Make the View clickable and handle the click (`performClick()`), and set `isClickable = true` in `onInitializeAccessibilityNodeInfo` | Expose semantics instead of a bare `Canvas` | Use a `Pressable` wrapper |
| Highlight matches the shape | `setOutlineProvider()` with a rounded or path outline | A `shape` on the clickable element | `borderRadius` |
| A card highlights as one target | Click listener on the container, not the children | Same | Same |

Also:

- Remove click listeners from static text and decorative images; the system highlights anything it thinks is clickable.
- A full-screen video that is always clickable keeps a highlight over it. Make it interactive only while its controls are showing.
- `state_hovered` selectors and native tooltips never trigger under gaze. Style the pressed and selected states instead.
- Use Jetpack Compose 1.10.0 or later (earlier versions highlight a rectangle around rounded elements) and React Native 0.85 or later.
- The system scales the window so 48dp spans about 3 degrees, then resizes it to fit the field of view. Support widths from about 360dp to 1280dp.
- Don't request eye tracking permissions; see the Compatibility Requirements reference.

Test Look and Pinch in Meta Spatial Simulator's Look and Pinch mode, and on a Meta VR Glasses device if you have one. The simulator's Look and Pinch mode is on by default, and its **Show Interactive Elements** overlay shows what the system treats as interactive.

When standard semantics can't express what you need (excluding an element, grouping descendants, a gaze tooltip), use the Meta VR Gaze SDK. Run `metavr docs search "Gaze SDK"` for the current API.

## Best Practices

1. **Tap targets**: Minimum 48dp x 48dp for all interactive elements. Controller pointer is less precise than a finger.
2. **Hover states**: Hover feedback is decoration for controller and hand-ray hover, never required. Under Look and Pinch the system draws the highlight and the app gets no hover events, so nothing may depend on hover.
3. **Keyboard navigation**: Support `Tab` key navigation and visible focus indicators. Meta VR users with keyboards expect this.
4. **Avoid multi-touch**: Pinch-to-zoom and two-finger gestures do not work. Provide alternative controls (zoom buttons, sliders).
5. **Avoid long press**: Long press is unreliable with controller input. Use explicit secondary actions (menu buttons, swipe actions) instead.
6. **Avoid swipe gestures for critical actions**: Swipe-to-delete and swipe-to-dismiss are hard with a controller. Provide button alternatives.
7. **Test all input methods**: Verify with controller, hand tracking, and Bluetooth keyboard, and with Look and Pinch in Meta Spatial Simulator.

## Testing Input

Build and install with Android Studio or Gradle, then use ADB to launch and inspect the app:

```bash
./gradlew installDebug
adb shell am start -n com.example.yourapp/.MainActivity
adb logcat -s InputDispatcher:D
```

The Meta Spatial Simulator provides desktop iteration for panel layout and basic input. Always finish by testing controller, hand, and keyboard input on a Meta VR device.
