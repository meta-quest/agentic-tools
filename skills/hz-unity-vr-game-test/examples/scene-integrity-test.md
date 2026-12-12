# Example: Scene Integrity Test Suite

## Prompt
Ask the agent to run the scene integrity tests for task T-NNN and preserve build plans and problem logs.

## Context
Prototype scene with ~50 objects. Need systematic verification before on-device testing. Build artifacts like `build_tasks.md` and `docs/problem_log.md` are preserved.

## Expected Behavior
Run all 6 SI categories with structured Unity CLI queries and checked-in/shared `run_script` helpers; use Meta XR Operator only for the play-mode physics cases:

1. **SI-MAT** (Materials): iterate all Renderers, check for null materials and error shaders
2. **SI-PLC** (Placement): verify spawn point inside the starting room, props resting on
   surfaces, goals on the floor, collectibles grounded
3. **SI-COL** (Colliders): all walls >= 1m thick, floor >= 1m thick, triggers correctly
   configured, safety net present
4. **SI-TXT** (Text/UI): all text content non-empty, fontSize > 0, forward vectors face
   room interior
5. **SI-PHY** (Physics): teleport to each area center at Y=0.5, verify Y >= 0 after 1s.
   Teleport to Y=-20, verify respawn
6. **SI-ENM** (Enemies): activate each enemy, poll position over 5s, verify it stays within
   level bounds

## Key Verification
- Results recorded in test report with PASS/FAIL per test ID
- Any FAIL becomes a P-entry in problem_log.md
- All SI tests run BEFORE interactive gameplay tests
