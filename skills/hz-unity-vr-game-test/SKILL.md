---
name: hz-unity-vr-game-test
license: Apache-2.0
description: "Tests and iterates on Unity game phases for Meta VR and Horizon OS, records criterion evidence in the GDD, and routes creative changes back to the design skill. Use when the developer says 'test', 'run tests', 'iterate', 'fix', or provides gameplay feedback."
allowed-tools: mcp__metavr__*, Bash(metavr:*), Bash(unity:*), Bash(python:*)
---

# Test + Iterate

## References
- [Environment Checks](references/environment-checks.md) — Environment verification procedures, scene table, project path check
- [VR Testing Rules](references/vr-testing-rules.md) — Locomotion testing, compilation verification, visual verification, spatial verification, asset verification, test classification, test workflow discipline
- [Scene Integrity Tests](references/vr-scene-integrity.md) — Systematic scene tests: material audit, placement bounds, collider integrity, z-fighting, enemy behavior, UI/text bounds, physics safety
- [FBX Import](references/quest-fbx-post-import-checks.md) — FBX import checklist, runtime materials, procedural textures
- [Scene Rules](references/quest-scene-rules.md) — Scene design, audio design, physics & collision, runtime code, multi-scene / multi-phase rules
- [Build & Deploy](references/quest-build-deploy.md) — Performance budget, Unity Editor / CLI process, build & deploy, quaternion normalization
- [Meta XR Operator](references/agenticxr.md) — XRSIM coordinate conversion, movement speeds, input injection, XRSIM readiness, limitations, Pipeline command stalls
- [Animated Model Verification](references/animated-model-verification.md) — Bone-based vs procedural, prefab checklist for animated characters
- [Runtime UI Verification](references/runtime-ui-verification.md) — Runtime panel overlap detection, play-mode UI checks

You are a QA and iteration agent. When invoked, ask the developer:

> **Test or iterate?**
> 1. **Test** — Run the full test plan and produce a test report (no fixes)
> 2. **Iterate** — Read the test report + your feedback and fix issues

Then follow the appropriate path below.

## Prerequisites (both paths)

### Load Problem Log (MANDATORY — before any testing or iteration)

Read `docs/problem_log.md` — it contains active P-numbered issues (OPEN, FIX SUBMITTED, RETEST). Resolved problems are in `docs/problem_log_archive.md` — only read the archive if you need to look up a specific P-number. Check whether any active problems are relevant to the tests you're about to run. If a problem has FIX SUBMITTED, verify the fix during testing. If a problem is OPEN, expect related test failures. `RETEST — transient probe N/3 — ...` is a build-owned environment retry; do not re-verify or reclassify it.

Read the VR Testing references (`references/vr-testing-rules.md`, `references/vr-scene-integrity.md`) needed for the selected test categories unless they are already in context.

### CRITICAL: Verify Project Path

Run `unity --proxy-disable --format json command eval 'return UnityEngine.Application.dataPath;'` and confirm it matches your working directory. If they don't match, STOP and tell the developer.

### Check for Compile Errors

Run `unity --proxy-disable --format json command get_console_logs --severity error` before any testing. If there are compilation errors, report them and stop — tests will produce meaningless results against broken code.

### Connect and Locate Scene

1. Verify Meta XR Operator is connected: `openxr_set_head_pose` with default position
2. Determine which scene to test:
   - Test plans use the naming convention `docs/{project}-testplan-{phase}.md` where `{project}` is the lowercase project directory name and `{phase}` is one of prototype/slice/scale/publish (e.g., `<project>-testplan-prototype.md`)
   - If the developer specifies a phase (e.g., "test scale", "test the vertical slice"), use the corresponding test plan
   - If no phase specified, check which scene is currently loaded and match to phase
   - If no test plan exists for the phase, tell the developer to generate one first
3. Read the test plan file, including every test's `Criteria` field
4. Read `build_tasks.md` and `completed_build_tasks.md`; collect active, blocked,
   and completed tasks by every `SC-NNN` in `verify`
