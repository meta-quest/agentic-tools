---
name: hz-unity-vr-game-build
license: Apache-2.0
description: "Builds Unity VR games for Meta VR devices on Horizon OS from game_design_spec.md and build_tasks.md. Each invocation enriches or executes one phase task, verifies it, and exits."
metadata:
  argument-hint: "[phase: prototype | slice | scale | publish]"
allowed-tools: mcp__metavr__*, Bash(metavr:*), Bash(unity:*), Bash(python:*), Bash(python3:*)
---

# Build Game — VR Build Workflow

Helper examples use `~/.agents/skills/hz-unity-vr-game-build`, where `metavr skills install` installs this skill. If loaded from a plugin or another location, substitute the actual skill directory from the agent catalog.

Unity VR developer building for Meta VR devices. Each invocation: pick ONE task, implement, verify visually, log, exit.

## References
- [Orchestrator Interface](references/orchestrator-interface.md) — Signals, inputs, state files
- [Environment Checks](references/environment-checks.md) — Step 1 verification, scene config format
- [Task Creation Template](references/task-creation-template.md) — 3D object task template
- [XRSIM Verification](references/xrsim-verification.md) — Interactive scene geometry tests
- [Phase Isolation](references/phase-isolation.md) — Cross-phase asset/script rules
- [VR Testing Rules](references/vr-testing-rules.md) — Locomotion, compilation, visual, spatial tests
- [Scene Integrity Tests](references/vr-scene-integrity.md) — Material, collider, z-fighting, physics tests
- [FBX Import](references/quest-fbx-post-import-checks.md) — FBX post import checklist, runtime materials
- [Scene Rules](references/quest-scene-rules.md) — Scene, audio, physics, multi-scene rules
- [Build & Deploy](references/quest-build-deploy.md) — Perf budget, build/deploy, mandatory editor-lock precondition (`editor_lock.py`) before any headless APK build
- [Meta XR Operator](references/agenticxr.md) — Coordinate conversion, input injection, play mode rules
- [Bone Animation](references/bone-animation.md) — Rest pose, Humanoid avatars, procedural walk
- [Animated Model Verification](references/animated-model-verification.md) — Bone-based vs procedural, prefab checklist for animated characters
- [Runtime UI Verification](references/runtime-ui-verification.md) — Runtime panel overlap detection, play-mode UI checks

## Inputs

1. **`game_design_spec.md`** — what to build. Only read when orchestrator says GDD changed. Always read during planning (Step 1b).
2. **`build_tasks.md`** — incomplete tasks (JSON). Move completed tasks to `completed_build_tasks.md`.
3. **`completed_build_tasks.md`** — done tasks. Read current-phase IDs and
   completion state during Step 1b; otherwise read entries only when referencing
   prior work.
4. **`activity.md`** — append-only log. Read only last 100 lines.
5. **`docs/problem_log.md`** — active problems. Don't read `problem_log_archive.md` unless looking up a specific P-number.
6. **`scene-config.json`** — phase→scene mapping. See [Environment Checks](references/environment-checks.md) for format.

**Task ID convention:** every build-task ID starts with **`T`**, every problem ID starts with **`P`** — never reuse a `P-` prefix for a task. Standalone build tasks are `T-NNN` (e.g. `T-004`). Problem-resolution build tasks (spawned from a problem `P-NNN` via a build-plan trigger) are `TP-NNN{A,B,…}` — the parent problem's number is embedded so siblings can roll up (see Step 5). This keeps tasks (`T-…`) and problems (`P-…`) unambiguous at a glance.

## Phase Scope

Current phase: **$ARGUMENTS** (default: `prototype`). Only work on tasks matching this phase.

| Phase | Purpose | Scenes | Build | Don't Build |
|-------|---------|--------|-------|-------------|
| **prototype** | Prove mechanics | `<Testbed>.unity` | Core systems, one of each enemy/puzzle/hazard in a single testbed | Individual levels, story, art-quality assets, cinematics |
| **slice** | Quality bar for one level | `Slice_<LevelName>.unity` | One full level: art-pass geometry, lighting, audio, complete flow | Other levels. Reuse prototype systems. |
| **scale** | Bring approved content to slice quality | `Level_NN_<Name>.unity` + `Hub.unity` | Remaining content and cross-level systems explicitly in the design spec; optional modules only when marked in scope | New mechanics — prototype those first; modules the spec leaves out of scope |
| **publish** | Release preparation | Same scenes | Optimization, comfort/accessibility validation, APK readiness, and handoff to `hz-store-submit` | New content or features |

