---
name: hz-quest-link
license: Apache-2.0
description: Sets up and troubleshoots Meta Horizon Link on Meta VR and Horizon OS, which streams Unity and Unreal editor sessions over USB or Wi-Fi. Use when connecting a Meta Quest device to a PC, or when Link shows a black screen, disconnects, or conflicts with the OpenXR runtime.
allowed-tools: Bash(metavr:*), Bash(adb:*), PowerShell
---

# Horizon Link Skill

Set up and troubleshoot Meta Horizon Link for streaming PC VR content to Meta Quest devices. Horizon Link lets developers play-test Unity or Unreal scenes directly on the device without building an APK.

This skill covers Quest 2, Quest 3, Quest 3S, and Quest Pro over USB-C or Wi-Fi (Air Link). Horizon Link runs on a **Windows PC** — run all commands in PowerShell (Windows Terminal or `powershell.exe`), not `cmd.exe`.

## When to Use This Skill

Use this skill when you need to:

- Connect a Meta Quest device to a PC for real-time VR testing via Link
- Diagnose why Horizon Link is not working (stuck loading, black screen, wrong runtime)
- Fix random disconnections, performance issues, audio problems, or update breakage
- Troubleshoot laptop-specific issues (NVIDIA Optimus, GPU routing)
- Stream a Unity or Unreal editor Play session to the device

## Troubleshooting Flow

### Step 1: Triage

Identify the symptom category. Ask the user if it isn't clear from their description:

| # | Symptom | Guide section |
|---|---------|---------------|
| 1 | Device not detected over USB (`adb devices` empty) | 1 |
| 2 | Air Link — PC not appearing in the device's Air Link list | 2 |
| 3 | Black screen or stuck on loading (3 dots) | 3 |
| 4 | Keeps disconnecting (random drops, silent disconnect) | 4 |
| 5 | Wrong OpenXR runtime (Unity launches to the wrong device, no tracking) | 5 |
| 6 | Unity/Unreal scene not visible on the device | 6 |
| 7 | OVRServer crash or hang (high CPU/GPU, error dialogs) | 7 |
| 8 | Laptop NVIDIA Optimus — wrong GPU (black screen, lag, "GPU not supported") | 8 |
| 9 | Broken after a firmware, Windows, or GPU driver update | 9 |

### Step 2: Run the Doctor

Run the bundled diagnostic instead of issuing the checks by hand. It runs every system check in one pass — USB device, adb, device info (model, firmware, battery, USB speed), VR processes, OVRService, OpenXR runtime, Meta app version, GPU/Optimus, HAGS, VBS, Hyper-V, network profile, firewall, USB power, ODT overrides, streaming handshake, Unity log, OVR logs, RAM, and disk space — and prints a two-section report: a **Summary** (one line per check, tagged with the triage section) followed by a **Detail** section with raw logs and device properties for deeper diagnosis.

`$S` below is this skill's directory: `~/.agents/skills/hz-quest-link` after
`metavr skills install hz-quest-link`.

```powershell
$S = "$HOME/.agents/skills/hz-quest-link"
& "$S/scripts/quest-link-doctor.ps1"
```

Add `-Json` for machine-readable output. If PowerShell blocks the script, run it with `powershell -ExecutionPolicy Bypass -File "$S/scripts/quest-link-doctor.ps1"`.

The doctor is read-only and degrades gracefully when `adb` or the Unity `Editor.log` are absent. It prefers `metavr` over raw `adb` when available. Read its summary rather than re-running the raw commands — that is the context-efficient path. Complement it with `metavr doctor`, which reports the host-side setup (installed software and paths) the script doesn't cover.

### Step 3: Look Up the Fix

Match each section the doctor suggests to the detailed guide and apply the fix. Read the bundled reference or fetch it from the published GitHub repo:

- Bundled: [`references/quest-link-troubleshooting.md`](references/quest-link-troubleshooting.md)
- GitHub: `https://github.com/meta-quest/agentic-tools/blob/main/skills/hz-quest-link/references/quest-link-troubleshooting.md`

One numbered section per triage category above, with diagnostics and fixes. Combine the guide's steps with the doctor's Detail section to give targeted advice based on what was actually detected on this machine.

## Quick Setup (Non-Troubleshooting)

For first-time Link setup, run the doctor once to confirm the PC side is healthy, then:

1. **Services** — the doctor's `VR processes` check should be PASS (`OVRServer_x64`, `OVRServiceLauncher`). If not, launch the Meta Horizon Link app.
2. **USB** — the doctor's `adb device` / `USB device` checks should show your device. If empty: use a data cable (not charge-only), enable Developer Mode, and accept the USB debugging prompt on the device.
3. **OpenXR runtime** — the doctor's `OpenXR runtime` check should show Meta Horizon Link. If not, open Meta Horizon Link app → Settings → General → "Set Meta Horizon Link as active OpenXR Runtime," then restart Unity.
4. **Enable Link on the device** — put it on → Quick Settings (clock area) → Horizon Link → Enable.
5. **Play in engine** — enter Play mode in Unity/Unreal; the scene should appear on the device.

## Gotchas

1. **Horizon Link and Meta Quest Developer Hub (MQDH) are separate apps.** MQDH is for device management. Horizon Link is for PC-to-device streaming. Neither replaces the other.
2. **OpenXR runtime changes require a Unity restart.** The path is cached at editor startup.
3. **The XR Simulator and SteamVR can hijack the OpenXR runtime.** The doctor reads the active runtime from `HKLM:\SOFTWARE\Khronos\OpenXR\1`; the value should contain `oculus_openxr_64.json`.
4. **USB cable quality matters.** Many USB-C cables are charge-only.
5. **Air Link requires 5 GHz Wi-Fi.** The PC should be wired to the router via Ethernet.

## References

- [`scripts/quest-link-doctor.ps1`](scripts/quest-link-doctor.ps1) — one-pass PowerShell system scan; prints a structured report and the suggested triage section for each problem
- [`references/quest-link-troubleshooting.md`](references/quest-link-troubleshooting.md) — developer-focused troubleshooting guide (9 failure modes with diagnostics and fixes)
- `hz-vr-debug` — General VR debugging with metavr logs and device inspection
- `hz-new-project-creation` — Creating a Meta VR Unity project from scratch
