# Debugging

This reference covers debugging tools and techniques for Meta Spatial SDK applications, including the Data Model Inspector, OVR Metrics Tool, logcat filtering, metavr integration, and common issue diagnosis.

## Data Model Inspector (DMI)

The Data Model Inspector is a real-time ECS debugging tool integrated into Android Studio via the Meta Horizon plugin. It provides a live view of all entities and their components in the running application.

### Accessing DMI

1. Connect your Meta VR device via USB
2. Launch your Spatial SDK app on the device
3. In Android Studio, open the Data Model Inspector panel (View > Tool Windows > Data Model Inspector)
4. Select your running application process

### Capabilities

- **Entity browser**: view all active entities in the DataModel, listed by ID and name
- **Component inspector**: select an entity to see all attached components and their current attribute values
- **Live updates**: attribute values update in real time as the application runs
- **Entity search**: filter entities by name, component type, or ID
- **Entity creation/destruction monitoring**: see when entities are created or destroyed

### Using DMI Effectively

```
Example DMI output:

Entity #42 "robot_arm"
  ├── Transform
  │     position: (1.2, 0.8, -2.1)
  │     rotation: (0, 0.707, 0, 0.707)
  │     scale: (1.0, 1.0, 1.0)
  ├── Mesh
  │     uri: apk:///models/robot_arm.glb
  ├── Grabbable
  │     enabled: true
  └── Health
        current: 85
        max: 100
```

DMI is invaluable for verifying that:

- Entities have the expected components attached
- Component attribute values match expectations
- Entities are being created and destroyed at the right times
- Transform positions match what you see on the device

## OVR Metrics Tool

The OVR Metrics Tool provides a real-time performance overlay displayed on the device, showing key metrics like frame rate, CPU/GPU utilization, and memory usage.

### Enabling OVR Metrics Tool

The performance overlay can be enabled through Meta Quest Developer Hub (MQDH) or via ADB shell commands:

```bash
# Enable the performance overlay via ADB
metavr adb shell setprop debug.oculus.perf.level 1
```

### Key Metrics to Monitor

| Metric            | Target                   | Warning Threshold           |
| ----------------- | ------------------------ | --------------------------- |
| App FPS           | 72/90/120 Hz (matches refresh) | Below target consistently  |
| CPU frame time    | Under frame budget       | Above 11ms (90 Hz)          |
| GPU frame time    | Under frame budget       | Above 11ms (90 Hz)          |
| Draw calls        | Varies by workload (80-600 Quest 2, 200-1000 Quest 3) | Above range for workload type |
| Triangles         | 750K-1M (Quest 2), 1M-2M (Quest 3)  | Above range                    |
| Memory usage      | Under 2 GB               | Above 3 GB                  |

### Frame Budget Reference

| Refresh Rate | Frame Budget |
| ------------ | ------------ |
| 72 Hz        | 13.9 ms      |
| 90 Hz        | 11.1 ms      |
| 120 Hz       | 8.3 ms       |

If either CPU or GPU frame time exceeds the budget, the application will drop frames.

## Logcat Debugging

Use logcat to monitor Spatial SDK runtime messages, warnings, and errors.

### Spatial SDK Log Tags

| Tag                | Description                                     |
| ------------------ | ----------------------------------------------- |
| `SpatialSDK`       | General Spatial SDK runtime messages             |
| `Compositor`       | VR compositor frame submission and layer info    |
| `Panel`            | Panel rendering, creation, and lifecycle events  |
| `Scene`            | Scene loading, environment configuration         |
| `DataModel`        | Entity and component operations                  |
| `ECS`              | System execution, queries, lifecycle             |
| `ISDK`             | Interaction SDK input events and state           |
| `Physics`          | Physics simulation messages                      |
| `MRUK`             | Mixed Reality Utility Kit scene understanding    |
| `GlXF`             | Scene file loading and parsing                   |

### Filtering for Spatial SDK Messages

```bash
# View all Spatial SDK messages
metavr log | grep "SpatialSDK\|Panel\|Scene\|DataModel"

# View only errors
metavr log --level E

# View panel-specific messages
metavr adb logcat --tag Panel

# View scene loading messages
metavr adb logcat --tag Scene --level I

# View ECS system execution issues
metavr adb logcat --tag ECS --level W
```

## Screenshot and Video Capture

### Screenshot Capture

```bash
# Capture a screenshot of the current VR view
metavr capture screenshot

# Capture and save to a specific location
metavr capture screenshot --output ./debug_screenshot.png
```

### Performance Tracing

```bash
# Capture a Perfetto performance trace (default 5 seconds)
metavr perf capture --duration 10000

# The trace is captured and saved with a session ID
# Load and analyze the trace using the session ID
metavr perf load <session_id>
```

## metavr Usage for Debugging

The `metavr` CLI provides essential debugging commands for Spatial SDK development.

### Application Logs

