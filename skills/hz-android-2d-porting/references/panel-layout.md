# Panel Layout for 2D Apps on Horizon OS

## How Panels Work

On Horizon OS, 2D Android apps run inside **panels** -- floating rectangular windows positioned in 3D space. Panels are rendered as textures on flat surfaces that float in front of the user, either over passthrough (the real world) or within a virtual environment.

Key characteristics:
- Panels are **resizable** by the user (drag a corner to resize)
- Panels can be **repositioned** in 3D space (grab an edge to move)
- Multiple panels from different apps can be open simultaneously
- Horizon OS shows the panel's title and its close, minimize, and theater actions in a **Control Bar** that appears when the user hovers just below the bottom-center edge. The panel itself carries no chrome, so don't draw your own title bar or close button
- The panel surface acts as the app's display -- standard Android rendering applies within it

## Default Panel Sizes and Resizing

Without a `<layout>` default, a panel opens at 1024 x 640 dp when the app declares a landscape orientation and at 400 x 640 dp otherwise. Users can resize panels from 320 to 1600 dp wide and 500 to 960 dp tall on Meta Quest and Meta VR Glasses.

| Size | Width | Height | Guidance |
|---|---|---|---|
| Default | 1024dp | 640dp | Declare this size, and make the main layout work at 800 x 500dp too |
| Minimum | 320dp | 500dp | Keep core navigation and actions usable down to 320 dp |
| Maximum | 1600dp | 960dp | Not configurable by developers. Cap the text measure and let margins grow rather than stretching a column |

Users can resize panels freely. Your app must handle arbitrary dimensions within reason. The minimum and maximum are resize limits, not recommended sizes.

On Meta VR Glasses, design your main layout at 800 x 500dp and declare 1024 x 640dp, the largest recommended size.
See https://developers.meta.com/vr/documentation/android-apps/features-overview#window-sizes.

Set the launch size with the standard `<layout>` element. `android:minWidth` and `android:minHeight` can raise the resize floor, but values below 320 x 500 dp have no effect:

```xml
<activity android:name=".MainActivity" android:resizeableActivity="true">
    <layout
        android:defaultWidth="1024dp"
        android:defaultHeight="640dp" />
</activity>
```

Keep `android:resizeableActivity="true"`. With `false`, dragging a corner scales the panel like a zoom instead of giving the app a new size, so the layout never reflows.

On Meta VR Glasses, the system scales the window for Look and Pinch target sizes and may resize it to fit the field of view, so widths from about 360 dp to 1280 dp must stay usable.

## Responsive Layout Strategies

Use the responsive layout tools that fit the existing app. For Compose, window-size classes make panel breakpoints explicit:

```kotlin
@OptIn(ExperimentalMaterial3WindowSizeClassApi::class)
@Composable
fun AdaptiveApp() {
    val windowSizeClass = calculateWindowSizeClass(LocalContext.current as Activity)

    when (windowSizeClass.widthSizeClass) {
        WindowWidthSizeClass.Compact -> {
            // Single-column layout (narrow panel)
            SingleColumnLayout()
        }
        WindowWidthSizeClass.Medium -> {
            // Two-column layout (medium panel)
            TwoColumnLayout()
        }
        WindowWidthSizeClass.Expanded -> {
            // Full multi-pane layout (wide panel)
            MultiPaneLayout()
        }
    }
}

@Composable
fun SingleColumnLayout() {
    Scaffold(
        topBar = { TopAppBar(title = { Text("My App") }) }
    ) { padding ->
        LazyColumn(
            modifier = Modifier
                .fillMaxSize()
                .padding(padding)
        ) {
            items(data) { item ->
                ListItem(
                    headlineContent = { Text(item.title) },
                    supportingContent = { Text(item.description) },
                    modifier = Modifier.fillMaxWidth()
                )
            }
        }
    }
}
```

### Configuration Changes

Handle panel resizing by declaring `configChanges` in your manifest to avoid activity recreation on resize:

```xml
<activity
    android:name=".MainActivity"
    android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|density"
    android:resizeableActivity="true">
```

In Compose, window size changes trigger recomposition automatically. For Views, listen for configuration changes:

```kotlin
override fun onConfigurationChanged(newConfig: Configuration) {
    super.onConfigurationChanged(newConfig)
    val widthDp = newConfig.screenWidthDp
    val heightDp = newConfig.screenHeightDp
    updateLayoutForSize(widthDp, heightDp)
}
```

## Optional Multiple Panels

