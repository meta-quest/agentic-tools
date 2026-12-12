# Common Issues and Diagnostics

This reference catalogs common issues encountered during Meta VR development and provides diagnostic steps for each.

## Install Fails

`metavr app install` fails; match the error before retrying:

| Error | Fix |
|---|---|
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | The installed build has a different signing key. Uninstalling deletes its app data: wait for the user's approval, then run `metavr app uninstall --yes <package>` and install again |
| `INSTALL_FAILED_VERSION_DOWNGRADE` | Raise `versionCode`, or install with `--downgrade` (accepted only when the installed build is debuggable) |
| `INSTALL_FAILED_NO_MATCHING_ABIS` | Build for `arm64-v8a` |
| `INSTALL_FAILED_TEST_ONLY` | Install with `--allow-test` (`-t`) |
| `APK file not found` | Locate the actual build output before retrying |

Any other failure with no `INSTALL_FAILED` or `INSTALL_PARSE_FAILED` code is a device connection problem; see [Device Connection](https://github.com/meta-quest/agentic-tools/blob/main/skills/metavr-cli/references/device-connection.md) in the `metavr-cli` skill instead of retrying.

For any other `INSTALL_FAILED_*` or `INSTALL_PARSE_FAILED_*` code, report the
exact code to the user instead of retrying unchanged. See
[App Management](https://github.com/meta-quest/agentic-tools/blob/main/skills/metavr-cli/references/metavr-app-management.md)
in the `metavr-cli` skill for the full table.

## Black Screen on Launch

The application launches but the user sees only a black screen.

### Diagnostic Steps

1. **Check logs for exceptions during startup:**
   ```bash
   metavr adb logcat --tag AndroidRuntime --level E
   ```

2. **Verify entitlement:**
   Look for `Entitlement check failed` in the logs. During development, ensure the device is registered as a test device in the Meta Quest Developer Hub.

3. **Check VR focus:**
   Look for `vrapi_EnterVrMode` in the logs. If the app never enters VR mode, there may be an initialization error.
   ```bash
   metavr log | grep -i "VrMode\|focus"
   ```

4. **Verify rendering pipeline:**
   For Unity apps, check that the XR plugin is loaded:
   ```bash
   metavr log | grep -i "XR\|OpenXR\|Oculus"
   ```

5. **Check permissions:**
   Some features require permissions that, if missing, cause a silent black screen. Verify the AndroidManifest.xml includes required VR permissions.

## Tracking Loss

The device loses positional tracking, causing the view to freeze or show a warning.

### Diagnostic Steps

1. **Check tracking state in logs:**
   ```bash
   metavr adb logcat --tag XrRuntime --level W
   metavr adb logcat --tag Guardian --level W
   ```

2. **Common causes:**
   - Poor lighting -- the inside-out cameras need visible features to track
   - Reflective surfaces nearby (mirrors, glass, TV screens)
   - Rapid head movement exceeding tracking speed
   - Cameras physically covered or obstructed
   - Blank walls with no visual features

3. **Resolution:**
   Improve room lighting, avoid reflective surfaces, and ensure the device cameras are clean and unobstructed.

## Controller Disconnect

One or both controllers lose connection to the device.

### Diagnostic Steps

1. **Check controller status in logs:**
   ```bash
   metavr adb logcat --tag InputDispatcher --level W
   ```

2. **Common causes:**
   - Low battery in the controller
   - Controller firmware needs updating
   - Bluetooth interference from nearby devices
   - Controller physically too far from the device

3. **Resolution:**
   - Replace or recharge controller batteries
   - Update controller firmware via Settings on the device
   - Re-pair the controller: hold the Menu + Y (left) or Oculus + B (right) buttons
   - Move closer to the device and away from interfering devices

## App Crashes

The application terminates unexpectedly.

### Diagnostic Steps

1. **Check for Java/Kotlin exceptions:**
   ```bash
   metavr log | grep "FATAL EXCEPTION"
   ```
   The stack trace following this line identifies the crash location.

2. **Check for native crashes:**
   ```bash
   metavr adb logcat --tag DEBUG --level E
   ```
   Look for signal information (`SIGSEGV`, `SIGABRT`, `SIGBUS`) and the backtrace.

3. **Check for out-of-memory:**
   ```bash
   metavr log | grep -i "OutOfMemoryError\|OOM\|lowmemory"
   ```
   Meta VR devices have limited memory. Large textures, uncompressed audio, and memory leaks are common culprits.

4. **Check for ANR (Application Not Responding):**
   ```bash
   metavr log | grep "ANR in"
   ```
   ANRs occur when the main thread is blocked for more than 5 seconds. Common causes include synchronous file I/O, network calls on the main thread, and deadlocks.

5. **Review the full crash context:**
   ```bash
   metavr log --level W
   ```
   Look at warnings leading up to the crash for clues about the root cause.

## Performance Issues

The application stutters, judders, or has visible frame drops.

### Diagnostic Steps

1. **Check frame rate in logs:**
   ```bash
   metavr adb logcat --tag VrApi | grep "FPS"
   ```
   Apps target 72Hz, 90Hz, or 120Hz depending on the device and app configuration. Sustained FPS below the target indicates a problem.

2. **Check for thermal throttling:**
   ```bash
   metavr adb logcat --tag ThermalService --level W
   ```
   When the device overheats, the system reduces CPU and GPU clock speeds, causing performance drops.

3. **Check CPU/GPU timing:**
   ```bash
   metavr adb logcat --tag VrApi | grep -i "cpu\|gpu\|frame"
   ```
   If CPU frame time exceeds the frame budget, the app is CPU-bound. If GPU frame time exceeds it, the app is GPU-bound.

4. **Common causes and solutions:**
   - **Too many draw calls** -- Batch geometry, use instancing, reduce material count
   - **Overdraw** -- Reduce transparent layers, simplify shaders
   - **Complex shaders** -- Optimize fragment shaders, reduce texture sampling
   - **Physics or scripts** -- Profile C#/Blueprint logic, reduce per-frame allocations
   - **Memory pressure** -- Compress textures (use ASTC), reduce mesh complexity

## Permission Errors

A feature silently fails or throws an error due to missing permissions.

### Required Permissions

| Feature                | Permission                                     |
| ---------------------- | ---------------------------------------------- |
| Hand tracking          | `com.oculus.permission.HAND_TRACKING`           |
| Passthrough visualization | `com.oculus.feature.PASSTHROUGH` (manifest feature, not a permission) |
| Raw passthrough camera images | Separate PCA API: the platform overview lists `horizonos.permission.HEADSET_CAMERA` or `android.permission.CAMERA`; check the API-specific requirements below. A runtime user grant is required. |
| Eye tracking           | `com.oculus.permission.EYE_TRACKING`            |
| Face tracking          | `com.oculus.permission.FACE_TRACKING`           |
| Microphone             | `android.permission.RECORD_AUDIO`              |
| Internet access        | `android.permission.INTERNET`                  |
| File read/write        | `android.permission.READ_EXTERNAL_STORAGE`     |
| Spatial anchors        | `com.oculus.permission.USE_ANCHOR_API`          |
| Scene understanding    | `com.oculus.permission.USE_SCENE`               |
| Body tracking          | `com.oculus.permission.BODY_TRACKING`           |

### Diagnostic Steps

1. **Check the app manifest for the required permission.**
2. **Check logs for permission denial:**
   ```bash
   metavr log | grep -i "permission\|denied\|security"
   ```
3. **Verify runtime permission grants:**
   Some permissions require runtime user approval in addition to the manifest declaration.

## Audio Issues

No audio, distorted audio, or audio not spatialized correctly.

### Diagnostic Steps

1. **Check audio focus:**
   ```bash
   metavr adb logcat --tag AudioFlinger --level W
   metavr adb logcat --tag AudioManager --level W
   ```
   If another app or the system holds audio focus, your app may be ducked or muted.

2. **Verify spatial audio setup:**
   - Ensure the spatial audio SDK is initialized in your app
   - Check that audio sources have 3D spatial properties configured
   - Verify the audio listener is attached to the head/camera object

3. **Check device volume:**
   The user may have the volume set to zero or the device may be muted via the physical buttons.

## Hand Tracking Not Working

Hand tracking does not activate or hands are not detected.

### Diagnostic Steps

1. **Check manifest entries:**
   The application manifest must include:
   ```xml
   <uses-permission android:name="com.oculus.permission.HAND_TRACKING" />
   <uses-feature android:name="oculus.software.handtracking" android:required="false" />
   ```

2. **Verify hand tracking is enabled on the device:**
   Hand tracking must be enabled in the device settings under Movement Tracking.

3. **Check logs for hand tracking initialization:**
   ```bash
   metavr log | grep -i "hand"
   ```

4. **Common causes:**
   - Hands are outside the camera field of view
   - Poor lighting prevents hand detection
   - Gloves or accessories interfere with detection
   - Controllers are still active (some apps switch modes)

## Passthrough Not Working

The passthrough camera feed does not appear or shows a black/gray background.

### Diagnostic Steps

1. **Check device compatibility:**
   Full-color passthrough is available on Quest 3, Quest 3S, Quest Pro, and Meta VR Glasses. Quest 2 supports grayscale passthrough only. That list is for visualization. On Quest, raw PCA requires Quest 3 or Quest 3S running Horizon OS v74 or later; Quest Pro does not support raw PCA.

2. **Check the passthrough feature declaration:**
   ```xml
   <uses-feature android:name="com.oculus.feature.PASSTHROUGH" android:required="true" />
   ```
   Use `android:required="false"` when passthrough is optional. `com.oculus.permission.USE_SCENE` grants scene data, not passthrough visualization. For Unity visualization, configure **Passthrough Support** in OVRManager and regenerate the managed manifest.

   Raw PCA also requires passthrough to be running. For Unity's managed `PassthroughCameraAccess` component, turn on **Enable Passthrough Camera Access** in OVRManager before regenerating the manifest, then verify it declares `horizonos.permission.HEADSET_CAMERA`. Regeneration removes that declaration if PCA is disabled or **Passthrough Support** is set to **None**. `android.permission.CAMERA` alone is not sufficient for the managed component. Request the required permission through the app's runtime consent flow; if denied, leave camera access off.

3. **Verify passthrough initialization in logs:**
   ```bash
   metavr log | grep -i "passthrough\|scene\|insight"
   ```

4. **Check native OpenXR layer composition and blend-mode support:**
   For `XR_FB_passthrough`, verify the extension is enabled, the passthrough
   layer is submitted in the intended order, and overlaid projection layers use
   source alpha where passthrough should show through. Query
   `xrEnumerateEnvironmentBlendModes` for the system and view configuration,
   then use a supported mode in `XrFrameEndInfo::environmentBlendMode`.
   Do not treat `XR_ENVIRONMENT_BLEND_MODE_ALPHA_BLEND` as a universal
   passthrough requirement or assume it is exposed on every device.

5. **Common causes:**
   - Missing passthrough feature declaration in the manifest
   - Passthrough layer not added to the compositor
   - Camera access blocked by another process
   - Device does not support the requested passthrough mode
