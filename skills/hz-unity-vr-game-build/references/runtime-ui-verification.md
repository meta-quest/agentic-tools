# Runtime UI Panel Verification

## Table of Contents
- [Canvas and placement rules](#canvas-and-placement-rules)
- [Overlap detection for wall-mounted panels](#overlap-detection-for-wall-mounted-panels)
- [Verification sequence](#verification-sequence)

## Canvas and placement rules

For canvas setup, `SetParent` usage, and world-space UI positioning, apply rules from the `hz-unity-meta-quest-ui` skill. For bounds-based object placement, apply rules from the `hz-unity-placement` skill.

UI panels created at runtime (`Start()`/`Awake()`) do NOT exist in scene YAML — verify in play mode only.

## Overlap detection for wall-mounted panels

After fixing ANY panel positioning, verify ALL panels on the same surface — not just the ones you changed. In play mode, use a checked-in `unity --proxy-disable command run_script` helper. For UGUI, check active `Graphic` components for `CanvasRenderer` culling and take the world-space corners from `RectTransform.GetWorldCorners`. For mesh UI, take the eight corners of `Renderer.localBounds` and use the renderer transform to convert those corners to world space. Convert both sets of points to wall-local space and compare their extents along the two in-plane axes. Do not project `Renderer.bounds`: its world-axis-aligned box can inflate the footprint on a rotated wall.

## Verification sequence

1. Enter play mode through Pipeline and wait for a ready state.
2. Run the shared bounds helper with `unity --proxy-disable command run_script` to list UGUI and mesh panel extents on the target surface.
3. Check no two panels' bounds overlap.
4. Set the player's viewpoint with Meta XR Operator, save a player Game-view image with Pipeline `screenshot`, and inspect a bounded preview to confirm the expected panels are visible. The returned path is not visual evidence by itself.
5. Only then mark FIX SUBMITTED.
