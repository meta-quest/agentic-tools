# Scene Integrity Test Categories

## Table of Contents
- [Overview](#overview)
- [Category 1: Material Audit](#category-1-material-audit)
- [Category 2: Placement Bounds](#category-2-placement-bounds)
- [Category 3: Collider Integrity](#category-3-collider-integrity)
- [Category 3b: Z-Fighting Detection](#category-3b-z-fighting-detection)
- [Category 4: Enemy Behavior](#category-4-enemy-behavior)
- [Category 5: UI / Text Bounds](#category-5-ui--text-bounds)
- [Category 5b: Interactive UI Visibility](#category-5b-interactive-ui-visibility)
- [Category 6: Physics Safety](#category-6-physics-safety)
- [Generating Scene Integrity Tests](#generating-scene-integrity-tests)

## Overview

Every VR project's test plan must include Scene Integrity tests. These verify systematic properties across ALL objects in the scene — they catch the classes of bugs that specific named-object tests miss. Run these before interactive testing.

Tests follow the same ID/Description/Expected Result format. They don't name specific objects — they say "all renderers" or "all props." The executing agent adapts to whatever tools are available.

### Category 1: Material Audit
Catches: purple materials on device, invisible models, untextured surfaces, shader errors.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-MAT1 | Check all renderers for valid materials | 0 renderers with null material or error shader name |
| SI-MAT2 | Check all materials have valid shader (not Hidden/InternalErrorShader) | 0 materials with error shader |
| SI-MAT3 | For asset-bound textures, verify a serialized reference in the active shader’s expected texture property (for example, `_BaseMap` on URP Lit). For runtime-bound textures, inspect the binding code, shader property, and texture source in preflight. Report FAIL for a known defect; otherwise mark BLOCKED until a target build confirms the rendered binding after initialization. | 0 missing texture bindings; no PASS for runtime-only bindings without target-build evidence |
| SI-MAT4 | Check no material has _BaseColor set to (0,0,0,0) or fully transparent | 0 invisible materials |

### Category 2: Placement Bounds
Catches: floating props, objects clipping through walls, wrong scale, missing from rooms.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-PLC1 | Check all props have bounds.min.y >= floor level (-0.1m tolerance) | 0 props below floor |
| SI-PLC2 | Check all props have bounds within room walls | 0 props extending past room boundaries |
| SI-PLC3 | Check all props have renderer.bounds.size > 0.01m in all axes | 0 invisible-tiny props |
| SI-PLC4 | Check all graffiti/decals are flush against wall (within 0.05m of wall surface) | 0 floating decals |
| SI-PLC5 | Verify expected prop count per room matches scene hierarchy child count | 0 rooms missing expected props |

### Category 3: Collider Integrity
Catches: player walkthrough, thin walls, invisible blockers, oversized colliders.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-COL1 | Check all wall colliders >= 1m thick in world space | 0 thin walls |
| SI-COL2 | Check all floor colliders >= 1m thick in world space | 0 thin floors |
| SI-COL3 | Check no collider extends into adjacent rooms (bounds within own room) | 0 cross-room colliders |
| SI-COL4 | Walk player perimeter of each room hugging walls — verify position stays within room bounds | 0 walkthrough points |
| SI-COL5 | Check all door openings: sum of door panel widths >= opening width | 0 gaps in doors |
| SI-COL6 | Check all FBX-imported renderers have a Collider component | 0 uncollidered FBX props on or near gameplay paths |

### Category 3b: Z-Fighting Detection
Catches: flickering surfaces from coplanar geometry.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-ZF1 | Check all pairs of renderers within 0.5m for coplanar surfaces (normals dot product >0.99 AND plane distance <0.01m) | 0 coplanar pairs within 0.01m |

### Category 4: Enemy Behavior
Catches: enemies stuck in walls, wrong orientation, firing after death, pathfinding failures.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-ENM1 | Activate enemies, poll positions over 5s — verify all stay within room bounds | 0 enemies outside room |
| SI-ENM2 | Activate enemies, verify all face toward player (dot product forward-toPlayer > 0) | 0 enemies facing away |
| SI-ENM3 | Kill each enemy, wait 3s, verify 0 new projectiles spawn from dead enemy positions | 0 post-death attacks |
| SI-ENM4 | Verify all enemies start inactive before player enters their room | 0 prematurely active enemies |
| SI-ENM5 | Verify enemy collider bounds fit within walkable corridors (not wider than narrowest passage) | 0 oversized enemy colliders |

### Category 5: UI / Text Bounds
Catches: text overflow, reversed text, floating UI, unreadable text.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-TXT1 | Check generated text fits its intended panel. For `TextMeshProUGUI`, compare text bounds with the parent `RectTransform` in the same space. For mesh TMP, transform the corners of its local text bounds into the intended panel’s local plane and compare against that panel’s usable extents; do not use the world AABB | 0 overflowing text |
| SI-TXT2 | Check all TMP text content is non-empty where expected | 0 blank text displays |
| SI-TXT3 | Check all TMP fontSize > 0 and autoSizeMax > 0 | 0 zero-size text |
| SI-TXT4 | Check all world-space TMP forward vector faces room interior (not wall) | 0 backward-facing text |
| SI-TXT5 | Check all Canvas worldCamera is assigned (for world-space canvases) | 0 unassigned canvas cameras |

### Category 5b: Interactive UI Visibility
Catches: invisible buttons, missing UI elements, runtime-created UI that never spawned, conditional-compilation UI stripped from builds.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-UIV1 | In play mode, require at least one qualifying visual on each interactive UI element (buttons, selectors, menus, HUD), either on the element or on an active child. For UGUI, require an enabled `Graphic` on an active Canvas, nontrivial `RectTransform` area, and no `CanvasRenderer` culling. For mesh UI, require an enabled `Renderer` with nontrivial bounds. Confirm visibility from the player viewpoint. | 0 interactive UI elements missing a visible graphic or mesh |
| SI-UIV2 | For each interactive UI, capture screenshot from player viewpoint — UI must be visible in the image | 0 UI elements missing from screenshots |
| SI-UIV3 | Verify required `#if DEVELOPMENT_BUILD` components in a Player built with Development Build enabled. Check them in Editor Play Mode only if their guard also includes `UNITY_EDITOR`. | 0 required dev-only components missing from the Development Player; not evaluated if only Editor Play Mode ran |
| SI-UIV4 | For runtime-created UI (buttons built in Start()), verify child count > 0 after Start() completes | 0 empty runtime UI containers |

### Category 6: Physics Safety
Catches: fall-through, gravity race conditions, respawn failures, safety net gaps.

| ID | Test Description | Expected Result |
|----|-----------------|-----------------|
| SI-PHY1 | Teleport player to each room center at Y=0.5, wait 1s — verify Y >= 0 | 0 fall-through rooms |
| SI-PHY2 | Teleport player to Y=-20, verify respawn within 2s | Safety net teleport fires |
| SI-PHY3 | Verify ground plane or safety net exists below all walkable areas | Ground plane present |
| SI-PHY4 | Walk through all room transitions — verify continuous floor (no gaps > 0.1m) | 0 floor gaps |
| SI-PHY5 | Verify all spawn points are inside room bounds and above floor | 0 invalid spawn positions |

### Generating Scene Integrity Tests

When generating a test plan for a new scene:
1. List all rooms with their world-space bounds (wall positions)
2. List all expected props per room from the scene hierarchy
3. Auto-populate SI test IDs with room-specific parameters
4. Scene Integrity tests go BEFORE hand-authored Visibility/Geometry/Placement tests
5. Failures in SI tests often indicate systematic issues — fix the root cause before running interactive tests