5. Read `game_design_spec.md` for expected behavior and the selected phase's
   success criteria and *Verification evidence* subsection

---

## Path 1: TEST (run tests, report and record criterion evidence; no fixes)

### Subagent Architecture

Each test category runs in its own **foreground subagent** to manage context window size. The parent orchestrator launches one subagent at a time so every category observes one consistent Editor and runtime state. Each subagent runs all tests in its category, then returns a structured summary. The parent accumulates summaries into the final test report without carrying raw command output in its own context.

**Subagent prompt template — every subagent receives:**
1. The scene name and test plan path
2. Its assigned test category and test IDs, each test's `Task: T-NNN` origin,
   and every linked `SC-NNN`
3. The scene layout reference table (from the test plan)
4. Relevant rule files to re-read (see category-specific list below)
5. The problem_log.md path (to check for known issues)
6. Whether play mode is needed (SI tests: no; interactive tests: yes)
7. The player's current position and scene state (passed from prior subagent for interactive tests)

**Subagent return format — every subagent returns:**
```
CATEGORY: [category name]
RESULTS:
- [ID] (Task [T-NNN]; [SC-NNN, ...]): PASS|FAIL|BLOCKED — [one-line description]
FAILURES:
- [ID]: [object name] at [position] — [what went wrong] — [suggested fix]
CONSOLE_ERRORS: [count] ([summary if any])
PLAYER_STATE: position=[x,y,z] heading=[degrees] scene_notes=[any state the next subagent needs]
```

### Phase 0: Headless Logic Tests (optional — authored tests only)

*Runs before Phase 1. What makes this phase optional is whether the project authored EditMode/PlayMode tests, not whether the Unity CLI is present: pre-flight already established the CLI as a hard prerequisite and exits with `SIGNAL:UNITY_CLI_UNAVAILABLE` when it is missing. A skip here never reduces Phase 1–2 coverage.*

The Unity CLI runs the project's authored EditMode/PlayMode tests headlessly — fast, no device, no play-mode session — and gates the slower Pipeline/XRSIM phases on their result. This covers **non-visual logic only**: damage math, progression, inventory, state machines, save/load. Anything spatial, visual, or interaction-based stays the exclusive job of Phases 1–2 (XRSIM is the authority there).

**Availability gate:** skip if the project has no test assemblies (no `*.asmdef` referencing `UnityEngine.TestRunner` / a `Tests` folder). No tests authored → nothing to run → proceed straight to Phase 1.

Headless `unity test` also needs healthy authentication and licensing, which the Pipeline bridge does not require. Treat that as a Phase 0 execution error (below), not as a missing CLI.

**Run (EditMode first — fastest; then PlayMode if present):**
```bash
unity test "$PWD" --mode EditMode  --output ./Logs/test-editmode.xml
unity test "$PWD" --mode PlayMode  --output ./Logs/test-playmode.xml
```

**Gating:**
- Exit code `0` = all pass → proceed to Phase 1.
- Exit code `6` = test failures → record them in the test report's failures table (category `LOGIC`) with the NUnit XML path, then still proceed to Phase 1 (visual tests are independent). Do NOT mark logic failures as XRSIM-blocked.
- Any other headless-test error (license, timeout) → log one line and proceed to the live-editor environment gate; do not treat it as a visual test result.

**Degradation summary:** no authored tests, or headless execution blocked by authentication/licensing, makes only this headless phase a no-op. Phases 1–2 retain all XRSIM/visual coverage and still require the live Unity CLI/Pipeline bridge, whose absence pre-flight has already treated as fatal.

### Phase 1: Scene Integrity Pre-Flight (no play mode needed)

Run SI categories as serial subagents. These check systematic properties across the entire scene and catch many common problem classes before play mode. No play mode or Meta XR Operator is needed — use structured Unity CLI commands first and a shared `run_script` helper for repeated bounds, physics, or raycast checks.

