---
name: hz-android-2d-porting
license: Apache-2.0
description: "Ports existing Android 2D phone or tablet apps to Meta VR and Horizon OS: input adaptation (including Look and Pinch), panel layout, and store design requirements. For panel UI design, use hz-panel-designer."
allowed-tools: Bash(metavr:*)
---

# Android 2D App Porting to Horizon OS

## When to Use

Use this skill when:

- Porting an existing Android 2D app to run on Meta VR devices
- Adapting a mobile Android app for Horizon OS panels
- Preparing an Android app for Meta VR Glasses, where Look and Pinch is the default input
- Troubleshooting input, layout, or compatibility issues with a 2D app on Meta VR devices
- Preparing an Android app for Horizon Store submission
- Evaluating whether an existing Android app is compatible with Horizon OS

To audit a finished port against the public 2D VRCs before Store submission, use hz-android-2d-readiness, which grades the app and points back here for fixes.

## Overview

Horizon OS is built on Android (AOSP) and can run standard Android applications inside **panels** -- floating 2D windows positioned in 3D space. Most well-built Android apps work on Meta VR devices with minimal changes, but several areas require attention:

1. **Input**: There is no touchscreen. Users interact via controller pointer (ray-casting), hand tracking, or connected peripherals, and on Meta VR Glasses by looking at a target and pinching (Look and Pinch).
2. **Layout**: Apps run in resizable panels, not full-screen on a fixed display.
3. **Compatibility**: Dependencies and permissions must work without Google Play Services or unavailable hardware.
4. **Design and performance**: Apps must meet Horizon Store requirements on mobile hardware.

The goal of porting is to make the app feel native to the Meta VR experience while preserving existing functionality.

## Porting Workflow

### Step 0: Decide What Must Not Change on Phone

Before editing, list what the phone or tablet build must keep: features, dependencies, permissions, layouts, and release configuration. The port adds Horizon OS behavior; it doesn't change the phone app.

