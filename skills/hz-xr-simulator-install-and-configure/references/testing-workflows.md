# XR Simulator Testing Workflows

## Contents

- [Basic testing workflow](#basic-testing-workflow)
- [Common testing scenarios](#common-testing-scenarios)
- [Scriptable testing](#scriptable-testing)
- [Debugging with XR Simulator](#debugging-with-xr-simulator)
- [Limitations to be aware of](#limitations-to-be-aware-of)
- [When to test on a physical device](#when-to-test-on-a-physical-device)

## Basic Testing Workflow

Follow these steps each time you test your application in the XR Simulator:

1. **Choose the simulator environment**. Follow the Quick Start in `SKILL.md` to select the runtime for your app. In the simulator frontend, where available, choose the room. Select the input mode for the scenario you want to test.

2. **Set up input mapping**. Review the keyboard/mouse mapping. Adjust if your application requires specific controller buttons or hand poses that differ from defaults.

3. **Launch the app in simulator mode**. In Unity, enter Play Mode. In Unreal, use VR Preview. The simulator intercepts OpenXR calls and renders the scene.

4. **Navigate the scene with mouse and keyboard**. Use right-click + mouse to look around, WASD to move, and mapped keys to interact with objects.

5. **Test interactions**. Trigger controller buttons or hand poses to interact with UI elements, grab objects, or activate locomotion. Observe that your application responds correctly.

6. **Review logs and output**. Check the engine console or log files for warnings, errors, or unexpected behavior during the session.

## Common Testing Scenarios

### UI Interaction Testing

Test that menus, panels, buttons, and sliders respond to simulated input:

- Point the simulated controller ray at UI elements and press the trigger key.
- With hand tracking enabled, simulate a pinch gesture while the index finger ray intersects a button.
- Verify hover states, click feedback, and navigation between UI screens.
- Test UI at varying distances and angles from the user.

### Locomotion Testing

Validate movement systems in your application:

- **Teleport**: Aim with the thumbstick (mapped keys), press to show the arc, release to teleport. Confirm landing position and orientation are correct.
- **Smooth locomotion**: Use thumbstick-mapped keys for continuous movement. Check speed, direction relative to head or controller, and collision with obstacles.
- **Snap turn**: Press thumbstick left/right mappings. Verify the turn angle and smoothness.
- **Climbing or flying**: Test vertical movement mechanics if your app supports them.

### Object Interaction Testing

Test grab, release, throw, and manipulation:

- Move the simulated hand or controller near a grabbable object. Press the grip key to grab.
- Move the object around. Verify it follows the controller/hand position and rotation.
- Release the grip key. Confirm the object drops or remains in place as expected.
- Test two-handed manipulation by switching between left and right controller input groups.
- Verify distance grab mechanics if implemented.

### Mixed Reality Testing

For apps using passthrough and scene understanding, use this workflow where the
simulator frontend is available. Skip this room-selection workflow if you are
using the Linux `meta-xr-simulator` package, which has no frontend.

- Enable your app's passthrough feature and select a synthetic environment in the simulator frontend.
- Verify that your app renders correctly over the synthetic passthrough feed.
- Test plane detection by placing virtual content on detected surfaces (tables, walls, floors).
- Validate spatial anchors by creating, saving, and reloading them across sessions.
- Test occlusion behavior where virtual objects should appear behind real-world surfaces.

### Guardian Boundary Testing

Validate boundary-aware behavior:

- Where boundary simulation is available, move the simulated head toward the boundary.
- Confirm your application responds to guardian proximity events (e.g., dimming the scene, showing warnings).
- Test what happens when the user "steps outside" the boundary.
- Verify stationary boundary mode vs. room-scale boundary mode behavior.

## Scriptable Testing

### Automating Input Sequences

Drive the connected app with the input commands documented in
`hz-xr-simulator-control`. Put the sequence in your test harness and assert the
app outcome, such as whether the intended object moved. Input delivery alone
does not show that the app handled the input.

### Video Capture

Use `metavr xrsim record` for compositor video where supported. See
`hz-xr-simulator-control` for the workflow. A compositor recording shows what
happened; it does not replay head, controller, or hand inputs.

### CI/CD Integration

Build the desktop app and launch it directly with the simulator runtime selected
for that process. To use a different supported core configuration, set
`META_XRSIM_CONFIG_JSON` to its absolute path before launch. See the
Configuration Guide listed in `SKILL.md` for saved-setting precedence and the
separate Unity Editor activation behavior.

Run your test sequence against the connected app. Check the expected outcome
and retain logs and any visual evidence for diagnosis. A screenshot file's
existence does not show that the expected scene rendered.

## Debugging with XR Simulator

### Engine Debugger

The simulator runs your application on the desktop, so standard debugging tools work:

- Set breakpoints in your IDE (Visual Studio, Rider, VS Code) and step through XR interaction code.
- Watch variables for controller state, hand pose data, and head tracking values.
- Inspect the OpenXR call stack to understand how your application communicates with the runtime.

### Visual Debugging Overlays

Enable debug overlays in the simulator to visualize:

- Controller ray directions and hit points
- Hand skeleton joint positions
- Guardian boundary outlines
- Detected plane surfaces and their normals
- Spatial anchor positions

### Log Output Analysis

Use `metavr xrsim runtime logs` to locate the local simulator logs.

Review logs for:

- Runtime initialization and feature activation messages
- Input event traces showing button presses and pose updates
- Warnings about unsupported API calls
- Error messages from failed operations

### Comparing Simulator vs. Device Behavior

When behavior differs between simulator and device:

1. Reproduce the issue in both environments.
2. Capture logs from both the simulator and the device (via `adb logcat` for on-device).
3. Compare the OpenXR call sequences and return values.
4. Check whether the issue is related to timing (simulator runs at desktop frame rate, device at 72/90/120 Hz).
5. Verify that mock data returned by the simulator matches the format your code expects.

## Limitations to Be Aware Of

- **Performance characteristics differ from Meta VR hardware**. The simulator runs on a desktop CPU and GPU. Frame times, draw call budgets, and memory limits do not match Meta VR hardware. Never use simulator results for performance optimization decisions.
- **Some platform APIs return mock data**. System-level APIs such as the system keyboard, social/friends list, in-app purchases, and notifications return stub responses or may not be available.
- **Rendering quality and resolution differ**. The simulator does not replicate the device display's resolution, refresh rate, or lens distortion. Fixed foveated rendering is not applied.
- **Thermal throttling does not apply**. The device dynamically adjusts performance based on thermal state. The simulator does not simulate this behavior.
- **Audio spatialization may differ**. The simulator outputs audio through desktop speakers or headphones. HRTF and spatial audio behavior may not match the device's built-in audio pipeline.
- **Haptics are not available**. Controller vibration and haptic feedback cannot be experienced in the simulator.

## When to Test on a Physical Device

The simulator is valuable for rapid iteration but cannot replace on-device testing for:

- **Final performance validation**: Confirm frame rate, GPU utilization, and memory usage on Meta VR hardware.
- **Haptic feedback tuning**: Adjust vibration patterns and intensities with physical controllers in hand.
- **Comfort testing**: Evaluate motion sickness, field of view, and ergonomics on the actual device.
- **Store submission**: Meta requires on-device testing and validation before accepting store submissions.
- **Sensor-dependent features**: Test actual camera-based hand tracking, passthrough quality, and environment mesh accuracy with real sensors.
- **Multi-user co-location**: Validate shared physical spaces with multiple real devices.

Use the simulator for development and functional testing, then validate on device before shipping.
