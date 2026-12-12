# Orchestrator Interface

## Table of Contents
- [Invocation](#invocation)
- [Prompt Context](#prompt-context)
- [Signals](#signals)
- [State Files](#state-files)
- [Progress Output](#progress-output)
- [Orchestrator Marker File](#orchestrator-marker-file)
- [Building a compatible external runner](#building-a-compatible-external-runner)

This document defines the contract between the `hz-unity-vr-game-build` skill and any orchestrator that calls it. The skill owns all game-building knowledge. The orchestrator owns all process management. Neither has knowledge of the other's internals.

## Invocation

The orchestrator calls the agent with the skill repeatedly, one invocation per unit of work, using the agent's non-interactive mode. For example, with `claude -p`:

```
claude -p "Read and execute $HOME/.agents/skills/hz-unity-vr-game-build/SKILL.md with phase=<phase>. [context]"
```

Each invocation, the skill:
1. Checks environment (Unity CLI/Pipeline, project path, scene)
2. Fixes the highest-priority OPEN problem, OR picks the next incomplete task
3. Builds/fixes it, verifies it, logs it, commits it
4. Emits a signal indicating the result
5. Exits

The orchestrator decides whether to call again based on the signal.

## Prompt Context

The orchestrator should include these in the prompt text:

| Context | Example | Purpose |
|---------|---------|---------|
| Phase | `phase=scale` | Which phase to work on |
| GDD status | `Do NOT read game_design_spec.md — it has not changed` | Token optimization |
| Selected unit of work | `orchestrator selected P-NNN` + the problem entry inline OR `orchestrator selected the next build task` + the task JSON inline | Orchestrator pre-selects ONE unit **and inlines its full text** so the skill reads NOTHING from `build_tasks.md`/`problem_log.md` to get it — bounded regardless of file size |
| Problem verdict | `orchestrator confirmed there are NO actionable OPEN/RETEST problems — do NOT read docs/problem_log.md` | Skip the Step 0/2a problem-log read on task iterations; counter-bearing transient retries use RETEST and need no separate parser |
| Activity hint | `Read only the last 100 lines of activity.md` | Limit context window usage |

**Deterministic selection (recommended).** Before selecting work, inspect the
current phase's queue and GDD handoff state:

1. An active `BUILD-PLAN: publish` sentinel plus `BUILD-PLAN: required` →
   invoke build once so it replaces the sentinel with the technical release
   queue; expect `SIGNAL:PHASE_PLANNED`. A required marker without its sentinel
   is the recovery form and is handled the same way.
2. Zero tasks for any other phase → invoke `hz-unity-vr-game-design <phase>` in
   interactive mode, or halt on `SIGNAL:PHASE_PLANNING_NEEDED`. Do not call the
   phase complete merely because no queue was created.
3. Otherwise select the highest-priority actionable problem, then the first
   actionable task matching the phase. An unexhausted environment retry is a
   normal RETEST entry (`RETEST — transient probe N/3 — ...`), so the canonical
   first-word status rule selects it without parsing the counter. For tasks,
   treat a `blocked` value beginning `transient probe N/3` as actionable only
   while `N` is below 3. Inline the selected entry.
4. Complete the phase only when tasks existed and all are completed, no blocked
   task or permanent blocked problem remains, no OPEN/RETEST problem remains,
   and no `BUILD-PLAN: required` marker remains. A probe transition emits
   `SIGNAL:DONE`; on the next invocation, an unexhausted RETEST or task retry is
   selected again, while an exhausted block is skipped in favor of other work.
   Only the final queue check emits `SIGNAL:TASKS_BLOCKED`. `BUILD-PLAN: complete`
   plus an exhausted publish queue is complete only when no blocker remains.

A selected task may be unready when inlined. Build Step 1c enriches it and then
reloads the same ID from `build_tasks.md`, so the orchestrator does not need to
mutate task text.

## Signals

The skill emits exactly one signal per invocation as a line in its output. The orchestrator parses the output for these signals to decide its next action.

| Signal | Meaning | Suggested Response |
|--------|---------|-------------------|
| `SIGNAL:DONE` | The invocation completed and persisted progress: a task/fix completed, or a probe counter advanced/cleared | Call again for normal selection; RETEST counters below `3/3` select the same problem, while exhausted blocks yield to other work |
| `SIGNAL:ALL_COMPLETE` | No tasks, OPEN problems, or permanent blockers remain | Stop calling — all work done |
| `SIGNAL:STAGE_COMPLETE` | Stage boundary reached, on-device tests needed | Pause, notify user for testing |
| `SIGNAL:PHASE_PLANNING_NEEDED` | No design tasks or approved publish marker exist | Invoke `hz-unity-vr-game-design <phase>` interactively, or halt |
| `SIGNAL:PHASE_PLANNED` | Build consumed the publish sentinel/marker and created the technical release queue | Re-enter normal task selection |
| `SIGNAL:DESIGN_REVISION_NEEDED` | Build or test evidence requires a creative decision | Invoke `hz-unity-vr-game-design revise <phase> <section>` with the cited evidence |
| `SIGNAL:DESIGN_REVISION_COMPLETE` | Design applied the requested revision and linked replacement tasks | Reinvoke build with `DESIGN REVISION COMPLETE` context, then enter normal task selection; do not preselect the old problem |
| `SIGNAL:PLANNING_BLOCKED` | The design skill needs human input or approval | Halt and surface its `blocked`, `needed from`, and `resume with` details |
| `SIGNAL:TASKS_BLOCKED` | No actionable work remains, but blocked tasks or permanent blocked problems prevent phase completion | Halt and surface each blocker |
| `SIGNAL:TASK_NEEDS_SCENE_TARGET` | Task target is ambiguous after enrichment | Halt for target confirmation |
| `SIGNAL:UNITY_CLI_UNAVAILABLE` | Unity CLI or Pipeline bridge failed after retries | Restore the CLI/package/editor connection, then retry |
| `SIGNAL:META_XR_OPERATOR_PROXY_DOWN` | XR Operator installation/readiness failed immediately, or tools disconnected after bounded runtime retries | Install or enable XR Operator, confirm `metavr xroperator status`, then retry |
| `SIGNAL:META_XR_OPERATOR_NOT_FOCUSED` | XRSIM did not reach `FOCUSED` after bounded retries | Restart XRSIM through `metavr xrsim app quit` / `app ensure-running`, then re-enter play mode |

`SIGNAL:DESIGN_REVISION_NEEDED` is followed by three detail lines so the design
run can resume without rediscovery:

```
SIGNAL:DESIGN_REVISION_NEEDED
- phase: <prototype|slice|scale|publish>
- section: <creative section that must be revised>
- evidence: <problem or test-report path and identifiers>
```

## State Files

These files are the handoff mechanism. The skill reads and writes them. The orchestrator does not need to parse them — it only needs to ensure they exist and are accessible.

| File | Purpose | Written By |
|------|---------|-----------|
| `game_design_spec.md` | Design source of truth plus implementation/test evidence | Design owns creative content; build/test may update only handoff markers and *Verification evidence* |
| `build_tasks.md` | Incomplete tasks (JSON array) | Design skill creates creative tasks; build enriches, splits, and creates publish tasks |
| `completed_build_tasks.md` | Done tasks (JSON array) | Skill (on completion) |
| `activity.md` | Append-only log of what each invocation did | Skill |
| `docs/problem_log.md` | Active problems with status and priority | Skill + user |
| `docs/problem_log_archive.md` | Resolved problems (moved here when VERIFIED) | Skill |
| `scene-config.json` | Phase-to-scene mapping and frozen scenes | Skill (planning) |

## Progress Output

The skill prints progress lines prefixed with `[BUILD]` during execution:

```
[BUILD] Step 0: Loading problem log...
[BUILD] Step 1: Verifying environment...
```

Orchestrators can filter/display these for live monitoring.

## Orchestrator Marker File

A compatible external runner writes `.orchestrator` in the project root:

```json
{"name": "game-build-runner", "pid": 12345}
```

When it exits (cleanly or via signal handler), it removes `.orchestrator`.

The skill checks for this file to determine its execution mode:
- **File present:** Non-interactive mode. Emit signals and exit after one unit of work. Do not prompt the user. The runner must implement this mode and preserve the build plans and problem logs.
- **File absent:** Interactive mode. Can run planning interactively, ask questions, execute multiple tasks.

The skill does NOT read the orchestrator name or change behavior based on which orchestrator is running — it only checks presence/absence.

## Building a compatible external runner

Use an external runner only when it implements this document's marker, queue, and signal
contract. A chat goal or a command name does not establish that those features are available.
The runner should:

1. Write `.orchestrator` on startup, remove on exit
2. Call your agent's non-interactive mode in a loop, for example `claude -p "execute hz-unity-vr-game-build with phase=X"`
3. Parse `SIGNAL:` lines from the agent's output
4. Route `PHASE_PLANNING_NEEDED` to `hz-unity-vr-game-design <phase>` and
   `DESIGN_REVISION_NEEDED` to
   `hz-unity-vr-game-design revise <phase> <section>`. After
   `DESIGN_REVISION_COMPLETE`, reinvoke build with that context but no preselected
   problem; build moves the problem to `BLOCKED — awaiting build tasks` and
   enters normal task selection. Re-enter task selection after `PHASE_PLANNED`
5. Before declaring an empty queue complete, inspect the publish marker and
   blocked tasks as described above
6. Handle its own process management (Unity launch, crash recovery, health checks)
7. Create its own documentation alongside its script
8. Preserve build artifacts: `build_tasks.md`, `completed_build_tasks.md`,
   `game_design_spec.md`, `docs/problem_log.md`, `activity.md`, and
   `scene-config.json`

An orchestrator is compatible when it implements the queue, marker, and signal
rules in this document; treating every empty queue as complete is not compatible.
