# Example: XRSIM Full Playthrough (T-061)

## Example test request
Ask the agent to run task T-061, verify the full playthrough in XR Simulator, and preserve build plans and problem logs.

## Context
All vertical slice build tasks complete. About 1,000 scene objects, 3 levels, and a dozen or more runtime game systems listed in the design spec. Build artifacts preserved.

## Expected Behavior
1. Enter play mode, verify XRSIM FOCUSED
2. Walk from spawn (Z=-19) through the starting area and hub to Level 1 via thumbstick
   locomotion
3. Verify each runtime system named in the design spec with Meta XR Operator `unity_*`
   hierarchy/perception tools (for example: player rig, scoring, HUD, tutorial, audio,
   collectibles, hazards, NPCs, moving platforms)
4. Run interactive tests: walk near a collectible (verify collection), teleport into a
   water hazard (verify respawn), teleport to Y=-20 (verify safety net)
5. Use Pipeline `screenshot` at each level and inspect a preview of the saved image to confirm the layout. The returned path only confirms where it was saved.
6. Categorize remaining tests: only mechanics that need physical gestures (for example
   swinging, throwing, two-handed grabs) are genuinely device-only

## Key Verification
- Continuous walking path from spawn to Level 1 with no obstructions
- Every runtime system in the design spec is present at play mode start
- Collectible, water hazard, and safety net verified interactively
- Only physical-gesture tests marked as BLOCKED (not floor/wall/visibility tests)
