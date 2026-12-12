# Animated Model Verification

When placing animated characters (animals, NPCs, enemies), verify the model supports bone-based animation — do NOT use static mesh models with procedural `transform.position` movement.

## Table of Contents
- [Bone-based vs procedural](#bone-based-vs-procedural)
- [Pre-placement checklist](#pre-placement-checklist)
- [Common failures](#common-failures)

## Bone-based vs procedural

- **Bone-based (correct):** A `SkinnedMeshRenderer` deforms against a bone hierarchy, and an `Animator` plays clips that move the bones. The rig and clips do not have to come from an FBX.
- **Procedural (rocking):** Model has `MeshFilter + MeshRenderer` (static mesh), no bones, and no skeletal clips. Moving via `transform.position` slides the rigid mesh; rotating via `transform.rotation` spins it. The visual result is rocking/sliding, not walking — there are no bones to deform.

## Pre-placement checklist

1. Verify the model has a `SkinnedMeshRenderer` bound to the expected bones and an `Animator` on the rig.
2. For an **imported FBX rig**, check its rig import settings and the clips the character uses. Check the FBX’s clip settings only when the clips come from that FBX. When using a vendor asset, prefer its configured prefab to the raw FBX.
3. For a **runtime-created humanoid rig**, do not require an FBX or `.fbx.meta`. After setup, verify `Animator.avatar` is non-null, `isValid`, and `isHuman`. Check that `GetBoneTransform()` resolves the humanoid bones the character needs.
4. In Play Mode, trigger the intended clip and confirm the bones and skinned mesh move as expected. If the character uses an `AnimatorOverrideController`, verify the variant’s clip mapping.

## Common failures

- Using a placeholder static mesh instead of the animated prefab from the asset pack. For an imported vendor asset, check that the scene uses the configured animated prefab before debugging the animation code.
- Correct prefab placed but animation still looks wrong: verify the AnimatorController state transitions fire (`animator.GetCurrentAnimatorStateInfo(0)`), check `animator.speed` is reasonable (0.3–2.0), ensure `applyRootMotion = false` for script-driven movement, and call `animator.Rebind()` after additive scene loads on device.