- Put panel-only UI (wide-panel layouts, extra windows, Horizon OS-specific controls) in the `quest` flavor's source set, or behind `HorizonOsDetector.isOnHorizonOs(context)` when the difference is small. Don't change shared layouts for every Android device.
- Move a phone-only dependency (for example Play Services) to the phone flavor instead of deleting it from `main`.
- If the app already has product flavors, read [Already have flavors?](references/gradle-setup.md#already-have-flavors) before adding one.

### Step 1: Initial Testing

Build and install the existing app with its normal Android workflow. Android Studio, Gradle, and `adb` all work with a connected Meta VR device:

```bash
./gradlew installDebug
adb shell am start -n com.example.yourapp/.MainActivity
```

Prefer `metavr app install <apk>` and `metavr app launch <package>` over raw adb here, then stream `metavr adb logcat --follow` during this first run. Note any immediate crashes, black screens, input problems, or layout breakage.

Test the phone or tablet build. An Android TV (Leanback) build renders on Horizon OS but ignores every click, because Horizon OS sends pointer events, not D-pad focus navigation.

### Step 2: Compatibility Audit

Check whether the app depends on Google Play Services, unsupported hardware, or prohibited permissions before changing its UI. Make unsupported features optional or replace them with Horizon OS alternatives. See [Compatibility Requirements](references/compatibility-requirements.md), and match symptoms against [Common Port Failures](references/common-port-failures.md).

### Step 3: Input Adaptation

The most common porting issue is input. Touch events are translated from the controller pointer, but:

- **Hover feedback** appears for controller and hand rays; it decorates and is never required
- **Scrolling** uses the thumbstick, not swipe gestures
- **Multi-touch** gestures (pinch-to-zoom) do not translate directly
- **Tap targets** must be large enough for pointer accuracy (48dp minimum)
- **Hover-only UI** fails under Look and Pinch, where the app receives no hover events

See [Input Adaptation Reference](references/input-adaptation.md) for detailed guidance.

### Step 4: Layout Adjustment

Panels are resizable and can have various aspect ratios. Your app must handle:

- Dynamic width and height changes
- Landscape and portrait orientations
- Different effective DPI values

Panels open at 1024x640dp for an app that declares a landscape orientation and 400x640dp otherwise (on Meta VR Glasses, an app that declares 1024x640dp opens at 800x500dp, the recommended size there; 1024x640dp is the largest recommended size), and users resize them between 320 and 1600dp wide and 500 and 960dp tall. Keep `android:resizeableActivity="true"`; with `false`, resizing zooms the panel instead of reflowing the layout.

Use responsive Android layouts and window-size breakpoints. See [Panel Layout Reference](references/panel-layout.md).

Before building a multi-pane UI into one panel, check `hz-metavrx-layout-sdk`: secondary panes can be separate windows anchored to the main panel instead of widening it.

Simulator-only tip: Meta Spatial Simulator in the Live channel has Look and Pinch but not the Meta VR Glasses window size (`metavr ssim start --profile` can't apply it there: metavr 1.12.0 stops with an error, and later versions start without it and warn). On the simulator, `adb shell wm density 256` lays a 1024x640dp panel out at about 800x500dp; `adb shell wm density reset` undoes it. It changes density only, not field of view, and is not for a headset.

### Step 5: Gradle and Manifest Updates

Update your build configuration to target Horizon OS:

```kotlin
// build.gradle.kts
android {
    defaultConfig {
        minSdk = 29       // the docs ask for 29-34
        targetSdk = 36    // 2D-only apps: 34-37; apps that add Meta Spatial SDK: 34
    }
}
```

Add required manifest entries for device targeting. See [Gradle Setup Reference](references/gradle-setup.md).

### Step 6: Input Testing

Test with all supported input methods:

- **Controller**: point-and-click, thumbstick scroll, trigger tap
- **Hand tracking**: pinch-to-select, hand scroll
- **Look and Pinch**: in Meta Spatial Simulator's Look and Pinch mode, look at a target and pinch; every flow must work without controllers. Test Look and Pinch in Meta Spatial Simulator's Look and Pinch mode, and on a Meta VR Glasses device if you have one
- **Keyboard/mouse**: Bluetooth peripherals, system keyboard for text fields

Use the Meta Spatial Simulator for rapid desktop iteration, then validate on-device with the Meta Horizon OS Android Studio plugin or normal ADB tooling. Keep `metavr adb logcat --follow` running during each input pass — it catches input errors that don't visibly crash.

### Step 7: Store Submission

Before submitting to the Horizon Store:

- Verify all [Compatibility Requirements](references/compatibility-requirements.md)
- Test on at least Quest 3, Quest 3S, and Quest 2 (if targeting them), and test Look and Pinch in Meta Spatial Simulator for Meta VR Glasses
- Confirm the app works in both passthrough and immersive home environments
- Review Meta's content policies and technical requirements

## Definition of Done

A port is done when:

- The phone build behaves as it did before the port (Step 0).
- The main task is usable at 1024x640dp and at 800x500dp, the size Meta VR Glasses open a 1024x640dp declaration at.
- Every control has a hit target of at least 48dp.
- With Look and Pinch on in Meta Spatial Simulator, **Show Interactive Elements** highlights every control and no static content.
- Resizing the panel keeps state: scroll position, form input, and playback.

## Quick Compatibility Check

### Works on Horizon OS

| Feature | Status | Notes |
|---|---|---|
| Standard Android Views | Supported | TextView, RecyclerView, etc. |
| Jetpack Compose | Supported | Full Compose UI toolkit; 1.10.0+ for Look and Pinch |
| React Native | Supported | Uses the standard Android application path; 0.85+ for Look and Pinch |
| WebView | Supported | Chromium-based |
| Media playback (ExoPlayer) | Supported | Video and audio |
| Networking (HTTP, WebSocket) | Supported | Wi-Fi connectivity |
| Room / SQLite | Supported | Local database |
| WorkManager | Supported | Background tasks. Merges `WAKE_LOCK`, which is review-required for Store upload |
| Bluetooth (peripherals) | Supported | Keyboard, mouse, gamepad |
| Android Accessibility APIs | Supported | TalkBack equivalent available |
| Multiple panels | Supported | Check the Meta VR Layout SDK (`hz-metavrx-layout-sdk`) before building multi-pane UI into one panel; it anchors and places windows. Or launch activities with `FLAG_ACTIVITY_LAUNCH_ADJACENT`, `FLAG_ACTIVITY_NEW_TASK`, and `FLAG_ACTIVITY_MULTIPLE_TASK` ([panel-layout.md](references/panel-layout.md)) |

### Restricted or Unavailable

| Feature | Status | Notes |
|---|---|---|
| Telephony / SMS | Not available | No cellular radio |
| NFC | Not available | No NFC hardware |
| GPS / Fine location | Limited | Wi-Fi-based location only |
| Fingerprint / BiometricPrompt | Not available | Use another sign-in method, such as passkey or device code |
| Google Play Services | Not available | Use Meta equivalents or alternatives |
| ARCore | Not available | Use Meta Spatial SDK for spatial features |
| Multi-touch gestures | Limited | Single pointer from controller |
| Google Cast | Not available | Hide Cast controls |
| Android TV (Leanback) UI | No input | Ship the phone or tablet UI |
| Dolby AC-4 audio | Not supported | Use AC-3, E-AC-3, or Dolby Atmos |
| Local notifications | Not documented for Horizon OS | `POST_NOTIFICATIONS` is review-required. Server-sent notifications use Platform SDK User Notifications. Device behavior untested on hardware |

### Common Issues and Fixes

| Issue | Cause | Fix |
|---|---|---|
| App crashes on launch | Missing Google Play Services dependency | Remove or make GMS optional |
| UI renders but ignores clicks | Android TV (Leanback) build | Ship the phone or tablet build |
| Panel zooms instead of reflowing on resize | `android:resizeableActivity="false"` | Set it to `true` |
| Thumbstick doesn't scroll a list | Custom scroller or D-pad key listener | Handle `ACTION_SCROLL` in `onGenericMotionEvent()` |
| Buttons too small to tap | Touch targets under 48dp | Increase minimum tap target size |
| Keyboard doesn't appear | Custom input field not using `InputConnection` | Use standard `EditText` or `TextField` |
| Layout broken | Fixed-size layout assumptions | Use responsive Views or Compose layouts |
| App requests unavailable permissions | Telephony, NFC, or other absent hardware | Guard with `hasSystemFeature()` checks |
| APK rejected for prohibited permissions | Library or plugin silently added a prohibited permission | Run `aapt dump permissions your-app.apk`, then check [prohibited list](https://developers.meta.com/vr/resources/permissions-prohibited/) |
| APK rejected for invalid signature | Signed with v1-only scheme | v2 signing is default in AGP 7.0+; for older AGP, add `v2SigningEnabled = true` to your signing config |

More symptoms and fixes: [Common Port Failures](references/common-port-failures.md).

## Testing Tools

- **Meta Horizon OS Android Studio plugin**: Device connection, deployment, and Horizon OS development support
- **Meta Spatial Simulator**: Desktop simulation for 2D Android apps on Horizon OS
- **Android Studio, Gradle, and ADB**: Standard Android build, install, launch, and logcat workflows
- **metavr**: Optional command-line convenience for device and app operations. If `metavr` isn't on PATH (for example, only the plugin's MCP server is installed), run `npx -y metavr <command>`

## Performance Considerations

Meta VR devices have mobile-class hardware with strict thermal limits:
- **GPU**: Qualcomm Adreno (varies by model)
- **RAM**: 6-12 GB shared between system and apps
- **Thermal**: Sustained workloads may trigger thermal throttling
- Avoid heavy overdraw and complex shader effects in 2D UI
- Minimize background work to reduce power consumption
- Test with representative data loads (large lists, images, etc.)

## References

- [Compatibility Requirements](references/compatibility-requirements.md) -- store requirements and API compatibility
- [Input Adaptation](references/input-adaptation.md) -- adapting touch to controller, hand, and Look and Pinch input
- [Panel Layout](references/panel-layout.md) -- responsive layout for Horizon OS panels
- [Gradle Setup](references/gradle-setup.md) -- build configuration and manifest entries
- [Common Port Failures](references/common-port-failures.md) -- symptoms, causes, and fixes seen in real ports
