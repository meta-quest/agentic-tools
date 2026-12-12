# Field-of-View Readiness

## Contents

- What gets clipped
- Field-of-view values
- Audit: quick scan
- Migrate: measure
- Severity
- Migration guidance
- Limits

Meta VR Glasses have a narrower field of view than Quest, so every audit checks for content the player would no longer see. The audit only finds candidates; the geometry is computed when migrating, because it needs the running project.

## What gets clipped

In VR the user can turn their head, so most content is never permanently off-screen. Two cases still break:

- **Head-locked content** — UI attached to the camera at a fixed angular offset: reticles, health and ammo counters, minimaps, tutorial pins, vignette and letterbox overlays. If that offset fit the wider field of view but falls outside the narrower one, it is clipped every frame and can never be brought into view.
- **Peripheral cues** — world content placed to the side that the player is expected to notice while looking at something else: a warning light, an arrow to the next objective, a character entering from the edge. With a narrower view it goes unseen unless the player happens to look there.

## Field-of-view values

Take the values from `essentials/field-of-view.md`. Meta VR Glasses have a nominal straight-ahead field of view of 70° × 66°, an upper bound; fit and gaze direction shrink what a person sees. Keep essential UI within the 58° × 54° perceived target, a conservative design figure rather than a hard edge: content outside it is at risk, and content outside 70° × 66° is clipped even in the best case. For the "fit before, not now" comparison, use the current target device's published values. If you don't have both sets, say so rather than guessing numbers.

## Audit: quick scan

Don't compute geometry in the audit, and don't open every hit or trace the scene layout for this pass; inventory what the scan in `SKILL.md` and the files you already read show:

- Canvases in screen space (`m_RenderMode` 0 or 1), and any `Canvas`, `RectTransform`, or `Renderer` whose ancestry passes through the camera, `CenterEyeAnchor`, or the `OVRCameraRig` center eye. Screen Space Overlay canvases don't render in the headset at all.
- Full-screen vignette or letterbox overlays.
- Cues the design expects players to catch at the edge of their view, where those files make it evident.

Report each with what it shows and why it might be clipped, marked as unmeasured.

## Migrate: measure

Compute the geometry; never estimate it from scene or prefab YAML. Get **resolved** transforms from the running project — Play mode or a build — and apply the frustum test. To reach HUD states without clicking through by hand, drive the running build with Meta XR Operator. If you can't run the project, report the candidates as unmeasured.

1. Express both views as tangent half-angles, `{ leftTan, rightTan, upTan, downTan }`, for the target view (the 58° × 54° perceived target for essential UI) and the current device.
2. For each candidate, read its resolved corner world positions and the center-eye camera world transform.
3. Per corner, in eye space with `z > 0`: `tanX = x/z`, `tanY = y/z`; a corner is inside a view when `-leftTan <= tanX <= rightTan` and `-downTan <= tanY <= upTan`. An element is **at risk** when at least one corner is inside the current device's view but outside the perceived target, and **clipped** when a corner is outside the 70° × 66° nominal view too.
4. Report each element at risk or clipped by severity, with per-corner margins in degrees past the target edge.

For peripheral cues, check that each one is reachable within the target view from where the player is expected to look, or has another way to draw attention.

## Severity

- **Critical** — always-visible HUD the player relies on (reticle, health, ammo, objective marker) clipped.
- **Warning** — secondary HUD partially clipped, a peripheral cue the player needs to progress, or a comfort overlay mis-sized for the narrower view.
- **Advice** — decorative head-locked element near the edge.

## Migration guidance

- Pull the HUD inward within the target's angular budget; prefer the primary 0–30° zone for must-see HUD.
- For a fixed-size world-space HUD (a camera-parented World Space canvas or renderer), reduce its physical extent or move it farther along the camera's forward axis without changing its eye-space X/Y offset. Moving it along its own sightline shrinks it without bringing its center inward; moving it closer makes it subtend a larger angle. Keep text and targets usable, then remeasure the corners.
- For a Screen Space - Camera canvas, changing `planeDistance` alone does not change angular size: Unity fits the canvas to the camera frustum at that distance. Adjust the element's layout or scale within the canvas, then remeasure.
- Convert edge HUD to an off-screen indicator (arrow or edge glow) when it must live at the periphery, and do the same for peripheral cues the player must notice.
- Re-tune vignette and letterbox to the narrower view rather than the wider one.
- Avoid simply hiding clipped HUD — relocate it; the information is usually needed.

## Limits (state these in the report)

- The audit lists candidates; only the migration measurement says what is clipped.
- First-order model: mono central frustum. Stereo (an element visible to one eye only) and lens distortion are refinements, not covered.
- If the measurement couldn't run, say so — never report "no issues found" for a pass that didn't run.
