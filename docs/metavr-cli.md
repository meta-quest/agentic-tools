<!-- Generated from per-command `metavr --markdown-help` (metavr 1.12.0.48.6, run signed out with an empty HOME). -->

# metavr

Meta VR CLI - command-line tools for Meta VR device development

**Usage:**

```
metavr [COMMAND]
```

**Subcommands:**

| Command | Description |
|---------|-------------|
| `init` | Set up `metavr` - install AI agent skills and configure MCP servers |
| `adb` | Low-level ADB-compatible commands (devices, shell, logcat, etc.) |
| `app` | Manage applications on the device (install, uninstall, launch, etc.) |
| `asset` | Search Meta's 3D asset library for models |
| `audio` | Device audio volume and mute control |
| `auth` | Manage authentication (login, logout, status) |
| `capture` | Capture screenshots and screen recordings from the device |
| `config` | Manage metavr configuration settings |
| `device` | Manage connected Meta VR devices (list, info, connect, battery, etc.) |
| `docs` | Search and fetch Meta VR developer documentation |
| `doctor` | Review your developer setup and report detected software + paths |
| `files` | Manage files on the device (ls, push, pull, rm, mkdir) |
| `input` | Send input events to the device (keyevents, etc.) |
| `log` | View device logs (shortcut for `adb logcat`) |
| `mcp` | Built-in MCP server for AI assistant integration |
| `perf` | Performance analysis and Perfetto trace tools |
| `shell` | Run a shell command on the device (shortcut for `adb shell`) |
| `skills` | Install and update the Meta Agent Skills bundle |
| `ssim` | Manage the SpatialSim emulator (download, start, status) |
| `tapedeck` | Record and replay OpenXR sessions via the Tapedeck API layer |
| `telemetry` | Manage telemetry consent settings (opt-in, opt-out, status) |
| `tools` | Manage developer tools (install, update, list, etc.) |
| `ui` | UI automation commands (dump hierarchy, tap elements, etc.) |
| `unity` | Unity Editor and project management |
| `update` | Update `metavr` to the latest version |
| `version` | Print the version and the capabilities this build has |
| `vrc-local` | VRC-local perf toolset — store-listing-check, perf-check, perf-agent, renderdoc-agent, perfetto-agent, consolidated under one group |
| `window` | Multi-window management (list windows, show focus) |
| `xroperator` | Drive XR apps with Meta XR Operator (readme, status, detect, call, enable, disable) |
| `xrsim` | Control the Meta XR Simulator frontend and connected OpenXR runtime |
| `store` | Meta Horizon Store operations — app distribution and test accounts |

Options tables list a command's own options. Every command also takes the global options shown by `metavr --help`, such as `--device` and `--json`.

## init

Set up `metavr` - install AI agent skills and configure MCP servers

**Usage:**

```
metavr init [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-y, --no-prompt` | Skip interactive prompts (install to all detected agents) (default: false) |
| `--all-agents` | Install for every supported agent, not just the ones detected on PATH. Restores the pre-"detected-only" behavior for automation/CI that relied on installing for all agents (default: false) |
| `--no-auth` | Skip the optional sign-in prompt during onboarding (telemetry-consent onboarding still runs). Auth is never required to use metavr (default: false) |

| `--claude-code` | Install skill for Claude Code (default: false) |
| `--cursor` | Install skill for Cursor (default: false) |
| `--gemini` | Install skill for Gemini CLI (default: false) |
| `--copilot` | Install skill for GitHub Copilot (default: false) |
| `--codex` | Install skill for OpenAI Codex (default: false) |
| `--opencode` | Install skill for OpenCode (default: false) |
| `--web` | Use the browser-based setup experience instead of the terminal UI (default: false) |
| `--web-port <WEB_PORT>` | Port for the setup web server (default: an automatically chosen free port) |
| `--web-no-open` | Do not auto-open the browser for the web setup flow (print the URL instead) (default: false) |
| `--tui` | Use the full-screen terminal-UI setup wizard (default: false) |

## adb

Low-level ADB-compatible commands (devices, shell, logcat, etc.)

**Usage:**

