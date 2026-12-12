# Device Connection Triage

Map the output of any failing metavr or adb device command to one row below. For `No devices connected` or `offline`, use **Drops after listing** if the device was listed earlier in this task. Otherwise, for no devices on Linux with Developer Mode already on, use **USB permissions (Linux)**; for the remaining cases, use **No device** or **Offline**. If the user has no headset at all, see [No headset](#no-headset).

## Check once, then act or stop

- Run `metavr device list` once per task. Reuse the serial it returns.
- When more than one device is listed, pass the serial with `-d <serial>` (`--device <serial>`). `device info` takes it positionally instead: `metavr device info <serial>`. In MCP, pass it in the tool's device parameter: `target` on `metavr_device`, `metavr_app`, and `metavr_files`; `device_id` or `device` on the UI and perf tools.
- For any row whose **Who acts** column includes User, give the user its next step and wait for confirmation. Run only the row's recovery commands, once each, ending with one `metavr device list` re-check. If any recovery command or that re-check fails, stop and report the error.
- Do not repeat `device list`, `device connect`, `device info`, `device battery`, `device proximity`, `log`, `adb logcat`, `adb shell`, or `adb forward` against a device that is not in the `device` state, except for the single recovery and re-check above.
- Do not reboot, reset, or change device settings to clear a connection error. Ask the user before restarting the device.

## States

| State | What metavr or adb prints | Fix | Who acts |
|---|---|---|---|
| No device | `No devices connected` (`[]` with `--json`) | Power on and wake the device. Use a data-capable USB-C cable; try another cable or port. Turn on Developer Mode in the Meta Horizon mobile app. On Windows, install the [Oculus ADB Drivers](https://developers.meta.com/vr/downloads/package/oculus-adb-drivers/) or Meta Quest Developer Hub (MQDH). | User |
| Developer Mode blocked | The Meta Horizon app asks you to join a developer team | Sign in with a verified Meta developer account that belongs to a developer organization, then turn on Developer Mode. | User |
| USB permissions (Linux) | `Access denied (insufficient permissions)`, a device in the `unknown` state, `no permissions` from `adb devices`, or no devices even with Developer Mode on | Add a udev rule for USB vendor `2833` (commands below), log out and back in, then replug the cable. | User (needs `sudo`) |
| Unauthorized | `unauthorized`, or `Device unauthorized` | Put on the device and choose **Always allow from this computer** at the USB debugging prompt. If no prompt appears, unplug and replug the cable. | User |
| Offline | `offline`, or `Device offline` | Ask the user to unplug and replug the USB cable. If they have a standalone adb installed, they can also run `adb kill-server`. Then run `metavr device list` once. Restart the device only after the user agrees. | User, then agent |
| Drops after listing | The device was listed, then the next command reports `No devices connected` or `offline`, or the user says it dropped | Ask the user to replug the cable and keep the device awake. If adb printed `adb server version (...) doesn't match this client`, two adb copies are installed: ask the user to run `which -a adb` (Windows: `where.exe adb`) and keep one first on `PATH`, or, with their approval, run `metavr config set adb-path <PATH>`. | User, then agent |
| USB transport error | `error: closed`, `protocol fault`, `Input/Output Error`, `No such device (it may have been disconnected)`, or `Pipe error` | Ask the user to replug the cable, or try another data-capable cable or a port directly on the computer (no hub). Then run `metavr device list` once. | User, then agent |
| adb server unavailable | `cannot connect to daemon`, `failed to start daemon`, `daemon still not running`, or `ADB server is not available` | Ask the user to quit other tools that run their own adb (Android Studio, Unity, MQDH) or run `adb kill-server` from their standalone adb. After confirmation, run `metavr device list` once. If that re-check fails, stop and report it; ask the user to check for duplicate adb copies with `which -a adb` (Windows: `where.exe adb`). | User, then agent |
| Multiple devices | `Multiple devices connected. Please specify a device with --device` | One device on both USB and Wi-Fi appears twice, once as `<ip>:<port>`; pass the USB serial with `-d <serial>`. If the entries are different devices, or you can't tell, ask the user which one to use and reuse that serial. | Agent; asks the user if the devices differ |
| Wi-Fi connect fails | `metavr device connect <ip>` fails or times out | Ask the user to wake the device, put it and the computer on the same network, and attach USB. After confirmation and one successful USB device check, run `metavr device wifi enable -d <serial>` once, then `metavr device list` once. If either fails, stop and report it; use the confirmed USB serial for the task. | User, then agent |
| adb missing | `ADB executable not found` | Install MQDH or Android SDK Platform-Tools, or run `metavr config set adb-path <PATH>`. Then stop and wait for the user. | User |

## No headset

If the user has no headset and the app is a 2D Android app, offer [Meta Spatial Simulator](https://developers.meta.com/vr/documentation/android-apps/spatial-sim-overview). It runs the app as a panel on macOS (Apple silicon) or Windows and shows up in `metavr device list` like a connected device. It can't run Spatial SDK, OpenXR, Unity, or Unreal apps, apps that need Google Play services, or apps whose `minSdkVersion` is above 34 (it runs Android 14, API level 34). Check the app against these before offering it. With the user's agreement:

```bash
metavr tools install spatialsim   # once
metavr ssim start
metavr ssim status                # reports the simulator's serial
```

Then run `metavr device list` once, and pass the simulator's serial with `-d` if another device is also listed.

## Linux USB permissions

Give the user these commands to run:

```bash
echo 'SUBSYSTEM=="usb", ATTR{idVendor}=="2833", MODE="0660", GROUP="plugdev", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/51-meta-vr.rules
sudo groupadd -f plugdev
sudo usermod -aG plugdev "$USER"
sudo udevadm control --reload-rules && sudo udevadm trigger
```

After they log out and back in and replug the cable, run `metavr device list` once.

## Sources

- [Test your app on your device](https://developers.meta.com/vr/documentation/android-apps/enable-developer-mode) — Developer Mode, USB debugging prompt, duplicate adb
- [Use ADB with Meta Quest](https://developers.meta.com/vr/documentation/native/android/ts-adb) — drivers, Wi-Fi ADB, multiple devices
