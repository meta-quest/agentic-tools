# XR Simulator Installation Guide

## Contents

- [System requirements](#system-requirements)
- [Download sources](#download-sources)
- [Installation steps](#installation-steps)
- [Unity setup](#unity-setup)
- [Unreal Engine setup](#unreal-engine-setup)
- [Updating the XR Simulator](#updating-the-xr-simulator)

## System Requirements

### Windows (Full Support)

| Component | Minimum | Recommended |
|---|---|---|
| OS | Windows 10 64-bit | Windows 11 64-bit |
| GPU | Integrated graphics (limited) | Dedicated NVIDIA or AMD GPU |
| RAM | 8 GB | 16 GB |
| Disk | 2 GB free | 5 GB free |
| CPU | Quad-core | 8+ cores |

### macOS (Limited Support)

| Component | Minimum | Recommended |
|---|---|---|
| OS | macOS 12 Monterey | macOS 13 Ventura or later |
| GPU | Integrated Apple Silicon GPU | Apple Silicon M1 Pro or later |
| RAM | 8 GB | 16 GB |
| Disk | 2 GB free | 5 GB free |

macOS support is limited. Some features such as full passthrough simulation and certain rendering paths may not be available.

## Download Sources

### Meta Quest Developer Hub (MQDH)

The recommended way to obtain the XR Simulator:

1. Open Meta Quest Developer Hub (MQDH).
2. Navigate to the Downloads or Tools section.
3. Locate "Meta XR Simulator" in the available tools list.
4. Click Download and wait for the package to finish.

### Direct Download from Developer Portal

1. Visit the Meta VR developer downloads page at `https://developers.meta.com/vr/downloads/`.
2. Find the XR Simulator package under the Tools section.
3. Download the installer for your platform.

## Installation Steps

### Windows

1. Locate the downloaded installer (`.exe` or `.msi` file).
2. Run the installer with administrator privileges if prompted.
3. Follow the installation wizard. Accept the default installation path or choose a custom location.
4. The installer registers the XR Simulator OpenXR runtime automatically.
5. Optionally add the installation directory to your system PATH for command-line access.

### macOS

1. Locate the downloaded archive (`.zip` or `.tar.gz` file).
2. Extract the archive to your preferred location (e.g., `/Applications/MetaXRSimulator/` or `~/Library/MetaXRSimulator/`).
3. If the system blocks the application, go to System Settings > Privacy & Security and allow it.
4. No automatic PATH registration occurs. Add the directory to your PATH manually if needed:
   ```bash
   export PATH="$PATH:/Applications/MetaXRSimulator"
   ```

### Verify Installation

After installation, confirm the simulator is available:

- Check runtime activation using the engine-specific setup below.
- On Windows, check the registry or OpenXR runtime configuration for the Meta XR Simulator entry.
- Run the simulator standalone executable to confirm it launches without errors.

## Unity Setup

### Prerequisites

- A Unity Editor on Windows or Apple Silicon macOS that is compatible with your
  selected XR plugin and, for Editor activation, your installed Meta XR Core SDK.
  Check the package requirements in Unity Package Manager.
- **Editor activation:** Use a Meta XR Core SDK release that provides the
  **Meta XR Simulator** controls. Use the Unity OpenXR Plugin (v1.13.0 or later
  on macOS), or the Oculus XR Plugin on Windows.
- **System-wide activation:** Use the Unity OpenXR Plugin (v1.13.0 or later on
  macOS) and the Meta VR CLI. Changing the system runtime requires
  administrator rights on Windows and macOS. This route does not require Core SDK.

### Steps

1. **Install the standalone Meta XR Simulator** for Windows or Apple Silicon
   macOS. Do not add `com.meta.xr.simulator` to the Unity project. Remove that
   legacy package in Package Manager if the project still contains it.
2. **Keep the intended XR loader enabled** for PC/Standalone in XR Plug-in Management.
3. **Select the simulator runtime**:
   - **Editor activation:** Look for **Meta XR Simulator** under **Window** >
     **Meta**, or under the top-level **Meta** menu in older Core SDK releases.
     **Status** opens a modal dialog; use it only interactively and close it before
     continuing. Do not invoke **Status** from automation. For Core SDK releases
     that use `XR_SELECTED_RUNTIME_JSON`, a non-modal check can compare that
     variable in the Unity Editor process with the installed simulator manifest
     selected by Core SDK. A shell's environment or the Windows registry does not
     tell you the Editor's selection. If you cannot verify it, leave it unchanged.
     Record the initial selection. If the simulator is already selected, leave it
     selected. Otherwise choose **Activate**, check the Unity Console, and confirm
     the selection again. This selects the runtime for the Editor only.
   - **System-wide activation:** Before activation on Windows, read and note the
     machine's 64-bit `ActiveRuntime` manifest path:

     ```powershell
     reg query "HKLM\SOFTWARE\Khronos\OpenXR\1" /v ActiveRuntime /reg:64
     ```

     If it already points to an installed Meta XR Simulator manifest, leave it selected.
     If no runtime is set or you cannot identify the current runtime, stop before
     switching. Use Editor activation if available. Without a known prior runtime,
     the Windows deactivation script may restore a stale `PreviousActiveRuntime`
     value instead of restoring the original state. If you confirmed a different
     runtime, run `metavr xrsim runtime activate` and recheck `ActiveRuntime` to
     verify the switch. On macOS, leave the simulator selected if it is already active;
     otherwise run `metavr xrsim runtime activate`.
     Follow `hz-xr-simulator-control` for frontend and administrator requirements.
4. Enter Play mode. If the simulator does not show the app, confirm the intended
   XR loader is enabled. For Editor activation, recheck the selection as in step 3.
   Where the simulator frontend is available, select a synthetic environment there.
5. Exit Play mode. Undo only the change you made:
   - **Editor activation:** Choose **Deactivate** in the same submenu only if
     your checks showed the simulator was inactive before setup, this setup
     activated it, and it is still active. Leave a pre-existing Editor selection alone.
   - **System-wide activation:** On Windows, do not use `changed` to decide:
     `changed: true` does not verify the registry state. Run
     `metavr xrsim runtime deactivate` only if the before-and-after checks show
     that this setup switched to Meta XR Simulator and `ActiveRuntime` still points
     to that same manifest. After deactivation, re-run the read-only `reg query`
     from step 3. Confirm that the original manifest path is back. A different,
     missing, or unreadable value means restoration is unverified. Report what you found and
     stop. Do not edit the registry.
     On macOS, deactivate only if activation changed the runtime; leave it alone
     if activation reported `changed: false`.
     Use your own terminal if administrator approval is required; the Editor's
     **Deactivate** menu does not undo a system-wide switch.

## Unreal Engine Setup

### Prerequisites

- Windows for the Meta XR Plugin's Unreal editor integration
- Unreal Engine 5.2 or later (5.3+ recommended)
- Meta XR Plugin installed and enabled

### Steps

1. **Install Meta XR Plugin**. In Unreal, open Edit > Plugins. Search for "Meta XR" and enable the plugin. Restart the editor if prompted.

2. In **Project Settings** > **Plugins** > **Meta XR**, set **XR API** to
   **Epic Native OpenXR**.
3. In the main toolbar, open **Meta XR Runtime** and select **Meta XR Simulator**.
   If the dropdown is named **Meta XR Simulator**, enable its toggle instead.
   If the editor asks to restart, choose **OK** in that dialog. Manually
   restarting the editor is not a substitute for accepting the dialog.
4. Select **VR Preview**. The editor selection applies to this editor process,
   not the system-wide OpenXR runtime. Where the simulator frontend is
   available, select a synthetic environment there.

### Troubleshooting Unreal

- If VR Preview launches with a black screen, confirm **Epic Native OpenXR**
  is selected and the toolbar dropdown has **Meta XR Simulator** checked.
- If controller input does not register, check the input mapping configuration in the simulator settings.
- Review the Output Log for Meta XR Simulator messages during startup.

## Updating the XR Simulator

1. Check Meta Quest Developer Hub for available updates periodically.
2. Download the latest version from MQDH or the developer portal.
3. Run the installer again. It will upgrade the existing installation in place.
4. After updating, restart your engine editor to pick up the new runtime.
5. Review the release notes for any configuration changes or new features.