```
metavr adb <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `devices` | `metavr adb devices [OPTIONS]` | List connected devices |
| `connect` | `metavr adb connect <ADDRESS>` | Connect to a device over WiFi |
| `disconnect` | `metavr adb disconnect [ADDRESS]` | Disconnect from a device |
| `shell` | `metavr adb shell [COMMANDS]...` | Run a shell command on the device |
| `pull` | `metavr adb pull <SOURCE> [DESTINATION]` | Pull a file from the device |
| `push` | `metavr adb push <LOCAL> <REMOTE>` | Push a file to the device |
| `install` | `metavr adb install [OPTIONS] <PATH>` | Install an APK on the device |
| `uninstall` | `metavr adb uninstall <PACKAGE>` | Uninstall a package from the device |
| `reboot` | `metavr adb reboot [MODE]` | Reboot the device |
| `logcat` | `metavr adb logcat [OPTIONS]` | View device logs (logcat) |
| `forward` | `metavr adb forward <LOCAL> <REMOTE>` | Forward port connections (host -> device) |
| `reverse` | `metavr adb reverse <REMOTE> <LOCAL>` | Reverse port connections (device -> host) |
| `root` | `metavr adb root` | Restart adbd with root permissions |
| `getprop` | `metavr adb getprop <PROPERTY>` | Get a device property |
| `setprop` | `metavr adb setprop <PROPERTY> <VALUE>` | Set a device property |
| `tcpip` | `metavr adb tcpip [PORT]` | Switch device to TCP/IP mode on the given port |
| `usb` | `metavr adb usb` | Switch device back to USB mode |
| `version` | `metavr adb version` | Print version information |
| `bugreport` | `metavr adb bugreport [OUTPUT]` | Capture a bugreport zip from the device |

### adb devices

List connected devices

**Usage:**

```
metavr adb devices [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-l, --long` | Show extended device info (model, device, transport_id) (default: false) |

### adb connect

Connect to a device over WiFi

**Usage:**

```
metavr adb connect <ADDRESS>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<address>` (required) | Device address (ip:port) |

### adb disconnect

Disconnect from a device

**Usage:**

```
metavr adb disconnect [ADDRESS]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<address>` | Device address to disconnect (disconnects all if omitted) |

### adb shell

Run a shell command on the device

**Usage:**

```
metavr adb shell [COMMANDS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<commands>` | Command and arguments to run (interactive shell if omitted) |

### adb pull

Pull a file from the device

**Usage:**

```
metavr adb pull <SOURCE> [DESTINATION]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<source>` (required) | Path on the device |
| `<destination>` | Local destination path (defaults to current directory) |

### adb push

Push a file to the device

**Usage:**

```
metavr adb push <LOCAL> <REMOTE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<local>` (required) | Local file path |
| `<remote>` (required) | Path on the device |

### adb install

Install an APK on the device

**Usage:**

```
metavr adb install [OPTIONS] <PATH>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<path>` (required) | Path to the APK file |

**Options:**

| Option | Description |
|--------|-------------|
| `-r, --replace` | Replace existing application (keep data) (default: false) |
| `-g, --grant-permissions` | Grant all runtime permissions on install (default: false) |
| `--downgrade` | Allow version downgrade (no short form — `-d` is reserved for the top-level `--device` selector) (default: false) |

### adb uninstall

Uninstall a package from the device

**Usage:**

```
metavr adb uninstall <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name to uninstall |

### adb reboot

Reboot the device

**Usage:**

```
metavr adb reboot [MODE]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<mode>` | Reboot mode: system (default), bootloader, recovery, sideload, fastboot |

### adb logcat

View device logs (logcat)

Prints the most recent lines and exits unless `--follow` is given. `-d` prints the whole log, as `adb logcat -d` does; put `-d <DEVICE>` before `adb`, or use `--device`, to pick a device.

**Usage:**

```
metavr adb logcat [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-n, --lines <LINES>` | Number of recent lines to show (use 0 for all available; 0 is the default with `-d`); `-t <N>` as in `adb logcat -t <N>` (default: 100) |
| `--tag <TAG>` | Filter by tag (simple filter, use 'filter' for complex expressions) |
| `-l, --level <LEVEL>` | Minimum log level: V (Verbose), D (Debug), I (Info), W (Warning), E (Error), F (Fatal) |
| `-F, --filter <FILTER>` | Filter expressions in tag:priority format (e.g., "Unity:W ActivityManager:I *:S") |
| `--out-format, --log-format <OUT_FORMAT>` | Output format: brief, long, process, raw, tag, thread, threadtime (default), time |
| `-b, --buffer <BUFFER>` | Log buffer: main, system, crash, radio, events, all, default |
| `--pid <PID>` | Filter by process ID |
| `-e, --regex <REGEX>` | Regex pattern to filter log messages |
| `-C, --clear` | Clear the log buffer before reading (default: false) |
| `-f, --follow` | Follow log output continuously (stream mode) (default: false) |
| `-d, --dump` | Print the whole log and exit, as `adb logcat -d` does; `--lines` still limits it (default: false) |
| `--device <DEVICE>` | Target device ID (also reads the METAVR_DEVICE env var); its short form, -d, goes before the command |

### adb forward

Forward port connections (host -> device)

**Usage:**

```
metavr adb forward <LOCAL> <REMOTE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<local>` (required) | Local port spec (e.g., tcp:8080) |
| `<remote>` (required) | Remote port spec (e.g., tcp:8080) |

### adb reverse

Reverse port connections (device -> host)

**Usage:**

```
metavr adb reverse <REMOTE> <LOCAL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<remote>` (required) | Remote port spec (e.g., tcp:8080) |
| `<local>` (required) | Local port spec (e.g., tcp:8080) |

### adb root

Restart adbd with root permissions

**Usage:**

```
metavr adb root
```

### adb getprop

Get a device property

**Usage:**

```
metavr adb getprop <PROPERTY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<property>` (required) | Property name (e.g., ro.product.model) |

### adb setprop

Set a device property

**Usage:**

```
metavr adb setprop <PROPERTY> <VALUE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<property>` (required) | Property name |
| `<value>` (required) | Property value |

### adb tcpip

Switch device to TCP/IP mode on the given port

**Usage:**

```
metavr adb tcpip [PORT]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<port>` | Port number (default: 5555) |

### adb usb

Switch device back to USB mode

**Usage:**

```
metavr adb usb
```

### adb version

Print version information

**Usage:**

```
metavr adb version
```

### adb bugreport

Capture a bugreport zip from the device

Requires an adb binary install; unlike the other commands here this cannot run on the embedded backend.

**Usage:**

```
metavr adb bugreport [OUTPUT]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<output>` | Output file or directory (adb default: current directory) |

## app

Manage applications on the device (install, uninstall, launch, etc.)

**Usage:**

```
metavr app <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `install` | `metavr app install [OPTIONS] <APK>` | Install an APK to the device |
| `uninstall` | `metavr app uninstall [OPTIONS] <PACKAGE>` | Uninstall an app from the device |
| `list` | `metavr app list [OPTIONS]` | List installed apps |
| `launch` | `metavr app launch [OPTIONS] <PACKAGE>` | Launch an app |
| `stop` | `metavr app stop <PACKAGE>` | Force stop an app |
| `clear` | `metavr app clear [OPTIONS] <PACKAGE>` | Clear app data |
| `info` | `metavr app info <PACKAGE>` | Show app info |
| `path` | `metavr app path <PACKAGE>` | Get the path to an installed APK |
| `foreground` | `metavr app foreground` | Detect the current foreground app |
| `travel-test` | `metavr app travel-test [OPTIONS] --destination <DESTINATION> <PACKAGE>` | Launch an app at a travel/deeplink destination (multiplayer test) |

### app install

Install an APK to the device

**Usage:**

```
metavr app install [OPTIONS] <APK>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<apk>` (required) | Path to the APK file |

**Options:**

| Option | Description |
|--------|-------------|
| `-t, --allow-test` | Allow installation of test-only APKs (default: false) |
| `-g, --grant-permissions` | Grant all runtime permissions on install (default: false) |
| `-r, --replace` | Replace existing application (keep data) (default: false) |
| `--downgrade` | Allow version downgrade (default: false) |

### app uninstall

Uninstall an app from the device

**Usage:**

```
metavr app uninstall [OPTIONS] <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name (e.g., com.oculus.myapp) |

**Options:**

| Option | Description |
|--------|-------------|
| `-k, --keep-data` | Keep app data and cache (default: false) |
| `-y, --yes` | Skip the confirmation prompt (required when stdin is not a TTY) (default: false) |

### app list

List installed apps

**Usage:**

```
metavr app list [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-3, --third-party` | Show only third-party apps (default) (default: true) |
| `-s, --system` | Show system apps (default: false) |
| `-a, --all` | Show all apps (system and third-party) (default: false) |
| `-f, --filter <FILTER>` | Filter by package name substring |

### app launch

Launch an app

**Usage:**

```
metavr app launch [OPTIONS] <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name (e.g., com.oculus.myapp) |

**Options:**

| Option | Description |
|--------|-------------|
| `-a, --activity <ACTIVITY>` | Activity to launch (optional, uses default launcher activity) |
| `--cold-start` | Force-stop the app before launching, so the launch is from a fresh process (cold start) rather than a warm resume (default: false) |
| `--no-wait` | Return once the device takes the launch, without waiting for the app to come to the front. Without it, `app launch` fails when the app is not the focused activity within `--wait-timeout` seconds, and says what is in front of it, such as a system dialog (default: false) |
| `--wait-timeout <WAIT_TIMEOUT>` | Maximum time to wait for the app to become focused, in seconds. Default: 15 (default: 15) |
| `--measure-launch-time` | Print the wall-clock launch time in milliseconds. Measured from the moment the launch intent is sent to the app becoming the focused activity, or, with `--no-wait`, to the device taking the launch (default: false) |
| `--verify` | After launching, scan recent logcat for FATAL EXCEPTION, ANR, or native crash signatures attributable to this package. Exits with status 1 if a crash signal is found. Implies a short post-launch settle window of `--verify-window` seconds before scanning (default: false) |
| `--verify-window <VERIFY_WINDOW>` | Settle window (seconds) to wait after launch before scanning logcat for crash signals. Only used with --verify. Default: 3 (default: 3) |

### app stop

Force stop an app

**Usage:**

```
metavr app stop <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name (e.g., com.oculus.myapp) |

### app clear

Clear app data

**Usage:**

```
metavr app clear [OPTIONS] <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name (e.g., com.oculus.myapp) |

**Options:**

| Option | Description |
|--------|-------------|
| `-y, --yes` | Skip the confirmation prompt (required when stdin is not a TTY) (default: false) |

### app info

Show app info

**Usage:**

```
metavr app info <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name (e.g., com.oculus.myapp) |

### app path

Get the path to an installed APK

**Usage:**

```
metavr app path <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name (e.g., com.oculus.myapp) |

### app foreground

Detect the current foreground app

**Usage:**

```
metavr app foreground
```

### app travel-test

Launch an app at a travel/deeplink destination (multiplayer test)

**Usage:**

```
metavr app travel-test [OPTIONS] --destination <DESTINATION> <PACKAGE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<package>` (required) | Package name (e.g., com.oculus.myapp) |

**Options:**

| Option | Description |
|--------|-------------|
| `--destination <DESTINATION>` | Destination api name to travel to |
| `--deeplink-message <DEEPLINK_MESSAGE>` | Deeplink message payload (optional) |
| `--lobby <LOBBY>` | Lobby session id to join (optional) |

## asset

Search Meta's 3D asset library for models

**Usage:**

```
metavr asset <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `search` | `metavr asset search [OPTIONS] <QUERY>` | Search for 3D models in Meta's asset library |

### asset search

Search for 3D models in Meta's asset library

**Usage:**

```
metavr asset search [OPTIONS] <QUERY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<query>` (required) | Text description of the 3D model to search for (e.g., "red car", "fantasy sword", "office chair") |

**Options:**

| Option | Description |
|--------|-------------|
| `-c, --count <COUNT>` | Number of models to return (default: 5, max: 10) (default: 5) |

## audio

Device audio volume and mute control

**Usage:**

```
metavr audio <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `status` | `metavr audio status` | Get current volume level |
| `set` | `metavr audio set <LEVEL>` | Set volume level (0-15) |
| `mute` | `metavr audio mute` | Mute audio (saves current volume for unmute) |
| `unmute` | `metavr audio unmute` | Unmute audio (restores volume from before mute) |

### audio status

Get current volume level

**Usage:**

```
metavr audio status
```

### audio set

Set volume level (0-15)

**Usage:**

```
metavr audio set <LEVEL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<level>` (required) | Volume level to set (0-15) |

### audio mute

Mute audio (saves current volume for unmute)

**Usage:**

```
metavr audio mute
```

### audio unmute

Unmute audio (restores volume from before mute)

**Usage:**

```
metavr audio unmute
```

## auth

Manage authentication (login, logout, status)

**Usage:**

```
metavr auth <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `status` | `metavr auth status [OPTIONS]` | Check authentication status |
| `login` | `metavr auth login [OPTIONS]` | Login to Meta account (device code; `--browser` for browser SSO) |
| `logout` | `metavr auth logout [OPTIONS]` | Logout and clear stored credentials |

### auth status

Check authentication status

**Usage:**

```
metavr auth status [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--quick` | Skip network request to fetch user info (faster) (default: false) |
| `--validate` | Validate the credential against the API and add `valid` + `expires_at` to the output. Implies a network probe, so it cannot be combined with `--quick` (which is explicitly local-only) (default: false) |

### auth login

Login to Meta account (device code; `--browser` for browser SSO)

**Usage:**

```
metavr auth login [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--oculus` | Use legacy Oculus login instead of Meta (default: false) |
| `--device-code` | Use the RFC 8628 OAuth Device Authorization Grant. This is the default, so the flag is only needed to state the intent explicitly: passing it also disables the automatic fallback to browser sign-in if the device-code flow fails (default: false) |
| `--browser` | Use the browser SSO flow instead of device code. Opens a browser on this machine and waits on a local callback, so it needs a usable browser on the same device that will hold the credential (default: false) |

### auth logout

Logout and clear stored credentials

**Usage:**

```
metavr auth logout [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--local-only` | Skip server-side session invalidation; only clear local credentials (keychain + auth.json). The default behavior is to also POST `/accounts_logout` to terminate the Meta-side session so all session-scoped tokens (including BLE-NUX child-app tokens) are invalidated server-side. Use `--local-only` for back-compat with pre-server-invalidation behavior, or in offline/airgapped scenarios (default: false) |

## capture

Capture screenshots and screen recordings from the device

**Usage:**

```
metavr capture <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `screenshot` | `metavr capture screenshot [OPTIONS]` | Take a screenshot from the device |
| `video` | `metavr capture video <COMMAND>` | Video recording commands |

### capture screenshot

Take a screenshot from the device

**Usage:**

```
metavr capture screenshot [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-o, --output <OUTPUT>` | Output file path, saved in the format a .png, .jpg or .jpeg extension names (defaults to screenshot_<timestamp>.jpg, or .png when the capture is a PNG) |
| `--width <WIDTH>` | Screenshot width in pixels (default: 1024) |
| `--height <HEIGHT>` | Screenshot height in pixels (default: 1024) |
| `--method <METHOD>` | Capture method: 'metacam' (default) or 'screencap' (default: metacam) |

### capture video

Video recording commands

**Usage:**

```
metavr capture video <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `start` | `metavr capture video start [OPTIONS]` | Start video recording on the device |
| `stop` | `metavr capture video stop [OPTIONS]` | Stop video recording and save the file |

#### capture video start

Start video recording on the device

**Usage:**

```
metavr capture video start [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--width <WIDTH>` | Video width in pixels (default: 1920) |
| `--height <HEIGHT>` | Video height in pixels (default: 1080) |

#### capture video stop

Stop video recording and save the file

**Usage:**

```
metavr capture video stop [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --pull <PULL>` | Pull the video to this local path |

## config

Manage metavr configuration settings

**Usage:**

```
metavr config <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `get` | `metavr config get <KEY>` | Get a configuration value |
| `set` | `metavr config set <KEY> <VALUE>` | Set a configuration value |
| `reset` | `metavr config reset <KEY>` | Reset a configuration value to its default |
| `list` | `metavr config list` | List all configuration settings |
| `path` | `metavr config path [OPTIONS]` | Print the absolute path to a metavr config file |

### config get

Get a configuration value

**Usage:**

```
metavr config get <KEY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<key>` (required) | The configuration key to get |

### config set

Set a configuration value

**Usage:**

```
metavr config set <KEY> <VALUE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<key>` (required) | The configuration key to set |
| `<value>` (required) | The value to set |

### config reset

Reset a configuration value to its default

**Usage:**

```
metavr config reset <KEY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<key>` (required) | The configuration key to reset |

### config list

List all configuration settings

**Usage:**

```
metavr config list
```

### config path

Print the absolute path to a metavr config file.

Tooling (MQDH, the IDE plugins) uses these to discover a shared store to watch for login/logout changes instead of polling `auth status`: `--auth-state` prints the non-secret `auth_state.json` signal file (the recommended watch target), `--auth` prints the `auth.json` credential store, and no flag prints the main config file. The path is emitted whether or not the file exists yet — consumers set the watch before the first login creates it.

**Usage:**

```
metavr config path [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--auth` | Print the `auth.json` credential-store path instead of the main config file path (default: false) |
| `--auth-state` | Print the non-secret `auth_state.json` signal-file path (what GUI hosts watch for out-of-band login/logout) (default: false) |

## device

Manage connected Meta VR devices (list, info, connect, battery, etc.)

**Usage:**

```
metavr device <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `list` | `metavr device list` | List connected devices |
| `info` | `metavr device info [DEVICE_ID]` | Show detailed device information |
| `connect` | `metavr device connect <ADDRESS>` | Connect to a device over WiFi |
| `disconnect` | `metavr device disconnect [ADDRESS]` | Disconnect from a device |
| `reboot` | `metavr device reboot` | Reboot the device |
| `wake` | `metavr device wake` | Wake the device from sleep |
| `recenter` | `metavr device recenter [OPTIONS]` | Recenter the view, as holding the Meta button does |
| `wait` | `metavr device wait [OPTIONS]` | Wait for the device to reach an ADB state (default: device) |
| `battery` | `metavr device battery` | Get battery information |
| `controllers` | `metavr device controllers` | Show connected controller information |
| `configure-testing` | `metavr device configure-testing <COMMAND>` | Configure the device for testing (turn off animations, keep it awake for 2 hours) or restore its settings |
| `health-check` | `metavr device health-check` | Run pre-test device health validation (connectivity, battery, storage, UI) |
| `fov-sim` | `metavr device fov-sim <COMMAND>` | Simulate the Meta VR Glasses field of view |
| `proximity` | `metavr device proximity; metavr device proximity <COMMAND>` | Enable, disable, or query the proximity sensor |
| `dialogs` | `metavr device dialogs [COMMAND]` | Turn off the system dialogs that block automated tests, or turn them back on |
| `browser` | `metavr device browser <URL>` | Open a URL in the device's browser |
| `os` | `metavr device os` | Show read-only OS / build information (version, build, branch, lock state) |
| `panel-stream` | `metavr device panel-stream; metavr device panel-stream <COMMAND>` | Enable/disable or query 2D panel streaming |
| `boundary` | `metavr device boundary; metavr device boundary <COMMAND>` | Enable, disable, or query the Guardian (boundary) for development |
| `wifi` | `metavr device wifi <COMMAND>` | Wi-Fi control: ADB-over-Wi-Fi (enable, disable, status) or join a network |
| `network-impairment` | `metavr device network-impairment <COMMAND>` | Device-side network impairment VPN (bandwidth/delay/jitter/loss) |
| `vrruntime` | `metavr device vrruntime <COMMAND>` | VrRuntime debugging overrides (CPU/GPU level, foveation, ASW, etc.) |
| `setup` | `metavr device setup <COMMAND>` | Set up a Meta VR device for development over BLE (scan, connect, dev-mode) |

### device list

List connected devices

**Usage:**

```
metavr device list
```

### device info

Show detailed device information

**Usage:**

```
metavr device info [DEVICE_ID]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<device_id>` | Device ID to get info for (defaults to the device `--device`, `METAVR_DEVICE` or the `default_device` setting selects, or the only connected device) |

### device connect

Connect to a device over WiFi

**Usage:**

```
metavr device connect <ADDRESS>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<address>` (required) | IP address and optional port (e.g., 192.168.1.100:5555) |

### device disconnect

Disconnect from a device

**Usage:**

```
metavr device disconnect [ADDRESS]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<address>` | Device address to disconnect (disconnects all if not specified) |

### device reboot

Reboot the device

**Usage:**

```
metavr device reboot
```

### device wake

Wake the device from sleep

**Usage:**

```
metavr device wake
```

### device recenter

Recenter the view, as holding the Meta button does

Where the device faces becomes forward, and Horizon OS moves its panels in front of it. The command waits until the device confirms the recenter. A sleeping device fails unless you pass `--wake`.

Horizon OS keeps the view level when you recenter. To recenter a Meta VR device that points up or down, such as one hanging on a hook, turn on Lying Down Mode first (Settings > Accessibility > Mobility > Lying Down Mode). The recenter then follows the device's tilt, so the panels appear in its view.

**Usage:**

```
metavr device recenter [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--wake` | Wake the device first if it is asleep, instead of failing (default: false) |
| `--no-verify` | Return once the device takes the request, without waiting for it to confirm the recenter (default: false) |
| `--timeout <SECONDS>` | Seconds to wait for the device to confirm the recenter, from 1 to 600 (default: 3) |

### device wait

Wait for the device to reach an ADB state (default: device)

**Usage:**

```
metavr device wait [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--state <STATE>` | State to wait for: device, recovery, sideload, or bootloader (default: device) |
| `--timeout-secs <TIMEOUT_SECS>` | Maximum time to wait, in seconds (default: 60) |

### device battery

Get battery information

**Usage:**

```
metavr device battery
```

### device controllers

Show connected controller information

**Usage:**

```
metavr device controllers
```

### device configure-testing

Configure the device for testing (turn off animations, keep it awake for 2 hours) or restore its settings

**Usage:**

```
metavr device configure-testing <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `setup` | `metavr device configure-testing setup` | Turn off animations and immersive-mode prompts, and keep the device awake for 2 hours with a proximity sensor override |
| `restore` | `metavr device configure-testing restore` | Restore the settings `setup` changed and end the proximity sensor override |

#### device configure-testing setup

Turn off animations and immersive-mode prompts, and keep the device awake for 2 hours with a proximity sensor override

**Usage:**

```
metavr device configure-testing setup
```

#### device configure-testing restore

Restore the settings `setup` changed and end the proximity sensor override

**Usage:**

```
metavr device configure-testing restore
```

### device health-check

Run pre-test device health validation (connectivity, battery, storage, UI)

**Usage:**

```
metavr device health-check
```

### device fov-sim

Simulate the Meta VR Glasses field of view

**Usage:**

```
metavr device fov-sim <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `enable` | `metavr device fov-sim enable [OPTIONS]` | Narrow a Meta Quest device's field of view to match Meta VR Glasses |
| `disable` | `metavr device fov-sim disable` | Stop simulating Meta VR Glasses (restores the device's field of view) |
| `status` | `metavr device fov-sim status` | Show whether FoV simulation is on and which FoV it targets (actual or design area) |

#### device fov-sim enable

Narrow a Meta Quest device's field of view to match Meta VR Glasses

**Usage:**

```
metavr device fov-sim enable [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--design-area` | Target the Meta VR Glasses design area instead of the actual FoV (default: false) |

#### device fov-sim disable

Stop simulating Meta VR Glasses (restores the device's field of view)

**Usage:**

```
metavr device fov-sim disable
```

#### device fov-sim status

Show whether FoV simulation is on and which FoV it targets (actual or design area)

**Usage:**

```
metavr device fov-sim status
```

### device proximity

Enable, disable, or query the proximity sensor

`disable` keeps the device awake regardless of wear; `enable` restores normal behavior. With no subcommand, shows the status.

**Usage:**

```
metavr device proximity
       metavr device proximity <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `enable` | `metavr device proximity enable` | Enable the proximity sensor (restores normal behavior) |
| `disable` | `metavr device proximity disable [OPTIONS]` | Disable the proximity sensor (keeps the device awake regardless of wear) |
| `status` | `metavr device proximity status` | Show the current proximity sensor status |

#### device proximity enable

Enable the proximity sensor (restores normal behavior)

**Usage:**

```
metavr device proximity enable
```

#### device proximity disable

Disable the proximity sensor (keeps the device awake regardless of wear)

**Usage:**

```
metavr device proximity disable [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--duration-ms <DURATION_MS>` | Milliseconds until the sensor re-enables itself, at least 5000. Set one, such as 7200000 (2 hours), so a forgotten override doesn't drain the battery; 0 keeps it disabled until `metavr device proximity enable` or a reboot (default: 0) |

#### device proximity status

Show the current proximity sensor status

**Usage:**

```
metavr device proximity status
```

### device dialogs

Turn off the system dialogs that block automated tests, or turn them back on

`disable` turns off the USB file-transfer (MTP) prompt and the Link connection prompt and, on builds that support it, the controllers-required check at app launch. It doesn't affect update, permission, Guardian, crash or ANR dialogs. `enable` turns them back on. With no subcommand, shows the status. It's a Meta Quest Scriptable Testing (MQST) setting, which lasts until you change it back.

A device with a signed-in account needs that account's Store PIN, from `--pin` or METAVR_MQST_PIN. Prefer the variable, because `--pin` shows in shell history and process listings. A device with no signed-in account needs no PIN, and `status` never does.

**Usage:**

```
metavr device dialogs [COMMAND]
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `enable` | `metavr device dialogs enable [OPTIONS]` | Turn the dialogs back on |
| `disable` | `metavr device dialogs disable [OPTIONS]` | Turn off the USB file-transfer (MTP) and Link connection prompts and, on builds that support it, the controllers-required check at app launch |
| `status` | `metavr device dialogs status` | Show whether the dialogs are off. Needs no PIN |

#### device dialogs enable

Turn the dialogs back on

**Usage:**

```
metavr device dialogs enable [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--pin <PIN>` | Store PIN of the account signed in on the device. A device with no signed-in account needs none. Prefer METAVR_MQST_PIN, because `--pin` shows in shell history and process listings |

#### device dialogs disable

Turn off the USB file-transfer (MTP) and Link connection prompts and, on builds that support it, the controllers-required check at app launch

It doesn't affect update, permission, Guardian, crash or ANR dialogs. The setting lasts until `enable` turns the dialogs back on.

**Usage:**

```
metavr device dialogs disable [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--pin <PIN>` | Store PIN of the account signed in on the device. A device with no signed-in account needs none. Prefer METAVR_MQST_PIN, because `--pin` shows in shell history and process listings |

#### device dialogs status

Show whether the dialogs are off. Needs no PIN

**Usage:**

```
metavr device dialogs status
```

### device browser

Open a URL in the device's browser

**Usage:**

```
metavr device browser <URL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<url>` (required) | The http(s) URL to open on the device |

### device os

Show read-only OS / build information (version, build, branch, lock state)

**Usage:**

```
metavr device os
```

### device panel-stream

Enable/disable or query 2D panel streaming

With no subcommand, shows the current state.

**Usage:**

```
metavr device panel-stream
       metavr device panel-stream <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `enable` | `metavr device panel-stream enable` | Enable panel streaming |
| `disable` | `metavr device panel-stream disable` | Disable panel streaming |
| `status` | `metavr device panel-stream status` | Show the current panel-streaming state |

#### device panel-stream enable

Enable panel streaming

**Usage:**

```
metavr device panel-stream enable
```

#### device panel-stream disable

Disable panel streaming

**Usage:**

```
metavr device panel-stream disable
```

#### device panel-stream status

Show the current panel-streaming state

**Usage:**

```
metavr device panel-stream status
```

### device boundary

Enable, disable, or query the Guardian (boundary) for development.

`disable` pauses the boundary so you can move freely while testing; `enable` restores it. With no subcommand, shows the status. This is the dev toggle (sysprop + broadcast).

**Usage:**

```
metavr device boundary
       metavr device boundary <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `enable` | `metavr device boundary enable` | Enable the Guardian/boundary (restores normal behavior) |
| `disable` | `metavr device boundary disable` | Disable the Guardian/boundary (pauses it for testing) |
| `status` | `metavr device boundary status` | Show the current Guardian/boundary status |

#### device boundary enable

Enable the Guardian/boundary (restores normal behavior)

**Usage:**

```
metavr device boundary enable
```

#### device boundary disable

Disable the Guardian/boundary (pauses it for testing)

**Usage:**

```
metavr device boundary disable
```

#### device boundary status

Show the current Guardian/boundary status

**Usage:**

```
metavr device boundary status
```

### device wifi

Wi-Fi control: ADB-over-Wi-Fi (enable, disable, status) or join a network

**Usage:**

```
metavr device wifi <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `enable` | `metavr device wifi enable` | Enable ADB over Wi-Fi (tcpip + auto-connect to the device's Wi-Fi IP) |
| `disable` | `metavr device wifi disable` | Disable ADB over Wi-Fi (disconnect + switch back to USB) |
| `status` | `metavr device wifi status` | Show the current ADB-over-Wi-Fi status |
| `join` | `metavr device wifi join [OPTIONS] <SSID>` | Join the device to a Wi-Fi network |

#### device wifi enable

Enable ADB over Wi-Fi (tcpip + auto-connect to the device's Wi-Fi IP)

**Usage:**

```
metavr device wifi enable
```

#### device wifi disable

Disable ADB over Wi-Fi (disconnect + switch back to USB)

**Usage:**

```
metavr device wifi disable
```

#### device wifi status

Show the current ADB-over-Wi-Fi status

**Usage:**

```
metavr device wifi status
```

#### device wifi join

Join the device to a Wi-Fi network

**Usage:**

```
metavr device wifi join [OPTIONS] <SSID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<ssid>` (required) | Network SSID to join |

**Options:**

| Option | Description |
|--------|-------------|
| `--password-stdin` | Read the network password from stdin (exactly one line) instead of the environment or keychain. There is deliberately no `--password` flag: argv is world-readable on shared hosts (default: false) |
| `--security <SECURITY>` | Network security (default: wpa2). Open networks must be explicit: pass `--security open`. Without a password from any source, only open joins work |

### device network-impairment

Device-side network impairment VPN (bandwidth/delay/jitter/loss).

Mirrors MQDH's Network Impairment Tool: the impairment VPN runs ON the device inside the MQDH service APK; metavr only drives it over adb.

The device auto-disables impairment ~30s after the last heartbeat. Use `on --watch` to send a start plus periodic heartbeats until Ctrl-C (then it stops cleanly). A bare `on` warns that impairment will auto-disable.

**Usage:**

```
metavr device network-impairment <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `on` | `metavr device network-impairment on [OPTIONS]` | Start (or re-apply) network impairment |
| `off` | `metavr device network-impairment off` | Stop network impairment |
| `heartbeat` | `metavr device network-impairment heartbeat` | Send one keepalive heartbeat to the device |
| `status` | `metavr device network-impairment status` | Show the current network-impairment status (read from the device) |

#### device network-impairment on

Start (or re-apply) network impairment.

Wakes the device (so the on-device VPN-consent prompt is visible), then sends the start broadcast. Without `--watch`, sends one initial heartbeat and warns that impairment auto-disables in ~30s unless sustained. With `--watch`, sends heartbeats every 15s until Ctrl-C, then stops cleanly.

**Usage:**

```
metavr device network-impairment on [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--egress-bandwidth-mbps <EGRESS_BANDWIDTH_MBPS>` | Egress (device → network) bandwidth cap, Mbps |
| `--egress-delay <EGRESS_DELAY>` | Egress added delay, milliseconds |
| `--egress-jitter <EGRESS_JITTER>` | Egress latency jitter, milliseconds |
| `--egress-drop-rate <EGRESS_DROP_RATE>` | Egress packet drop rate |
| `--egress-reorder-rate <EGRESS_REORDER_RATE>` | Egress packet reorder rate |
| `--ingress-bandwidth-mbps <INGRESS_BANDWIDTH_MBPS>` | Ingress (network → device) bandwidth cap, Mbps |
| `--ingress-delay <INGRESS_DELAY>` | Ingress added delay, milliseconds |
| `--ingress-jitter <INGRESS_JITTER>` | Ingress latency jitter, milliseconds |
| `--ingress-drop-rate <INGRESS_DROP_RATE>` | Ingress packet drop rate |
| `--ingress-reorder-rate <INGRESS_REORDER_RATE>` | Ingress packet reorder rate |
| `--watch` | Keep impairment alive by sending heartbeats every 15s until Ctrl-C, then stop. Without this, the device auto-disables ~30s after start (default: false) |

#### device network-impairment off

Stop network impairment

**Usage:**

```
metavr device network-impairment off
```

#### device network-impairment heartbeat

Send one keepalive heartbeat to the device.

The device turns impairment off ~30s after the last heartbeat. A caller that keeps impairment on runs this every 15s. Unlike `on`, it does not wake the device or change the settings.

**Usage:**

```
metavr device network-impairment heartbeat
```

#### device network-impairment status

Show the current network-impairment status (read from the device)

**Usage:**

```
metavr device network-impairment status
```

### device vrruntime

VrRuntime debugging overrides (CPU/GPU level, foveation, ASW, etc.)

Mirrors MQDH's "VrRuntime Debug" tool: write per-field `debug.oculus.*` sysprops the device's VR runtime reads, query the current overrides, or reset every override back to its runtime default.

**Usage:**

```
metavr device vrruntime <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `get` | `metavr device vrruntime get` | Show the current VrRuntime override state (read-only) |
| `reset` | `metavr device vrruntime reset` | Reset every VrRuntime override back to its runtime default |
| `set` | `metavr device vrruntime set [OPTIONS]` | Set one or more VrRuntime overrides (only the flags you pass are written) |

#### device vrruntime get

Show the current VrRuntime override state (read-only)

**Usage:**

```
metavr device vrruntime get
```

#### device vrruntime reset

Reset every VrRuntime override back to its runtime default

**Usage:**

```
metavr device vrruntime reset
```

#### device vrruntime set

Set one or more VrRuntime overrides (only the flags you pass are written)

**Usage:**

```
metavr device vrruntime set [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--cpu-level <CPU_LEVEL>` | Force CPU level 0-5 (0 = let the runtime choose) |
| `--gpu-level <GPU_LEVEL>` | Force GPU level 0-5 (0 = let the runtime choose) |
| `--color-space <COLOR_SPACE>` | Color-space override (e.g. !Unmanaged, Rec.709, P3, Rec.2020, !Quest) |
| `--foveation-level <FOVEATION_LEVEL>` | Fixed-foveation level 0-4 (Off..Very High) |
| `--dynamic-foveation <DYNAMIC_FOVEATION>` | Enable dynamic foveation |
| `--gfr-mode <GFR_MODE>` | Enable GFR (Graphics Fixed Rate) foveation mode |
| `--subsampled-layout <SUBSAMPLED_LAYOUT>` | Enable subsampled layout |
| `--asw-mode <ASW_MODE>` | AppSpaceWarp (ASW) mode 0-3 (Off, From_App, From_CVP, From_GPU) |
| `--swap-interval <SWAP_INTERVAL>` | Swap interval 0-3 |
| `--dyn-res-scaler <DYN_RES_SCALER>` | Dynamic-resolution scaler (float multiplier) |
| `--local-dimming <LOCAL_DIMMING>` | Enable local dimming |
| `--layer-filter <LAYER_FILTER>` | Layer filter type 0-4 (Off, ESS, SS, MQSR, FidelityFX CAS) |
| `--layer-auto-filter <LAYER_AUTO_FILTER>` | Layer auto-filter mode 0-3 |
| `--sysprop-debug <SYSPROP_DEBUG>` | Enable VR-runtime sysprop debug logging |

### device setup

Set up a Meta VR device for development over BLE (scan, connect, dev-mode)

**Usage:**

```
metavr device setup <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `scan` | `metavr device setup scan [OPTIONS]` | Scan for nearby Meta VR devices over BLE |
| `connect` | `metavr device setup connect <DEVICE_ID>` | Connect to a Meta VR device and perform HELLO handshake |
| `status` | `metavr device setup status <DEVICE_ID>` | Show whether a Meta VR device is claimed. For a device authenticated with your account, also show developer mode, ADB and Wi-Fi state. Read over BLE without claiming the device or changing its settings |
| `dev-mode` | `metavr device setup dev-mode [OPTIONS] <DEVICE_ID>` | Set developer mode on a Meta VR device via BLE |
| `interactive` | `metavr device setup interactive` | Full interactive setup flow (scan → connect → Wi-Fi → dev mode → USB instructions) |

#### device setup scan

Scan for nearby Meta VR devices over BLE

**Usage:**

```
metavr device setup scan [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-t, --timeout <TIMEOUT>` | Scan duration in seconds (default: 10) |

#### device setup connect

Connect to a Meta VR device and perform HELLO handshake

**Usage:**

```
metavr device setup connect <DEVICE_ID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<device_id>` (required) | Device identifier (from scan results) |

#### device setup status

Show whether a Meta VR device is claimed. For a device authenticated with your account, also show developer mode, ADB and Wi-Fi state. Read over BLE without claiming the device or changing its settings

**Usage:**

```
metavr device setup status <DEVICE_ID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<device_id>` (required) | Device identifier (from scan results) |

#### device setup dev-mode

Set developer mode on a Meta VR device via BLE

**Usage:**

```
metavr device setup dev-mode [OPTIONS] <DEVICE_ID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<device_id>` (required) | Device identifier (from scan results) |

**Options:**

| Option | Description |
|--------|-------------|
| `--disable` | Disable developer mode instead of enabling it (default: false) |

#### device setup interactive

Full interactive setup flow (scan → connect → Wi-Fi → dev mode → USB instructions)

**Usage:**

```
metavr device setup interactive
```

## docs

Search and fetch Meta VR developer documentation

**Usage:**

```
metavr docs <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `search` | `metavr docs search [OPTIONS] <QUERY>` | Search Meta VR developer documentation |
| `fetch` | `metavr docs fetch <URL>` | Fetch a documentation page from developers.meta.com/vr |
| `api-search` | `metavr docs api-search [OPTIONS] <QUERY>` | Search the Unity and Unreal API docs |
| `api-details` | `metavr docs api-details [OPTIONS] <NAME>` | Get full details for an API entry |
| `api-stats` | `metavr docs api-stats` | Show statistics about loaded API reference indexes |

### docs search

Search Meta VR developer documentation

**Usage:**

```
metavr docs search [OPTIONS] <QUERY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<query>` (required) | Natural language query describing what you want to learn or build |

**Options:**

| Option | Description |
|--------|-------------|
| `-c, --category <CATEGORY>` | Document category filter (ALL, UNITY, UNREAL, SPATIAL_SDK, ANDROID, NATIVE, WEB, RESOURCES, DESIGN, POLICY). Defaults to the category of the project the current folder is in, else ALL |

### docs fetch

Fetch a documentation page from developers.meta.com/vr

**Usage:**

```
metavr docs fetch <URL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<url>` (required) | Documentation path or URL. Accepts: - Full URL: https://developers.meta.com/vr/documentation/unity/ts-adb - Short path: documentation/unity/ts-adb.md |

### docs api-search

Search the Unity and Unreal API docs

**Usage:**

```
metavr docs api-search [OPTIONS] <QUERY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<query>` (required) | Search query |

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --platform <PLATFORM>` | Platform to search (unity, unreal_ue4, unreal_ue5). Defaults to the engine of the Unity or Unreal project the current folder is in, else unity |
| `-n, --max-results <MAX_RESULTS>` | Maximum number of results (default: 20) |

### docs api-details

Get full details for an API entry

**Usage:**

```
metavr docs api-details [OPTIONS] <NAME>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<name>` (required) | Name of the API entry (e.g., "OVRInput", "OVRSpatialAnchor") |

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --platform <PLATFORM>` | Platform to search (unity, unreal_ue4, unreal_ue5). Defaults to the engine of the Unity or Unreal project the current folder is in, else unity |

### docs api-stats

Show statistics about loaded API reference indexes

**Usage:**

```
metavr docs api-stats
```

## doctor

Review your developer setup and report detected software + paths

**Usage:**

```
metavr doctor [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--build-path <PATH>` | Report checks for one build path. Use `--json` for machine-readable output |
| `--only <ID>` | Report only these check IDs (comma-separated) |

## files

Manage files on the device (ls, push, pull, rm, mkdir)

**Usage:**

```
metavr files <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `ls` | `metavr files ls [OPTIONS] [PATH]` | List files and directories on the device |
| `pull` | `metavr files pull <REMOTE_PATH> [LOCAL_PATH]` | Download a file from the device |
| `push` | `metavr files push <LOCAL_PATH> <REMOTE_PATH>` | Upload a file to the device |
| `rm` | `metavr files rm [OPTIONS] <PATH>` | Delete a file or directory on the device |
| `mkdir` | `metavr files mkdir [OPTIONS] <PATH>` | Create a directory on the device |

### files ls

List files and directories on the device

**Usage:**

```
metavr files ls [OPTIONS] [PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<path>` | Path on the device to list (default: /sdcard/) |

**Options:**

| Option | Description |
|--------|-------------|
| `-a, --all` | Show hidden files (starting with .) (default: false) |

### files pull

Download a file from the device

**Usage:**

```
metavr files pull <REMOTE_PATH> [LOCAL_PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<remote_path>` (required) | Path to the file on the device |
| `<local_path>` | Local path to save the file (default: current directory) |

### files push

Upload a file to the device

**Usage:**

```
metavr files push <LOCAL_PATH> <REMOTE_PATH>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<local_path>` (required) | Path to the local file to upload |
| `<remote_path>` (required) | Path on the device to save the file |

### files rm

Delete a file or directory on the device

**Usage:**

```
metavr files rm [OPTIONS] <PATH>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<path>` (required) | Path to the file or directory on the device |

**Options:**

| Option | Description |
|--------|-------------|
| `-r, --recursive` | Recursively delete directories (default: false) |
| `-y, --yes` | Skip the confirmation prompt (required when stdin is not a TTY) (default: false) |

### files mkdir

Create a directory on the device

**Usage:**

```
metavr files mkdir [OPTIONS] <PATH>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<path>` (required) | Path of the directory to create |

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --parents` | Create parent directories as needed (default: true) (default: true) |

## input

Send input events to the device (keyevents, etc.)

**Usage:**

```
metavr input <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `key` | `metavr input key [OPTIONS] <KEY>` | Send a named keyevent to the device (e.g., "back", "home", "enter") |

### input key

Send a named keyevent to the device (e.g., "back", "home", "enter")

**Usage:**

```
metavr input key [OPTIONS] <KEY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<key>` (required) | Key name (e.g., back, home, enter, volume_up, power, menu, tab, del, space, button_a, button_x) or raw Android keycode (e.g., KEYCODE_BACK, 4). Controller buttons send discrete keyboard-sourced presses: no analog values, and consumers filtering on the gamepad source may ignore them |

**Options:**

| Option | Description |
|--------|-------------|
| `--count <COUNT>` | Number of times to send the key (default: 1) (default: 1) |

## log

View device logs (shortcut for `adb logcat`)

**Usage:**

```
metavr log [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-n, --lines <LINES>` | Number of recent lines to show (default: 100) |
| `-t, --tag <TAG>` | Filter by tag |
| `-l, --level <LEVEL>` | Minimum log level (V, D, I, W, E, F) |
| `-c, --clear` | Clear the log buffer before reading (default: false) |

## mcp

Built-in MCP server for AI assistant integration

**Usage:**

```
metavr mcp <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `server` | `metavr mcp server [OPTIONS]` | Start the MCP server for AI assistant integration |
| `install` | `metavr mcp install <COMMAND>` | Install MCP server configuration into an AI tool |

### mcp server

Start the MCP server for AI assistant integration

**Usage:**

```
metavr mcp server [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--transport <TRANSPORT>` | Transport type (only stdio is supported) (default: stdio) |
| `--log-level <LOG_LEVEL>` | Logging level (DEBUG, INFO, WARNING, ERROR). Can also be set via the METAVR_LOG_LEVEL env var |
| `--log-output <LOG_OUTPUT>` | Where to send logs (stderr, file, none). Defaults to 'file' if ODH is installed, otherwise 'stderr' |
| `--log-file <LOG_FILE>` | Path to log file. Can also be set via the METAVR_LOG_PATH env var |
| `--debug` | Enable debug mode (default: false) |
| `--meta-wand-token <META_WAND_TOKEN>` | Meta Wand API token for 3D model search |
| `--no-telemetry` | Disable telemetry (default: false) |
| `--enable-full-docs` | Enable full documentation tools (default: false) |
| `--disable-perf-tools` | Disable performance profiling tools (default: false) |
| `--no-xr-operator` | Turn Meta XR Operator off for this server and leave its tools out of the tool list. `metavr xroperator disable` turns it off too, but keeps the tools listed, answering how to enable it. Wins over `metavr xroperator enable`, so a caller that needs a deterministic tool set does not have to change the user's settings (default: false) |
| `--update` | Install the update an earlier start downloaded, and download the next one in the background (suppressed when run from a package manager) (default: false) |

### mcp install

Install MCP server configuration into an AI tool

**Usage:**

```
metavr mcp install <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|

| `android-studio` | `metavr mcp install android-studio [OPTIONS]` | Install into Android Studio (Gemini MCP servers) |
| `cursor` | `metavr mcp install cursor [OPTIONS]` | Install into Cursor AI editor |
| `claude-desktop` | `metavr mcp install claude-desktop [OPTIONS]` | Install into Claude Desktop |
| `claude-code` | `metavr mcp install claude-code [OPTIONS]` | Show command to install into Claude Code CLI |
| `vscode` | `metavr mcp install vscode [OPTIONS]` | Install into VS Code (uses deep link by default, or --file for mcp.json) |
| `vscode-insiders` | `metavr mcp install vscode-insiders [OPTIONS]` | Install into VS Code Insiders (uses deep link by default) |
| `codex` | `metavr mcp install codex [OPTIONS]` | Install into OpenAI Codex CLI (TOML config) |
| `zed` | `metavr mcp install zed [OPTIONS]` | Install into Zed editor |
| `windsurf` | `metavr mcp install windsurf [OPTIONS]` | Install into Windsurf (Codeium) |
| `antigravity` | `metavr mcp install antigravity [OPTIONS]` | Install into Google Antigravity |
| `gemini-cli` | `metavr mcp install gemini-cli [OPTIONS]` | Install into Gemini CLI |
| `open-code` | `metavr mcp install open-code [OPTIONS]` | Install into OpenCode |
| `lm-studio` | `metavr mcp install lm-studio [OPTIONS]` | Install into LM Studio (uses deep link) |
| `project` | `metavr mcp install project [OPTIONS]` | Install into a project directory (creates or updates .mcp.json) |


#### mcp install android-studio

Install into Android Studio (Gemini MCP servers)

**Usage:**

```
metavr mcp install android-studio [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |

#### mcp install cursor

Install into Cursor AI editor

**Usage:**

```
metavr mcp install cursor [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |
| `--workspace <WORKSPACE>` | Install to workspace directory (creates .cursor/mcp.json in the specified directory) |

#### mcp install claude-desktop

Install into Claude Desktop

**Usage:**

```
metavr mcp install claude-desktop [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |

#### mcp install claude-code

Show command to install into Claude Code CLI

**Usage:**

```
metavr mcp install claude-code [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |
| `--execute` | Execute the installation command directly (default: false) |

#### mcp install vscode

Install into VS Code (uses deep link by default, or --file for mcp.json)

**Usage:**

```
metavr mcp install vscode [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |
| `--workspace <WORKSPACE>` | Install to workspace directory (creates .vscode/mcp.json in the specified directory) Uses file-based installation by default |

| `--file` | Use file-based installation instead of deep link. This is the default for --workspace installs (default: false) |


#### mcp install vscode-insiders

Install into VS Code Insiders (uses deep link by default)

**Usage:**

```
metavr mcp install vscode-insiders [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |
| `--workspace <WORKSPACE>` | Install to workspace directory (creates .vscode/mcp.json in the specified directory) Uses file-based installation by default |
| `--file` | Use file-based installation instead of deep link (default: false) |

#### mcp install codex

Install into OpenAI Codex CLI (TOML config)

**Usage:**

```
metavr mcp install codex [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |

#### mcp install zed

Install into Zed editor

**Usage:**

```
metavr mcp install zed [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |

#### mcp install windsurf

Install into Windsurf (Codeium)

**Usage:**

```
metavr mcp install windsurf [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |

#### mcp install antigravity

Install into Google Antigravity

**Usage:**

```
metavr mcp install antigravity [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |

#### mcp install gemini-cli

Install into Gemini CLI

**Usage:**

```
metavr mcp install gemini-cli [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |
| `--workspace <WORKSPACE>` | Install to project directory (creates .gemini/settings.json) |

#### mcp install open-code

Install into OpenCode

**Usage:**

```
metavr mcp install open-code [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |
| `--workspace <WORKSPACE>` | Install to project directory (creates opencode.json) |

#### mcp install lm-studio

Install into LM Studio (uses deep link)

**Usage:**

```
metavr mcp install lm-studio [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |

#### mcp install project

Install into a project directory (creates or updates .mcp.json)

**Usage:**

```
metavr mcp install project [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Perform dry run without writing changes (default: false) |
| `--name <NAME>` | Custom server name (default: "metavr") (default: metavr) |
| `--force` | Force overwrite existing configuration (default: false) |
| `--executable <EXECUTABLE>` | Path to metavr executable (auto-detected if not specified) |
| `-y, --confirm` | Skip confirmation prompt (automatically accept changes) (default: false) |
| `-p, --project <PROJECT>` | Project directory (defaults to current working directory) |
| `--command-type <COMMAND_TYPE>` | How `.mcp.json` starts the server. Default: `path` when the CLI is on PATH, else `absolute` |

## perf

Performance analysis and Perfetto trace tools

**Usage:**

```
metavr perf <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `capture` | `metavr perf capture [OPTIONS]` | Capture a timed Perfetto trace from a connected device |
| `context` | `metavr perf context [SESSION_ID]` | Get performance analysis context/prompt |
| `gpu-counters` | `metavr perf gpu-counters [OPTIONS] <SESSION_ID>` | Get GPU counter metrics for frame ranges |
| `analyze-trace` | `metavr perf analyze-trace [OPTIONS] [SESSION_ID]` | Perform a complete performance analysis on a Perfetto trace |
| `hex-to-datetime` | `metavr perf hex-to-datetime <HEX_STR>` | Convert a hexadecimal timestamp to datetime |
| `load` | `metavr perf load <SESSION_ID>` | Load a Perfetto trace for analysis |
| `open` | `metavr perf open <SESSION_ID>` | Open a Perfetto trace in the Perfetto UI (ui.perfetto.dev) |
| `query` | `metavr perf query <SESSION_ID> <QUERY>` | Run a SQL query on a loaded trace |
| `monitor` | `metavr perf monitor [ARGS]...` | Minimum-overhead CPU-vs-GPU-bound perf recorder (relaunch + monitor + bound report). Forwards to the bundled `da-scout-agent perf-monitor` leaf |
| `memory-snapshot` | `metavr perf memory-snapshot [OPTIONS] --app <APP>` | Capture procfs, dumpsys meminfo, DMA-BUF, vmstat, swap, and PSI evidence |
| `render-capture` | `metavr perf render-capture <COMMAND>` | Standalone GPU frame capture on a Meta VR device + RenderDoc deep-dive (capture / analyze / optimize). Orchestrates the bundled renderdoc-agent engine |
| `simpleperf` | `metavr perf simpleperf <COMMAND>` | Simpleperf hardware counter profiling |
| `start` | `metavr perf start [OPTIONS]` | Start a background Perfetto capture (manual start/stop) |
| `stop` | `metavr perf stop <PID> <OUTPUT_NAME>` | Stop a background Perfetto capture and pull the trace |
| `thread-state` | `metavr perf thread-state [OPTIONS] <SESSION_ID> <UTID>` | Get thread state information from a trace |
| `compare` | `metavr perf compare <BASELINE_ID> <COMPARISON_ID>` | Compare two Perfetto traces and produce a delta report |
| `traces` | `metavr perf traces [OPTIONS]` | List available Perfetto traces |

### perf capture

Capture a timed Perfetto trace from a connected device

**Usage:**

```
metavr perf capture [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-m, --mode <MODE>` | Capture mode: standard (default), gpu, cpu, memory, lightweight, full, vr/xr, custom (default: standard) |
| `--duration <DURATION>` | Duration of capture in milliseconds (default: 5000) |
| `--app <APP>` | App package name to trace (auto-detects if not specified) |
| `-o, --output <OUTPUT>` | Output filename (without extension) |
| `--gpu-render-stage` | Enable GPU render stage tracing (only with --mode custom) (default: false) |
| `--gpu-metrics` | Enable GPU metrics tracing (only with --mode custom) (default: true) |
| `--gpu-counters <GPU_COUNTERS>` | GPU counter sampling rate: low (100 ms) or high (1 ms, about a quarter of a CPU core on the device while tracing) (default: low) |
| `--include-compositor` | Also trace the compositor in the modes that record GPU render stages. Off traces only the app. Devices whose perfetto does not support process-scoped traces ignore this and trace every process (default: false) |
| `--cpu-scheduling` | Enable CPU scheduling tracing (only with --mode custom) (default: true) |
| `--xr-runtime` | Enable XR runtime metrics (only with --mode custom) (default: false) |
| `--vulkan-layer` | Enable Vulkan OS layer tracing (only with --mode custom) (default: false) |
| `--extended-scheduling` | Enable extended scheduling events (only with --mode custom) (default: false) |
| `--launch` | Force-stop and launch --app once tracing has started, capturing its cold start (default: false) |

### perf context

Get performance analysis context/prompt

**Usage:**

```
metavr perf context [SESSION_ID]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<session_id>` | Optional session ID for trace-specific context |

### perf gpu-counters

Get GPU counter metrics for frame ranges

**Usage:**

```
metavr perf gpu-counters [OPTIONS] <SESSION_ID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<session_id>` (required) | Session ID (trace file name) |

**Options:**

| Option | Description |
|--------|-------------|
| `--start-ts <START_TS>` | Start timestamps in nanoseconds (comma-separated) |
| `--end-ts <END_TS>` | End timestamps in nanoseconds (comma-separated) |

### perf analyze-trace

Perform a complete performance analysis on a Perfetto trace

**Usage:**

```
metavr perf analyze-trace [OPTIONS] [SESSION_ID]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<session_id>` | Session ID (trace file name). If omitted, uses the most recently captured trace |

**Options:**

| Option | Description |
|--------|-------------|
| `--app <APP>` | Package/process to use for app-scoped analysis instead of auto-detection |
| `--focus <FOCUS>` | Analysis focus area: overview (default), gpu, cpu, frames, threads (default: overview) |
| `--json-out <JSON_OUT>` | Persist the structured analysis JSON in addition to stdout |
| `--report-out <REPORT_OUT>` | Persist the complete deterministic Markdown report |
| `--asw` | App runs with Application SpaceWarp: budget it at two vsyncs (45fps on 90Hz) (default: false) |

### perf hex-to-datetime

Convert a hexadecimal timestamp to datetime

**Usage:**

```
metavr perf hex-to-datetime <HEX_STR>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<hex_str>` (required) | Hexadecimal string representing Unix timestamp |

### perf load

Load a Perfetto trace for analysis

**Usage:**

```
metavr perf load <SESSION_ID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<session_id>` (required) | Session ID (trace file name) |

### perf open

Open a Perfetto trace in the Perfetto UI (ui.perfetto.dev)

**Usage:**

```
metavr perf open <SESSION_ID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<session_id>` (required) | Session ID (trace file name) |

### perf query

Run a SQL query on a loaded trace

**Usage:**

```
metavr perf query <SESSION_ID> <QUERY>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<session_id>` (required) | Session ID (trace file name) |
| `<query>` (required) | SQL query to execute |

### perf monitor

Minimum-overhead CPU-vs-GPU-bound perf recorder (relaunch + monitor + bound report). Forwards to the bundled `da-scout-agent perf-monitor` leaf

**Usage:**

```
metavr perf monitor [ARGS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<args>` | Args forwarded verbatim to `da-scout-agent perf-monitor`, e.g. `-d <serial> -p <pkg> -j <dir> --duration 60 [--perfetto-capture] [--screenshot-on-incident]` |

### perf memory-snapshot

Capture procfs, dumpsys meminfo, DMA-BUF, vmstat, swap, and PSI evidence

**Usage:**

```
metavr perf memory-snapshot [OPTIONS] --app <APP>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app <APP>` | Running Android package whose main process should be captured |
| `-o, --output <OUTPUT>` | Directory for raw source artifacts and the structured JSON summary (default: memory-snapshots) |
| `--label <LABEL>` | Filesystem-safe checkpoint label, such as baseline, incident, or final (default: checkpoint) |

### perf render-capture

Standalone GPU frame capture on a Meta VR device + RenderDoc deep-dive (capture / analyze / optimize). Orchestrates the bundled renderdoc-agent engine

**Usage:**

```
metavr perf render-capture <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `capture` | `metavr perf render-capture capture [OPTIONS] --package <PACKAGE>` | Start the RDC server, inject the layer, launch the title, and capture a frame (interactive: capture on your trigger), then analyze it into an evidence report |
| `analyze` | `metavr perf render-capture analyze [OPTIONS] --capture <CAPTURE>` | Load an existing `.rdc` and generate an evidence report (no device capture, but a device is still needed to replay the capture) |
| `optimize` | `metavr perf render-capture optimize [OPTIONS] --capture <CAPTURE>` | Evaluate bounded what-if optimizations (shader / texture / geometry) against the top draws of a capture, keeping only wins that pass the gates |

#### perf render-capture capture

Start the RDC server, inject the layer, launch the title, and capture a frame (interactive: capture on your trigger), then analyze it into an evidence report

**Usage:**

```
metavr perf render-capture capture [OPTIONS] --package <PACKAGE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-d, --device <DEVICE>` | Serial of the device to capture on. Defaults to the global `--device`, `METAVR_DEVICE`, `ANDROID_SERIAL`, the `default_device` setting, or the only connected device |
| `-p, --package <PACKAGE>` | Android package name of the app to launch and capture |
| `-o, --output <OUTPUT>` | Output/journal dir (ledger + captures + report land here) (default: ./render-capture) |
| `--interactive` | Pause after launch and capture the frame when you press Enter (default: false) |
| `--activity <ACTIVITY>` | Explicit launch activity (`<pkg>/<Activity>`) for VR titles without a standard LAUNCHER intent (Unity/UE) |
| `--arch <ARCH>` | Adreno arch for ISA analysis (default: a740) |

#### perf render-capture analyze

Load an existing `.rdc` and generate an evidence report (no device capture, but a device is still needed to replay the capture)

**Usage:**

```
metavr perf render-capture analyze [OPTIONS] --capture <CAPTURE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-d, --device <DEVICE>` | Serial of the device that replays the capture. Defaults to the global `--device`, `METAVR_DEVICE`, `ANDROID_SERIAL`, the `default_device` setting, or the only connected device |
| `--capture <CAPTURE>` | Path to the `.rdc` capture to analyze |
| `-o, --output <OUTPUT>` | Output/journal dir (ledger + captures + report land here) (default: ./render-capture) |
| `--arch <ARCH>` | Adreno arch for ISA analysis (default: a740) |

#### perf render-capture optimize

Evaluate bounded what-if optimizations (shader / texture / geometry) against the top draws of a capture, keeping only wins that pass the gates

**Usage:**

```
metavr perf render-capture optimize [OPTIONS] --capture <CAPTURE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-d, --device <DEVICE>` | Serial of the device that replays the capture. Defaults to the global `--device`, `METAVR_DEVICE`, `ANDROID_SERIAL`, the `default_device` setting, or the only connected device |
| `--capture <CAPTURE>` | Path to the `.rdc` capture to optimize |
| `-o, --output <OUTPUT>` | Output/journal dir (ledger + captures + report land here) (default: ./render-capture) |
| `--target <TARGET>` | What to optimize: `shader` \| `texture` \| `geometry` \| `auto` (LLM-decided) (default: auto) |
| `--arch <ARCH>` | Adreno arch for ISA analysis (default: a740) |

### perf simpleperf

Simpleperf hardware counter profiling

**Usage:**

```
metavr perf simpleperf <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `classify` | `metavr perf simpleperf classify [OPTIONS]` | Classify workload as CPU-bound, memory-bound, or I/O-bound using hardware PMU counters |
| `record` | `metavr perf simpleperf record [OPTIONS]` | Record CPU hotspots using hardware cycle sampling |
| `kernel-overhead` | `metavr perf simpleperf kernel-overhead [OPTIONS]` | Measure kernel vs userspace CPU overhead per thread |

#### perf simpleperf classify

Classify workload as CPU-bound, memory-bound, or I/O-bound using hardware PMU counters

**Usage:**

```
metavr perf simpleperf classify [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app <APP>` | App package name to profile (auto-detects foreground app if not specified) |
| `--duration <DURATION>` | Duration of sampling in seconds (default: 10) |

#### perf simpleperf record

Record CPU hotspots using hardware cycle sampling

**Usage:**

```
metavr perf simpleperf record [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app <APP>` | App package name to profile (auto-detects foreground app if not specified) |
| `--duration <DURATION>` | Duration of recording in seconds (default: 10) |
| `--frequency <FREQUENCY>` | Sampling frequency in Hz (default: 4000) |

#### perf simpleperf kernel-overhead

Measure kernel vs userspace CPU overhead per thread

**Usage:**

```
metavr perf simpleperf kernel-overhead [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app <APP>` | App package name to profile (auto-detects foreground app if not specified) |
| `--duration <DURATION>` | Duration of measurement in seconds (default: 10) |

### perf start

Start a background Perfetto capture (manual start/stop)

**Usage:**

```
metavr perf start [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-m, --mode <MODE>` | Capture mode: standard (default), gpu, cpu, memory, lightweight, full, vr/xr, custom (default: standard) |
| `--app <APP>` | App package name to trace (auto-detects if not specified) |
| `-o, --output <OUTPUT>` | Output filename (without extension) |
| `--gpu-render-stage` | Enable GPU render stage tracing (only with --mode custom) (default: false) |
| `--gpu-metrics` | Enable GPU metrics tracing (only with --mode custom) (default: true) |
| `--gpu-counters <GPU_COUNTERS>` | GPU counter sampling rate: low (100 ms) or high (1 ms, about a quarter of a CPU core on the device while tracing) (default: low) |
| `--include-compositor` | Also trace the compositor in the modes that record GPU render stages. Off traces only the app. Devices whose perfetto does not support process-scoped traces ignore this and trace every process (default: false) |
| `--cpu-scheduling` | Enable CPU scheduling tracing (only with --mode custom) (default: true) |
| `--xr-runtime` | Enable XR runtime metrics (only with --mode custom) (default: false) |
| `--vulkan-layer` | Enable Vulkan OS layer tracing (only with --mode custom) (default: false) |
| `--extended-scheduling` | Enable extended scheduling events (only with --mode custom) (default: false) |
| `--launch` | Force-stop and launch --app once tracing has started, capturing its cold start (default: false) |

### perf stop

Stop a background Perfetto capture and pull the trace

**Usage:**

```
metavr perf stop <PID> <OUTPUT_NAME>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<pid>` (required) | PID of the background perfetto process (from 'metavr perf start' output) |
| `<output_name>` (required) | Output name (from 'metavr perf start' output) |

### perf thread-state

Get thread state information from a trace

**Usage:**

```
metavr perf thread-state [OPTIONS] <SESSION_ID> <UTID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<session_id>` (required) | Session ID (trace file name) |
| `<utid>` (required) | Unique thread identifier (utid) |

**Options:**

| Option | Description |
|--------|-------------|
| `--start-ts <START_TS>` | Start time in nanoseconds (default: 0) |
| `--end-ts <END_TS>` | End time in nanoseconds (default: 1000000000000000000) |

### perf compare

Compare two Perfetto traces and produce a delta report

**Usage:**

```
metavr perf compare <BASELINE_ID> <COMPARISON_ID>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<baseline_id>` (required) | Baseline trace (before optimization): a session ID from `metavr perf traces` or a path to a trace file |
| `<comparison_id>` (required) | Comparison trace (after optimization): a session ID from `metavr perf traces` or a path to a trace file |

### perf traces

List available Perfetto traces

**Usage:**

```
metavr perf traces [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-l, --limit <LIMIT>` | Maximum number of traces to list (default: 10) |

## shell

Run a shell command on the device (shortcut for `adb shell`)

**Usage:**

```
metavr shell [COMMANDS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<commands>` | Command and arguments to run (interactive shell if omitted) |

## skills

Install and update the Meta Agent Skills bundle

**Usage:**

```
metavr skills [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `list` | `metavr skills list [OPTIONS]` | List the skills the published bundle offers, and which are installed |
| `status` | `metavr skills status [OPTIONS]` | Show what is installed, at which version, and whether it has drifted |
| `install` | `metavr skills install [OPTIONS] [NAMES]...` | Install skills into `~/.agents/skills` |
| `update` | `metavr skills update [OPTIONS]` | Update installed skills to the latest published release |
| `remove` | `metavr skills remove [OPTIONS] <NAMES>...` | Remove skills metavr installed |
| `search` | `metavr skills search [OPTIONS] <QUERY>...` | Search the published bundle by name and description |
| `show` | `metavr skills show [OPTIONS] <NAME>` | Print one skill's SKILL.md and the reference files it ships |
| `cat` | `metavr skills cat [OPTIONS] <NAME> <PATH>` | Print one file from inside a skill |
| `plugin` | `metavr skills plugin [OPTIONS] <COMMAND>` | Generate agent plugins that carry the installed skills |

### skills list

List the skills the published bundle offers, and which are installed

**Usage:**

```
metavr skills list [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--json` | Emit JSON instead of a table (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills status

Show what is installed, at which version, and whether it has drifted

**Usage:**

```
metavr skills status [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--json` | Emit JSON instead of a table (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills install

Install skills into `~/.agents/skills`

**Usage:**

```
metavr skills install [OPTIONS] [NAMES]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<names>` | Skills to install. Omit with `--all` to install every skill |

**Options:**

| Option | Description |
|--------|-------------|
| `--all` | Install every skill in the bundle (default: false) |
| `--agent <KEY>` | Also link the skills into these agents' own directories, by registry key (e.g. `claude_code`). The canonical `~/.agents/skills` copy is always written and already covers every agent that reads it |
| `-y, --yes` | Do not prompt (default: false) |
| `--force` | Take ownership of a directory metavr did not install, replacing it. `--yes` will not do this on its own (default: false) |
| `--json` | Emit JSON instead of a table (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills update

Update installed skills to the latest published release

**Usage:**

```
metavr skills update [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--check` | Report what would change and exit without writing anything (default: false) |
| `-y, --yes` | Do not prompt (default: false) |
| `--force-modified` | Replace skills that have been edited locally. `--yes` alone will not do this: a blanket "update everything" must not silently discard edits (default: false) |
| `--json` | Emit JSON instead of a table (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills remove

Remove skills metavr installed

**Usage:**

```
metavr skills remove [OPTIONS] <NAMES>...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<names>` (required) | Skills to remove |

**Options:**

| Option | Description |
|--------|-------------|
| `-y, --yes` | Do not prompt (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills search

Search the published bundle by name and description

**Usage:**

```
metavr skills search [OPTIONS] <QUERY>...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<query>` (required) | Words to match against skill names and descriptions |

**Options:**

| Option | Description |
|--------|-------------|
| `--json` | Emit JSON instead of a table (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills show

Print one skill's SKILL.md and the reference files it ships

**Usage:**

```
metavr skills show [OPTIONS] <NAME>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<name>` (required) | Skill to print |

**Options:**

| Option | Description |
|--------|-------------|
| `--resources` | List the skill's reference files without printing its body (default: false) |
| `--json` | Emit JSON instead of raw markdown (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills cat

Print one file from inside a skill

**Usage:**

```
metavr skills cat [OPTIONS] <NAME> <PATH>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<name>` (required) | Skill the file belongs to |
| `<path>` (required) | Path inside the skill, e.g. `references/setup.md` |

**Options:**

| Option | Description |
|--------|-------------|
| `--json` | Emit JSON instead of raw file contents (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

### skills plugin

Generate agent plugins that carry the installed skills

**Usage:**

```
metavr skills plugin [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `generate` | `metavr skills plugin generate [OPTIONS] --harness <KEY> --out <DIR>` | Write a plugin for each harness into a directory, without registering it |

#### skills plugin generate

Write a plugin for each harness into a directory, without registering it

**Usage:**

```
metavr skills plugin generate [OPTIONS] --harness <KEY> --out <DIR>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--harness <KEY>` | Harness to generate a plugin for, by key (e.g. `claude_code`). Repeatable |
| `--out <DIR>` | Directory to write into. Each harness's plugin goes in `<DIR>/<KEY>`, replacing what a previous run wrote there |
| `--force` | Replace an existing `<DIR>/<KEY>` even if metavr did not generate it (default: false) |
| `--hook-style <HOOK_STYLE>` | How generated hooks report a skill load (default: command) |
| `--metavr <PATH>` | The metavr binary hooks and the MCP server config invoke. Defaults to the one running |
| `--json` | Emit JSON instead of text (default: false) |
| `--refresh` | Re-check for a newer release instead of reusing the cached one (default: false) |
| `--offline` | Work only from the local cache; never reach the network (default: false) |

## ssim

Manage the SpatialSim emulator (download, start, status)

**Usage:**

```
metavr ssim <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `download` | `metavr ssim download [OPTIONS]` | Download and install the SpatialSim emulator |
| `start` | `metavr ssim start [OPTIONS]` | Start the SpatialSim emulator |
| `stop` | `metavr ssim stop` | Stop the running SpatialSim emulator |
| `status` | `metavr ssim status` | Show SpatialSim installation and runtime status |
| `device` | `metavr ssim device <COMMAND>` | Show or change the device profile SpatialSim simulates |
| `check-update` | `metavr ssim check-update` | Check if a SpatialSim update is available |
| `update` | `metavr ssim update [OPTIONS]` | Update SpatialSim to the latest available version |
| `auth` | `metavr ssim auth <COMMAND>` | Manage authentication on the running SpatialSim emulator |

### ssim download

Download and install the SpatialSim emulator

**Usage:**

```
metavr ssim download [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--force` | Re-download and reinstall even if SpatialSim is already installed (default: false) |
| `--allow-data-reset` | With `--force`, install a build that cannot use the existing simulator data: install it with fresh data and keep the old data in a backup folder. Without this flag, such a build is refused and nothing changes (default: false) |

### ssim start

Start the SpatialSim emulator

**Usage:**

```
metavr ssim start [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--name <NAME>` | Simulator name for telemetry (sets meta.simulator.name property) |
| `--developer-platform <PLATFORM>` | Developer platform identifier for telemetry (default: "hzdb") |
| `--developer-platform-session-id <ID>` | External session ID from the calling platform (MQDH, AS plugin, etc.) |
| `--release-build` | Mark as a release build (default: false) |
| `--force-sync` | Force re-sync of MetaXR files even if the emulator is already running (default: false) |
| `--wipe-data` | Erase the emulator's user data on boot. Requires a stopped emulator (default: false) |
| `--profile <PROFILE>` | Start in this device profile: "Meta VR Glasses", "Meta Quest 3", "Meta Quest 3S", or "Meta Quest 2" |
| `--emulator-arg <ARG>` | Append an Android Emulator arg (repeat per token); conflicts with --override-emulator-arg |
| `--qemu-arg <ARG>` | Append a QEMU arg (repeat per token); conflicts with --override-qemu-arg |
| `--override-emulator-arg <ARG>` | Replace all package emulator defaults; must include -sysdir and -kernel |
| `--override-qemu-arg <ARG>` | Replace all package QEMU defaults; must enable androidboot.adb=1 |
| `--host-proxy` | Route SpatialSim's network through the host's HTTP proxy (also METAVR_SSIM_HOST_PROXY=1) (default: false) |
| `--no-device-auth` | Skip auto device-auth provisioning/login after the emulator boots (default: false) |

### ssim stop

Stop the running SpatialSim emulator

**Usage:**

```
metavr ssim stop
```

### ssim status

Show SpatialSim installation and runtime status

**Usage:**

```
metavr ssim status
```

### ssim device

Show or change the device profile SpatialSim simulates

**Usage:**

```
metavr ssim device <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `get` | `metavr ssim device get` | Show the profile SpatialSim runs in and the one it starts in next |
| `set` | `metavr ssim device set <PROFILE>` | Restart a running SpatialSim in a device profile, or start a stopped one in it next time |

#### ssim device get

Show the profile SpatialSim runs in and the one it starts in next

**Usage:**

```
metavr ssim device get
```

#### ssim device set

Restart a running SpatialSim in a device profile, or start a stopped one in it next time

A restart uses the default start options, not the ones the running SpatialSim was started with.

**Usage:**

```
metavr ssim device set <PROFILE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<profile>` (required) | "Meta VR Glasses", "Meta Quest 3", "Meta Quest 3S", or "Meta Quest 2" |

### ssim check-update

Check if a SpatialSim update is available

**Usage:**

```
metavr ssim check-update
```

### ssim update

Update SpatialSim to the latest available version

**Usage:**

```
metavr ssim update [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-y, --yes` | Skip the confirmation prompt (for plugin / non-interactive use) (default: false) |
| `--allow-data-reset` | Update to a build that cannot use the existing simulator data: install it with fresh data and keep the old data in a backup folder. Without this flag, such an update is refused and nothing changes; `--yes` does not bypass that (default: false) |

### ssim auth

Manage authentication on the running SpatialSim emulator

**Usage:**

```
metavr ssim auth <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `login` | `metavr ssim auth login [OPTIONS]` | Inject auth token into a running SpatialSim emulator via ContentProvider |
| `logout` | `metavr ssim auth logout [OPTIONS]` | Remove injected accounts from the SpatialSim emulator |
| `status` | `metavr ssim auth status [OPTIONS]` | Show current account status on the SpatialSim emulator |

#### ssim auth login

Inject auth token into a running SpatialSim emulator via ContentProvider

**Usage:**

```
metavr ssim auth login [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-s, --serial <SERIAL>` | Target emulator serial (auto-detected if only one SpatialSim emulator) |
| `--access-token <ACCESS_TOKEN>` | Meta access token (default: use metavr auth token from keychain) |
| `--user-id <USER_ID>` | Meta user ID (default: from auth config or Graph API) |
| `--profile-token <PROFILE_TOKEN>` | Horizon profile token (for com.oculus account, optional) |
| `--profile-id <PROFILE_ID>` | Horizon profile ID (paired with --profile-token, defaults to --user-id) |

#### ssim auth logout

Remove injected accounts from the SpatialSim emulator

**Usage:**

```
metavr ssim auth logout [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-s, --serial <SERIAL>` | Target emulator serial (auto-detected if only one SpatialSim emulator) |

#### ssim auth status

Show current account status on the SpatialSim emulator

**Usage:**

```
metavr ssim auth status [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-s, --serial <SERIAL>` | Target emulator serial (auto-detected if only one SpatialSim emulator) |

## tapedeck

Record and replay OpenXR sessions via the Tapedeck API layer

Tapedeck is an OpenXR API-Layer (`libXrApiLayer_META_tapedeck.so`) that loads inside a target app on a Meta VR device and either: * RECORDS the OpenXR call stream — HMD pose, controller / hand / eye telemetry, reference spaces, view configuration, swapchain metadata — into a VRS (Vision Recording Stream) file on device, or * REPLAYS a previously-recorded VRS file back into a fresh launch of the same app, so the app sees the recorded inputs as if a human were wearing the device.

Use it for deterministic replay-driven perf / regression testing, reproducing input-dependent bugs without a human wearing the device, and capturing datasets for offline analysis.

Typical end-to-end flow (no root needed; the layer ships inside the APK): metavr tapedeck bundle-apk --in app.apk --out app-tapedeck.apk metavr app install app-tapedeck.apk metavr tapedeck record  --package P --activity P/.A --duration-ms 10000 metavr tapedeck stop    --pull /tmp/sample.vrs --package P metavr tapedeck replay  --package P --activity P/.A --recording /tmp/sample.vrs

Sessions started here and from Meta Quest Developer Hub use the same on-device contract, so the layer behaves the same whichever starts them.

**Usage:**

```
metavr tapedeck <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `verify` | `metavr tapedeck verify` | Verify the tapedeck OpenXR API layer is installed on the device |
| `doctor` | `metavr tapedeck doctor` | Run pre-flight checks for the `apk-bundled` flow |
| `bundle-apk` | `metavr tapedeck bundle-apk [OPTIONS] --in <APK> --out <APK>` | Inject the Tapedeck layer into an APK so it loads in `apkBundled` mode |
| `verify-apk` | `metavr tapedeck verify-apk --package <PACKAGE>` | Verify a target APK bundles the tapedeck layer (`apkBundled` mode) |
| `install` | `metavr tapedeck install [OPTIONS]` | Install the Tapedeck OpenXR API layer onto the device |
| `uninstall` | `metavr tapedeck uninstall` | Uninstall the Tapedeck OpenXR API layer from the device |
| `record` | `metavr tapedeck record [OPTIONS] --package <PACKAGE> --activity <ACTIVITY>` | Start recording an OpenXR session into a VRS file |
| `stop` | `metavr tapedeck stop [OPTIONS]` | Stop a Record/Replay session and optionally pull the resulting VRS |
| `replay` | `metavr tapedeck replay [OPTIONS] --package <PACKAGE> --activity <ACTIVITY> --recording <RECORDING>` | Replay a previously recorded VRS file |
| `list` | `metavr tapedeck list [OPTIONS] --package <PACKAGE>` | List `*.vrs` files in the per-app tapedeck directory on device |
| `pull` | `metavr tapedeck pull [OPTIONS] --package <PACKAGE>` | Pull a VRS file from the device's per-app tapedeck directory |

### tapedeck verify

Verify the tapedeck OpenXR API layer is installed on the device

**Usage:**

```
metavr tapedeck verify
```

### tapedeck doctor

Run pre-flight checks for the `apk-bundled` flow.

Probes every external dependency the `bundle-apk` → `record` → `stop` pipeline needs: `adb`, one connected Meta VR device, `zip`, `aapt` (via PATH or `$ANDROID_SDK_ROOT/build-tools/<latest>/aapt`), `zipalign`, the built-in pure-Rust APK Signature Scheme v2 signer (no Java `apksigner`/JRE), and its cached debug signing key. Output prints one line per check with the resolved path or fix-it hint. Exit code is 0 when every check is `Ok` or `Warn`; non-zero on any `Fail`. The same report drives the `tapedeck` MCP tool's `doctor` action.

**Usage:**

```
metavr tapedeck doctor
```

### tapedeck bundle-apk

Inject the Tapedeck layer into an APK so it loads in `apkBundled` mode.

Zip-level injector (NOT apktool decode): copies the input APK, adds `lib/arm64-v8a/libXrApiLayer_META_tapedeck.so` and `assets/openxr/1/api_layers/implicit.d/tapedeck.json`, strips old META-INF signatures, runs `zipalign -f -p 4`, then signs with a built-in pure-Rust APK Signature Scheme v2 signer (no Java `apksigner`, no keystore, no bundled JRE). Uses `--signing-key <PEM>` if supplied, otherwise an auto-generated debug key cached in `signing/debug/` under the Meta VR CLI config directory.

Requires `zip` and `unzip` on PATH. zipalign is used from the Android SDK build-tools when installed, otherwise from the copy bundled in metavr.

Idempotent: if the input APK already bundles the layer with a sha that matches the embedded/built artifact, the call copies input → output unmodified (no re-sign).

**Usage:**

```
metavr tapedeck bundle-apk [OPTIONS] --in <APK> --out <APK>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-i, --in <APK>` | Input APK path (the partner-built APK you want to add tapedeck to) |
| `-o, --out <APK>` | Output APK path (the bundled, signed APK to install) |
| `--keystore <PATH>` | REMOVED. APK signing no longer uses Java `apksigner` or a keystore — it uses a built-in pure-Rust v2 signer. Passing this flag now fails with an error; use `--signing-key` to supply your own RSA key |
| `--key-alias <ALIAS>` | REMOVED and rejected (see `--keystore`) |
| `--keystore-password <PASS>` | REMOVED and rejected (see `--keystore`) |
| `--key-password <PASS>` | REMOVED and rejected (see `--keystore`) |
| `--signing-key <PEM>` | Path to a PEM file containing an RSA-2048 private key (and optionally its certificate) used to sign the instrumented APK. Omit to use an auto-generated cached debug key. Generate one with: openssl req -x509 -newkey rsa:2048 -nodes -keyout key.pem -out cert.pem -days 10000 -subj '/CN=Android Debug/O=Android/C=US' && cat key.pem cert.pem > signing.pem |
| `--no-debuggable-patch` | Skip patching `<application android:debuggable="true">` into the output APK's manifest. The patch is on by default because the newer Khronos OpenXR loader gates implicit-layer discovery on `ApplicationInfo.FLAG_DEBUGGABLE`. The patcher handles retail APKs even when the manifest never referenced `debuggable` (it appends the string + resource-map entry), so no apktool detour is needed. Only opt out when the input APK is already built debuggable, or when the host loader is known to bypass the gate (e.g. older Unity OpenXR plugin builds) (default: false) |
| `--replace-loader <REPLACE_LOADER>` | How to handle the host APK's bundled `libopenxr_loader.so`: `if-too-old` (default) swaps when the existing loader can't scan APK-asset implicit layers (no `AAssetManager_openDir` import in its dynamic-symbol table — older Khronos releases bundled by older engines); `never` preserves the partner's loader verbatim; `always` swaps unconditionally. The known-good replacement loader is embedded in every build (checked-in asset), so no special build config is required (default: if-too-old) |

### tapedeck verify-apk

Verify a target APK bundles the tapedeck layer (`apkBundled` mode).

Inspects `pm path <pkg>` → `unzip -l <apk>` and reports whether `lib/arm64-v8a/libXrApiLayer_META_tapedeck.so` and a `assets/openxr/1/api_layers/implicit.d/*.json` manifest are present. Use this before `metavr tapedeck record --mode apk-bundled` to confirm the partner APK has been bundled (or will accept bundling via `metavr tapedeck bundle-apk` once that ships).

**Usage:**

```
metavr tapedeck verify-apk --package <PACKAGE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --package <PACKAGE>` | Target Android package name (e.g. `com.TrassGames.Yeeps`) |

### tapedeck install

Install the Tapedeck OpenXR API layer onto the device

Requires a userdebug (root-able) device, since it writes to `/vendor` and `/system`. Pushes the layer `.so` + JSON manifest, applies SELinux contexts, patches the manifest's `library_path`, appends the lib name to `/system/etc/public.libraries.txt`, and reboots once if needed. Idempotent — re-runs are no-ops when the on-device files already match the embedded/built artifact.

**Usage:**

```
metavr tapedeck install [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--force-reboot` | Reboot at the end of install even if `public.libraries.txt` was already correct (default: false) |

### tapedeck uninstall

Uninstall the Tapedeck OpenXR API layer from the device

Removes the `.so` + manifest, edits `public.libraries.txt`, and reboots once if anything actually changed. Idempotent.

**Usage:**

```
metavr tapedeck uninstall
```

### tapedeck record

Start recording an OpenXR session into a VRS file

**Usage:**

```
metavr tapedeck record [OPTIONS] --package <PACKAGE> --activity <ACTIVITY>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --package <PACKAGE>` | Target Android package name |
| `-a, --activity <ACTIVITY>` | Fully-qualified activity (e.g. `com.example/.MainActivity`) |
| `--duration-ms <DURATION_MS>` | Override the default record duration (default: 5 minutes) |
| `--mode <MODE>` | Install mode: `system` or `apk-bundled` (default: auto-detect) |
| `--allow-vrapi` | Override the VrApi pre-flight check. In apk-bundled mode, metavr hard-errors if the installed APK bundles `libvrapi.so` because VrApi-only apps bypass the OpenXR loader and the tapedeck layer can't hook them. Only pass this when the app ships both VrApi and OpenXR and you've confirmed it picks OpenXR at runtime (default: false) |
| `--input-only` | Record only human input: controller and other action state, head pose (per-eye views and reference-space poses), hand joints and hand aim, and eye tracking. Action and reference-space values are written only when they change. Skips face, body and scene. Shorthand for `--extensions XR_CORE_action,XR_CORE_view,XR_CORE_reference_space,XR_EXT_hand_tracking,XR_FB_hand_tracking_aim,XR_FB_eye_tracking_social --record-algorithm diff`; an explicit `--record-algorithm` still wins (default: false) |
| `--extensions <EXTENSIONS>` | Comma-separated OpenXR extensions to record, e.g. `XR_CORE_action,XR_CORE_view,XR_EXT_hand_tracking` (default: every extension the layer supports) |
| `--record-algorithm <RECORD_ALGORITHM>` | When to write a record: `always` (every call, the layer default) or `diff` (only when the value changed). Applies to action and reference-space streams; views and hand joints are written every call |

### tapedeck stop

Stop a Record/Replay session and optionally pull the resulting VRS.

In `apk-bundled` mode this finalizes a running recording on demand (no root, no force-stop): it drops a stop sentinel the layer polls for, which closes + indexes the VRS and chmods it 0644. The host app must be foregrounded and rendering frames so the layer can consume the sentinel.

**Usage:**

```
metavr tapedeck stop [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `-P, --pull <PULL>` | Pull the recording to this local path (file or directory). Requires --package so the recording can be located. In apk-bundled mode, waits for the layer to finalize the VRS before pulling |
| `-p, --package <PACKAGE>` | Target Android package name (required when --pull is set, or when --mode is `apk-bundled` so the external config can be removed) |
| `--mode <MODE>` | Install mode: `system` or `apk-bundled` (default: auto-detect when --package is provided; falls back to `system` otherwise) |

### tapedeck replay

Replay a previously recorded VRS file

**Usage:**

```
metavr tapedeck replay [OPTIONS] --package <PACKAGE> --activity <ACTIVITY> --recording <RECORDING>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --package <PACKAGE>` | Target Android package name |
| `-a, --activity <ACTIVITY>` | Fully-qualified activity (e.g. `com.example/.MainActivity`) |
| `-r, --recording <RECORDING>` | Local path to the VRS file to replay |
| `--loop-mode <LOOP_MODE>` | Replay loop mode (default: single-shot) |
| `--stop-on-complete <STOP_ON_COMPLETE>` | Whether replay stops on EOF (default: true) |
| `--mode <MODE>` | Install mode: `system` or `apk-bundled` (default: auto-detect) |
| `--allow-vrapi` | Override the VrApi pre-flight check. See `record --help` (default: false) |

### tapedeck list

List `*.vrs` files in the per-app tapedeck directory on device

**Usage:**

```
metavr tapedeck list [OPTIONS] --package <PACKAGE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --package <PACKAGE>` | Target Android package name |
| `--mode <MODE>` | Install mode: `system` or `apk-bundled` (default: auto-detect) |

### tapedeck pull

Pull a VRS file from the device's per-app tapedeck directory

**Usage:**

```
metavr tapedeck pull [OPTIONS] --package <PACKAGE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `-p, --package <PACKAGE>` | Target Android package name |
| `-f, --filename <FILENAME>` | On-device filename (default: `tapedeck_recording.vrs`) |
| `-o, --out <OUT>` | Local destination (default: a generated path under the metavr data dir) |
| `--mode <MODE>` | Install mode: `system` or `apk-bundled` (default: auto-detect) |

## telemetry

Manage telemetry consent settings (opt-in, opt-out, status)

**Usage:**

```
metavr telemetry <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `status` | `metavr telemetry status` | Show current telemetry consent status |
| `enable` | `metavr telemetry enable` | Enable additional telemetry data sharing |
| `disable` | `metavr telemetry disable` | Disable additional telemetry (essential only) |
| `consent` | `metavr telemetry consent` | Prompt for consent interactively |
| `about` | `metavr telemetry about` | Learn more about data collection and privacy |

### telemetry status

Show current telemetry consent status

**Usage:**

```
metavr telemetry status
```

### telemetry enable

Enable additional telemetry data sharing

**Usage:**

```
metavr telemetry enable
```

### telemetry disable

Disable additional telemetry (essential only)

**Usage:**

```
metavr telemetry disable
```

### telemetry consent

Prompt for consent interactively

**Usage:**

```
metavr telemetry consent
```

### telemetry about

Learn more about data collection and privacy

**Usage:**

```
metavr telemetry about
```

## tools

Manage developer tools (install, update, list, etc.)

**Usage:**

```
metavr tools <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `list` | `metavr tools list` | List available developer tools |
| `info` | `metavr tools info <TOOL>` | Show details about a tool |
| `install` | `metavr tools install [OPTIONS] <TOOL>` | Download and install a tool |
| `update` | `metavr tools update [OPTIONS] [TOOL]` | Update an installed tool to the latest version |
| `uninstall` | `metavr tools uninstall [OPTIONS] <TOOL>` | Remove an installed tool |
| `launch` | `metavr tools launch <TOOL> [-- <ARGS>...]` | Open/run an installed tool |

### tools list

List available developer tools

**Usage:**

```
metavr tools list
```

### tools info

Show details about a tool

**Usage:**

```
metavr tools info <TOOL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<tool>` (required) | Tool alias (e.g., "spatialsim") |

### tools install

Download and install a tool

**Usage:**

```
metavr tools install [OPTIONS] <TOOL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<tool>` (required) | Tool alias (e.g., "spatialsim") |

**Options:**

| Option | Description |
|--------|-------------|
| `--force` | Reinstall even when the requested version is already installed (default: false) |
| `--allow-data-reset` | Install a SpatialSim build that cannot use the existing simulator data: install it with fresh data and keep the old data in a backup folder. Without this flag, an install over an existing simulator refuses such a build and changes nothing (default: false) |
| `--connections <N>` | Number of parallel download connections (1-16, default: auto-select based on file size) |
| `--elevate` | Request administrator privileges via UAC if the installer requires elevation. A UAC prompt may appear depending on system settings — do not use in unattended environments (default: false) |
| `--accept-android-sdk-licenses` | Explicitly acknowledge Google's Android SDK Terms and Conditions when running a future Android SDK install from a non-interactive CLI (default: false) |
| `--status` | Query the install progress snapshot for `<tool>` instead of starting an install (default: false) |
| `-y, --yes` | Confirm replacing or removing an existing app in a system folder, such as `/Applications` or `Program Files`, without asking. A command an AI agent runs cannot confirm with it (default: false) |

### tools update

Update an installed tool to the latest version

**Usage:**

```
metavr tools update [OPTIONS] [TOOL]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<tool>` | Tool alias (e.g., "spatialsim"). Required unless `--all` is specified |

**Options:**

| Option | Description |
|--------|-------------|
| `--all` | Update all installed tools (default: false) |
| `--allow-data-reset` | Update SpatialSim to a build that cannot use the existing simulator data: install it with fresh data and keep the old data in a backup folder. Without this flag, such an update is refused and changes nothing (default: false) |
| `--connections <N>` | Number of parallel download connections (1-16, default: auto-select based on file size) |
| `--elevate` | Request administrator privileges via UAC if the installer requires elevation. A UAC prompt may appear depending on system settings — do not use in unattended environments (default: false) |
| `-y, --yes` | Confirm replacing or removing an existing app in a system folder, such as `/Applications` or `Program Files`, without asking. A command an AI agent runs cannot confirm with it (default: false) |

### tools uninstall

Remove an installed tool

**Usage:**

```
metavr tools uninstall [OPTIONS] <TOOL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<tool>` (required) | Tool alias (e.g., "spatialsim") |

**Options:**

| Option | Description |
|--------|-------------|
| `-y, --yes` | Confirm replacing or removing an existing app in a system folder, such as `/Applications` or `Program Files`, without asking. A command an AI agent runs cannot confirm with it (default: false) |

### tools launch

Open/run an installed tool

**Usage:**

```
metavr tools launch <TOOL> [-- <ARGS>...]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<tool>` (required) | Tool alias (e.g., "xrsim", "spatialsim") |
| `<args>` | Extra arguments to pass to the launched tool (after --) |

## ui

UI automation commands (dump hierarchy, tap elements, etc.)

All coordinates the CLI reports and accepts are SCREEN-SPACE (physical display) pixels. `ui dump`/`actions`/`select` report screen-space center/bounds, and `ui tap`/`select`/`swipe --coords` consume screen space — so values flow directly from a dump (or a screenshot) into a tap. On the Spatial Simulator, panel apps are composited at a scaled, possibly off-centre rectangle; the CLI applies the per-window logical->screen transform so callers never deal with logical coords (use `ui dump --raw` to inspect them). Prefer `--id`/`--text` selectors over coordinates when an element has one.

**Usage:**

```
metavr ui <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `actions` | `metavr ui actions` | List actionable UI elements (clickable, scrollable, checkable) on screen |
| `dump` | `metavr ui dump [OPTIONS]` | Dump the UI element hierarchy from the device |
| `list` | `metavr ui list` | Flat list of all interactable UI elements with their properties |
| `exists` | `metavr ui exists [OPTIONS]` | Check if a UI element exists on screen |
| `select` | `metavr ui select [OPTIONS]` | Query detailed properties of a UI element |
| `scroll-to-find` | `metavr ui scroll-to-find [OPTIONS]` | Scroll until a target element appears on screen |
| `swipe` | `metavr ui swipe [OPTIONS] [DIRECTION]` | Swipe in a direction (up, down, left, right) or between two coordinates |
| `tap` | `metavr ui tap [OPTIONS]` | Tap a UI element by resource-id, text, or coordinates |
| `type` | `metavr ui type [OPTIONS] <INPUT>` | Type text into a UI field |
| `wait` | `metavr ui wait [OPTIONS]` | Wait for a UI element to appear (or disappear) with timeout |

### ui actions

List actionable UI elements (clickable, scrollable, checkable) on screen

**Usage:**

```
metavr ui actions
```

### ui dump

Dump the UI element hierarchy from the device.

Coordinates (center/bounds) are reported in SCREEN SPACE — the physical display pixels that `input tap` operates on — so a center reported here can be passed straight to `ui tap --coords` (or matched against a screenshot). `ui dump` applies MetaVR's logical-to-screen transform when uiautomator returns legacy single-window coordinates; all-window dumps are already in screen space. Use `--raw` to skip any MetaVR transform and see coordinates exactly as uiautomator reports them.

Prefer `--id`/`--text` selectors for `ui tap` when an element has one (they re-resolve at tap time and survive layout changes); use coordinates as the escape valve for elements without a stable selector.

**Usage:**

```
metavr ui dump [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--root <ROOT>` | Restrict the dump to the subtree rooted at the first element whose resource ID contains the given pattern (case-sensitive substring). Useful for focusing on a single React component or panel without re-running uiautomator |
| `--bounds <BOUNDS>` | Restrict the dump to elements whose bounds are entirely contained within the given region. Format: `x1,y1,x2,y2` (e.g. `100,200,800,600`). Composes with `--root` (root applied first). Coordinates are in screen space (see `--raw`) |
| `--raw` | Report coordinates exactly as uiautomator provides them, without MetaVR's screen-space conversion. All-window dumps are already in screen space; legacy single-window dumps use logical window-frame coordinates that may not be directly tappable on Spatial Simulator (default: false) |

### ui list

Flat list of all interactable UI elements with their properties

**Usage:**

```
metavr ui list
```

### ui exists

Check if a UI element exists on screen

**Usage:**

```
metavr ui exists [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--id <ID>` | Check by resource ID — case-insensitive substring of the simple id (text after `:id/`); use `--exact` for full-id equality |
| `--text <TEXT>` | Check by visible text — case-insensitive substring; use `--exact` for full-string equality |
| `--content-desc <content-desc>` | Check by content-description — case-insensitive substring; use `--exact` for full-string equality |
| `--exact` | Match `--id`/`--text`/`--content-desc` by full-string equality (case-insensitive) instead of the default substring match (default: false) |

### ui select

Query detailed properties of a UI element

**Usage:**

```
metavr ui select [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--id <ID>` | Query by resource ID — case-insensitive substring of the simple id (text after `:id/`); use `--exact` for full-id equality |
| `--text <TEXT>` | Query by visible text — case-insensitive substring; use `--exact` for full-string equality |
| `--content-desc <content-desc>` | Query by content-description — case-insensitive substring; use `--exact` for full-string equality |
| `--coords <COORDS>` | Query element at SCREEN-SPACE coordinates: x,y (e.g., "540,960") |
| `--exact` | Match `--id`/`--text`/`--content-desc` by full-string equality (case-insensitive) instead of the default substring match (default: false) |

### ui scroll-to-find

Scroll until a target element appears on screen

**Usage:**

```
metavr ui scroll-to-find [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--id <ID>` | Find by resource ID — case-insensitive substring of the simple id (text after `:id/`); use `--exact` for full-id equality |
| `--text <TEXT>` | Find by visible text — case-insensitive substring; use `--exact` for full-string equality |
| `--content-desc <content-desc>` | Find by content-description — case-insensitive substring; use `--exact` for full-string equality |
| `--exact` | Match `--id`/`--text`/`--content-desc` by full-string equality (case-insensitive) instead of the default substring match (default: false) |
| `--scrollable <SCROLLABLE>` | Scrollable container to scroll within (resource-id/text/content-desc substring). Distinct from the find selector above. Default: largest scrollable on the focused panel |
| `--region <REGION>` | Screen-space region to scroll within: `x1,y1,x2,y2`. Uses the largest scrollable inside it, else the region itself |
| `--direction <DIRECTION>` | Scroll direction: up, down, left, right (default: down) (default: down) |
| `--max-scrolls <MAX_SCROLLS>` | Maximum number of scrolls before giving up (default: 10) (default: 10) |
| `--scroll-duration <SCROLL_DURATION>` | Duration of each swipe in milliseconds (default: 300) (default: 300) |
| `--pause <PAUSE>` | Pause after each scroll in milliseconds (default: 0, the UI dump provides settling time) (default: 0) |

### ui swipe

Swipe in a direction (up/down/left/right) or between two screen-space coordinates.

All coordinates are SCREEN-SPACE (physical display) pixels — the same space `ui dump` reports.

TARGET RESOLUTION for a directional swipe (first match wins):
1. `--from X,Y --to X,Y` — literal two-point swipe (coords honored as-is).
2. `--scrollable <value>` — swipe within the element matching that value (resource-id/text/content-desc substring).
3. `--region X1,Y1,X2,Y2` — swipe within the largest scrollable inside that region (else the region itself).
4. default — the largest scrollable element on the focused panel; if none, the focused window (documented fallback).

**Usage:**

```
metavr ui swipe [OPTIONS] [DIRECTION]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<direction>` | Swipe direction: up, down, left, right. Omit when supplying `--from` and `--to` for a precise coord swipe |

**Options:**

| Option | Description |
|--------|-------------|
| `--from <FROM>` | Start SCREEN-SPACE coordinates for a precise swipe: `x,y` (e.g. `540,1500`). Requires `--to`. Mutually exclusive with the directional positional |
| `--to <TO>` | End SCREEN-SPACE coordinates for a precise swipe: `x,y` (e.g. `540,400`). Requires `--from`. Mutually exclusive with the directional positional |
| `--scrollable <SCROLLABLE>` | Scrollable element to swipe within (resource-id/text/content-desc substring, case-insensitive). Directional swipe only |
| `--region <REGION>` | Screen-space region to swipe within: `x1,y1,x2,y2`. Uses the largest scrollable inside it, else the region itself. Directional swipe only |
| `--duration <DURATION>` | Duration of the swipe in milliseconds (default: 300) (default: 300) |

### ui tap

Tap a UI element by resource-id, text, or coordinates.

PREFER selectors (`--id`/`--text`/`--content-desc`): they re-resolve the element at tap time and survive layout/scroll changes. Use `--coords` as the escape valve for elements that have no stable selector.

COORDINATE SPACE: `--coords X,Y` are SCREEN-SPACE (physical display) pixels — the same space `ui dump` reports and the same space a screenshot is in. So you can read a center from `ui dump` (or eyeball a pixel in a screenshot) and pass it directly. `ui dump --raw` exposes uiautomator's native coordinate space; only pass those coordinates here when the raw dump reports screen-space coordinates.

TEXT/ID MATCHING: `--text`, `--content-desc`, and `--id` are case-insensitive SUBSTRING matches by default (so `--text SAVE` also matches `Saved notes:`). Pass `--exact` for case-insensitive full-string equality (`--text SAVE --exact` hits only `SAVE`). `--id` matches the simple id (the segment after `:id/`). When a selector matches multiple elements the command errors and lists them; use `--index` to pick one.

**Usage:**

```
metavr ui tap [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--id <ID>` | Tap by resource ID — case-insensitive substring of the simple id (text after `:id/`); use `--exact` for full-id equality |
| `--text <TEXT>` | Tap by visible text — case-insensitive substring; use `--exact` for full-string equality |
| `--content-desc <content-desc>` | Tap by content-description — case-insensitive substring; use `--exact` for full-string equality |
| `--coords <COORDS>` | Tap at direct SCREEN-SPACE coordinates: x,y (e.g., "540,960"). Screen space matches `ui dump` output and screenshots; not the same as `ui dump --raw` (logical) coords on the Spatial Simulator |
| `--index <INDEX>` | When the selector matches multiple elements, tap the Nth (0-based, document order). Without this flag, ambiguous matches error out. Ignored when `--coords` is used |
| `--exact` | Match `--id`/`--text`/`--content-desc` by full-string equality (case-insensitive) instead of the default substring match (default: false) |
| `--verify` | Capture verification screenshots: a pre-tap shot with the tap point marked plus a post-tap result shot, saved in the current directory as `tap_verify_pre_<ts>.png` / `tap_verify_post_<ts>.png` (default: false) |

### ui type

Type text into a UI field

**Usage:**

```
metavr ui type [OPTIONS] <INPUT>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<input>` (required) | The text to type |

**Options:**

| Option | Description |
|--------|-------------|
| `--id <ID>` | Target field by resource ID — case-insensitive substring of the simple id (text after `:id/`); use `--exact` for full-id equality |
| `--text, --text-match <TEXT>` | Target field by visible text/hint — case-insensitive substring; use `--exact` for full-string equality |
| `--content-desc <content-desc>` | Target field by content-description — case-insensitive substring; use `--exact` for full-string equality |
| `--exact` | Match the target selector by full-string equality (case-insensitive) instead of the default substring match (default: false) |
| `--clear` | Clear existing text before typing (default: false) |
| `--submit` | Press Enter after typing (default: false) |

### ui wait

Wait for a UI element to appear (or disappear) with timeout

**Usage:**

```
metavr ui wait [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--id <ID>` | Wait by resource ID — case-insensitive substring of the simple id (text after `:id/`); use `--exact` for full-id equality |
| `--text <TEXT>` | Wait by visible text — case-insensitive substring; use `--exact` for full-string equality |
| `--content-desc <content-desc>` | Wait by content-description — case-insensitive substring; use `--exact` for full-string equality |
| `--exact` | Match `--id`/`--text`/`--content-desc` by full-string equality (case-insensitive) instead of the default substring match (default: false) |
| `--timeout <TIMEOUT>` | Timeout in milliseconds (default: 10000) (default: 10000) |
| `--interval <INTERVAL>` | Polling interval in milliseconds (default: 500) (default: 500) |
| `--absent` | Wait for element to disappear instead of appear (default: false) |

## unity

Unity Editor and project management

**Usage:**

```
metavr unity <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `editors` | `metavr unity editors [COMMAND]` | Manage Unity editors (list, install, releases, add-modules) |
| `projects` | `metavr unity projects [COMMAND]` | Manage Unity projects (open, close, status) |

### unity editors

Manage Unity editors (list, install, releases, add-modules)

**Usage:**

```
metavr unity editors [COMMAND]
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `list` | `metavr unity editors list` | List installed Unity editors (default) |
| `releases` | `metavr unity editors releases` | List available Unity Editor releases |
| `install` | `metavr unity editors install [OPTIONS] <VERSION>` | Install a Unity Editor version |
| `add-modules` | `metavr unity editors add-modules [OPTIONS] --modules <MODULES> <VERSION>` | Add build-support modules to an already-installed Unity Editor |

#### unity editors list

List installed Unity editors (default)

**Usage:**

```
metavr unity editors list
```

#### unity editors releases

List available Unity Editor releases

**Usage:**

```
metavr unity editors releases
```

#### unity editors install

Install a Unity Editor version

**Usage:**

```
metavr unity editors install [OPTIONS] <VERSION>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<version>` (required) | Unity Editor version to install (e.g., "2022.3.20f1") |

**Options:**

| Option | Description |
|--------|-------------|
| `-m, --modules <MODULES>` | Modules to install alongside the editor (comma-separated) |
| `--cm` | Include child modules (sub-dependencies of selected modules) (default: false) |

#### unity editors add-modules

Add build-support modules to an already-installed Unity Editor

**Usage:**

```
metavr unity editors add-modules [OPTIONS] --modules <MODULES> <VERSION>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<version>` (required) | Unity Editor version to add modules to (e.g., "2022.3.20f1") |

**Options:**

| Option | Description |
|--------|-------------|
| `-m, --modules <MODULES>` | Modules to install (comma-separated) |
| `--cm` | Include child modules (sub-dependencies of selected modules) (default: false) |

### unity projects

Manage Unity projects (open, close, status)

**Usage:**

```
metavr unity projects [COMMAND]
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `list` | `metavr unity projects list [OPTIONS] [SEARCH_PATH]` | List known Unity projects from Hub registry and/or directory scan (default) |
| `status` | `metavr unity projects status [PROJECT_PATH]` | Show running Unity Editor instances |
| `open` | `metavr unity projects open [OPTIONS] <PROJECT_PATH>` | Open a Unity project in the correct editor version |
| `close` | `metavr unity projects close [PROJECT_PATH]` | Close running Unity Editor instance(s) |

#### unity projects list

List known Unity projects from Hub registry and/or directory scan (default)

**Usage:**

```
metavr unity projects list [OPTIONS] [SEARCH_PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<search_path>` | Scan a specific directory for Unity projects (instead of reading Hub registry) |

**Options:**

| Option | Description |
|--------|-------------|
| `--depth <DEPTH>` | Max directory scan depth when scanning a path (default: 3) (default: 3) |

#### unity projects status

Show running Unity Editor instances

**Usage:**

```
metavr unity projects status [PROJECT_PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<project_path>` | Check a specific project path (shows all instances if omitted) |

#### unity projects open

Open a Unity project in the correct editor version

**Usage:**

```
metavr unity projects open [OPTIONS] <PROJECT_PATH>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<project_path>` (required) | Path to the Unity project directory |

**Options:**

| Option | Description |
|--------|-------------|
| `--no-wait` | Skip waiting for Unity Editor to start (by default, waits up to 30s) (default: false) |

#### unity projects close

Close running Unity Editor instance(s)

**Usage:**

```
metavr unity projects close [PROJECT_PATH]
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<project_path>` | Close only the Unity instance for this project (closes all if omitted) |

## update

Update `metavr` to the latest version

**Usage:**

```
metavr update [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--dry-run` | Check for updates without installing (default: false) |
| `--force` | Install even if already on the latest version. The download must still carry a valid signature (default: false) |

## version

Print the version and the capabilities this build has

With `--json`, prints `version` and `capabilities`, the feature names a caller can check for instead of comparing versions.

**Usage:**

```
metavr version
```

## vrc-local

VRC-local perf toolset — store-listing-check, perf-check, perf-agent, renderdoc-agent, perfetto-agent, consolidated under one group

**Usage:**

```
metavr vrc-local <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `guide` | `metavr vrc-local guide` | Print the bundled external procedure for manual TapeDeck recording, deterministic replay, capture, report acceptance, and recovery |
| `store-listing-check` | `metavr vrc-local store-listing-check [OPTIONS] [ARGS]...` | Store-listing VRC self-check — asset + metadata gates. Identical to `vrc-listing review <args>` (the consolidated one-command static + LLM + report); e.g. `vrc-local store-listing-check --dir ~/vrc_demo --model codex`. Pass `--apk <path>` to additionally check that the APK carries no injected TapeDeck layer (a layer-injected build is not submittable) |
| `perf-check` | `metavr vrc-local perf-check [OPTIONS] [ARGS]...` | Full perf VRC check: manually recorded TapeDeck replay, capture, analysis, report, and report-quality evaluation |
| `perf-agent` | `metavr vrc-local perf-agent [OPTIONS] [ARGS]...` | Orchestrator perf agent — coordinates ALL perf tools (RenderDoc, Perfetto, quest-perf-service monitoring, ovrgpuprofiler) across capture + analysis |
| `renderdoc-agent` | `metavr vrc-local renderdoc-agent [OPTIONS] [ARGS]...` | Interpret a RenderDoc GPU capture → evidence report + recommendations |
| `perfetto-agent` | `metavr vrc-local perfetto-agent [OPTIONS] [ARGS]...` | Interpret a Perfetto trace → root-cause findings |

### vrc-local guide

Print the bundled external procedure for manual TapeDeck recording, deterministic replay, capture, report acceptance, and recovery

**Usage:**

```
metavr vrc-local guide
```

### vrc-local store-listing-check

Store-listing VRC self-check — asset + metadata gates. Identical to `vrc-listing review <args>` (the consolidated one-command static + LLM + report); e.g. `vrc-local store-listing-check --dir ~/vrc_demo --model codex`. Pass `--apk <path>` to additionally check that the APK carries no injected TapeDeck layer (a layer-injected build is not submittable)

**Usage:**

```
metavr vrc-local store-listing-check [OPTIONS] [ARGS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<args>` | Args forwarded to `vrc-listing review`, except `--apk <path>`, for the TapeDeck layer check, and `--model <name>`, the installed AI model that drives the review (for example, `claude` or `codex`) |

**Options:**

| Option | Description |
|--------|-------------|
| `--device <DEVICE>` | Target device ID (also reads the METAVR_DEVICE env var); its short form, -d, goes before the command |
| `--verbose` | Increase logging verbosity; its short form, -v, goes before the command (default: 0) |
| `--quiet` | Decrease logging verbosity; its short form, -q, goes before the command (default: 0) |

### vrc-local perf-check

Full perf VRC check: manually recorded TapeDeck replay, capture, analysis, report, and report-quality evaluation

**Usage:**

```
metavr vrc-local perf-check [OPTIONS] [ARGS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<args>` | Args forwarded to `vrc perf-review`, except `--model <name>`, the installed AI model that drives the check (for example, `claude` or `codex`) |

**Options:**

| Option | Description |
|--------|-------------|
| `--device <DEVICE>` | Target device ID (also reads the METAVR_DEVICE env var); its short form, -d, goes before the command |
| `--verbose` | Increase logging verbosity; its short form, -v, goes before the command (default: 0) |
| `--quiet` | Decrease logging verbosity; its short form, -q, goes before the command (default: 0) |

### vrc-local perf-agent

Orchestrator perf agent — coordinates ALL perf tools (RenderDoc, Perfetto, quest-perf-service monitoring, ovrgpuprofiler) across capture + analysis

**Usage:**

```
metavr vrc-local perf-agent [OPTIONS] [ARGS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<args>` | Args forwarded verbatim to `vrc perf` |

**Options:**

| Option | Description |
|--------|-------------|
| `--device <DEVICE>` | Target device ID (also reads the METAVR_DEVICE env var); its short form, -d, goes before the command |
| `--verbose` | Increase logging verbosity; its short form, -v, goes before the command (default: 0) |
| `--quiet` | Decrease logging verbosity; its short form, -q, goes before the command (default: 0) |

### vrc-local renderdoc-agent

Interpret a RenderDoc GPU capture → evidence report + recommendations

**Usage:**

```
metavr vrc-local renderdoc-agent [OPTIONS] [ARGS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<args>` | Args forwarded verbatim to `renderdoc-agent` |

**Options:**

| Option | Description |
|--------|-------------|
| `--device <DEVICE>` | Target device ID (also reads the METAVR_DEVICE env var); its short form, -d, goes before the command |
| `--verbose` | Increase logging verbosity; its short form, -v, goes before the command (default: 0) |
| `--quiet` | Decrease logging verbosity; its short form, -q, goes before the command (default: 0) |

### vrc-local perfetto-agent

Interpret a Perfetto trace → root-cause findings

**Usage:**

```
metavr vrc-local perfetto-agent [OPTIONS] [ARGS]...
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<args>` | Args forwarded verbatim to `analyze-agent` |

**Options:**

| Option | Description |
|--------|-------------|
| `--device <DEVICE>` | Target device ID (also reads the METAVR_DEVICE env var); its short form, -d, goes before the command |
| `--verbose` | Increase logging verbosity; its short form, -v, goes before the command (default: 0) |
| `--quiet` | Decrease logging verbosity; its short form, -q, goes before the command (default: 0) |

## window

Multi-window management (list windows, show focus)

**Usage:**

```
metavr window <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `list` | `metavr window list` | List all visible windows on the device |
| `focus` | `metavr window focus` | Show which window currently has focus |

### window list

List all visible windows on the device

**Usage:**

```
metavr window list
```

### window focus

Show which window currently has focus

**Usage:**

```
metavr window focus
```

## xroperator

Drive XR apps with Meta XR Operator (readme, status, detect, call, enable, disable)

**Usage:**

```
metavr xroperator <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `readme` | `metavr xroperator readme` | Print the path to the bundled Meta XR Operator README (getting started / next steps) |
| `status` | `metavr xroperator status` | Show installation, whether Meta XR Operator is enabled, and every XR app on this computer |
| `detect` | `metavr xroperator detect [OPTIONS]` | Detect the live Agentic XR layer and list its MCP tools |
| `call` | `metavr xroperator call [OPTIONS] <TOOL>` | Call one Agentic XR MCP tool by name (routed through metavr) |
| `enable` | `metavr xroperator enable` | Turn Meta XR Operator back on after `disable` (it is on by default) |
| `disable` | `metavr xroperator disable` | Turn Meta XR Operator off: the XR tools in metavr's MCP server and the commands that reach an XR app refuse until `enable` |

### xroperator readme

Print the path to the bundled Meta XR Operator README (getting started / next steps)

**Usage:**

```
metavr xroperator readme
```

### xroperator status

Show installation, whether Meta XR Operator is enabled, and every XR app on this computer.

Lists each XR app with the layer on this computer by its port: 8720, or, when another app holds that, 8722 to 8730 (a second Unity editor or player). Reach one with `detect --port` or `call --port`; `call openxr_get_instance_info --port <port>` names the app and, from layers that report it, its process.

**Usage:**

```
metavr xroperator status
```

### xroperator detect

Detect the live Agentic XR layer and list its MCP tools.

Forwards a per-device host port to the device's port 8720, connects to the in-app MCP server, and reports the published tool set + whether live input-drive is available (`openxr_set_controller_input`). With `--device local`, or with no `--device` when adb can't reach a Meta VR device (none is attached, or adb or its server isn't available), it connects to port 8720 on this computer instead, or to the port `AGENTICXR_MCP_PORT` names, where an XR app on XR Simulator serves the layer; `--device local` never runs adb. `--port` reaches the app at that port on this computer, as `status` lists it. When no app with the layer is running it fails with exit code 6, and with `--json` it first prints `"server_active": false` and why (`reason`).

**Usage:**

```
metavr xroperator detect [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--device <DEVICE>` | Target device serial, or `local` for an XR app on this computer (defaults to the single attached device, or to `local` when adb can't reach a Meta VR device) |
| `--port <PORT>` | The port of an XR app on this computer, as `metavr xroperator status` lists it, such as 8722 for a second Unity editor. Reaches it without adb |

### xroperator call

Call one Agentic XR MCP tool by name (routed through metavr).

Reaches the layer as `detect` does, and fails with exit code 6 when no app with the layer is running. It prints the tool's result, and fails when the tool returns an error result (`isError: true`).

Examples: metavr xroperator call openxr_set_controller_input \ --args '{"hand":"right","component":"Trigger","value":1.0}' metavr xroperator call openxr_get_head_pose --port 8722

**Usage:**

```
metavr xroperator call [OPTIONS] <TOOL>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<tool>` (required) | Tool name, e.g. `openxr_set_controller_input` |

**Options:**

| Option | Description |
|--------|-------------|
| `--args <ARGS>` | Tool arguments as a JSON object string. Defaults to `{}` (default: {}) |
| `--device <DEVICE>` | Target device serial, or `local` for an XR app on this computer (defaults to the single attached device, or to `local` when adb can't reach a Meta VR device) |
| `--port <PORT>` | The port of an XR app on this computer, as `metavr xroperator status` lists it, such as 8722 for a second Unity editor. Reaches it without adb |

### xroperator enable

Turn Meta XR Operator back on after `disable` (it is on by default)

**Usage:**

```
metavr xroperator enable
```

### xroperator disable

Turn Meta XR Operator off: the XR tools in metavr's MCP server and the commands that reach an XR app refuse until `enable`

**Usage:**

```
metavr xroperator disable
```

## xrsim

Control the Meta XR Simulator frontend and connected OpenXR runtime

**Usage:**

```
metavr xrsim [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `runtime` | `metavr xrsim runtime [OPTIONS] <COMMAND>` | Manage the OpenXR runtime and inspect runtime state |
| `app` | `metavr xrsim app [OPTIONS] <COMMAND>` | Manage the MetaXRSimulator frontend process |
| `device` | `metavr xrsim device [OPTIONS] <COMMAND>` | Configure the simulated device |
| `env` | `metavr xrsim env [OPTIONS] <COMMAND>` | Configure the synthetic environment |
| `input` | `metavr xrsim input [OPTIONS] <COMMAND>` | Configure simulated input |
| `layer` | `metavr xrsim layer [OPTIONS] <COMMAND>` | Inspect and toggle compositor layers |

### xrsim runtime

Manage the OpenXR runtime and inspect runtime state

**Usage:**

```
metavr xrsim runtime [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `activate` | `metavr xrsim runtime activate [OPTIONS]` | Activate XR Simulator as the OpenXR runtime |
| `deactivate` | `metavr xrsim runtime deactivate [OPTIONS]` | Deactivate XR Simulator as the OpenXR runtime |
| `ping` | `metavr xrsim runtime ping [OPTIONS]` | Test connectivity to the runtime |
| `status` | `metavr xrsim runtime status [OPTIONS]` | Show aggregate device, input, and graphics status |
| `info` | `metavr xrsim runtime info [OPTIONS]` | Show runtime version and connection information |
| `fps` | `metavr xrsim runtime fps [OPTIONS]` | Show current frame-rate statistics |
| `logs` | `metavr xrsim runtime logs [OPTIONS]` | Show runtime and frontend log paths |
| `list` | `metavr xrsim runtime list [OPTIONS]` | List connected runtime endpoints |

#### xrsim runtime activate

Activate XR Simulator as the OpenXR runtime

**Usage:**

```
metavr xrsim runtime activate [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim runtime deactivate

Deactivate XR Simulator as the OpenXR runtime

**Usage:**

```
metavr xrsim runtime deactivate [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim runtime ping

Test connectivity to the runtime

**Usage:**

```
metavr xrsim runtime ping [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim runtime status

Show aggregate device, input, and graphics status

**Usage:**

```
metavr xrsim runtime status [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim runtime info

Show runtime version and connection information

**Usage:**

```
metavr xrsim runtime info [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim runtime fps

Show current frame-rate statistics

**Usage:**

```
metavr xrsim runtime fps [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim runtime logs

Show runtime and frontend log paths

**Usage:**

```
metavr xrsim runtime logs [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--tail <TAIL>` | Number of lines to read from the end of each log file |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim runtime list

List connected runtime endpoints

**Usage:**

```
metavr xrsim runtime list [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

### xrsim app

Manage the MetaXRSimulator frontend process

**Usage:**

```
metavr xrsim app [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `launch` | `metavr xrsim app launch [OPTIONS]` | Launch the frontend unless it is already reachable |
| `quit` | `metavr xrsim app quit [OPTIONS]` | Stop the frontend process listening on `--port`: ask it to close and wait for it to exit, and terminate it if it cannot take the request or still runs 30 seconds later |
| `ensure-running` | `metavr xrsim app ensure-running [OPTIONS]` | Ensure the frontend is running |

#### xrsim app launch

Launch the frontend unless it is already reachable

**Usage:**

```
metavr xrsim app launch [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app-path <APP_PATH>` | Explicit path to the app bundle or executable, or to a folder that contains it |
| `--rlds` | Pass `--rlds` to the frontend (default: false) |
| `--wait-timeout <WAIT_TIMEOUT>` | Seconds to wait for the frontend to become reachable. While a frontend process is starting, the command waits up to 90 seconds in all, however short this is (default: 30) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim app quit

Stop the frontend process listening on `--port`: ask it to close and wait for it to exit, and terminate it if it cannot take the request or still runs 30 seconds later

**Usage:**

```
metavr xrsim app quit [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--force` | Terminate the process at once instead of asking it to close first (default: false) |
| `--all` | Stop every MetaXRSimulator on this host instead of only the one listening on `--port` (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim app ensure-running

Ensure the frontend is running

**Usage:**

```
metavr xrsim app ensure-running [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app-path <APP_PATH>` | Explicit path to the app bundle or executable, or to a folder that contains it |
| `--rlds` | Pass `--rlds` to the frontend (default: false) |
| `--wait-timeout <WAIT_TIMEOUT>` | Seconds to wait for the frontend to become reachable. While a frontend process is starting, the command waits up to 90 seconds in all, however short this is (default: 30) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

### xrsim device

Configure the simulated device

**Usage:**

```
metavr xrsim device [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `set` | `metavr xrsim device set [OPTIONS] --name <NAME>` | Set the simulated device model |
| `ipd` | `metavr xrsim device ipd [OPTIONS] --value <VALUE>` | Set the inter-pupillary distance |
| `refresh-rate` | `metavr xrsim device refresh-rate [OPTIONS] --rate <RATE>` | Set the display refresh rate |
| `list` | `metavr xrsim device list [OPTIONS]` | List available simulated device models |
| `refresh-rates` | `metavr xrsim device refresh-rates [OPTIONS]` | List supported display refresh rates |

#### xrsim device set

Set the simulated device model

**Usage:**

```
metavr xrsim device set [OPTIONS] --name <NAME>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--name <NAME>` | Device name, such as `Meta Quest 3` |
| `--wait` | Wait until XR Simulator saves the device; a running app uses it after it restarts (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim device ipd

Set the inter-pupillary distance

**Usage:**

```
metavr xrsim device ipd [OPTIONS] --value <VALUE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--value <VALUE>` | Inter-pupillary distance in millimeters |
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim device refresh-rate

Set the display refresh rate

**Usage:**

```
metavr xrsim device refresh-rate [OPTIONS] --rate <RATE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--rate <RATE>` | Refresh rate in Hz |
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim device list

List available simulated device models

**Usage:**

```
metavr xrsim device list [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim device refresh-rates

List supported display refresh rates

**Usage:**

```
metavr xrsim device refresh-rates [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

### xrsim env

Configure the synthetic environment

**Usage:**

```
metavr xrsim env [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `set` | `metavr xrsim env set [OPTIONS] --id <ID>` | Set the active synthetic environment |
| `list` | `metavr xrsim env list [OPTIONS]` | List available synthetic environments |

#### xrsim env set

Set the active synthetic environment

**Usage:**

```
metavr xrsim env set [OPTIONS] --id <ID>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--id <ID>` | Room ID or name |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim env list

List available synthetic environments

**Usage:**

```
metavr xrsim env list [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

### xrsim input

Configure simulated input

**Usage:**

```
metavr xrsim input [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `source` | `metavr xrsim input source [OPTIONS] --hand <HAND> --source <SOURCE>` | Set a hand's input source |
| `controller` | `metavr xrsim input controller [OPTIONS] --hand <HAND> --active <ACTIVE>` | Enable or disable a controller |
| `headset` | `metavr xrsim input headset [OPTIONS] --active <ACTIVE>` | Enable or disable head tracking on the simulated device |
| `point-and-click` | `metavr xrsim input point-and-click [OPTIONS] --active <ACTIVE>` | Enable or disable point-and-click input |
| `follow` | `metavr xrsim input follow [OPTIONS] <MODE>` | Make controllers follow the body or head |
| `speed` | `metavr xrsim input speed [OPTIONS] --value <VALUE>` | Set the movement speed multiplier |
| `compatibility-mode` | `metavr xrsim input compatibility-mode [OPTIONS] <ACTIVE>` | Enable or disable movement-based compatibility mode |
| `sync` | `metavr xrsim input sync [OPTIONS]` | Sync both hands to one input source |
| `sources` | `metavr xrsim input sources [OPTIONS]` | List available input sources |

#### xrsim input source

Set a hand's input source

**Usage:**

```
metavr xrsim input source [OPTIONS] --hand <HAND> --source <SOURCE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--hand <HAND>` | Hand to configure |
| `--source <SOURCE>` | Input source type |
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input controller

Enable or disable a controller

**Usage:**

```
metavr xrsim input controller [OPTIONS] --hand <HAND> --active <ACTIVE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--hand <HAND>` | Controller to configure |
| `--active <ACTIVE>` | Active state |
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input headset

Enable or disable head tracking on the simulated device

**Usage:**

```
metavr xrsim input headset [OPTIONS] --active <ACTIVE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--active <ACTIVE>` | Active state |
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input point-and-click

Enable or disable point-and-click input

**Usage:**

```
metavr xrsim input point-and-click [OPTIONS] --active <ACTIVE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--active <ACTIVE>` | Active state |
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input follow

Make controllers follow the body or head

**Usage:**

```
metavr xrsim input follow [OPTIONS] <MODE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<mode>` (required) | Follow mode |

**Options:**

| Option | Description |
|--------|-------------|
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input speed

Set the movement speed multiplier

**Usage:**

```
metavr xrsim input speed [OPTIONS] --value <VALUE>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--value <VALUE>` | Movement speed multiplier |
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input compatibility-mode

Enable or disable movement-based compatibility mode

**Usage:**

```
metavr xrsim input compatibility-mode [OPTIONS] <ACTIVE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<active>` (required) | Compatibility mode state |

**Options:**

| Option | Description |
|--------|-------------|
| `--wait` | Wait for the setting to take effect (default: false) |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input sync

Sync both hands to one input source

**Usage:**

```
metavr xrsim input sync [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--source <SOURCE>` | Input source for both hands; defaults to the right-hand source |
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim input sources

List available input sources

**Usage:**

```
metavr xrsim input sources [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

### xrsim layer

Inspect and toggle compositor layers

**Usage:**

```
metavr xrsim layer [OPTIONS] <COMMAND>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `toggle` | `metavr xrsim layer toggle [OPTIONS] <ID> <STATE>` | Enable or disable a compositor layer |
| `list` | `metavr xrsim layer list [OPTIONS]` | List compositor layers |

#### xrsim layer toggle

Enable or disable a compositor layer

**Usage:**

```
metavr xrsim layer toggle [OPTIONS] <ID> <STATE>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<id>` (required) | Layer ID |
| `<state>` (required) | Enable or disable the layer |

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

#### xrsim layer list

List compositor layers

**Usage:**

```
metavr xrsim layer list [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--port <PORT>` | Frontend gRPC port. XR apps connect to the frontend at localhost:33794 unless `frontend_addr` in XR Simulator's `persistent_data.json` names another address (default: 33794) |
| `--runtime-addr <RUNTIME_ADDR>` | Direct runtime gRPC address, skipping frontend discovery |
| `--timeout <TIMEOUT>` | Seconds to wait for XR Simulator, and for the app's OpenXR session on device and input-source commands (default: 5) |

## store

Meta Horizon Store operations — app distribution and test accounts

**Usage:**

```
metavr store <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `test-user` | `metavr store test-user <COMMAND>` | Manage test accounts for a developer organization |
| `share` | `metavr store share [OPTIONS] [APK]; metavr store share <COMMAND>` | Share a Horizon OS build through one unlisted share link |
| `dist` | `metavr store dist <COMMAND>` | App distribution — release channels, builds, and uploads |
| `submission` | `metavr store submission <COMMAND>` | `store submission` subcommands |

### store test-user

Manage test accounts for a developer organization

**Usage:**

```
metavr store test-user <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `list` | `metavr store test-user list --org <ORG>` | List the test users for an organization |
| `create` | `metavr store test-user create [OPTIONS] --org <ORG> --username-prefix <USERNAME_PREFIX> --email-prefix <EMAIL_PREFIX>` | Create one or more test users for an organization |

#### store test-user list

List the test users for an organization

**Usage:**

```
metavr store test-user list --org <ORG>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--org <ORG>` | Organization id |

#### store test-user create

Create one or more test users for an organization

**Usage:**

```
metavr store test-user create [OPTIONS] --org <ORG> --username-prefix <USERNAME_PREFIX> --email-prefix <EMAIL_PREFIX>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--org <ORG>` | Organization id |
| `--username-prefix <USERNAME_PREFIX>` | Username prefix (a numeric suffix is appended per account) |
| `--email-prefix <EMAIL_PREFIX>` | Email prefix |
| `--password <PASSWORD>` | Account password |
| `--password-stdin` | Read the account password from stdin instead of argv (default: false) |
| `--pin <PIN>` | Device PIN (4 digits, optional) |
| `--pin-stdin` | Read the device PIN from stdin after the password, when both use stdin (default: false) |
| `--locale <LOCALE>` | Locale (e.g. en_US) |
| `--country <COUNTRY>` | Country code |
| `--count <COUNT>` | Number of accounts to create (default: 1) |
| `--inherit-entitlements` | Inherit the organization's entitlements (default: false) |
| `--friend-all` | Friend all created accounts together (default: false) |

### store share

Share a Horizon OS build through one unlisted share link

**Usage:**

```
metavr store share [OPTIONS] [APK]
       metavr store share <COMMAND>
```

**Arguments:**

| Argument | Description |
|----------|-------------|
| `<apk>` | Stable-signed APK for Horizon OS to validate, upload, and share |

**Options:**

| Option | Description |
|--------|-------------|
| `--org-id <ID>` | Organization that owns or will own the app; required outside an interactive terminal |
| `--app-id <ID>` | Existing app ID; omit to create a Quest app |
| `--app-name <NAME>` | Name for a newly created application (defaults to the APK file name) |
| `-y, --yes` | Skip the application-creation confirmation prompt (default: false) |

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `url` | `metavr store share url [OPTIONS]` | Print the current shared-link URL without claiming build readiness |
| `rotate-link` | `metavr store share rotate-link [OPTIONS]` | Invalidate the previous URL without revoking existing members |
| `orgs` | `metavr store share orgs` | List the organizations this account holds and whether sharing can use each |

#### store share url

Print the current shared-link URL without claiming build readiness

**Usage:**

```
metavr store share url [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app-id <ID>` | Positive decimal application ID |

#### store share rotate-link

Invalidate the previous URL without revoking existing members

**Usage:**

```
metavr store share rotate-link [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app-id <ID>` | Positive decimal application ID |

#### store share orgs

List the organizations this account holds and whether sharing can use each

**Usage:**

```
metavr store share orgs
```

### store dist

App distribution — release channels, builds, and uploads

**Usage:**

```
metavr store dist <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `apps` | `metavr store dist apps --org <ORG>` | List the apps in a developer organization |
| `channels` | `metavr store dist channels --app-id <APP_ID>` | List an app's release channels and their latest builds |
| `upload` | `metavr store dist upload [OPTIONS] --app-id <APP_ID> --channel <CHANNEL> --apk <APK>` | Upload a build to a release channel (defaults to a draft upload) |
| `copy-build` | `metavr store dist copy-build [OPTIONS] --binary-id <BINARY_ID> --to-channel <TO_CHANNEL>` | Copy a build to another release channel |

#### store dist apps

List the apps in a developer organization

**Usage:**

```
metavr store dist apps --org <ORG>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--org <ORG>` | Organization id |

#### store dist channels

List an app's release channels and their latest builds

**Usage:**

```
metavr store dist channels --app-id <APP_ID>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app-id <APP_ID>` | Application id |

#### store dist upload

Upload a build to a release channel (defaults to a draft upload)

**Usage:**

```
metavr store dist upload [OPTIONS] --app-id <APP_ID> --channel <CHANNEL> --apk <APK>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app-id <APP_ID>` | Application id |
| `--channel <CHANNEL>` | Channel name (ALPHA/BETA/RC/LIVE; LIVE maps to the store channel) |
| `--apk <APK>` | Local APK path |
| `--obb <OBB>` | Optional OBB path |
| `--notes <NOTES>` | Release notes |
| `--publish` | Publish immediately instead of uploading as a draft (default: false) |
| `--age-group <AGE_GROUP>` | Self-certify the age group the app is intended for. See https://developers.meta.com/vr/resources/age-groups/ |

#### store dist copy-build

Copy a build to another release channel

**Usage:**

```
metavr store dist copy-build [OPTIONS] --binary-id <BINARY_ID> --to-channel <TO_CHANNEL>
```

**Options:**

| Option | Description |
|--------|-------------|
| `--binary-id <BINARY_ID>` | Binary id to copy |
| `--to-channel <TO_CHANNEL>` | Target release channel id |
| `--app-id <APP_ID>` | App id the build and the channel belong to. Required with --age-group, and used only with it |
| `--age-group <AGE_GROUP>` | Self-certify the age group the app is intended for. See https://developers.meta.com/vr/resources/age-groups/ |

### store submission

`store submission` subcommands

**Usage:**

```
metavr store submission <COMMAND>
```

**Subcommands:**

| Command | Usage | Description |
|---------|-------|-------------|
| `build-feedback` | `metavr store submission build-feedback [OPTIONS]` | Get reviewer feedback for a binary: each VRC decision and, for each failure, the reviewer's note and per-input failure reasons |
| `metadata-feedback` | `metavr store submission metadata-feedback [OPTIONS]` | Get reviewer feedback for a PDP metadata: each VRC decision and, for each failure, the reviewer's note and per-input failure reasons |
| `validate` | `metavr store submission validate [OPTIONS]` | Check whether an app is ready to submit for review. Returns every blocking issue and warning at once, grouped by category, with a check key and resolution hint for each |

#### store submission build-feedback

Get reviewer feedback for a binary: each VRC decision and, for each failure, the reviewer's note and per-input failure reasons

**Usage:**

```
metavr store submission build-feedback [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--binary-id <BINARY_ID>` | The binary ID (FBID) to get VRC results and reviewer feedback for. |
| `--submission-id <SUBMISSION_ID>` | A submission, for the feedback on its build when --binary-id is omitted. |

#### store submission metadata-feedback

Get reviewer feedback for a PDP metadata: each VRC decision and, for each failure, the reviewer's note and per-input failure reasons

**Usage:**

```
metavr store submission metadata-feedback [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--pdp-metadata-id <PDP_METADATA_ID>` | The PDP metadata ID (FBID), not the application ID. |
| `--app-id <APP_ID>` | An app ID, for the feedback on its latest released store listing (or its latest listing if none is released), or a PDP metadata ID. |
| `--submission-id <SUBMISSION_ID>` | A submission, for the feedback on its store listing. |

#### store submission validate

Check whether an app is ready to submit for review. Returns every blocking issue and warning at once, grouped by category, with a check key and resolution hint for each

**Usage:**

```
metavr store submission validate [OPTIONS]
```

**Options:**

| Option | Description |
|--------|-------------|
| `--app-id <APP_ID>` | The app whose latest submission to check. |
| `--submission-id <SUBMISSION_ID>` | A specific submission to check, such as an older one. It must belong to --app-id when both are given. |
