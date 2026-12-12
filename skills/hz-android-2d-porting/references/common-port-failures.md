# Common Port Failures

Recurring failures when phone and tablet apps first run on Horizon OS, grouped by area. Match the symptom, confirm the cause, apply the fix.

- [Build and Launch](#build-and-launch)
- [Input](#input)
- [Layout](#layout)
- [Sign-in, Purchases, and Services](#sign-in-purchases-and-services)
- [Media](#media)

## Build and Launch

| Symptom | Cause | Fix |
|---|---|---|
| UI renders, but no click does anything | Android TV (Leanback) build; its focus-only widgets ignore pointer events | Ship the phone or tablet build |
| Install fails with `INSTALL_FAILED_NO_MATCHING_ABIS` | Native libraries for `armeabi-v7a` or x86 only | Build `arm64-v8a` |
| App launches as an immersive app instead of a panel | `com.oculus.intent.category.VR` on the launcher activity | Remove the category |
| Crash on launch mentioning `GoogleApiAvailability`, `com.google.android.gms`, or a "dynamite" module | Google Play Services code runs unguarded | Check availability before each GMS call; disable the feature when it's absent |
| Splash screen hangs on "You're offline" with working Wi-Fi | Reachability check expects a cellular or telephony network | Check `NET_CAPABILITY_VALIDATED` on the active network through `ConnectivityManager` |
| Crash when tapping the microphone or voice search | No speech recognition service | Check `SpeechRecognizer.isRecognitionAvailable()`; hide voice input and keep text entry |

## Input

| Symptom | Cause | Fix |
|---|---|---|
| Thumbstick doesn't scroll a list, but dragging does | Custom scroller, or a `KEYCODE_DPAD_*` key listener | Handle `ACTION_SCROLL` (`AXIS_VSCROLL`, `AXIS_HSCROLL`) in `onGenericMotionEvent()` |
| Hands-only users get stuck in a screen | Back relies on B or Y, and hands have no Back gesture | Add an on-screen back control |
| Menu or tooltip never appears on Meta VR Glasses | Revealed on hover; Look and Pinch sends no hover events | Reveal on click or pinch |
| No highlight on a control under Look and Pinch | Custom-drawn control without click semantics | Expose click semantics (Input Adaptation reference) |
| Highlight sits on static text, or each part of a card lights up separately | Click listeners on non-interactive or child views | Remove them; put one listener on the card container |
| Pinch-to-zoom does nothing | Single pointer per hand or controller | Add zoom buttons or a slider |

## Layout

| Symptom | Cause | Fix |
|---|---|---|
| Corner drag zooms the panel instead of reflowing it | `android:resizeableActivity="false"` | Set it to `true` |
| Content clips or overlaps when the panel narrows | Fixed sizes, `Display.getSize()`, or one two-pane layout | Responsive breakpoints; test down to 320x500dp |
| App reloads, loses scroll, or restarts playback on resize | Activity recreated without saved state | Add `screenSize\|smallestScreenSize\|screenLayout\|orientation\|density` to `configChanges`, or restore state |
| App opens in a narrow tall panel | Portrait-locked `screenOrientation` | Don't lock orientation |
| Content sits in a narrow center column | Phone layout stretched into a wide panel | Add medium and wide layouts |
| Mobile-only UI: cellular data settings, "Get the app" links | Not gated by platform | Gate on `HorizonOsDetector.isOnHorizonOs(context)` ([compatibility-requirements.md](compatibility-requirements.md#horizon-os-and-feature-checks)) |

## Sign-in, Purchases, and Services

| Symptom | Cause | Fix |
|---|---|---|
| Browser sign-in completes but never returns to the app | No app-owned redirect | AppAuth with a private-use URI scheme and a `BROWSABLE` intent filter |
| Sign-in impossible without a keyboard | Only username and password entry on the headset | Offer a flow that works without a keyboard on the headset. This is [required for media apps](https://developers.meta.com/vr/documentation/android-apps/media-requirements/). Examples include device code (RFC 8628), passkey, QR code, and companion-app sign-in. |
| Google Sign-In button fails | GMS unavailable | Use a provider's OAuth flow through AppAuth |
| Purchase button fails | Google Play Billing unavailable | Meta In-App Purchases (`hz-platform-sdk`) |
| Push notifications never arrive | Firebase Cloud Messaging unavailable | Polling or a push service that doesn't need GMS |
| Cast button does nothing | Google Cast unavailable | Hide Cast controls on Horizon OS |
| Share button does nothing or lists dead targets | Hard-coded target package or custom share sheet | `Intent.createChooser()` with `ACTION_SEND` (the Android share sheet) |
| Selfie or scanner camera shows nothing useful | Assumes a phone rear camera | Front camera (`LENS_FACING_FRONT`) shows the user's avatar; forward passthrough cameras on Quest 3 and 3S need Camera2 and `horizonos.permission.HEADSET_CAMERA` |

## Media

| Symptom | Cause | Fix |
|---|---|---|
| Some titles play no audio, or only stereo | AC-4-only audio tracks; AC-4 isn't supported | Provide E-AC-3 or AC-3 tracks; check `MediaCodecList` |
| Volume control changes the whole device | System stream volume | Player-level volume (`Player.setVolume`) and mute |
| Video stays in a small embedded player | No full-screen mode | Offer a full-screen player |
| Screenshots or recordings of a protected stream are black | Secure (DRM) output is excluded from capture | Expected; verify playback on the device |
