# Bone Animation Rules

- ALWAYS: `bone.localRotation = restPose * Quaternion.Euler(delta)` — never assign raw Euler to localRotation
- Store rest poses in `Start()` BEFORE any animation modifies bones
- For imported humanoid FBX rigs (e.g., Mixamo), prefer configuring the Avatar at import. Use `AssetPostprocessor.OnPreprocessModel()` to set `ModelImporter.animationType = ModelImporterAnimationType.Human`. For a runtime-created rig, use `AvatarBuilder.BuildHumanAvatar` with the rig root and a `HumanDescription` matching its skeleton and humanoid bone mapping. Check `avatar != null && avatar.isValid && avatar.isHuman` before assigning `Animator.avatar` and calling `Animator.GetBoneTransform()`.
- Disable Animator even without AnimatorController — it resets bones to bind pose every frame. Set `applyRootMotion = false` if controlling position via script (patrol, etc.)
- Mixamo axes: X = forward/back, Z = horizontal. Use combined X+Z for diagonal swing arcs
- Leg bones are sensitive to large deltas — Mixamo humanoid UpLeg bones have ~180° Z in their rest rotation, so absolute `Quaternion.Euler` values produce inverted/sideways legs. Always use rest-pose-relative rotation (`restPose * Quaternion.Euler(smallDelta)`), and keep leg deltas small (≤15°). Arm bones are more forgiving because their rest rotations are closer to identity
- Walk animation only when actually moving — check position delta between frames, not `rb.linearVelocity` (velocity may be non-zero even when blocked by walls)
- Use `Resources.Load<GameObject>` for SkinnedMeshRenderer models (not `LoadAssetAtPath<Mesh>`)
- Legacy Animation component conflicts with transform — animating `localPosition` via Animation overrides script-set position. Use procedural animation (sin-wave bob in Update) instead of legacy Animation clips

## SkinnedMeshRenderer Head Hiding (First-Person VR Avatars)
- Layer-based culling (`camera.cullingMask`) does NOT hide individual bones of a single SkinnedMeshRenderer — the entire mesh renders as one draw call on the root object's layer. Setting child bone GameObjects to a different layer has no effect on rendering
- To hide the head from the local player: displace the head bone far away each frame in LateUpdate (`headBone.localPosition += Vector3.down * 200f`). Store `headRestLocalPos` in Start and restore it before position calculations each frame
- `localScale = Vector3.zero` on bones is unreliable — Unity's SkinnedMeshRenderer may not properly collapse vertices for zero-scale bones
- Backward position offsets (`centerEye.forward * offset`) push the entire body behind the camera on horizontal quadruped models — avoid for animals. Use bone displacement instead
- When cloning an avatar for a mirror and syncing bone transforms, **skip any bone that the source avatar deliberately displaces** (e.g., head hidden from local player). Otherwise the clone copies the displacement and the mirror avatar's head stretches off-screen. Track the displaced bone index and `continue` past it in the sync loop

## Procedural Walk Animation Axes
- Don't assume bone-local X axis = forward/back swing. Bones with complex rest rotations (e.g., `(283, 121, 333)`) have local axes that don't align with world directions. `restPose * Quaternion.Euler(swing, 0, 0)` produces sideways motion instead of a walking gait
- For reliable forward/back leg swing regardless of bone orientation: use world-space rotation around the character's right axis: `bone.localRotation = restPose; bone.rotation = Quaternion.AngleAxis(swing, transform.right) * bone.rotation;` — reset to rest first, then apply world-space rotation
- Mixamo axis conventions (X = forward/back, Z = horizontal) only apply to Mixamo rigs — always verify for custom rigs by testing visually

## Limb IK for SkinnedMeshRenderer
- Never move just the end effector bone (`foot.localPosition = target`) — the skinned mesh stretches between the static shoulder and the displaced foot, creating unnaturally elongated limbs
- Use 2-bone CCD IK on the full chain (upper→lower→foot): reset bones to rest pose each frame, then apply 2-3 CCD passes using `Quaternion.FromToRotation(currentDir, targetDir)` in world space
- Clamp the IK target to 90% of the chain's maximum reach (`upperLen + lowerLen`) — prevents legs from extending beyond the character's natural proportions. Quadruped legs are much shorter than human arms; the IK target (controller position) will almost always exceed the chain's reach