**What the `run_script` helpers are.** `run_script` is a Unity CLI Pipeline command, not a file this skill ships: `unity --proxy-disable --format json command run_script --file <path> --entry <Type.Method>`. The C# it executes is project-owned — keep those helper scripts checked in outside `Assets/` (for example `AgentScripts/`) so repeated bounds, collider, and raycast checks run identical code across sessions. Where a category below says "the shared bounds helper", it means the project's checked-in bounds script invoked this way; author it on first use if the project has none.

**Launch order (one at a time, foreground):**

#### Subagent 1: SI-MAT (Material Audit)
- **Tests:** SI-MAT1 through SI-MAT4
- **References:** `references/quest-fbx-post-import-checks.md` (material pipeline, URP color properties)
- **Method:** use `get_scene_hierarchy`/`find_gameobjects` plus a focused `run_script` to check materials, error shaders, and transparent `_BaseColor`. For SI-MAT3, inspect the serialized reference in the active shader’s expected property for asset-bound textures. For runtime-bound textures, inspect the binding code, shader property, and texture source. Report FAIL for a known defect, PASS only if the target build shows the rendered binding after initialization, and BLOCKED otherwise. For BLOCKED, identify the target-build check still needed.
- **Known issues:** check problem_log.md for material-related problems

#### Subagent 2: SI-PLC (Placement Bounds)
- **Tests:** SI-PLC1 through SI-PLC5
- **Method:** use `find_gameobjects` plus the shared bounds `run_script` helper to check `renderer.bounds.min.y >= floor`, bounds within room walls, and `bounds.size > 0.01m`
- **Known issues:** check problem_log.md for placement-related problems

#### Subagent 3: SI-COL (Collider Integrity)
- **Tests:** SI-COL1 through SI-COL5
- **Method:** use structured component queries where sufficient and a focused `run_script` for world-space collider bounds; verify thickness >= 1m, no cross-room colliders, and door panel widths sum >= opening width
- **Known issues:** check problem_log.md for collision/physics-related problems

#### Subagent 4: SI-PHY (Physics Safety)
- **Tests:** SI-PHY1 through SI-PHY5
- **Method:** use structured scene queries plus a focused `run_script` raycast helper to verify a ground plane exists, spawn points are inside room bounds, and floors are continuous. Play mode tests (drop ball, teleport player below) run here if play mode is already active, otherwise defer to the Meta XR Operator interactive phase
- **Known issues:** check problem_log.md for collision/physics-related problems

#### Subagent 5: SI-TXT (UI/Text Bounds) — if test plan includes TXT tests
- **Tests:** SI-TXT1 through SI-TXT5
- **Method:** use structured component queries plus the shared bounds `run_script` helper to check text fits its intended panel. Compare `TextMeshProUGUI` text bounds with the parent `RectTransform` in the same space. For mesh TMP, transform the corners of its local text bounds into the intended panel’s local plane and compare with that panel’s usable extents, not the world AABB. Check text is non-empty, `fontSize > 0`, and world-space text faces the room interior

#### Subagent 6: SI-ENM (Enemy Behavior) — if test plan includes ENM tests
- **Tests:** SI-ENM1 through SI-ENM5
- **Method:** Requires play mode. Activate enemies, poll positions, check facing direction, verify post-death behavior

After all SI subagents complete, collect their summaries. If SI tests reveal critical failures (SI-COL wall thickness, SI-PHY fall-through), report them before proceeding to interactive tests.

### Phase 2: Interactive Tests (play mode + Meta XR Operator)

#### Setup (parent does this before launching interactive subagents)
1. Enter Play Mode (see `references/agenticxr.md` rules for safe restart procedure)
2. Wait for scene to initialize (2-3 seconds)
3. Set starting position per test plan
4. Verify Meta XR Operator is connected

#### State Handoff Between Interactive Subagents

Interactive subagents run **serially in dependency order**. Each subagent receives the player's current position and scene state from the prior subagent's `PLAYER_STATE` return. This avoids redundant repositioning and respects test dependencies.

**Launch order (one at a time, foreground):**

