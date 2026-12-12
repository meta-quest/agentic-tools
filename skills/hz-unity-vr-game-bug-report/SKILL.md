---
name: hz-unity-vr-game-bug-report
license: Apache-2.0
description: "Triages bug reports for Unity games targeting Meta VR and Horizon OS. Detects an active build orchestrator, logs problems for it, or guides direct fixes when none is running. Use when users report gameplay bugs or request fixes."
allowed-tools: mcp__metavr__*, Bash(metavr:*), Bash(unity:*), Bash(python:*), Bash(python3:*)
---

# Bug Report Triage & Fix Workflow

Helper examples use `~/.agents/skills/hz-unity-vr-game-bug-report`, where `metavr skills install` installs this skill. If loaded from a plugin or another location, substitute the actual skill directory from the agent catalog.

## Overview

A build orchestrator is an external runner implementing the build skill's queue, marker, and signal contract that picks up OPEN problems from `docs/problem_log.md`, implements fixes, tests them in XRSIM (VR simulator), and marks them FIX SUBMITTED for on-device confirmation. It preserves build artifacts like `build_tasks.md`, `game_design_spec.md`, and problem logs (`docs/problem_log.md`, `docs/problem_log_archive.md`).

When an orchestrator is active, the agent's role in conversation is **triage only** — log problems, update statuses, answer questions. When no orchestrator is running, the agent can optionally take on the fix role directly.

## Startup Check

At the start of any conversation where the user reports a bug or requests a fix, check for an active orchestrator:

```
1. Look for .orchestrator file in the project root (created by a compatible external runner)
2. If found → Orchestrator Mode (log-only)
3. If NOT found → inform user and offer override
```

### Orchestrator Found

Tell the user (first time only):
> Build orchestrator detected. I'll log problems to `docs/problem_log.md` with status OPEN. The orchestrator will pick them up, implement fixes, and test in XRSIM.

**Behavior in Orchestrator Mode:**
- Log new problems with status **OPEN**
- Update statuses when user confirms fixes on device (FIX SUBMITTED → VERIFIED)
- Do NOT implement fixes (no code changes, no scene edits, no Unity CLI/Pipeline mutations)
- Do NOT set status to FIX SUBMITTED — only the orchestrator does that after implementing and testing
- Answer questions about the codebase, explain problems, suggest approaches in the problem description

### No Orchestrator Found

Tell the user:
> No build orchestrator (`.orchestrator` marker) was found in this project. An orchestrator autonomously picks up problems, implements fixes, and tests them in XRSIM while preserving build artifacts like build plans and problem logs.
>
> Would you like to:
> 1. **Continue without an orchestrator** — I'll implement and test fixes directly in this conversation
> 2. **Set up an external runner** — use the contract in the hz-unity-vr-game-build skill's orchestrator reference.

If the user chooses to continue without an orchestrator, switch to **Direct Fix Mode**.

## Problem Lifecycle

```
OPEN
  │  Orchestrator (or the agent in direct mode) picks up
  ▼
FIX SUBMITTED
  │  Tested in XRSIM by orchestrator (or the agent in direct mode)
  │  Awaiting on-device confirmation from user
  ▼
VERIFIED
  │  User confirmed fix on device
  ▼
  Done
```

Other terminal statuses: CLOSED, WON'T FIX, DUPLICATE, NOT A BUG

## Problem Log Format

New problems go in `docs/problem_log.md` with this format:

```markdown
## P-{NNN}: {Short title}

- **Date:** {YYYY-MM-DD}
- **Priority:** {P1|P2|P3}
- **Severity:** {Critical|High|Medium|Low} ({brief impact description})
- **Scene:** {scene name}
- **Root Cause:** {what's wrong and why}
- **Symptom:** {what the user sees}
- **Fix needed:** {description of what needs to change}
- **Status:** OPEN
```

To find the next problem number, check the last `## P-` entry in the log.

**Reading & writing the log — use the canonical scripts, don't hand-parse/hand-edit.** Both use a separator-tolerant entry split + first-word status rule, the same selection rule a compatible runner should use, so they never disagree with it. These scripts preserve build artifacts like `docs/problem_log.md` and archive handling:

- **List / summarize** (`list_problems.py`):
  ```
  python3 "$HOME/.agents/skills/hz-unity-vr-game-bug-report/references/list_problems.py" [--status outstanding|actionable|fixed|blocked|verified|all] [--format table|ids|json]
  ```
  Default `--status outstanding` (everything not verified/closed). `--format ids` to pipe P-numbers, `--format json` for structured fields.

- **Update / add / archive** (`update_problem.py`) — em-dash-safe, edits the entry's first `**Status:**` line only, appends dated notes:
  ```
  python3 "$HOME/.agents/skills/hz-unity-vr-game-bug-report/references/update_problem.py" set-status P-NNN "VERIFIED" --note "confirmed on device"
  python3 "$HOME/.agents/skills/hz-unity-vr-game-bug-report/references/update_problem.py" add "Title" --priority P2 --severity "High (...)" --scene X --root "..." --symptom "..."
  python3 "$HOME/.agents/skills/hz-unity-vr-game-bug-report/references/update_problem.py" archive P-NNN     # VERIFIED/CLOSED only (refuses otherwise)
  ```
  This tool is **mechanical only** — it does NOT enforce the policy gates above (e.g. in Orchestrator Mode the agent logs OPEN and sets FIX SUBMITTED→VERIFIED on user confirmation, but must NOT set FIX SUBMITTED). Apply those rules before calling it.

## Direct Fix Mode

When operating without an orchestrator, the agent takes on the full fix cycle:

1. **Log the problem** as OPEN (same format)
2. **Investigate** — read relevant scripts, check scene state
3. **Implement the fix** — edit code and modify the scene through Unity CLI/Pipeline commands
4. **Test in XRSIM** if available — enter play mode, verify visually
5. **Update status** to FIX SUBMITTED with fix description
6. **User confirms** on device → VERIFIED

In direct mode, follow the hz-unity-vr-game-build skill's rules for implementation and testing: [VR Testing Rules](https://github.com/meta-quest/agentic-tools/blob/main/skills/hz-unity-vr-game-build/references/vr-testing-rules.md), [Scene Rules](https://github.com/meta-quest/agentic-tools/blob/main/skills/hz-unity-vr-game-build/references/quest-scene-rules.md), and [FBX Post-Import Checks](https://github.com/meta-quest/agentic-tools/blob/main/skills/hz-unity-vr-game-build/references/quest-fbx-post-import-checks.md).

## Status Update Rules

- **OPEN → FIX SUBMITTED**: Only after a fix is implemented AND tested (by orchestrator or the agent in direct mode)
- **FIX SUBMITTED → VERIFIED**: Only when the user explicitly confirms on the device
- **VERIFIED is terminal**: Never reopen a VERIFIED problem. If it regresses, create a new problem referencing the original
- **Reopened problems**: If user sets a problem back to OPEN after on-device testing, the next fix must make an actual code/scene change — "should be fixed by dependency" is not valid
