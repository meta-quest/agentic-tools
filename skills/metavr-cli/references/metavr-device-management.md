# metavr Device Management

Device commands let you interact with connected Meta VR devices: listing devices,
querying device info, capturing screenshots, streaming logs, and more.

## Commands Overview

| Command | Description |
|---|---|
| `metavr device list` | List connected Meta VR devices |
| `metavr device info <device_id>` | Show detailed device information |
| `metavr device connect <address>` | Connect to a device over WiFi |
| `metavr device disconnect [address]` | Disconnect from a device |
| `metavr device reboot` | Reboot the device |
| `metavr device wake` | Wake the device from sleep |
| `metavr device wait` | Wait for a device to reach an ADB state |
| `metavr device battery` | Show battery level and charging status |
| `metavr device controllers` | Show connected controller information |
| `metavr device configure-testing setup` | Prepare a device for repeatable testing |
| `metavr device configure-testing restore` | Restore device settings after testing |
| `metavr device dialogs` | Turn off the system dialogs that block automated tests, or turn them back on |
| `metavr device health-check` | Validate device readiness before tests |
| `metavr device proximity` | Control the proximity sensor |
| `metavr device set-property` | Set Meta Quest Scriptable Testing properties (guardian, dialogs, autosleep) |
| `metavr audio status` | Show current audio volume |
| `metavr audio set <level>` | Set audio volume from 0-15 |
| `metavr audio mute` / `metavr audio unmute` | Mute or restore device audio |