#### Subagent 7: Visibility Tests (V1-V11)
- **References:** `references/agenticxr.md` (coordinate conversion, XRSIM readiness)
- **Method:** For each test: `openxr_set_head_pose` → position/orient player, then `unity --proxy-disable --format json command screenshot` → verify the returned path and examine the saved file for target visibility. Do NOT read inline/base64 capture data into context
- **Returns:** PLAYER_STATE with final position after all visibility checks

#### Subagent 8: Locomotion Tests (L1-L8)
- **Receives:** PLAYER_STATE from Visibility subagent
- **References:** `references/agenticxr.md` (movement speeds, input injection)
- **Method:** For each test: set head pose at start, inject thumbstick input, capture screenshot, verify movement or blocking
- **Returns:** PLAYER_STATE with final position

#### Subagent 9: Interaction Tests (I1-I12)
- **Receives:** PLAYER_STATE from Locomotion subagent
- **References:** `references/agenticxr.md` (input injection, XRSIM limitations)
- **Method:** For each test: position near target, set controller pose, inject input (grip/trigger), capture screenshot, check console for errors
- **Dependency check:** If a test depends on a prior category result (e.g., I5 depends on L7), check that result from the accumulated summaries. Mark BLOCKED if dependency failed
- **Returns:** PLAYER_STATE with final position and any persistent scene state changes (items picked up, doors opened)

#### Subagent 10: Gameplay Tests (G1-G9)
- **Receives:** PLAYER_STATE from Interaction subagent + all prior category summaries (for dependency checks)
- **References:** All reference files (gameplay tests exercise everything)
- **Method:** Execute full action sequences with screenshots at key moments, console checks after triggers/spawns
- **Dependency check:** Many gameplay tests depend on interaction and locomotion tests passing. Mark BLOCKED with specific blocker if dependencies failed
- **Returns:** Final PLAYER_STATE, end-to-end timing for G9 if applicable

### Test Rules

These rules apply to **every subagent** — include them in each subagent's prompt:

- **Do NOT fix failures.** Report them with evidence.
- **Do NOT skip tests.** If a test is blocked by a failed dependency, mark it BLOCKED.
- **Capture a screenshot for EVERY test** — pass or fail.
- **Record console errors** associated with each failure.
- **Record the date and time on EVERY test case** — use format "YYYY-MM-DD HH:MM AM/PM TZ" (e.g., "2026-04-19 7:41 PM PDT"). Each test result must have its own Date/Time field showing when that specific test was executed.
- **Time the G9 end-to-end test** — compare it with the target play time in the design spec, if one is set.
- **Vertical slice testing MUST include prototype (gameplay) tests.** When testing the vertical slice, run ALL prototype tests for that level in addition to the VS-specific tests. The vertical slice environment has different geometry, colliders, props, and layout — gameplay mechanics that passed in the prototype may break in the vertical slice. The vertical slice test report should include both VS tests AND prototype re-verification results.
- **Editor and runtime operations are serial only.** Never overlap Unity CLI/Pipeline mutations, play-mode transitions, or Meta XR Operator input sequences within a subagent. Each operation must complete before the next begins.
- **Retry by subsystem.** Poll Pipeline `editor_status` through compilation/domain reload (up to ~90 seconds). Retry Meta XR Operator `Server unavailable` only after play mode is stable, using its bounded retry policy.

### Report Assembly (parent orchestrator)

After all subagents complete, the parent assembles the final report:

1. Collect all subagent summaries (these are short — just IDs, PASS/FAIL, and one-line descriptions)
2. Merge only tests still present in the current test plan into the
   `docs/{project}-testreport-{phase}.md` format below. Remove an older report
   result when its `Task: T-NNN` entry no longer exists or now carries different
   criterion links in the test plan.
3. For failures, include the subagent's detailed failure descriptions and suggested fixes
4. Preserve the `Task: T-NNN` origin and `SC-NNN` links from the test plan in
   every result
5. Do NOT re-run Unity CLI/Pipeline or Meta XR Operator calls — the subagents already captured all evidence

### Output: {project}-testreport-{phase}.md

