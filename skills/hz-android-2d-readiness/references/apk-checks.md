# APK Checks

- [Commands](#commands)
- [Checks](#checks)
- [Reading the Output](#reading-the-output)

## Commands

The tools ship with the Android SDK: `aapt2` and `apksigner` in build-tools, `apkanalyzer` in cmdline-tools. `bundletool` is a separate download.

```bash
aapt2 dump badging app.apk                                   # SDK levels, native code, features, permissions, launcher
aapt2 dump xmltree --file AndroidManifest.xml app.apk        # full manifest: meta-data, intent filters, <layout>
aapt2 dump permissions app.apk                               # merged permission list
apksigner verify --verbose --print-certs app.apk             # signature schemes and certificate
```

**AAB or split APKs.** Convert an AAB to a universal APK before triage, signed with the release keystore so the signature check reads the real certificate, and extract it from the `.apks` archive:

```bash
bundletool build-apks --bundle=app.aab --output=app.apks --mode=universal \
  --ks=release.keystore --ks-key-alias=<alias>
unzip -p app.apks universal.apk > universal.apk
```

Without the release keystore, bundletool signs with its own debug key, so grade Signature Not evaluated rather than failing it. For a set of split APKs, run the checks on the base APK and confirm native libraries in the ABI split. Size applies to the APK uploaded to the Store; for an AAB or split set, grade it Not evaluated unless you have that APK. Install the universal APK, or the base APK with its splits, for the device checks.

## Checks

| Check | Signal | Result and severity | Requirement |
|---|---|---|---|
| 64-bit code | `native-code:` present but no `arm64-v8a` | Fail, Blocker | VRC.Quest.Packaging.6 |
| Minimum SDK | `minSdkVersion` outside 29-34 | Fail, Blocker | Store manifest rules |
| Target SDK | `targetSdkVersion` outside 34-37, or other than 34 on an app that also declares a `com.oculus.intent.category.VR` activity, unless the app was created before Jan 15, 2027 and targets 32-34 | Fail, Blocker | Store manifest rules, VRC.Quest.Packaging.4 |
| Target SDK | `targetSdkVersion` 35-37 on a 2D-only app | Pass: 34 is recommended, but 35-37 is accepted. Don't ask the developer to lower it | Store manifest rules |
| Install location | `installLocation` missing or not `auto` (value 0) | Fail, Blocker | Store manifest rules |
| Release build | `application-debuggable` in badging | Fail, Blocker for a Store build | VRC.Quest.Packaging.1 |
| Signature | No `Verified using v2 scheme ... true`, or a `CN=Android Debug` certificate | Fail, Blocker for a Store build | VRC.Quest.Packaging.2 |
| Size | APK over 1 GB | Fail, Blocker | VRC.Quest.Packaging.5 |
| Required hardware | `uses-feature:` (required) or `uses-implied-feature:` for telephony, NFC, GPS, or other hardware Meta VR devices lack | Fail, Blocker | VRC.Quest.Packaging.3 |
| Prohibited permissions | A permission on the current prohibited list | Fail, Blocker | VRC.Quest.Security.2 |
| Review-required permissions | A permission on the review-required list | Fail, Minor: needs a justification at submission | VRC.Quest.Security.2 |
| Eye tracking | `com.oculus.permission.EYE_TRACKING` or `horizonos.permission.EYE_TRACKING` | Fail: Blocker when Meta VR Glasses is targeted, otherwise Major | Look and Pinch launch requirements |
| Device targeting | No `com.oculus.supportedDevices` meta-data | Fail, Major: compatibility mode on every device | Device targeting |
| Device targeting | Lists a device the developer hasn't tested on | Fail, Minor: test there or remove it | Device targeting |
| Resizing | Launcher activity `resizeableActivity="false"` | Fail, Major: corner drags zoom the panel instead of resizing the layout | Panel resize |
| Resizing | Launcher `configChanges` lacks `screenSize` | No finding alone: the resize check in Device Checks decides whether state survives | Panel resize |
| Glasses window range | `vrglasses` targeted and `<layout android:minWidth>` above 360dp | Fail, Major | Look and Pinch window sizes |
| Orientation | Launcher `screenOrientation` is a portrait value | Fail, Major: opens in a 400x640dp panel | 2D design |
| Entry point | No `LAUNCHER` activity besides a `LEANBACK_LAUNCHER` one | Fail, Blocker | Core flow |

Fetch the current permission lists rather than relying on memory:

```bash
metavr docs fetch https://developers.meta.com/vr/resources/permissions-prohibited/
metavr docs fetch https://developers.meta.com/vr/resources/permissions-review-required/
```

**Hybrid apps** may declare `horizonos.permission.EYE_TRACKING` if they request it only when an immersive activity launches. A manifest can't show when a permission is requested, so confirm with the developer or the code before reporting it.

## Reading the Output

- `aapt2 dump badging` prints required features as `uses-feature: name='...'`, optional ones as `uses-feature-not-required:`, and features implied by permissions as `uses-implied-feature:`. An implied telephony feature (from `CALL_PHONE`, for example) counts as required unless the manifest declares it `required="false"`.
- `aapt2 dump xmltree` prints attributes as `A: http://schemas.android.com/apk/res/android:<name>(0x...)=<value>`. Enum values are numeric: `installLocation` 0 is `auto`, and `screenOrientation` 1, 7, 9, and 12 are portrait variants.
- `launchable-activity:` in badging names the launcher activity. Find its `<activity>` in xmltree to read `resizeableActivity`, `configChanges`, `screenOrientation`, its intent-filter categories, and its `<layout>` element.
