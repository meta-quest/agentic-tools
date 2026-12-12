# OVRCameraRig Reference

The OVRCameraRig prefab is the core XR rig in the Meta XR Core SDK (`com.meta.xr.sdk.core`). It replaces Unity's Main Camera for VR/MR development.

## Prefab Location

The OVRCameraRig prefab is part of the `com.meta.xr.sdk.core` package. Search for "OVRCameraRig" in the Project tab with filter set to "All" or "In Packages".

## Hierarchy

The OVRCameraRig hierarchy includes eye anchors, hand/controller anchors, and multimodal anchors under a TrackingSpace parent. To see the current structure, inspect the OVRCameraRig prefab directly or instantiate it in a scene.

## Attached Scripts

### OVRCameraRig.cs

Controls stereo rendering and head tracking. Maintains anchor Transforms for eyes and hands.

**Key Settings:**
- **Use Per Eye Cameras**: Use separate cameras for left/right eyes
- **Use Fixed Update For Tracking**: Update anchors in FixedUpdate() for physics fidelity (may cause judder if fixed rate doesn't match render rate)
- **Disable Eye Anchor Cameras**: Disable eye anchor cameras, use main camera for VR rendering

**Key Properties:**
- Use a scene query or retained component reference to find the rig. `OVRCameraRig.Instance`
  is **internal** in v205, not a public singleton API for user scripts.
- `UpdatedAnchors` - Event fired when eye pose anchors are set (subscribe for post-tracking-update logic)

**Key Methods:**
- `EnsureGameObjectIntegrity()` - Validates hierarchy structure
- `ComputeTrackReferenceMatrix()` - Gets the tracking reference matrix

### OVRManager.cs

The main VR hardware interface singleton. See [ovr-manager.md](ovr-manager.md) for full details.

## Setting Up OVRCameraRig

1. Inspect loaded/bootstrapped rigs and reuse the intended rig; remove only a default camera
   being replaced, not unrelated cameras.
2. For Core-only setup, load `Packages/com.meta.xr.sdk.core/Prefabs/OVRCameraRig.prefab` through
   `AssetDatabase` as a **`GameObject`**, then instantiate it. `Prefab` is not a Unity asset type:

   ```csharp
   var prefab = UnityEditor.AssetDatabase.LoadAssetAtPath<UnityEngine.GameObject>(
       "Packages/com.meta.xr.sdk.core/Prefabs/OVRCameraRig.prefab");
   if (prefab == null) throw new System.InvalidOperationException("OVRCameraRig prefab not found");
   var rig = UnityEditor.PrefabUtility.InstantiatePrefab(prefab) as UnityEngine.GameObject;
   if (rig == null) throw new System.InvalidOperationException("Rig instantiation failed");
   ```

3. Configure serialized OVRManager settings, then save the intended scene with an explicit
   non-empty path and check the save result. Save assets and verify persistence separately.

## Extended Rig Variants

For interaction, use `OVRQuickActionsAPI.AddOVRInteractionRig()` from the ISDK skill rather than
assuming a prefab named after a legacy rig variant. The OVR package's comprehensive prefab is
`Runtime/Prefabs/OVRComprehensiveInteractionRig.prefab` in v205; list the installed OVR
package's `Runtime/Prefabs/` to find the rig variants, and inspect their actual paths and wiring.

## Camera Configuration for MR/Passthrough

When enabling passthrough, the camera background and skybox must be configured. See [passthrough.md](passthrough.md) for the complete setup steps.

## Tracking Space

The TrackingSpace GameObject defines the reference frame for all tracking. Head-tracked pose values override the camera's Transform values, so the camera position always matches the user's real-world position and orientation.

For character-following setups, make the OVRCameraRig a child of the player object or create a tracking script that references the player.

## Doc Reference

- https://developers.meta.com/vr/documentation/unity/unity-ovrcamerarig
- API: https://developers.meta.com/vr/reference/unity/latest/class_o_v_r_camera_rig