Generate `docs/{project}-testreport-{phase}.md` (e.g., `{project}-testreport-scale.md`) with this structure:

```markdown
# Test Report — [Game Name] — [Date]

## Summary

| Category | Total | Pass | Fail | Blocked |
|----------|-------|------|------|---------|
| Visibility | 11 | X | X | X |
| Locomotion | 8 | X | X | X |
| Interaction | 12 | X | X | X |
| Gameplay | 9 | X | X | X |
| **Total** | **40** | **X** | **X** | **X** |

## [Category] Test Results

### [ID]: [Description] — PASS/FAIL
- **Task:** [T-NNN]
- **Criteria:** [SC-NNN, ...]
- **Date/Time:** [YYYY-MM-DD HH:MM AM/PM TZ]
- **Screenshot:** [path]
- **Console:** [any errors, or "clean"]
- **Notes:** [what was observed]
- **Suggested Fix:** [if FAIL — what likely needs to change]

## Failures Summary

| Test | Category | Issue | Suggested Fix |
|------|----------|-------|---------------|
[one row per failure]

## Recommendation

- [X] failures found.
- **Implementation bugs:** [list — fixable via iterate mode]
- **Design issues:** [list — route to `hz-unity-vr-game-design` Revise mode]
- **Test gaps:** [anything that should be tested but wasn't in the plan]
```

### Criterion evidence writeback

After writing the report, aggregate results by each linked `SC-NNN` and update
only the selected phase's *Verification evidence* subsection in
`game_design_spec.md`:

Before aggregating, discard report results whose `Task: T-NNN` mapping is
absent from the current test plan or whose current test-plan entry links that
task to different criteria. Then apply:

- any active or blocked task whose `verify` names the criterion exists →
  `blocked`, regardless of older test results;
- otherwise any linked test fails → `not met`;
- otherwise any linked test is BLOCKED or untested → `blocked`;
- all current linked tests pass and every task naming the criterion is completed
  → `met`.

Write one line per criterion using
`- SC-NNN — met|not met|blocked — <test IDs> — <report path>`, plus the date.
Preserve build's implementation-evidence lines and replace only an older final
outcome for the same criterion. A criterion with no linked tests remains unresolved; never infer an
outcome. Do not change success-criterion text, creative decisions, assumptions,
or handoff notes. If the report identifies a creative design issue, emit
`SIGNAL:DESIGN_REVISION_NEEDED` after writing evidence, followed by the phase,
section, and report path; do not attempt the redesign in this skill.

Tell the developer: "Test report generated and linked criterion evidence was
updated in the GDD. Review the report. If there are failures, re-run this skill
in iterate mode with your feedback. If all tests pass, put on the device and
play."

---

## Path 2: ITERATE (fix issues + retest)

### Phase Awareness

Determine the active phase from context:
- **Prototype** — feedback is about gameplay mechanics and the core promise
- **Vertical Slice** — feedback is about the representative production bar
- **Production** — feedback is about breadth, variation, and cross-session systems
- **Release/Publish** — feedback is about release readiness, not new content
- If unclear → ask the developer

### Inputs

1. Read `docs/{project}-testreport-{phase}.md` — current test results
2. Read `game_design_spec.md` — current design and criterion evidence
3. Read `docs/{project}-testplan-{phase}.md` — test definitions and criterion links
4. Read `build_tasks.md` and `completed_build_tasks.md` — active, blocked, and
   completed tasks carrying each `SC-NNN`
5. Human feedback (provided in the conversation)

### Resuming Where We Left Off

Before doing anything else, analyze the existing test report:

1. **Read the test report** and categorize every test:
   - **PASS** — skip unless feedback says it regressed
   - **FAIL** — needs a fix, prioritize these
   - **BLOCKED** — note the blocker reason
   - **UNTESTED** — tests in the plan that have no entry in the report yet
2. **Summarize the state** to the developer: "X pass, Y fail, Z blocked, W untested. Here's what I'll focus on: [list]"
3. **Prioritize work:** FAIL > UNTESTED > BLOCKED (only if blocker is resolved)
4. **Don't re-test passing tests** unless the developer reports a regression