```bash
# View recent logs
metavr log

# Show only errors
metavr log --level E

# Show warnings and above
metavr log --level W

# Stream logs continuously
metavr adb logcat --follow
```

### Device State

```bash
# Check device connection
metavr device list

# Show device details (requires device_id argument)
metavr device info <device_id>

# Check battery status
metavr device battery

# Capture visual state for debugging
metavr capture screenshot
```

### Build and Deploy Cycle

```bash
# Install a new build
metavr app install app/build/outputs/apk/debug/app-debug.apk

# Force-stop and relaunch
metavr app stop com.example.myspatialapp
metavr app launch com.example.myspatialapp
```

### Reset App Data

Clearing returns the app to a fresh state and deletes its data:
wait for the user's approval, then run:

```bash
metavr app clear --yes com.example.myspatialapp
```

### Performance Analysis

```bash
# Check current performance state
metavr perf capture

# Monitor thermal state
metavr adb logcat --tag ThermalService --level W
```

## Common Debugging Scenarios

### Panel Not Rendering

**Symptoms**: the panel entity exists but nothing is visible on the device.

**Diagnostic steps**:

1. Verify the panel is registered with the same `R.id.*` used by its `Panel`
   component:
   ```bash
   metavr log | grep -i "panel\|registration"
   ```
2. Check that `Panel(panelRegistrationId = R.id.panel_name)` uses the exact ID
   from the typed panel registration.
3. Verify the panel's `Transform` places it within the user's field of view (not behind or too far away).
4. Check for Compose or View exceptions in the logs:
   ```bash
   metavr log --level E | grep -i "compose\|view\|layout\|render"
   ```
5. Ensure the panel dimensions are reasonable (not zero or negative).

### 3D Object Not Visible

**Symptoms**: an entity with a `Mesh` component exists but the model does not appear.

**Diagnostic steps**:

1. Verify the glTF file path is correct and the file is included in the APK assets:
   ```bash
   metavr log | grep -i "mesh\|glb\|gltf\|asset\|load"
   ```
2. Check the `Transform` position -- the object might be too far away, behind the user, or inside the floor.
3. Verify the model scale is not zero or extremely small.
4. Check for mesh loading errors in the logs:
   ```bash
   metavr log --level E | grep -i "mesh\|load\|file\|uri"
   ```
5. Ensure the glTF file is valid (test it in a glTF viewer like glTF Sample Viewer or Blender).

### Input Not Responding

**Symptoms**: entities do not respond to pointer or grab interactions.

**Diagnostic steps**:

1. Verify `VRFeature(this)` is returned by `registerFeatures()` and that the app
   has not opted into the simple controller input system.
2. Check `Mesh.hittable` for mesh ray hits. For touch-grabbing, check the grab
   volume and its grabbable target separately; a grab collider does not make a
   pointer-only entity respond.
3. With ISDK, check that `IsdkSystem.registerInteractableObserver` targets the
   interactable entity. If using a legacy `InputListener`, attach it to the
   created `SceneObject` and reattach if that object is replaced. Keep the
   handle and remove it outside input dispatch.
4. Check ISDK logs for errors:
   ```bash
   metavr log | grep -i "isdk\|input\|pointer\|collider"
   ```
5. Ensure collider shapes match the visible geometry (a mismatched collider can cause misses).

### Physics Issues

**Symptoms**: physics simulation produces unexpected behavior (objects falling through floors, incorrect collisions, instability).

**Diagnostic steps**:

1. Verify `PhysicsFeature(spatial)` is returned by `registerFeatures()`.
2. Verify the entity's released physics component and collision configuration
   against the physics sample for that SDK version. ISDK grab volumes do not
   replace physics collision configuration.
3. Configure static versus dynamic bodies using that physics API, not a generic
   `Collider` / `RigidBody` checklist.
4. Check for physics errors in the logs:
   ```bash
   metavr log | grep -i "physics\|collision\|rigidbody"
   ```
5. Verify scale is realistic -- physics simulation works best with objects between 0.1 and 10 meters.
6. Check that collider shapes are appropriate for the geometry.

### Performance Degradation

**Symptoms**: frame drops, judder, or low FPS reported by OVR Metrics Tool.

**Diagnostic steps**:

1. Check the current performance metrics:
   ```bash
   metavr perf capture
   ```
2. Identify whether the bottleneck is CPU or GPU (check which frame time exceeds the budget).
3. For CPU bottlenecks:
   - Check the number of active systems and their execution time
   - Look for expensive queries or large entity counts
   - Profile with Perfetto for detailed CPU flame graphs
4. For GPU bottlenecks:
   - Reduce polygon count, draw calls, and texture resolution
   - Simplify shaders and reduce overdraw
   - Check for unnecessarily high panel DPI settings
5. Check for thermal throttling:
   ```bash
   metavr adb logcat --tag ThermalService --level W
   ```
6. Capture a Perfetto trace for detailed analysis:
   ```bash
   metavr perf capture --duration 10000
   # Then load and analyze the trace
   metavr perf load <session_id>
   ```
