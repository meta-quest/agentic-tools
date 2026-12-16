# Horizon Link Troubleshooting Guide

A developer-focused guide to diagnosing and fixing Meta Horizon Link issues. Covers USB Link and Air Link across Quest 2, Quest 3, Quest 3S, and Quest Pro.

Horizon Link streams your PC's VR output to the device in real time, letting you play-test Unity or Unreal scenes without building an APK. When it breaks, it blocks your entire development loop. This guide covers the failures developers actually hit, with diagnostic commands and fixes for each.

## Contents

- [1. Device Not Detected (USB)](#1-device-not-detected-usb)
- [2. Air Link — PC Not Appearing](#2-air-link--pc-not-appearing)
- [3. Stuck on Loading Screen (3 Dots)](#3-stuck-on-loading-screen-3-dots)
- [4. Random USB Disconnections](#4-random-usb-disconnections)
- [5. OpenXR Runtime Conflicts](#5-openxr-runtime-conflicts)
- [6. Unity Play Mode Not Visible on the Device](#6-unity-play-mode-not-visible-on-the-device)
- [7. OVRServer Crash or Hang](#7-ovrserver-crash-or-hang)
- [8. Laptop NVIDIA Optimus — Wrong GPU](#8-laptop-nvidia-optimus--wrong-gpu)
- [9. Broken After a Software Update](#9-broken-after-a-software-update)

---

## Before You Start

Run the bundled doctor first — it performs every check in this guide in one pass and tags each problem with the section to read:

```powershell
$S = "$HOME/.agents/skills/hz-quest-link"   # this skill's directory after `metavr skills install hz-quest-link`
& "$S/scripts/quest-link-doctor.ps1"
```

To check something by hand, run these in PowerShell (Windows Terminal or `powershell.exe`), not `cmd.exe` — the `Get-*` and `Select-String` commands require PowerShell:

```powershell
adb devices                                                               # device connected?
Get-ItemProperty "HKLM:\SOFTWARE\Khronos\OpenXR\1" -Name "ActiveRuntime"  # active OpenXR runtime (want oculus_openxr_64.json)
Get-Process | Where-Object { $_.ProcessName -match "OVR|Oculus" } | Select-Object ProcessName
Get-Content "$env:LOCALAPPDATA\Unity\Editor\Editor.log" -Tail 300 | Select-String "OpenXR|xrCreate|InitializeLoader"
```

---

## 1. Device Not Detected (USB)

**Symptom:** PC doesn't recognize the device when plugged in. `adb devices` returns nothing.

| Check | Fix |
|-------|-----|
| Cable is charge-only | Use the official Meta Link cable or a verified USB 3.0 data cable. Many USB-C cables only carry power. |
| Using a front panel or hub USB port | Plug into a rear motherboard USB 3.0 port (blue inserts or "SS" marking) |
| Developer Mode is off | Meta Horizon mobile app → Devices → select the device → Settings → Developer Mode → ON |
| USB debugging not authorized | Put on the device and accept the "Allow USB debugging" dialog |
| USB port isn't working | Try every available port on the PC |

**If nothing works:** Try the cable that shipped with the device. If that cable works but yours doesn't, the cable is the problem — not the PC or the device.

---

## 2. Air Link — PC Not Appearing

**Symptom:** The PC doesn't show up in the device's Air Link list, or no pairing code appears on the PC.

1. Ensure the Meta Horizon Link app is open with Air Link enabled in settings
2. Toggle Air Link off and back on in the device's Quick Settings
3. Check your network profile — a Public profile blocks the mDNS/SSDP discovery Air Link uses:
   ```powershell
   Get-NetConnectionProfile | Select-Object Name, InterfaceAlias, NetworkCategory
   ```
   If your active connection shows `Public`, switch it to `Private` in **Windows Settings -> Network & Internet** — but only on a trusted home network. Changing the profile on a corporate or shared network can relax firewall rules and have security side effects.
4. Verify both devices are on the same subnet and network
5. Disable any VPN on the PC
6. Restart the Oculus runtime service (run PowerShell as Administrator):
   ```powershell
   try { Restart-Service OVRService -Force -ErrorAction Stop; Write-Output "OVRService restarted." }
   catch { Write-Warning "Could not restart OVRService: $($_.Exception.Message). Run PowerShell as Administrator, or restart the Meta Horizon Link app." }
   ```

**Air Link requirements:** 5 GHz Wi-Fi (not 2.4 GHz), PC connected to the router via Ethernet, router in the same room as the play area.

---

## 3. Stuck on Loading Screen (3 Dots)

**Symptom:** Black screen with three animated loading dots that never resolve. This is the single most common Link failure.

**Cause:** A previous session ended abnormally (crash, cable pull, force-close), leaving the connection handshake in a stuck state. There is no timeout on this state, so it blocks indefinitely until the services are restarted.

**Fixes (try in order):**

1. **Restart the Oculus runtime service** — this fixes it the majority of the time. Run PowerShell as Administrator. `OVRService` supervises `OVRServer_x64` via `OVRServiceLauncher`, so restarting the service cleanly stops and relaunches the runtime:
   ```powershell
   try { Restart-Service OVRService -Force -ErrorAction Stop; Write-Output "OVRService restarted." }
   catch { Write-Warning "Could not restart OVRService: $($_.Exception.Message). Run PowerShell as Administrator, or restart the Meta Horizon Link app manually." }
   ```
   If the service is wedged and won't restart, kill the runtime processes (scoped) and start it again:
   ```powershell
   Get-Process OVRServer_x64, OVRServiceLauncher -ErrorAction SilentlyContinue | Stop-Process -Force
   Restart-Service OVRService -Force
   ```

2. **Check if USB discovery is stuck:**
   ```powershell
   adb logcat -d -t 500 | Select-String "USB setup"
   ```
   If you see `USB setup has been running for Xs` and it's been stuck for minutes, reset the connection: unplug and replug the cable, then restart the adb server (`adb kill-server; adb start-server`). Re-enable Link on the device. (`adb usb` only switches adbd back from TCP/IP mode and does not clear a stuck Link handshake; replug plus a server restart is the reliable reset.)

3. **Check firmware/app version mismatch** — the device firmware and PC app major versions must match. Update whichever is behind.

4. **Factory reset the device** — last resort. Settings → System → Factory Reset.

---

## 4. Random USB Disconnections

**Symptom:** The device drops to home mid-session without warning. Can happen every few minutes or after extended play.

**The #1 cause:** When the USB dialog appears on the device asking about file access, **deny storage permission**. Granting it triggers a Windows media scan that disconnects VR. This catches almost everyone.

**If that's not it:**

1. **Disable USB selective suspend:**
   ```powershell
   powercfg /setacvalueindex SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0
   powercfg /setdcvalueindex SCHEME_CURRENT 2a737441-1930-4402-8d77-b2bebba308a3 48e6b7a6-50f5-4782-a5d4-53bb8f07e226 0
   powercfg /setactive SCHEME_CURRENT
   ```

2. **Disable USB power management** on all USB Root Hubs: Device Manager → Universal Serial Bus controllers → each USB Root Hub → Properties → Power Management → uncheck "Allow the computer to turn off this device to save power"

3. **Check the cable.** Use a shorter, higher-quality cable and inspect for physical damage. Intermittent contact causes silent disconnects.

---

## 5. OpenXR Runtime Conflicts

**Symptom:** Unity or Unreal VR preview fails, launches to the wrong device, or has no tracking. This is the most common developer-specific issue.

**What's happening:** Multiple OpenXR runtimes can be installed on the same machine — Meta Horizon Link, Meta XR Simulator, and SteamVR all register as runtimes. Only one can be active, and it's easy to end up with the wrong one selected.

**How to fix:**

1. Open **Meta Horizon Link app → Settings → General** → click "Set Meta Horizon Link as active OpenXR Runtime"
2. Verify via registry:
   ```powershell
   Get-ItemProperty "HKLM:\SOFTWARE\Khronos\OpenXR\1" -Name "ActiveRuntime"
   ```
   The value should contain `oculus_openxr_64.json`. If it says `meta_openxr_simulator` or `steamxr`, the wrong runtime is active.
3. If SteamVR is the culprit: SteamVR Settings → Developer → uncheck "Set SteamVR as OpenXR runtime"
4. **Restart Unity after changing the runtime.** The runtime path is read once at editor startup and cached for the session. Changing it while Unity is running has no effect until you close and reopen the editor.

---

## 6. Unity Play Mode Not Visible on the Device

**Symptom:** The device shows the Link home environment and Unity is in Play mode, but the scene doesn't appear.

Work through this checklist in order — each step catches a different failure mode:

### 6a. Wrong OpenXR runtime

See section 5. This is the most common cause.

### 6b. XR loader not registered

Check the file `Assets/XR/XRGeneralSettingsPerBuildTarget.asset` in your Unity project:
- If `m_Loaders: []` is empty, or `m_AutomaticLoading: 0`: go to Edit → Project Settings → XR Plug-in Management, uncheck OpenXR, re-check it, and restart Unity.

### 6c. No XR initialization in the editor log

```powershell
Get-Content "$env:LOCALAPPDATA\Unity\Editor\Editor.log" -Tail 300 | Select-String "OpenXR|xrCreate|InitializeLoader" | Where-Object { $_ -notmatch "Tests\.dll|Assembly" }
```

- **No output at all** = OpenXR isn't even trying to start. The loader toggle fix above (6b) resolves this.
- **Error output** = OpenXR is starting but failing. Read the error message — it usually points directly to the issue.
- **`xrCreateInstance` with `oculus` in the path** = OpenXR started correctly. The problem is elsewhere.

### 6d. Unity wasn't restarted

If you changed the OpenXR runtime while Unity was open, you must close and reopen the editor. The runtime path is cached at startup.

---

## 7. OVRServer Crash or Hang

**Symptom:** OVRServer process crashes, killing the Link connection. Or OVRServer consumes excessive CPU/GPU even when VR isn't active.

**Fixes:**

1. **Restart the runtime service** (run PowerShell as Administrator):
   ```powershell
   try { Restart-Service OVRService -Force -ErrorAction Stop; Write-Output "OVRService restarted." }
   catch { Write-Warning "Could not restart OVRService: $($_.Exception.Message). Run PowerShell as Administrator, or restart the Meta Horizon Link app manually." }
   ```
   If it won't restart, kill the runtime processes (scoped) and start it again:
   ```powershell
   Get-Process OVRServer_x64, OVRServiceLauncher -ErrorAction SilentlyContinue | Stop-Process -Force
   Restart-Service OVRService -Force
   ```
2. **Update GPU drivers** — driver instability is the most common cause of OVRServer crashes. Download from the manufacturer's website, not Windows Update.
3. **Repair the Meta Horizon Link installation** via the installer's Repair option.
4. **Disconnect the USB cable when not using VR** to prevent idle resource consumption.

---

## 8. Laptop NVIDIA Optimus — Wrong GPU

**Symptom:** Black screen, extreme lag, or "GPU not supported" error on a laptop that has a supported discrete NVIDIA GPU.

**What's happening:** NVIDIA Optimus technology routes Link's video encoding pipeline through the integrated Intel/AMD GPU instead of the discrete NVIDIA GPU. The integrated GPU can't handle it.

**Fixes:**

1. **Force the discrete GPU:** NVIDIA Control Panel → Manage 3D Settings → Program Settings → add `OVRServer_x64.exe` and `OculusClient.exe` → set both to "High-performance NVIDIA processor". `OVRServer_x64.exe` is the runtime process that handles video encoding — it lives under `...\Support\oculus-runtime\`.
2. **Use the MUX switch** if your laptop has one — set it to discrete GPU only (check BIOS or manufacturer utility)
3. **Use NVIDIA Studio drivers** instead of Game Ready drivers — they handle Optimus routing more reliably
4. **Last resort:** Disable the integrated GPU in Device Manager (may cause issues with the laptop's own display)

---

## 9. Broken After a Software Update

**Symptom:** Link was working, then stopped after a firmware, Windows, or GPU driver update.

| What was updated | What to do |
|------------------|------------|
| **Device firmware** | Update the PC Meta Horizon Link app to match the device firmware major version. They must be in sync. |
| **Windows** | Update the Meta Horizon Link app and GPU drivers. If USB detection broke after the update, reinstall or update the USB and Link drivers. |
| **GPU driver** | Roll back: Device Manager → Display Adapters → your GPU → Properties → Driver → Roll Back Driver |

For a clean GPU driver rollback, use DDU (Display Driver Uninstaller) in Safe Mode, then install the previous working driver from the manufacturer's website.

---

## Quick Reference: Restart OVRService

This resolves the majority of transient Link failures. Try it first. Run PowerShell as Administrator — `OVRService` supervises `OVRServer_x64` via `OVRServiceLauncher`, so the service restart cleanly cycles the runtime.

```powershell
try { Restart-Service OVRService -Force -ErrorAction Stop; Write-Output "OVRService restarted." }
catch { Write-Warning "Could not restart OVRService: $($_.Exception.Message). Run PowerShell as Administrator, or restart the Meta Horizon Link app manually." }
```

If the service is wedged, kill the runtime processes (scoped) and start it again:
```powershell
Get-Process OVRServer_x64, OVRServiceLauncher -ErrorAction SilentlyContinue | Stop-Process -Force
Restart-Service OVRService -Force
```

---

## Key Log Patterns

When reading logs, these patterns tell you what's happening:

| Pattern | Where to find it | What it means |
|---------|-------------------|---------------|
| `xrstreaming: receive ping` | Device logcat | Link streaming is active and healthy |
| `USB setup has been running for Xs` | Device logcat | USB discovery is stuck — replug the cable and restart adb (`adb kill-server; adb start-server`) |
| `xrCreateInstance` + `oculus` | Unity Editor.log | OpenXR session started with the correct runtime |
| `m_Loaders: []` | XRGeneralSettings asset | XR loader not registered — re-toggle OpenXR in Project Settings |

---

## Things That Look Like Link Problems But Aren't

- **Controller drift or tracking loss** — this is a device-side issue (lighting, batteries, reflective surfaces), not a Link issue.
- **Guardian boundary warnings** — device-side. Redraw your boundary.
- **App crashes after launch** — this is your app crashing, not Link. Check `adb logcat` for the crash stack trace.
- **Blurry image quality** — some softness compared to native on-device rendering is inherent to Link's video compression. Increase bitrate in Meta app → Devices → Graphics Preferences if it's excessive.
