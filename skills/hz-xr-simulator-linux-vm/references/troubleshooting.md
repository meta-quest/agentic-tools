# Troubleshooting XR Simulator on a Linux VM

Start with the app's log and XR Simulator's own log in
`~/.config/MetaXR/MetaXrSimulator/logs/`, then `python3 $XRSIM_WEB_PY status`.

| Symptom | Cause | Fix |
| --- | --- | --- |
| `install_xrsim.sh`: "no public build of XR Simulator for Linux to download" | The download service did not answer, or the network blocks it | Retry; check that `https://www.oculus.com` is reachable from the VM. |
| `setup_vm.sh`: "no XR Simulator install found" | Step 1 did not run, or the install is elsewhere | Run `install_xrsim.sh`, or pass `--xrsim-dir DIR`. |
| `setup_vm.sh`: "could not unpack the graphics packages" | No apt, or the Ubuntu archive is unreachable | Install `xvfb` and `mesa-vulkan-drivers` with apt, or check `~/.local/share/xrsim/sys/apt/log`. |
| `xrsim_display`: "Xvfb needs /usr/bin/xkbcomp" | A VM swap reset `/usr/bin`, and `sudo` asked for a password | Run the `sudo install` command it prints once per VM boot. |
| The app says no OpenXR runtime was found | `XR_RUNTIME_JSON` is not set in that shell | `source ~/.xrsim/env.sh`; rerun `setup_vm.sh` if the file is missing. |
| `source ~/.xrsim/env.sh` says the XR Operator layer is gone | `metavr tools update xroperator` replaced its folder | Rerun `setup_vm.sh`. |
| The app fails to create a session | It is not a Vulkan app, or it runs without a display | XR Simulator on Linux accepts only Vulkan apps; run `xrsim_display` first. |
| The app's output or its layer log says `MCP port 8720 is in use` or `Failed to start MCP Server` | Another app with XR Operator holds 8720 | Both can run: start each app with its own `AGENTICXR_MCP_PORT` outside 8720-8730, such as 8740 (8721 is Web XRSim's), and reach each through its own connection. |
| Startup takes ~30 s, then no input | `persistent_data.json` names a `frontend_addr` (the simulator's desktop app) | Remove `frontend_addr` from `~/.config/MetaXR/MetaXrSimulator/persistent_data.json`. |
| Frames trail input | Software rendering on 2 vCPUs is about 0.4 s behind | Wait ~1 s after an input before grabbing a frame. |
| A few frames per second or fewer | Too many pixels for software Vulkan | Set `"eye_resolution_scale": 0.5` in `persistent_data.json`; simplify the scene. |
| Page says the link expired (401) | The token changed (new VM or new setup) | `python3 $XRSIM_WEB_PY status` prints the current link. |
| Page says "Waiting for your app" | No app runs with `XRSIM_WEB_VIEWER=1` | Start or restart the app; the page reconnects by itself. |