For screenshots, see the `metavr capture` commands. For scripted taps and UI dumps, see [Scripted UI Input](#scripted-ui-input). For logs, see `metavr log` and `metavr adb logcat`.

## metavr device list

List all connected Meta VR devices with serial numbers and status.

```bash
metavr device list
```

Example output:

```
Serial            Status     Model
1WMHH815K10234    device     Quest 3
```

## metavr device info

Display detailed information about a specific device. Requires a device ID argument.

```bash
metavr device info <device_id>
```

Returns information including:

- Device model and hardware revision
- OS version and build number
- Device state
- SDK version
- Device family

To get the device_id, first run `metavr device list`.

## metavr device connect

Establish a wireless ADB connection to a Meta VR device.

```bash
# Connect over Wi-Fi (device must be on same network)
metavr device connect 192.168.1.100

# With explicit port (default is 5555)
metavr device connect 192.168.1.100:5555
```

## metavr device disconnect

Disconnect from a connected device.

```bash
# Disconnect from all devices
metavr device disconnect

# Disconnect from a specific device
metavr device disconnect 192.168.1.100:5555
```

## metavr device reboot

Reboot the connected device.

```bash
metavr device reboot
```

The device will restart. You may need to run `metavr device connect` again once
it comes back up.

## metavr device wake

Wake the device from sleep mode without physically pressing the power button.

```bash
metavr device wake
```

This is useful during development when you need the device active but it is not
physically accessible.

## metavr device wait

Wait for the device to reach a specific ADB state before continuing a script.

```bash
# Wait until the device is available
metavr device wait

# Wait for recovery, sideload, or bootloader mode
metavr device wait --state recovery --timeout-secs 120
```

Use this after rebooting a device or when automation needs to wait for a stable
device connection.

## metavr device battery

Check the battery level and charging status.

```bash
metavr device battery
```

Returns the current battery percentage and whether the device is charging.

## metavr device controllers

Show information about connected controllers.

```bash
metavr device controllers
```

Use this before input-heavy tests to confirm the expected controllers are paired
and visible to the device.

## metavr device configure-testing

Prepare a Meta VR device for repeatable automated or semi-automated testing.

```bash
# Disable animations and apply test-friendly settings, and keep the device
# awake for 2 hours with a proximity sensor override
metavr device configure-testing setup

# Restore the settings and end the proximity sensor override after the test run
metavr device configure-testing restore
```

The proximity sensor override is what keeps the device awake, for 2 hours or
until it reboots. Run `restore` at the end of a test session so the device
returns to normal interactive behavior.

## metavr device dialogs

Turn off the system dialogs that block automated tests, or turn them back on.

```bash
# Turn off the dialogs. A device with a signed-in account needs that
# account's Store PIN
METAVR_MQST_PIN=<store-pin> metavr device dialogs disable

# Turn them back on after the test run
METAVR_MQST_PIN=<store-pin> metavr device dialogs enable

# Show whether the dialogs are off. Needs no PIN
metavr device dialogs status
```

`disable` turns off the USB file-transfer (MTP) prompt and the Link connection
prompt and, on builds that support it, the controllers-required check at app
launch. It doesn't affect update, permission, Guardian, crash or ANR dialogs.
The setting lasts until you turn the dialogs back on.

A device with no signed-in account needs no PIN. Pass the PIN in
`METAVR_MQST_PIN` rather than `--pin`, because `--pin` shows in shell history
and process listings.

## metavr device health-check

Run a pre-test validation pass for connectivity, battery, storage, and UI state.

```bash
metavr device health-check
```

Use this before longer test loops to catch obvious device issues before spending
time on build, install, or capture steps.

## metavr device proximity

Control the proximity sensor behavior. The proximity sensor detects when the device is being worn.

```bash
# Show current state (prompts for action)
metavr device proximity

# Disable the sensor (keeps the device awake regardless of wear)
metavr device proximity --disable

# Re-enable the sensor (restores normal behavior)
metavr device proximity --enable

# Disable for a specific duration (auto-reenables after)
metavr device proximity --disable --duration-ms 60000
```

Disabling the proximity sensor is useful during development when you need the
device to stay active while not being worn.

## metavr device set-property

`set-property` requires the Store PIN of the Meta account signed in on the
device. Pass it in `METAVR_MQST_PIN` (metavr 1.10 and later) and also
`HZDB_MQST_PIN` for older versions, as the recipes below do, rather than with
`--pin`. Have the user
run it in their own terminal so the PIN is typed at a hidden prompt and stays
out of shell history:

Leave the PIN empty to cancel without running the device command.

```bash
bash -c '
  printf "Store PIN: "
  read -rs METAVR_MQST_PIN < /dev/tty || exit 1
  echo
  test -n "$METAVR_MQST_PIN" || exit 1
  export METAVR_MQST_PIN HZDB_MQST_PIN="$METAVR_MQST_PIN"
  metavr device set-property --disable-autosleep --disable-dialogs
'
```

In PowerShell:

```powershell
& {
  $previousMetaPin = $env:METAVR_MQST_PIN
  $previousLegacyPin = $env:HZDB_MQST_PIN
  try {
    $pin = [System.Net.NetworkCredential]::new('', (Read-Host 'Store PIN' -AsSecureString)).Password
    if ([string]::IsNullOrEmpty($pin)) { return }
    $env:METAVR_MQST_PIN = $pin
    $env:HZDB_MQST_PIN = $pin
    metavr device set-property --disable-autosleep --disable-dialogs
  } finally {
    $env:METAVR_MQST_PIN = $previousMetaPin
    $env:HZDB_MQST_PIN = $previousLegacyPin
  }
}
```

Without a PIN, metavr sends a built-in default and the command fails PIN
verification. Do not guess the PIN or retry.

## Audio Control

Use `metavr audio` for device volume and mute control:

```bash
# Show current volume state
metavr audio status

# Set volume from 0-15
metavr audio set 8

# Mute and restore audio
metavr audio mute
metavr audio unmute
```

This is useful when automated tests or demos need deterministic device volume.

## Screenshots

For capturing screenshots, use the `metavr capture` command:

```bash
# Capture a screenshot
metavr capture screenshot

# Capture to a specific file
metavr capture screenshot -o my_screenshot.png

# Use Android screencap instead of the default Meta camera capture
metavr capture screenshot --method screencap -o my_screenshot.png
```

The default `metacam` method captures the device view at 1024 x 1024. Its width
and height can be overridden with `--width` and `--height`. Use `--method
screencap` when Meta camera capture is unavailable or when you need the Android
compositor output instead. Where Meta camera capture is missing or fails, as on
Spatial Simulator, `metacam` falls back to `screencap`. A `screencap` screenshot
has the display's native resolution unless you pass `--width` or `--height`,
which scale it down to fit. The output, and `--json`, give the saved size, the
method used, and the frame's own size when it was scaled.

Agents using the metavr MCP server should prefer the dedicated
`device_screenshot` tool. Set its `method` input to `metacam` or `screencap`; its
width and height inputs scale a `screencap` frame the same way. The JSON block
after the image gives the same size and method fields.

## Scripted UI Input

`metavr ui` reads the UI hierarchy and drives it for tests, CI, and agents:

```bash
# List elements with their screen-space centers
metavr ui dump

# Tap by text, resource ID, or content description; the element is found again at tap time
metavr ui tap --text "Continue"
metavr ui tap --id submit_button
metavr ui tap --content-desc "Close"

# Tap an element that has no selector, at a center read from ui dump
metavr ui tap --coords 334,817
```

Every coordinate `metavr ui` reports or accepts is in screen space: the
physical display pixels of a `screencap` screenshot. `--text`, `--id`, and
`--content-desc` match a case-insensitive substring; add `--exact` for a full
match, or `--index N` to pick one of several matches. Run `metavr ui --help`
for `actions`, `select`, `swipe`, `type`, `wait`, `exists`, and
`scroll-to-find`.

### Spatial Simulator Coordinates

Meta Spatial Simulator renders each app panel into its own buffer, then scales
the panel and places it on the display. `adb shell input tap x y`, which
`metavr ui tap` also runs, takes display pixels: the same space as
`adb exec-out screencap -p` and an `adb shell uiautomator dump --windows`
whose root element is `<displays>`. The simulator has no MetaCam, so
`metavr capture screenshot` captures with `screencap` there. A plain
`adb shell uiautomator dump` reports bounds in the panel's window coordinates,
so a raw `input tap` at those coordinates misses the element or hits a
different one. Tap by selector, or take coordinates from `metavr ui dump`, a
`<displays>` dump from `uiautomator dump --windows`, or a `screencap` image.

## Viewing Logs

For viewing device logs, use `metavr log` (shortcut) or `metavr adb logcat` (full):

```bash
# View recent logs (shortcut)
metavr log

# View errors only
metavr log --level E

# Stream logs continuously
metavr adb logcat --follow

# Filter by tag
metavr adb logcat --tag Unity
```

### Log Levels

| Level | Meaning |
|---|---|
| `V` | Verbose — highly detailed output |
| `D` | Debug — development info |
| `I` | Info — general operational messages |
| `W` | Warning — potential issues |
| `E` | Error — errors that need attention |
| `F` | Fatal — critical failures |

### Common Debugging Patterns

Check for errors:

```bash
metavr log --level E
```

Monitor Unity engine messages:

```bash
metavr adb logcat --tag Unity
```

Capture fresh logs for a specific scenario:

```bash
metavr adb logcat --clear
metavr adb logcat -n 2000 --level W
```

## Shell Access

Execute arbitrary shell commands directly on the device using `metavr adb shell` or `metavr shell`:

```bash
# Run a single command
metavr adb shell ls /sdcard/

# Check running processes
metavr adb shell "ps -A | grep com.mycompany"

# Check available disk space
metavr adb shell df -h

# List files in your app's data directory (debuggable builds only)
metavr adb shell run-as com.mycompany.myapp ls
```

This provides direct access to the Android shell on the Meta VR device for advanced
debugging and file system operations.

### Retail Devices Run User Builds

- `metavr adb root` fails.
- Other apps' data and system paths such as `/data/anr` are not readable.
- Read your own app's files with `metavr adb shell run-as <package> ...`; this
  requires a debuggable build.
- For system state, use `metavr adb shell dumpsys <service>` or a bugreport:
  `metavr adb bugreport` on metavr 1.10 and later, or `adb bugreport` with a
  standalone adb.
