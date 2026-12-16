# Compatibility Requirements for 2D Apps on Horizon OS

## Supported Android API Levels

Horizon OS is based on Android (AOSP). Use these SDK versions for 2D apps ([full table](https://developers.meta.com/vr/resources/publish-mobile-manifest/#specs)):

- **Minimum SDK**: `minSdkVersion` 29-34
- **Target SDK**: 34 to 37 for a 2D-only app, with 34 recommended. If you created your app before Jan 15, 2027, you can also target 32 or 33
- **Platform**: Horizon OS v76 (April 2025) and later run Android 14 (API 34)

```kotlin
// build.gradle.kts
android {
    defaultConfig {
        minSdk = 29
        targetSdk = 34  // minimum for apps created on or after Jan 15, 2027
    }
}
```

## Horizon OS Design Requirements

All 2D apps submitted to the Horizon Store must meet these requirements:

### Visual Requirements

- App must render correctly in a floating panel
- UI elements must be legible at Meta VR panel density, which depends on the device and the user's Display size setting
- Avoid pure black (`#000000`) and pure white (`#FFFFFF`) -- use dark and light grays, and keep light backgrounds at `#DADADA` or darker
- Minimum text size: 14sp for all text; 18sp or larger is more comfortable
- Sufficient contrast ratios: at least 4.5:1 for body text and 3:1 for headlines and non-text elements

### Functional Requirements

- App must launch without crashing on supported Meta VR devices
- App must be usable with controller pointer input (no touch-only interactions)
- App must handle panel resizing gracefully (no hard-coded dimensions)
- App must not request permissions for hardware that does not exist on target Meta VR devices (or must gracefully degrade)
- Back button / system gesture must work correctly to navigate or exit
- On Meta VR Glasses, every flow must work with Look and Pinch, without controllers

### Performance Requirements

- Show graphics or a loading indicator within 4 seconds of launch (VRC.Quest.Performance.3, Recommended for 2D apps)
- Run at the specified refresh rates (VRC.Quest.Performance.1, Recommended for 2D apps)
- App must not cause excessive battery drain in the background

## Supported APIs and Features

### Fully Supported

Standard Android UI frameworks work on Horizon OS:

```kotlin
// Standard Views -- fully supported
class MainActivity : AppCompatActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)
    }
}

// Jetpack Compose -- fully supported
@Composable
fun MyScreen() {
    Scaffold(
        topBar = { TopAppBar(title = { Text("My App") }) }
    ) { padding ->
        LazyColumn(modifier = Modifier.padding(padding)) {
            items(data) { item ->
                ListItem(headlineContent = { Text(item.title) })
            }
        }
    }
}
```

- **UI**: Views, Fragments, Jetpack Compose, Material Design Components
- **Data**: Room, DataStore, SharedPreferences, SQLite
- **Networking**: OkHttp, Retrofit, Ktor, WebSocket
- **Media**: ExoPlayer, MediaPlayer, AudioManager
- **Web**: WebView (Chromium-based), Custom Tabs
- **Background**: WorkManager (its manifest merges `WAKE_LOCK`, which is review-required for Store upload), Foreground Services, AlarmManager
- **Image**: Glide, Coil, Picasso
- **Cross-platform**: React Native and other frameworks that produce a standard Android app

### Restricted or Unavailable

These APIs are not available or have limited functionality on Meta VR devices:

```kotlin
// Check for feature availability before using restricted APIs
fun isTelephonyAvailable(context: Context): Boolean {
    return context.packageManager.hasSystemFeature(PackageManager.FEATURE_TELEPHONY)
}
```

| API / Feature | Status | Alternative |
|---|---|---|
| TelephonyManager | Not available | Not applicable |
| SmsManager | Not available | Not applicable |
| NfcManager | Not available | Not applicable |
| FingerprintManager / BiometricPrompt | Not available | Passkey, device code, or another sign-in method |
| LocationManager (GPS) | Limited | Wi-Fi-based coarse location only |
| Google Play Services | Not available | Meta Platform SDK or alternatives |
| Google Play Billing | Not available | Meta In-App Purchases |
| Firebase Cloud Messaging | Not available | Polling, or a push service that doesn't depend on GMS |
| Google Cast | Not available | Hide Cast controls |
| Dolby AC-4 audio | Not supported | AC-3, E-AC-3, or Dolby Atmos; query `MediaCodecList` |
| ARCore | Not available | Meta Spatial SDK |

### Horizon OS and Feature Checks

Use the Meta VR OS SDK's `HorizonOsDetector` (Meta VR OS Utility Library) when behavior must differ by platform, rather than checking system features yourself. Check individual Android hardware features separately when an optional feature actually needs them:

```kotlin
// app/build.gradle.kts
dependencies {
    implementation("com.meta.metavrx.util:util:1.0.0")
}
```

```kotlin
import metavrx.os.HorizonOsDetector

if (HorizonOsDetector.isOnHorizonOs(context)) {
    // Horizon OS-specific behavior
}
```

Do not infer the platform from `Build.MANUFACTURER`; that is not the supported Horizon OS detection mechanism.

**Horizon OS before v207:** these releases don't have the Meta VR OS SDK's `metavr.*` classes, so calling one throws `NoClassDefFoundError`. They expose the same APIs in the older `horizonos.*` (HorizonOsSdk) package, for example `horizonos.os.Build.HorizonOsSdk.getVersion()` for `metavr.os.Build.Version.getApiVersion()`. `HorizonOsDetector` and the library's `MetaVrOsSdkVersion.isAtOrAbove()` work on both sides of v207.

## Required Manifest Entries

At minimum, a Horizon OS-targeted app must include:

```xml
<!-- installLocation="auto" is required for Store upload -->
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    android:installLocation="auto">

    <application
        android:label="@string/app_name"
        android:icon="@mipmap/ic_launcher"
        android:theme="@style/Theme.MyApp">

        <!-- Target Meta VR devices -->
        <meta-data
            android:name="com.oculus.supportedDevices"
            android:value="quest2|questpro|quest3|quest3s|vrglasses" />

        <activity
            android:name=".MainActivity"
            android:exported="true"
            android:resizeableActivity="true"
            android:configChanges="orientation|screenSize|screenLayout|smallestScreenSize|density">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
```

## Prohibited and Review-Required Permissions

Ported 2D apps often carry permissions inherited from their original Android build — including permissions pulled in by third-party libraries and build plugins. APKs containing prohibited permissions are automatically rejected at upload time on the Horizon Store, before any manual review occurs.

**Before Submitting:**

1. Audit your `AndroidManifest.xml`, including merged manifests from all libraries and build plugins
2. Check the prohibited permissions list: https://developers.meta.com/vr/resources/permissions-prohibited/
3. Check the review-required permissions list: https://developers.meta.com/vr/resources/permissions-review-required/
4. Guard optional hardware features with their Android `hasSystemFeature()` constants and remove the corresponding `<uses-permission>` entries if the feature is not needed on Meta VR devices

> **Warning — Third-party libraries and SDKs**: Android library dependencies frequently add permissions to the merged manifest without any declaration in your own AndroidManifest.xml. Always inspect the final merged manifest before submission.

**Eye tracking:** a 2D app must not request `com.oculus.permission.EYE_TRACKING` or `horizonos.permission.EYE_TRACKING`; either fails the Look and Pinch launch review. A hybrid app may declare `horizonos.permission.EYE_TRACKING` but must not request it until its immersive activity launches.

To see every permission in your release APK:

```bash
aapt dump permissions your-app.apk
```

## Look and Pinch Launch Requirements

The example manifests list `vrglasses` (Meta VR Glasses, where Look and Pinch is the default input) in `com.oculus.supportedDevices`, as the Meta VR docs do. Before you submit, verify that the app meets all four [launch requirements](https://developers.meta.com/vr/documentation/android-apps/gaze-and-hands/):

| Requirement | What it means |
|---|---|
| No gaze permissions | Neither eye tracking permission is requested |
| Proper UI understanding | Interactive elements use standard click semantics, so the system can highlight them |
| 48dp minimum targets | Every interactive element is at least 48dp |
| No hover-dependent flows | Nothing appears only on hover |

## Entitlement Check

The published Kotlin Horizon Platform SDK has no entitlement-check API (the `hz-platform-sdk` skill states which release it targets). Store apps still need an entitlement check (https://developers.meta.com/vr/documentation/android-apps/ps-requirements); the documented path without a client API is the server-to-server `verify_entitlement` call (https://developers.meta.com/vr/documentation/android-apps/ps-entitlement-check/#server-apis). When porting an app that already has an OVR entitlement check, do not drop it until its replacement is in place. Any call can fail with status code 3 (`EntitlementFailure`).

Point the developer at the server-to-server call instead of writing a client-side check. Do not invent a Maven coordinate or write stand-in `horizon.platform.entitlements` classes.

See the `hz-platform-sdk` skill for the full Horizon Platform SDK integration pattern, including IAP and other platform features.

## Store Submission Requirements

Before submitting to the Horizon Store:

1. **App signing**: Use a release keystore (not debug) with a consistent signing key. The Horizon Store requires APK Signature Scheme v2 (v1-only APKs are rejected).
2. **Store assets**: Prepare all required assets before starting submission (the `hz-store-submit` skill covers the end-to-end submission workflow):
   - **App icon**: 512×512px, 24-bit PNG, solid fill, no transparency, squared corners
   - **Cover Landscape**: 2560×1440px (16:9), 24-bit PNG
   - **Cover Square**: 1440×1440px, 24-bit PNG
   - **Cover Portrait**: 1008×1440px, 24-bit PNG
   - **Screenshots**: exactly 5, no duplicates, real in-app captures only, no overlaid text; 2560×1440px, 16:9, 24-bit PNG
   - **Short description**: 500 characters max
   - **Long description**: 1500 characters max
3. **Privacy policy**: Required for all apps that collect user data
4. **Content rating**: Complete the content rating questionnaire
5. **Testing**: App must pass automated and manual review on target devices
6. **Performance**: Should run at the specified refresh rates on the lowest supported device (VRC.Quest.Performance.1, Recommended for 2D apps)
7. **Packaging**: `installLocation="auto"`, 64-bit native code (`arm64-v8a`), and an APK under 1 GB
8. **Accessibility**: Recommended to support TalkBack and sufficient contrast ratios

Submit via the [Meta VR Developer Dashboard](https://developers.meta.com/vr/manage/) after completing all requirements.