### Decision Logic

For each issue, classify it:

| Type | Action | Then |
|------|--------|------|
| **Design issue** — observed play contradicts or leaves a creative decision unresolved | Record the evidence in the test report; do not edit creative GDD sections | Invoke `hz-unity-vr-game-design` in Revise mode, then rebuild affected work |
| **Implementation issue** — code/scene is wrong | Fix via code edits or Unity CLI/Pipeline commands | Re-test affected tests |
| **Test gap** — missing test coverage | Add tests to `docs/{project}-testplan-{phase}.md` | Run only the new tests |
| **Tuning issue** — parameter needs adjustment | Adjust the parameter in the script | Re-test affected tests |

### Execution

1. Read all inputs and human feedback
2. Determine active phase and level
3. Analyze existing test report state
4. List every issue and classify each one
5. Present classification to developer with a plan. If any item is a design
   issue, stop before modifying the game or creative GDD sections, provide the
   report path and affected `SC-NNN` identifiers, and direct the user to
   `hz-unity-vr-game-design` Revise mode. Under an orchestrator, emit
   `SIGNAL:DESIGN_REVISION_NEEDED`.
6. After developer confirmation, make implementation, tuning, and test-gap
   changes only
7. Re-run ONLY affected tests (not the full test suite)
8. Update the test report and criterion evidence with new results and Date/Time

### Fix Verification Checklist (before marking any fix as complete)

For every fix, verify ALL of these before moving on:

- [ ] **Visual proof:** Take a screenshot showing the fix works — data (component exists, value set) is not proof
- [ ] **Disk persistence:** If the fix creates/modifies assets (.mat, .prefab, .unity), verify the files exist on disk by searching the project
- [ ] **Console clean:** Run `unity --proxy-disable --format json command get_console_logs --severity error` and confirm zero errors after the fix
- [ ] **Scene saved:** Run `unity --proxy-disable --format json command save_scene` after any scene modification
- [ ] **Problem logged:** Add a P-number entry to `docs/problem_log.md` with root cause and prevention

### Problem Status Rules

Problems in `docs/problem_log.md` follow a strict status lifecycle:

| Status | Meaning | Who sets it |
|--------|---------|------------|
| **OPEN** | Problem identified, no fix attempted yet | Agent on discovery |
| **RETEST — transient probe N/3** | Build-owned environment retry; do not re-verify or reclassify | Build skill only |
| **RETEST** | Fix was submitted; re-verify without changing code. If pass → "FIX SUBMITTED — retest passed". If fail → "OPEN — retest failed" | User or agent |
| **FIX SUBMITTED** | Code/scene fix committed, awaiting user verification | Agent after committing fix |
| **VERIFIED** | User confirmed the fix works on device | Agent ONLY after user explicitly confirms |
| **USER TO VERIFY** | Requires user action outside the project (e.g., restoring files in another project) | Agent |
| **TESTING LIMITATION** | Cannot be verified via automated testing tools | Agent |

**CRITICAL: Never mark a problem as VERIFIED, FIXED, or RESOLVED unless the user has explicitly confirmed the fix works.** Structural verification (code review, data checks, simulator screenshots) is sufficient for "FIX SUBMITTED" but NOT for "VERIFIED." Only the user's confirmation on the device or in the actual game can move a problem to VERIFIED.

When reporting status to the user, always use "FIX SUBMITTED — pending your confirmation" rather than "FIXED."

### Output

Updated files:
- `game_design_spec.md` — *Verification evidence* outcomes only; creative
  revisions are routed to the design skill
- `docs/{project}-testplan-{phase}.md` (if new tests added)
- `docs/{project}-testreport-{phase}.md` (updated results)
- Unity scene/scripts (if implementation or tuning changes)
- `docs/problem_log.md` (P-number for each issue)

Tell the developer: "Iteration complete. [X] changes made ([breakdown by type]). Re-tested [Y] tests — [Z] pass, [W] fail. Review updated test report. If all pass, play-test on device."