Check the Meta VR Layout SDK (`hz-metavrx-layout-sdk`) before building a
multi-pane UI into one panel: it anchors and places extra windows relative to the
main panel, so secondary panes don't have to widen it. To open another activity in its own panel
without an SDK, start it with `FLAG_ACTIVITY_LAUNCH_ADJACENT`,
`FLAG_ACTIVITY_NEW_TASK`, and `FLAG_ACTIVITY_MULTIPLE_TASK`. The Meta Spatial SDK is for immersive apps that need full
scene control, and opting into it adds lifecycle and rendering complexity that
basic 2D ports do not need.

## Panel Appearance in Passthrough

Panels appear over passthrough or a virtual environment. Design considerations:

- **Backgrounds**: Use a deliberate solid surface color. Avoid pure black (`#000000`) and pure white (`#FFFFFF`).
- **Contrast**: UI must be readable against varying real-world backgrounds. Use solid background colors for content areas.
- **Dark mode**: Strongly recommended. Dark panels are less visually intrusive in passthrough and reduce eye strain.
- **Panel edges**: The system renders a subtle border around the panel. Do not draw your own outer border.

```kotlin
// Recommend supporting dark theme
@Composable
fun MyAppTheme(content: @Composable () -> Unit) {
    MaterialTheme(
        colorScheme = darkColorScheme(), // Prefer dark theme on Meta VR devices
        typography = Typography,
        content = content
    )
}
```

## UI Scaling and Density

Meta VR panels report a display density that changes with the device and the user's Display size setting, so never hard-code it. Standard Android density-independent pixels (dp) work correctly:

- **Body text**: 14-16sp
- **Headers**: 20-24sp
- **Tap targets**: 48dp minimum
- **Padding**: 16dp standard, 8dp compact
- **Icons**: 24dp standard, use vector drawables

```kotlin
// Use dp and sp consistently -- they scale correctly on Meta VR devices
@Composable
fun QuestOptimizedCard() {
    Card(
        modifier = Modifier
            .fillMaxWidth()
            .padding(16.dp)  // Standard padding in dp
    ) {
        Column(modifier = Modifier.padding(16.dp)) {
            Text(
                text = "Title",
                style = MaterialTheme.typography.headlineSmall  // ~24sp
            )
            Spacer(modifier = Modifier.height(8.dp))
            Text(
                text = "Description text that should be easily readable",
                style = MaterialTheme.typography.bodyLarge  // ~16sp
            )
        }
    }
}
```

## Panel Focus Management

When multiple panels are open, only one has focus at a time. Handle focus changes properly:

```kotlin
override fun onWindowFocusChanged(hasFocus: Boolean) {
    super.onWindowFocusChanged(hasFocus)
    if (hasFocus) {
        // Panel gained focus -- resume animations, updates
        resumeContent()
    } else {
        // Panel lost focus -- pause non-essential work only (see Focus Loss below)
        pauseNonEssentialWork()
    }
}
```

### Focus Loss

Horizon OS keeps unfocused panels **visible** in the scene, so:

- **Rendering must continue uninterrupted when focus is lost.** Do not stop drawing or blank the panel when `hasFocus` is `false`. The panel remains visible to the user and must stay live.
- **Do not block input anywhere in your app.** The OS already routes pointer input to the panel the user points at, and keyboard input to the focused panel — your app does not need to suppress or ignore input on focus loss.

**Appropriate work to pause when focus is lost:**
- Background polling or periodic network requests
- Decorative animations (non-looping or ambient)
- Audio playback (unless the user expects background audio)

**Do not pause when focus is lost:**
- The render loop or `View.invalidate()` / `Choreographer` callbacks driving visible UI
- LiveData / StateFlow observers that keep the visible UI up to date
- Foreground services the user explicitly started (e.g., a recording or navigation service) — stopping these on focus loss is incorrect regardless of panel focus state

## Layout Anti-Patterns

Avoid these common mistakes when porting to panels:

1. **Fixed pixel dimensions**: Never use hard-coded pixel sizes for layout containers. Use `match_parent`, `wrap_content`, `fillMaxSize()`, or constraint-based sizing.
2. **Assumed screen size**: Do not assume a specific phone or tablet screen size. Panels can be any size.
3. **Full-screen overlays**: Modal dialogs and bottom sheets work, but full-screen overlays may look odd in a panel. Prefer inline content or standard `Dialog` components.
4. **Navigation drawers**: Side drawers work but can feel cramped in narrow panels. Consider a `NavigationRail` for medium/wide panels.
5. **Orientation lock**: Do not lock to landscape or portrait; a portrait-locked app opens in a narrow 400 x 640 dp panel. Let the panel be resized freely and adapt your layout.
