# metavr App Management

App commands let you install, launch, manage, and debug applications on connected
Meta VR devices.

## Commands Overview

| Command | Description |
|---|---|
| `metavr app list` | List installed apps |
| `metavr app install <path>` | Install an APK |
| `metavr app uninstall <package>` | Uninstall an app; unless `--keep-data`, this deletes its data, so wait for the user's approval |
| `metavr app launch <package>` | Launch an app |
| `metavr app stop <package>` | Stop a running app |
| `metavr app clear <package>` | Clear app data; wait for the user's approval |
| `metavr app info <package>` | Get app details |
| `metavr app path <package>` | Get APK path on device |
| `metavr app foreground` | Detect the current foreground app |

## metavr app list

List all installed applications on the connected device.

```bash
# List all apps (third-party only by default)
metavr app list

# List only system apps
metavr app list --system

# List all apps (system and third-party)
metavr app list --all

# Filter by package name substring
metavr app list --filter mycompany
```

Example output:

```
Package                           Version         Type
com.mycompany.myapp               1.2.3           user
com.oculus.vrshell                42.0.0.1        system
com.meta.environment.woodland     1.0.0           user
```

## metavr app install

Install an APK file onto the connected device.

```bash
# Install an APK
metavr app install ./build/myapp.apk

# Replace an existing installation (keeps data)
metavr app install --replace ./build/myapp.apk

# Install and grant all requested permissions
metavr app install --grant-permissions ./build/myapp.apk

# Allow version downgrade
metavr app install --downgrade ./build/myapp.apk
```

### Typical Development Workflow

Build and install in one step:

```bash
# Unity project example
metavr app install ./Builds/Android/myapp.apk

# After install, launch immediately
metavr app install ./Builds/Android/myapp.apk && metavr app launch com.mycompany.myapp
```

### Install Failures

Match the error before retrying:

| Error | Cause | Fix |
|---|---|---|
| `INSTALL_FAILED_UPDATE_INCOMPATIBLE` | The installed build is signed with a different key | Uninstalling the installed build deletes its app data: wait for the user's approval, then run `metavr app uninstall --yes <package>` and install again. `--keep-data` does not clear this error |
| `INSTALL_FAILED_VERSION_DOWNGRADE` | The APK's `versionCode` is lower than the installed build's | Raise `versionCode`, or install with `--downgrade` (accepted only when the installed build is debuggable) |
| `INSTALL_FAILED_NO_MATCHING_ABIS` | The APK has no `arm64-v8a` native libraries | Build for `arm64-v8a` |
| `INSTALL_FAILED_OLDER_SDK` | The APK's `minSdkVersion` is above the device's API level | Lower `minSdkVersion` or update the device OS. Check the level with `metavr adb shell getprop ro.build.version.sdk` |
| `INSTALL_PARSE_FAILED_NO_CERTIFICATES` | The APK is unsigned | Sign it with a debug or release key and install the signed output |
| `INSTALL_FAILED_TEST_ONLY` | The APK is marked `android:testOnly` (Android Studio and Gradle debug builds) | Install with `--allow-test` (`-t`) |
| `INSTALL_FAILED_INSUFFICIENT_STORAGE` | The device is out of space | Check with `metavr adb shell df -h /data`. Uninstalling an app deletes its data: ask the user which apps to remove and wait for the user's approval, then uninstall them and retry |
| `APK file not found` | The path does not point at a built APK | Locate the actual build output before retrying |

For any other `INSTALL_FAILED_*` or `INSTALL_PARSE_FAILED_*` code, report the
exact code to the user instead of retrying unchanged. Any other failure with no
such code is a device connection problem; follow
[Device Connection](device-connection.md) instead of retrying the install.

## metavr app uninstall

Remove an app from the device. Unless you pass `--keep-data`, this deletes the
app's data: wait for the user's approval first.

```bash
# Uninstall by package name
metavr app uninstall com.mycompany.myapp

# Keep app data and cache (useful for reinstalling later)
metavr app uninstall --keep-data com.mycompany.myapp

# Skip the confirmation prompt (required when not running in a terminal)
metavr app uninstall --yes com.mycompany.myapp
```

## metavr app launch

Start an app on the device.

```bash
# Launch by package name
metavr app launch com.mycompany.myapp

# Launch a specific activity
metavr app launch com.mycompany.myapp --activity .MainActivity
```

The app will open on the device. If the app is already running, this brings it
to the foreground.

## metavr app stop

Force stop a running app.

```bash
metavr app stop com.mycompany.myapp
```

This is equivalent to force-stopping the app from the system settings. Useful when
an app is unresponsive or you need a clean restart.

### Restart an App

Stop and relaunch in one step:

```bash
metavr app stop com.mycompany.myapp && metavr app launch com.mycompany.myapp
```

## metavr app clear

Clear all data for an app, including saved preferences, databases, and cache.
This deletes that data: wait for the user's approval first.

```bash
metavr app clear com.mycompany.myapp

# Skip the confirmation prompt (required when not running in a terminal)
metavr app clear --yes com.mycompany.myapp
```

This resets the app to a fresh-install state without uninstalling it. Useful for:

- Testing first-run experiences
- Clearing corrupted saved state
- Resetting configuration to defaults

## metavr app info

Get detailed information about an installed app.

```bash
metavr app info com.mycompany.myapp
```

Returns information including:

- Package name and version (code and name)
- Install location and APK path
- Data directory path
- First install and last update times
- App type (system or user)

### Check Permissions

Use `app info` to verify that your app has the correct permissions:

```bash
metavr app info com.mycompany.myapp
```

## metavr app path

Get the APK path for an installed app on the device.

```bash
metavr app path com.mycompany.myapp
```

Returns the path to the installed APK file on the device (e.g., `/data/app/com.mycompany.myapp-xxx/base.apk`).

## metavr app foreground

Detect the package currently in the foreground.

```bash
metavr app foreground
```

This is useful before trace capture or log filtering when the app package is not
known. Several metavr workflows can auto-detect the foreground app, but explicitly
checking it makes scripts easier to debug.

## Viewing App Logs

To view logs for your app, use `metavr log` or `metavr adb logcat`:

```bash
# View recent logs
metavr log

# View errors only
metavr log --level E

# Filter by Unity tag for Unity apps
metavr adb logcat --tag Unity

# Stream logs continuously
metavr adb logcat --follow
```

### Debugging a Crash

To investigate an app crash:

```bash
# 1. Clear old logs
metavr adb logcat --clear

# 2. Launch the app
metavr app launch com.mycompany.myapp

# 3. Reproduce the crash, then capture error logs
metavr log --level E
```

Look for stack traces, `FATAL EXCEPTION` entries, or `AndroidRuntime` errors in
the output.

### Common Log Tags for Meta VR Apps

| Tag | Source |
|---|---|
| `Unity` | Unity engine messages |
| `UE4` / `LogUE` | Unreal Engine messages |
| `VrApi` | VR API (runtime, tracking) |
| `OpenXR` | OpenXR loader and runtime |
| `OVRPlugin` | Meta OVR plugin layer |
| `AndroidRuntime` | Java/Kotlin runtime crashes |
