# Code Scan

- [How to Scan](#how-to-scan)
- [Services and Sign-in](#services-and-sign-in)
- [Input and Look and Pinch](#input-and-look-and-pinch)
- [Platform and Layout](#platform-and-layout)
- [Media](#media)

## How to Scan

Prefer the source tree: search it for each pattern below, then read the call site to judge whether it is guarded. With only an APK, list its packages and classes:

```bash
apkanalyzer dex packages app.apk | grep -E 'com\.google\.android\.gms|com\.google\.firebase|com\.android\.billingclient'
unzip -p app.apk META-INF/androidx.compose.ui_ui.version     # Compose UI version, when bundled
```

A class in the APK proves a dependency exists, not that a code path reaches it unguarded. List an APK-only match under Not Evaluated, naming the dependency, until the source or a device check confirms a failure; then grade it from the tables below.

## Services and Sign-in

| Pattern | Verify | If unguarded |
|---|---|---|
| `com.google.android.gms` | Each call checks availability first, or lives in a phone-only flavor | Blocker if it runs at launch or on a core flow; Major otherwise |
| Play-Services-backed Firebase SDKs: Analytics, Performance Monitoring, Google sign-in through Firebase Auth, App Check's Play Integrity provider (Cloud Messaging has its own row) | Each call checks availability first, or lives in a phone-only flavor | Blocker if it runs at launch or on a core flow; Major otherwise |
| Other Firebase SDKs (Firestore, Realtime Database, Cloud Storage, Crashlytics, Remote Config) | Nothing; they don't need Play Services | No finding |
| `com.android.billingclient` (Play Billing) | Purchases have a Horizon OS path (Meta In-App Purchases) | Blocker when purchases are core |
| `com.google.firebase.messaging` (FCM) | Notifications have another delivery path | Major |
| `com.google.android.gms.cast`, `MediaRouteButton` | Cast controls are hidden on Horizon OS | Major: a button that does nothing |
| `GoogleSignIn`, `com.google.android.gms.auth` | Another sign-in method exists | Blocker if it's the only sign-in |
| `androidx.credentials` `getCredential` | `GetCredentialException` is caught, with a fallback | Blocker when it runs at launch |
| Browser sign-in (Custom Tabs, AppAuth) | A `BROWSABLE` intent filter with the app's private-use URI scheme receives the redirect | Blocker: sign-in never returns |
| Media app sign-in | The sign-in flow works without a keyboard on the headset (for example, device code, passkey, QR code, or a companion-app flow) | Blocker: the [media app requirements](https://developers.meta.com/vr/documentation/android-apps/media-requirements/) require a keyboard-free flow |
| `SpeechRecognizer` | `isRecognitionAvailable()` is checked before showing voice input | Major: voice search crashes |
| `TelephonyManager` data state or network type used as an online check | Reachability uses `ConnectivityManager` network capabilities | Blocker when it gates launch ("You're offline") |
| Paid app with no entitlement check | Check runs within 10 seconds of launch | Major: VRC.Quest.Security.1 (Recommended) |

## Input and Look and Pinch

Severities marked *glasses* are Blockers when Meta VR Glasses is targeted and Major otherwise.

| Pattern | Verify | If it fails |
|---|---|---|
| `setOnHoverListener`, `Modifier.hoverable`, `PointerEventType.Enter`, `state_hovered`, CSS `:hover` in WebView content | Hover only decorates; no menu, tooltip, or control appears only on hover | *glasses*: no hover-dependent flows |
| Custom-drawn controls: `Canvas` plus `pointerInput` with no `clickable` or semantics; Views overriding `onTouchEvent` with no click listener | The element is clickable, handles the click, and exposes click semantics | *glasses*: proper UI understanding |
| Click listeners on child views of a card, or on static text | One listener on the container; none on static content | Minor |
| `KEYCODE_DPAD_*` handlers on scrolling content; custom scrollers | Scrolling also handles `ACTION_SCROLL` in `onGenericMotionEvent()` | Major: thumbstick doesn't scroll |
| Pinch-to-zoom (`ScaleGestureDetector`, `transformable`) | Zoom buttons or a slider exist | Major when zoom is core |
| Long press or swipe as the only path to an action | A visible alternative exists | Major |
| Jetpack Compose UI below 1.10.0, React Native below 0.85 | Upgrade planned | *glasses*: hover shapes and UI understanding |

## Platform and Layout

| Pattern | Verify | If it fails |
|---|---|---|
| `Build.MANUFACTURER`, `Build.MODEL`, or device names compared to strings | Uses `HorizonOsDetector.isOnHorizonOs(context)` instead | Minor |
| Mobile-only UI: cellular data settings, "Get the app" links, phone version strings | Hidden on Horizon OS | Minor |
| `Display.getSize()`, `getRealMetrics()`, hard-coded pixel sizes | Layout reads current `WindowMetrics` or `Configuration` | Major if layout breaks on resize |
| `ACTION_SEND` with `setPackage()`, or a custom share sheet | Uses `Intent.createChooser()` | Minor |
| Rear-camera assumptions (`LENS_FACING_BACK`) | Front camera (`LENS_FACING_FRONT`) shows the user's avatar; passthrough cameras need Camera2 on Quest 3 and 3S | Major when the camera flow is core |

## Media

Apply to apps that stream or play video and audio.

| Pattern | Verify | If it fails |
|---|---|---|
| `audio/ac4`, `MimeTypes.AUDIO_AC4` preferred or required | An AC-3, E-AC-3, or E-AC-3 JOC track is available; AC-4 isn't supported | Major: titles play without audio |
| `AudioManager.setStreamVolume`, `adjustStreamVolume` behind the player's volume control | Uses player-level volume (`Player.setVolume`) and mute | Major |
| No caption track selection | Captions can be turned on | Minor (Recommended) |
| AV1-only streams | HEVC, VP9, or AVC fallback; AV1 needs Quest 3 or later | Blocker on older devices you target |