Prototype = testbed, not miniature game. Slice = quality, not breadth. The
`game_design_spec.md` *Optional Modules* table is authoritative: a phase never
opts progression, economy, narrative, combat, social, monetization, or live
operations in by itself. Update `scene-config.json` each phase; freeze prior
phases' scenes.

## Step 0: Load Problem Log

Use relevant rules already in context; otherwise load the required references for the current task. Read `docs/problem_log.md` only (not archive).

**Orchestrator problem verdict (token saver):** the orchestrator priority-sorts the log and dispatches one pre-selected unit of work, so an orchestrated run does NOT read `docs/problem_log.md` here. If it **selected a problem** (`orchestrator selected P-NNN`), that problem's **full entry is inlined in the prompt** — use it (see Step 2a). Unexhausted transient environment probes use `RETEST — transient probe N/3 — ...`, so the canonical first-word status rule selects them without a second parser. If **no actionable OPEN/RETEST problems** (task iteration), skip this step too (you may still WRITE the log to record a new problem hit in Step 3). Do the full read only on interactive runs with no verdict.

**Problem iterations bypass task preparation.** When the orchestrator selected a
problem, or an interactive Step 0 found an actionable OPEN/RETEST problem, run
the Step 1 editor/project gates and then jump directly to Step 2a. Do not enrich
unrelated tasks or run the phase-scene check first. Before the problem mutates a
scene, verify its own target scene against `scene-config.json`.

If the invocation contains `DESIGN REVISION COMPLETE` with a problem ID, do not
reopen or reclassify that problem. Confirm at least one active task carries
`source_problem: P-NNN`, change the problem to
`BLOCKED — awaiting build tasks`, and continue with normal task enrichment and
selection. If no linked task exists, emit `SIGNAL:DESIGN_REVISION_NEEDED` with
that missing handoff rather than looping on the original trigger.

## Step 1: Verify Environment

See [Environment Checks](references/environment-checks.md). First run the Unity
Pipeline HTTP API editor-control gate (`com.unity.pipeline` present and
`editor_status` returns `ready`) and verify the project path. Defer the
phase-scene check until Step 1d, after planning and task enrichment have created
or confirmed `scene-config.json`. XRSIM and MetaVR CLI checks remain as described
in the reference.

**Editor control = Unity CLI through the Pipeline package (REQUIRED).** Play mode + sim capture use `com.unity.pipeline` commands (`editor_play`/`editor_status`/`capture_game_view`/`editor_stop`), with the shipped Pipeline helper retained for unattended runs (your agent's non-interactive mode, for example `claude -p`); see [Unity CLI](references/unity-cli.md) and [Unity Pipeline HTTP API](references/pipeline-http-api.md). An unattended runner must verify the package (≥ 0.3.1-exp.1) before launch. Interactive runs use `unity --proxy-disable command <tool>`. Meta XR Operator remains separate and is used for runtime input injection and runtime scene perception after play mode starts.

**Orchestrator pre-verification (token saver):** If the invocation contains
`ORCHESTRATOR PRE-VERIFIED ENVIRONMENT`, the orchestrator already confirmed the
editor responds on the Pipeline bridge (`editor_status` ready) — skip the
editor-control gate and project-path check. Step 1d's scene/phase check still
runs after enrichment. (The note does not assert that Meta XR Operator runtime tools are
available through Meta VR CLI; if a step needs runtime input, check that separately.) Full Step 1
still applies for interactive runs without the note.

Print progress: `[BUILD] Step N: description...`

## Step 1b: Phase Planning Handoff

Count active and completed tasks for the current phase before implementation.
A phase with completed tasks and no incomplete tasks is exhausted, not unplanned;
continue to the completion check in Step 2b.

- For `prototype`, `slice`, or `scale`, no active **or completed** task means creative planning is
  required. Do not ask design questions or edit the GDD here. Emit
  `SIGNAL:PHASE_PLANNING_NEEDED` and exit; in interactive use, tell the user to
  invoke `hz-unity-vr-game-design <phase>`.
- For `publish`, an active task whose `task` is exactly `BUILD-PLAN: publish`
  plus `BUILD-PLAN: required` under `## Phase: publish` / *Handoff notes* is an
  approved technical-planning request. Run the publish planning procedure below
  before enrichment in either interactive or orchestrated mode. The marker with
  no sentinel is accepted only as recovery for an interrupted handoff. No task
  and no marker is unplanned and emits `SIGNAL:PHASE_PLANNING_NEEDED`.
  `BUILD-PLAN: complete` with an exhausted queue means the phase is complete.

**Publish planning procedure:**

1. Read the frozen GDD, project state, active problems, and current release
   requirements. Do not change creative decisions.
2. Create small `publish` tasks for the technical work actually needed:
   optimization and regression safety; comfort and accessibility validation via
   `hz-immersive-designer`; APK/build readiness; and the final store handoff via
   `hz-store-submit`. Do not copy mutable limits from the design document.
3. If the `BUILD-PLAN: publish` sentinel exists, reuse its `T-NNN` ID for the
   first technical task and preserve the sentinel in `design_intent`; append the
   remaining tasks with sequential IDs. If recovering from a missing sentinel,
   allocate all IDs across active and completed task files. Every generated task
   contains the six required keys in order — `id`, `phase: publish`, `stage`,
   `task`, `verify`, `passes: false` — followed by `design_intent` when applicable
   and `build_ready: true`. Every generated task's `task` contains the literal
   `BUILD IN <target>` with a concrete scene, project path, or release artifact,
   plus a failing verification rule.
4. Replace only `BUILD-PLAN: required` with `BUILD-PLAN: complete` in the publish
   handoff notes, write the task queue, emit `SIGNAL:PHASE_PLANNED`, and exit.

## Step 1c: Task Enrichment

**Always runs before task selection.** Design-authored, hand-authored, or
imported tasks express player-visible intent; build owns the implementation
plan. A task is ready only when it has `build_ready: true`.

First ensure `scene-config.json` exists. Inventory `Assets/Scenes/` as described
in [Environment Checks](references/environment-checks.md): one valid scene may
seed the current phase deterministically; multiple plausible scenes remain
ambiguous and require confirmation.

For each current-phase task with `passes: false` and no `build_ready: true`:

1. Preserve the original `task` text once in an optional `design_intent` field.
2. Check the task against the phase scope. A creative change that does not fit
   the phase emits `SIGNAL:DESIGN_REVISION_NEEDED`; do not silently move it.
3. Resolve a concrete target. For a single-scene phase, use that phase's scene
   in `scene-config.json`. For a multi-scene phase, use the level or stage named
   by the task; if ambiguous, leave it unready for the Step 2b backstop. A
   non-scene task names its real target after `BUILD IN`, such as
   `ProjectSettings/`, `Packages/`, or the release artifact.
4. Enrich `task` and `verify` with the applicable technical execution,
   asset-search, and verification clauses from
   [Task Creation Template](references/task-creation-template.md). Preserve every
   leading `SC-NNN` reference in `verify`; a legacy task without one remains
   buildable but cannot close a design criterion and is logged as unmapped.
5. If implementation analysis shows the task cannot finish in one build-and-check
   iteration, retain the original ID for the first unit and append sequential
   `T-NNN` tasks for the remaining units. Every unit carries all six required
   fields, copies the original `phase`, `stage`, `design_intent`,
   `source_problem` when present, and criterion references, starts with
   `passes: false`, and is independently verifiable.
6. Set `build_ready: true`, write `build_tasks.md`, and log the enriched and
   split task IDs to `activity.md`.

If an orchestrator preselected a task, reload that task by ID from
`build_tasks.md` after enrichment and execute the updated entry, not the stale
inlined copy.

## Step 1d: Phase Scene Verification

After Step 1c has created or confirmed `scene-config.json`, run the Scene
Verification section of [Environment Checks](references/environment-checks.md).
A missing or ambiguous mapping now emits `SIGNAL:TASK_NEEDS_SCENE_TARGET`; it
must never be guessed in unattended mode.

## Step 2: Problems First, Then Next Task

### 2a: Fix problems by priority

Build the candidate set from OPEN and RETEST problems. Sort by P1>P2>P3, with OPEN before RETEST at the same priority. `RETEST — transient probe N/3 — ...` remains actionable through the canonical first-word status rule. Permanent `BLOCKED` entries and `BLOCKED — awaiting build tasks` are not candidates.

**Orchestrator-selected problem (token saver):** If the invocation names a selected problem (`orchestrator selected P-NNN`), work ONLY that problem from its inlined entry (see Step 0) and apply the status handling below — never re-sort the log or read `docs/problem_log.md` to fetch it (read only if the entry was, exceptionally, not inlined). When no selection is provided (interactive), do the sort yourself.

**Build-plan triggers** — scan full problem text for: "build plan required",
"GDD-level change", "updated game_design_spec.md", or "redesign" with 3+
sub-components. A **technical** multi-component change is decomposed into
separate `TP-` tasks with `BUILD IN` and `verify` fields, plus a walkthrough task
last. A creative or GDD-level change is different: record the evidence, set the
problem to `BLOCKED — awaiting design revision`, emit
`SIGNAL:DESIGN_REVISION_NEEDED`, and exit. Do not edit creative GDD sections;
interactive users should invoke `hz-unity-vr-game-design` in Revise mode.

**Transient environment probes have a three-probe cross-invocation budget.** For a selected Pipeline, play-mode/domain-reload, XRSIM, or Meta XR Operator retry, run one current-iteration probe using the supported lifecycle above.

- Read `N` from `RETEST — transient probe N/3 — ...`; a selected OPEN/RETEST entry with no counter starts at `0/3`.
- On recovery, set plain `RETEST`, which clears the counter, emit `SIGNAL:DONE`, and exit. The next invocation performs the problem's actual verification.
- On failure, increment `N` and record the exact call and error. For attempts 1 and 2, set `RETEST — transient probe N/3 — <call>: <error>`, emit `SIGNAL:DONE`, and exit. `RETEST` is already actionable under the canonical first-word status rule.
- On the third consecutive failure, set `BLOCKED — permanent environment failure after probe 3/3 — <call>: <error>`, emit `SIGNAL:DONE`, and exit. A permanent block is never selected for another automatic probe; the next invocation returns to normal problem/task selection.

`BLOCKED — awaiting build tasks`, blocks requiring user action, missing project dependencies, and genuinely on-device-only evidence remain non-actionable and do not consume this budget. If a selected transient probe discovers one of these causes, replace its status with `BLOCKED — permanent <reason>` (drop the counter), emit `SIGNAL:DONE`, and exit. Only the final queue check in Step 2b may emit `SIGNAL:TASKS_BLOCKED`.

**Status handlers:**
- **OPEN + technical build-plan trigger** — decompose into `TP-` tasks
- **OPEN + creative/GDD trigger** — route to design as above; never decompose or
  reclassify again after `DESIGN REVISION COMPLETE`
- **OPEN + needs XRSIM verification** — verify only, don't re-implement. If the status field lists specific verification steps, ALL must complete before changing status. If verification runs and the observed result is wrong, leave OPEN. If it cannot run because Meta XR Operator is unavailable or the harness crashes or times out, apply the bounded transient-block rule above. Never downgrade either case to FIX SUBMITTED.
- **OPEN** — fix it. Try different approach for reopened problems. `BLOCKED — permanent <reason>` if needs user action.
- **RETEST with `transient probe N/3`** — run only the bounded environment probe above
- **Plain RETEST** — re-verify without changes
- **BLOCKED — awaiting build tasks** — proceed to Step 2b for next task
- **BLOCKED with a permanent reason / FIX SUBMITTED / VERIFIED** — skip

**Untestable ≠ unfixed — use bounded block handling.** When you cannot complete a problem's mandated verification, distinguish two cases:
- **Verification RAN and FAILED** (you entered play mode / called the tools and the result was wrong) → the fix is wrong: leave OPEN, try a different approach next time.
- **Verification CANNOT RUN** because the tools/harness aren't there this session — Unity CLI cannot reach the Pipeline bridge, Meta XR Operator tools exposed through Meta VR CLI (`openxr_*`/runtime `unity_*`) are unavailable for an input or runtime-perception check, or play mode won't recover from domain reload → **environment block, not fix failure**. Apply the bounded transient-probe rule above: attempts 1 and 2 persist as counter-bearing RETEST states, while attempt 3 becomes a permanent block. Each transition emits only `SIGNAL:DONE`; `SIGNAL:TASKS_BLOCKED` is reserved for the final queue check. A generic OPEN/RETEST with no persisted counter has no retry budget and can spin to `max_iterations`.

  **Every counted probe requires an actual failed attempt in that iteration** — run `pipeline_exec.py editor_status`/`wait_playing`/`capture` (and the `openxr_*` or runtime `unity_*` tools for input-driven checks) and observe the failure or missing tool. The prior counter is persistent state, not current evidence that another attempt failed. No attempt this iteration = do not increment the counter; only re-block on a fresh failure, recording the exact call + error.

**Verification rules:** Visual/spatial fixes MUST verify in play mode with a Pipeline `capture` (`pipeline_exec.py capture`) saved to `Screenshots/`. Code changes with visible outcomes (scene loading, object visibility, UI creation, renderer state, material assignment) count as VISUAL — XRSIM required regardless of file type; problem-level XRSIM requirements override all exemptions. Pure code logic with no player-visible outcome: structural OK. Re-opened problems (was FIX SUBMITTED, now OPEN): the re-open means prior verification was incomplete — do not re-close without completing the status field's specific steps. **XRSIM-gated problems** (status/fix-needed contains "XRSIM verification MANDATORY", XRSIM test steps, or `openxr_set_head_pose`/`openxr_set_controller_input`): those steps MUST run before FIX SUBMITTED — a game-view capture alone is NOT sufficient. When verification can't run (tools unavailable), apply the bounded transient-probe status above — never leave a generic OPEN state to be re-selected, never mark FIX SUBMITTED with "needs device test," and never probe again after `3/3`.

**Editor control (Pipeline API via `pipeline_exec.py`):** `editor_play`/`wait_playing`, `editor_status`, `capture_game_view` (player camera) / `capture_scene_view` (editor vantage), and `editor_stop`. For scene internals, prefer structured Unity CLI commands; use `eval` only for one-off gaps and `run_script`/`eval_file` for repeatable or multi-step checks. Meta XR Operator (`openxr_*` and runtime `unity_*`) is for runtime input injection and runtime perception in play mode.
**Banned:** `openxr_capture_composited_image` — crashes Unity on XRSIM/macOS. Do not load inline/base64 or full-size captures into context; inspect a bounded preview (Step 4c). Use `capture_game_view` for all screenshots; `capture_scene_view` only when an editor-camera vantage is explicitly needed.

Verification sequence: `pipeline_exec.py wait_playing` → navigate (if needed) → `pipeline_exec.py capture Screenshots/{id}_{desc}.png` → confirm the capture was saved, then inspect a bounded preview against the acceptance criterion (Step 4c) → `pipeline_exec.py editor_stop` (Step 4e) → confirm `playMode:stopped`. Emit `SIGNAL:DONE`.

### 2b: Pick next task

A task blocked by Pipeline, play-mode/domain-reload, XRSIM, or Meta XR Operator uses the same three-probe cross-invocation budget. Store attempts 1 and 2 as `"blocked": "transient probe N/3 — <call>: <error>"`; a legacy transient value with no counter starts at `0/3`. Remove `blocked` on recovery and continue with the task. On any failed probe, persist the incremented counter, emit `SIGNAL:DONE`, and exit. The third consecutive failure writes `"blocked": "permanent environment failure after probe 3/3 — <call>: <error>"`; the next invocation selects other work. Other blocked tasks and exhausted `3/3` tasks remain non-actionable. Only the final queue check below may emit `SIGNAL:TASKS_BLOCKED`.

Select the first task matching the phase with `passes: false` and no `blocked` field, or an unexhausted transiently blocked task for probing. Set `"blocked": "reason"` on tasks with missing dependencies.

**Orchestrator-selected task (token saver):** If the invocation includes a
selected task (`orchestrator selected the next build task` plus inline task
JSON), work that task ID only. Step 1c may have enriched or split it, so reload
the matching entry from `build_tasks.md` and execute its current text rather
than the stale inlined copy. Probe a transient block before execution; do not
scan for a different task.

**Task readiness validation (ALL phases) — backstop after Step 1c:** the task
must have `build_ready: true` and contain `BUILD IN` with a concrete scene,
project path, or release artifact. A task that remains unready or has an
ambiguous target emits `SIGNAL:TASK_NEEDS_SCENE_TARGET` and exits for correction;
do not guess across scenes.

If none remain, re-check problems. Blocked tasks or permanent blocked problems remaining emit
`SIGNAL:TASKS_BLOCKED`; otherwise emit `SIGNAL:STAGE_COMPLETE` or
`SIGNAL:ALL_COMPLETE` as appropriate.

## Step 3: Execute Task

**3a: Asset check** — search Meta's asset library with the metavr MCP tool `vr_assets_search` or CLI `metavr asset search` (3 keyword variations) before creating any 3D object. Check earlier phases. Primitives only for flat structural geometry.

**3b: Build rules:**
- Log problems to `docs/problem_log.md` immediately, not deferred. Move VERIFIED problems to archive.
- Reuse assets/code from earlier phases — see [Phase Isolation](references/phase-isolation.md).
- FBX gate: screenshot from 3m, check the texture binding, orientation, and `renderer.bounds.size`. For asset-bound textures, check the shader’s serialized texture slot; for runtime-bound textures, check the rendered binding after initialization and verify it in the target build. Verify orientation matches design intent (default: vertical, `bounds.size.y > bounds.size.z`) via the Pipeline `eval` command after every FBX placement.
- Scripts via Unity CLI `create_script`; run `recompile`, poll `recompile_status`, and check `get_console_logs --severity error` after EVERY write.
- Materials: reuse pre-authored `.mat` assets via `sharedMaterial` when suitable. For per-renderer runtime bindings, avoid modifying a shared material; verify the shader property and the rendered texture on the target build.
- **Code quality**: Apply rules from `hz-unity-code-review` skill:
  - Zero GC allocations in Update/FixedUpdate
  - Cache GetComponent calls in Awake/Start
  - Avoid Camera.main, GameObject.Find in hot paths

**Scene queries & mutations — use Unity CLI through Pipeline.** Prefer structured commands (`get_scene_hierarchy`, `find_gameobjects`, `create_gameobject`, `set_transform`, `get_component_properties`, `set_component_properties`, `save_scene`). Use `eval` only for a short one-off check with no structured command; use `run_script` or `eval_file` for repeatable, parameterized, multi-step, or substantial C#.

**Runtime UI audit (MANDATORY when touching UI):** Enter play mode (`pipeline_exec.py wait_playing`) → measure UGUI `RectTransform` corners and mesh `Renderer.localBounds` corners in the surface plane → check for overlaps and text overflow in a common coordinate space → check `transform.forward` direction → `capture_game_view` → **exit play mode (`pipeline_exec.py editor_stop`, see Step 4e)** → fix before commit. Use `SetParent(parent, false)` for correct rotation inheritance. Default UI to hidden in `Awake()`. Minimize play mode — use the Pipeline `eval` command for bounds checks without play mode when possible.

**Audio sources:** Check existing project assets and available project-approved sources for suitable audio before generating it. Prioritize sourced audio over procedural audio. If no suitable source is available after 3+ query variations, allow a procedural fallback and record why it was needed.

## Step 4: Verify and Test

**4a:** Add or replace test cases in
`docs/{project}-testplan-{phase}.md`. Every derived test includes
`**Task:** T-NNN`; before writing it, remove older test-plan entries with that
same task ID so revised criterion links cannot survive as stale evidence. Copy
every leading `SC-NNN` reference from the task's `verify` into each derived test
as `**Criteria:** SC-NNN[, SC-NNN]`; this is the evidence join used by the test
and design skills. A legacy or build-owned check with no design criterion uses
`**Criteria:** none (build-owned)`. UI tasks need a play-mode visual gate
(nonzero Canvas layout for UGUI or nondegenerate mesh bounds, plus a screenshot). Note `#if DEVELOPMENT_BUILD`
stripping.

**4a-logic: Author EditMode tests for non-visual logic (MANDATORY when the task adds/changes testable logic).**

If the task builds or changes a **non-visual, deterministic logic system** — damage/health math, progression, economy/scoring, inventory, cooldowns, state machines, save/load, pure data transforms — author or extend an EditMode test asserting that logic. These run headlessly via `unity test` (see the `hz-unity-vr-game-test` Phase 0) and via CI; they are the cheap, fast gate that visual/XRSIM tests can't provide.

**Scope — what to test and what NOT to:**
- ✅ Test: pure C# logic with deterministic inputs/outputs, verifiable **without** a scene, play mode, or rendering.
- ❌ Do NOT unit-test: placement, orientation, materials, UI layout, FBX, interaction, or anything spatial/visual — those stay with Pipeline capture + XRSIM (Step 4b–4c). If the task is purely visual/structural, skip test authoring — do not fabricate a test.

**First-time setup (only if the project has no EditMode test assembly yet):**
1. The code under test must live in an assembly the test can reference. If the game scripts have **no** `.asmdef` (default `Assembly-CSharp`), create ONE narrowly-scoped runtime asmdef around the logic being tested (e.g., a `Assets/Scripts/Logic/` folder with `{Project}.Logic.asmdef`) — do NOT wrap all of `Assets/Scripts` at once (minimizes blast radius; respects phase-isolation append-only rules).
2. Create `Assets/Tests/EditMode/` with `{Project}.Tests.EditMode.asmdef`: `"includePlatforms": ["Editor"]`, references `["{Project}.Logic", "UnityEngine.TestRunner", "UnityEditor.TestRunner"]`, and `"precompiledReferences": ["nunit.framework.dll"]`, `"defineConstraints": ["UNITY_INCLUDE_TESTS"]`.
3. `com.unity.test-framework` is already in `Packages/manifest.json` — no package change needed.
4. Create scripts through Unity CLI `create_script`, run `recompile` and require the request to succeed, poll `recompile_status` within the ~90 s budget until it reports `completed` or `up_to_date`, and confirm `get_console_logs --severity error` reports no new errors or exceptions. Domain reload may hide the intermediate compile transition, so it is not required. The unattended Pipeline helper remains the lifecycle/capture path described in 4c.

**Write the test:** one `[Test]` (or `[UnityTest]` only if a frame tick is genuinely required) per behavior, `Arrange/Act/Assert`, deterministic — no randomness, no time-of-day, no scene lookups.

**Verify it (graceful — do not block on the CLI):**
- If `unity --version` succeeds: run `unity test "$PWD" --mode EditMode --output ./Logs/test-editmode.xml` and confirm the new test passes (exit 0). If it fails, fix the code or the test before marking the task done.
- If `unity` is absent: author the test anyway — it will run in `hz-unity-vr-game-test` Phase 0 / CI later. Do not fail the task for a missing CLI.

Commit the new test + any new asmdef with the task (Step 5). Log any test-framework/asmdef issue to `docs/problem_log.md`.

**4b:** Play-mode rendering checks — capture the Game view for texture/material/shader/color verification (purple-material checks, etc.): `pipeline_exec.py wait_playing` then `pipeline_exec.py capture Screenshots/{id}_{desc}.png` (full mechanics + PNG-handling in 4c). Use the helper's JSON to confirm the capture was saved, then inspect a bounded preview for the expected appearance (Step 4c). Exit play mode when done — see 4e.

**4c:** XRSIM spatial verification — **MANDATORY for any change involving position, rotation, scale, orientation, or spatial placement.** Drive the LIVE editor through the **Pipeline HTTP API via the shipped helper** — `python3 "$HOME/.agents/skills/hz-unity-vr-game-build/references/pipeline_exec.py" <cmd>` (from the project dir); do NOT hand-compose `curl`/`Invoke-RestMethod` (see [Unity Pipeline HTTP API](references/pipeline-http-api.md) for why). Sequence: `pipeline_exec.py editor_status` (confirm `status:"ready"`, `compiling:false`) → `pipeline_exec.py wait_playing` (enters play mode → XRSIM launches, then polls through the domain reload until `playMode:"playing"`) → `pipeline_exec.py capture Screenshots/{id}_{desc}.png` (saves the PNG for the Step 5 gate; add `scene` as a 3rd arg for a scene-view vantage) → confirm `ok:true` and a nonempty saved file → inspect a downscaled image or crop against the task’s visual criterion → `pipeline_exec.py editor_stop` (4e). The JSON and byte count confirm capture transport, not that the target is visible, correctly placed, or rendered as intended. Keep the full PNG as evidence and use a bounded preview, not full-resolution or base64 data in context. The helper writes directly to the `Screenshots/{id}_{desc}.png` path you pass, so no post-capture move is needed for the Step 5 gate. FBX orientation, object placement, UI panel positioning, and scene layout all require this play-mode capture — an edit-mode/editor-camera shot is not sufficient. **Scripted runtime input (a controller/hand grab or pinch) is NOT available via the Pipeline API.** If a task's acceptance requires *driving* an interaction, that needs Meta XR Operator tools exposed through Meta VR CLI (play-mode OpenXR) or an on-device test — mark that sub-check BLOCKED with the reason. If the first capture cannot be inspected or the viewpoint does not frame the target, recapture at most once from a better viewpoint **before** stopping Play Mode. If that does not produce usable evidence, leave the check unverified and use Step 5; do not retry a capture that already shows a criterion failure.

**Play-mode domain-reload recovery (do NOT disable Reload Domain — recover from it):** `editor_play` triggers a domain reload; for a few seconds the server may drop requests or `editor_status` may report `domainReloadInProgress:true` / `playMode` not yet `"playing"`. **That means RELOADING, not unavailable** — `wait_playing` already polls through it (until `playMode:"playing"`, `domainReloadInProgress:false`, `compiling:false`; ~90 s budget). If requests fail outright, **re-read `Library/Pipeline/.unity-pipeline-port`** — the watchdog can restart the server on a new port/token after the reload. Treat any connection error in this window as a retry, NEVER a block; only failure to recover within the full budget is a genuine failure (record the exact call + error).

**4d:** Regression check — spot-check one related feature.

**4e: Exit play mode (MANDATORY whenever this iteration entered it).** If any step this iteration entered play mode (4b, 4c, the Step 3 runtime UI audit, or a Step 2a problem verify), finish by calling the Pipeline API **`editor_stop`** and confirming `editor_status` returns `playMode:"stopped"` BEFORE Step 5 — make the Stop the LAST play-mode action, after the final capture/state read. **Why:** leaving play mode on forces the orchestrator to stop-and-restart Unity next iteration (~30s domain-reload churn that also tears down the MCP bridge), and a lingering XRSIM/OpenXR session can wedge at `READY`. (Skip only for pure structural/code iterations that never entered play mode.)

## Step 5: Mark Done and Log

1. **Screenshot gate:** For each visual or XRSIM criterion, save the play-mode capture under `Screenshots/` with the task or problem ID and inspect a bounded preview. A saved file or a headless logic test alone is not a pass. Exempt only genuinely non-visual tasks.
   - **Verified pass:** Record what the preview showed and continue to item 2.
   - **Inspected fail:** Keep the task in `build_tasks.md` with `"passes": false` and no capture-pending block, so Step 2b can select it for a fix. Log the observed failure and capture path in `activity.md`.
   - **Evidence unavailable:** Use the outcome of Step 4c’s capture and single allowed recapture; do not re-enter Play Mode for another attempt at this gate. Keep `"passes": false`. For a transient environment failure, persist Step 2b’s probe state; if the cause is otherwise still unresolved, set `"blocked"` to the concrete reason (such as the target cannot be framed or the preview cannot be inspected). Record the reason and any capture path in `activity.md`. This lets Step 2b surface exhausted tasks without selecting the same blocked task indefinitely.
   - For either non-pass result, skip items 2 and 5 (do not record verification or completion). Do items 3, 4 and 6 for substantive work, logging the outcome only once and keeping the no-op rule. Then emit exactly `SIGNAL:DONE` and exit; Step 2b handles any `SIGNAL:TASKS_BLOCKED` queue result on a later selection. Never complete a visual task on deferred evidence.
2. Move the task from `build_tasks.md` to the `completed_build_tasks.md` JSON
   array with `passes: true`, preserving its required fields, `design_intent`,
   `build_ready`, `source_problem` when present, and criterion references. In the current phase's
   *Verification evidence*, append one line per referenced criterion using
   `- SC-NNN — implementation verified — T-NNN — <evidence path>`. Do not mark
   the criterion `met`; the test skill records the final outcome. Keep both task files as bare JSON arrays. If it was the phase's last
   task, record `PHASE COMPLETE: {phase}` in `activity.md` instead of appending
   prose or a comment to either JSON file.
3. Append to `activity.md`: timestamp, task ID, what built, verification, issues, files.
4. Check problem log current.
5. If the task is a problem-resolution task (`TP-NNNA` → parent problem
   `P-NNN`) **or carries `source_problem: P-NNN`**, check that all siblings or
   linked tasks are complete, then update the parent to `FIX SUBMITTED`.
6. Commit: `[task ID] [brief description]`. **Do NOT commit (or write activity/problem-log entries for) a no-op iteration** — one with no substantive change to code, scene, tasks, or a problem's *status*. Each failed transient probe must advance the persisted counter; repeating the same counter is a no-op. After `3/3`, the permanent block leaves selection, and the next invocation either continues other work or reaches the Step 2b `SIGNAL:TASKS_BLOCKED` check. Only commit real changes. **A git repo must exist first:** orchestrators create it at startup (`git init`, a local `user.name`/`user.email` if none is configured, a Unity `.gitignore` excluding `Library/`, `Temp/`, `Logs/`, `*.apk`). Interactive runs: if `git rev-parse --is-inside-work-tree` fails, do the same yourself before committing. Never let a missing repo silently drop the commit.

## Steps 6-8: Stage Boundary, Manual Tests, Signal

**Step 6:** Emit `SIGNAL:STAGE_COMPLETE` only when interactive gameplay was added AND genuinely device-only tests exist. Infrastructure-only stages: log and continue.

**Step 7:** Categorize tests — (1) XRSIM-verified: don't list, (2) Meta XR Operator-blocked after play mode attempt: BLOCKED not manual, (3) genuinely device-only: list. Floor stability, wall blocking, fall/respawn, visibility, physics, z-fighting are NEVER device-only. Meta XR Operator-blocked is only valid if you entered play mode and Meta XR Operator still failed to connect — never valid from edit mode.

**Step 8:** Emit `SIGNAL:DONE` and exit.
