---
name: hz-unity-vr-game-design
license: Apache-2.0
description: "Plans creative VR game design documents and build-task queues for Unity projects targeting Meta VR devices on Horizon OS, covering creative direction, player motivation and rewards, gameplay structure, optional narrative, and phase planning. Produces design artifacts only; never implements or validates the game."
metadata:
  argument-hint: "[prototype|slice|scale|publish|all|1|2|3|4] or revise <phase> <section> — default prototype"
allowed-tools: Read, Write, Edit, Glob, Bash(python3:*)
---

# VR game design planning for Meta VR devices

Turn a concept into two shared project artifacts, and nothing else:

| Artifact | Location | Shape |
| --- | --- | --- |
| `game_design_spec.md` | project root | cumulative Markdown, one stable section per phase |
| `build_tasks.md` | project root | one JSON array of small, individually verifiable tasks |

Build reads both artifacts; test reads the GDD plus build-generated test plans
and writes criterion outcomes back to the GDD. All three skills match on the
phase identifiers `prototype`, `slice`, `scale`, `publish` and on the task field
names, so those strings are fixed and are never renamed, localized, or
abbreviated. In prose those phases are called Gameplay Prototype, Vertical
Slice, Production, and Release/Publish; the identifiers in the files never
change.

`game_design_spec.md` is a creative game design document. It settles what the
game is — the player's role and promise, its tone and the sensory means that
produce it, what makes it distinctive and unique to VR, what the player is
doing minute to minute and across sessions, why they keep going, and what they
earn. `build_tasks.md` is the queue that turns those decisions into work.

This skill does not make implementation decisions. It states player-visible
intent and acceptance criteria; `hz-unity-vr-game-build` owns technical
decomposition and validation.

## 1. Boundaries

- Plan and write the two artifacts. Do not author game code, edit Unity scenes,
  prefabs, assets, or project settings, run builds, deploy packages, or operate
  a device. If a request mixes planning and implementation, finish the approved
  planning work, write tasks for the rest, and hand those tasks to the build
  skill rather than implementing them here.
- Both artifacts are append-mostly shared state. Other tools and people edit
  them between runs. Re-read them at the start of every run and preserve
  content this run did not deliberately change.
- Never allocate `P-NNN` or `TP-NNN` style identifiers, and never create
  `docs/problem_log.md`. Those belong to other skills in the chain.
- Do not prescribe implementation. State the player-visible intent and record
  implementation dependencies as handoff notes for build.
- Nothing in these artifacts is confidential-by-default: write them as material
  a project team outside this session could read.

## 2. Arguments

`$ARGUMENTS` selects the phase. Matching is case-insensitive and ignores
surrounding whitespace.

| Input | Selects | Phase name |
| --- | --- | --- |
| *(empty)* | `prototype` | Gameplay Prototype |
| `prototype`, `1` | `prototype` | Gameplay Prototype |
| `slice`, `2` | `slice` | Vertical Slice |
| `scale`, `3` | `scale` | Production |
| `publish`, `4` | `publish` | Release/Publish |
| `all` | every phase in order, one at a time, pausing after each phase for build evidence and confirmation before the next | — |

The phase selectors are exactly the identifiers and numeric aliases above. The
additional form `revise <phase> <section>` selects that phase in Revise mode;
the phase still uses its identifier or numeric alias, while `<section>` names a
GDD section. Orchestrators use this form after
`SIGNAL:DESIGN_REVISION_NEEDED`. A display name such as "vertical slice" is not
a phase alias.

Anything else — a misspelling, a number outside 1–4, or a revision without both
a valid phase and section — is never guessed. Echo what was received, list the
accepted forms, and ask which is meant. If no answer can be obtained, emit the
planning-blocked signal (§8) and write nothing.

`all` plans each phase as a separate pass with its own questions or proposed
answers, plan, approval, write, and build-evidence checkpoint. It never asks
later-phase questions during Gameplay Prototype and never collapses multiple
phases into one write.

## 3. Start of every run

1. Establish the project root: the directory containing the Unity project
   (`Assets/`, `Packages/`, `ProjectSettings/`). If more than one candidate is
   plausible, ask which; unattended, emit the planning-blocked signal.
2. Look for `game_design_spec.md`, `build_tasks.md`,
   `completed_build_tasks.md`, `activity.md`, and the current or preceding
   phase's `docs/*-testplan-<phase>.md` and `docs/*-testreport-<phase>.md` files at
   that root.
3. Read `game_design_spec.md` and `build_tasks.md` in full when present. From
   `completed_build_tasks.md`, read the full entries for the current and
   preceding phase — including `verify`, `passes`, and build-added metadata —
   plus all identifiers. Read the last 100 lines of `activity.md` and the
   relevant phase test report when present. The spec sets what is decided; task
   completion and test reports supply evidence. Treat the GDD's *Verification
   evidence* as the outcome index and the linked reports as its source.
4. Select the mode (§4), then follow the planning procedure (§5).

## 4. Modes

**No spec at the project root — new design.** Start with `prototype`: recommend
planning and building the Gameplay Prototype before continuing to Vertical
Slice, then work through the Gameplay Prototype questions in the design brief
one at a time, beginning with the three mandatory ones. Create the spec and task
file only after the prototype plan is confirmed. If a later phase
was requested, apply the prerequisite rules in §6 and offer to plan `prototype`
first; unattended, emit the planning-blocked signal.

**Spec present.** Summarize what it already covers — phases present, open
questions, unevidenced success criteria, active tasks, and archived completed
tasks. If the invocation explicitly names Add or Revise plus a phase, use that
mode. Otherwise offer exactly three modes and wait for a choice:

| Mode | Effect | Constraint |
| --- | --- | --- |
| Add | Appends new phase content, hypotheses, and tasks; updates only affected rows in the global tables | Deletes nothing; rewrites no existing phase section or unrelated global row |
| Revise *&lt;section&gt;* | Changes one named section and the tasks tied to it | Requires the section name; touches nothing else |
| Replace | Discards the existing design and writes a new one | Requires the confirmation below |

Revise may change the player-visible intent or criterion linkage of an active
task that has not passed. If build previously enriched that task, replace its
`task` and `verify` with the revised design-authored values, update
`design_intent`, and remove `build_ready` and `blocked` when present so build
must enrich and reselect it. Preserve unrelated extra keys. Tasks archived by build are never edited: supersede them
with a new task that names the one it replaces. No identifier is ever reused or
renumbered.

Replace is destructive. Proceed only after the user confirms in a message that
names both `game_design_spec.md` and `build_tasks.md` and states that they may
be overwritten. A bare "yes", "go ahead", or "replace it" is not that
confirmation: ask once more, quoting both filenames. Proceed only if the next
message meets the bar above; otherwise stop without writing.

If the mode cannot be established because nobody is available to choose, emit
the planning-blocked signal and write nothing.

## 5. Planning procedure

### Progressive conversation

Each phase asks its own questions when that phase's planning begins. Name the
selected phase, then work through its question group in
[references/design-brief.md](references/design-brief.md) **one question at a
time**, waiting for each answer before asking the next. Never present a phase's
questions as a list, and never ask a later phase's questions during an earlier
phase.

Before asking anything, check whether the selected phase already has a
`## Phase: <identifier>` section with design decisions and success criteria. If
it does, the phase is specified: confirm what is recorded and resolve only its
*Open questions*. If it does not, ask that phase's questions and use the answers
to write the phase section and derive its build tasks — a phase whose questions
were answered always ends with both `game_design_spec.md` and `build_tasks.md`
updated.

Three questions are mandatory and open Gameplay Prototype planning in this
order: a basic description of the game, single-player or multiplayer, and hands
or controllers or both. They are never defaulted and never folded into a
proposal bundle.

After every fifth question asked in a phase, stop and offer to either continue
one at a time or have the agent propose every remaining answer as one labeled
bundle for a single review. Because the mandatory three come first, the first
checkpoint always falls after they are settled. When the bundle is chosen,
present one concise proposal, distinguish stated facts from assumptions, and ask
the user to confirm or correct it rather than resuming the interview.

For later phases, read the preceding phase's evidence before the first question.

If Vertical Slice is requested before the Gameplay Prototype has been built and
evaluated, explicitly recommend building the prototype first. Offer to finish
prototype planning and hand it to build, while allowing an interactive user to
continue with clearly labeled evidence gaps if they choose.

For the selected phase, in order:

1. **Resolve the current phase's brief.** Use the progressive intake in
   [references/design-brief.md](references/design-brief.md), asking that phase's
   questions one at a time with a defaults checkpoint after every fifth. Take
   answers from the user's concept where stated; infer a defensible default
   where the concept implies one and label it an assumption. Skip any question
   already answered and say what was taken as answered. Never work through the
   full reference as a questionnaire.
2. **Settle the creative direction.** Work through
   [references/creative-design.md](references/creative-design.md): player role
   and promise, mood, style, and tone with the sensory and gameplay choices that
   produce them, distinctive identity, *what makes this game unique to VR* and
   which embodied or spatial affordance answers that, and the opening experience from launch
   to the player's first self-directed action. Gameplay Prototype records the
   initial creative hypotheses; Vertical Slice resolves style, mood, pacing,
   sensory direction, reward cadence, and the representative design into the
   production bar. The global *Creative Direction* section is revised in place as those
   answers become evidence-backed decisions.
3. **Settle motivation, rewards, and gameplay structure**, from the same
   reference. In *Player Motivation and Rewards*, say why the player takes the
   next action, stays for the session, and comes back; whether play is
   self-directed, objective-driven, or a deliberate mix; what makes the player
   choose or accept an objective; and what each reward reinforces and which
   player goal it serves. In *Gameplay Structure*, say
   what play is moment to moment, across one session, and over time, including
   what changes, how challenge varies, and what progress, failure, and recovery
   mean. If narrative is in scope in *Optional Modules*, settle the global
   *Narrative and World* section too; if not, leave that section absent.
4. **Check prerequisites** for this phase (§6).
5. **Make the creative decisions** the phase requires: what the player does,
   what it feels like, what it earns, and what changes. Every decision is
   stated as a player-visible outcome. Record implementation dependencies as
   handoff notes without selecting the technique.
6. **Convert claims into hypotheses and success criteria** using the formats in
   [references/spec-format.md](references/spec-format.md). A design claim that
   cannot be written as a falsifiable statement is an open question, not a
   decision.
7. **Derive tasks** (§7).
8. **Present the plan and obtain approval** before touching any file.
9. **Write** the spec sections and the task entries.
10. **Validate the handoff.** Re-read `build_tasks.md` and run
    `python3 -m json.tool build_tasks.md` to confirm it is a bare JSON array;
    check that every new task has all six required fields, a non-empty `verify`,
    and `passes: false`. If `python3` is unavailable, perform the structural
    check from the re-read and state in the report that machine parsing did not
    run. `python3` is granted for this check only. Repair only content this
    skill wrote; never delete or rewrite another tool's state to satisfy
    validation.
11. **Report** the completed planning run (§9).

Steps 1 through 3 are decision-driven: take what the concept already states,
infer and label what it implies, and ask only where the answer changes the
current phase. Questions are asked one at a time, and the phase's list is a
priority order to draw from, not a quota to fill. Later-phase questions stay
deferred until their phase begins. When the user chooses agent proposals, bundle
all remaining answers for one confirmation. These creative sections are not
optional — a phase planned with them blank has nothing to aim at — but honest
provisional answers and named open questions are preferable to an exhaustive
interview. On a later phase, revisit only what changed or what that phase must
resolve.

### Approval

The plan shown before any write states: the mode; the phase; each design
decision in one line; the hypothesis and success-criterion identifiers to be
added; the number of tasks, their stages, and the identifier range they will
occupy; every file path that will change; and anything that would be
overwritten. A bundle of agent-proposed answers may include this plan, so one
user confirmation can both correct the proposals and approve the write. Write
only after that confirmation. An instruction in the invoking request to create
or update the files is approval for that plan — replace mode excepted, which
always needs the confirmation in §4.

After writing an orchestrator-requested revision, ensure at least one active task
builds or verifies the revised decision. Add the incoming problem ID to each such
task as `source_problem: P-NNN`; this is handoff metadata, not a new identifier.
Then emit:

```
SIGNAL:DESIGN_REVISION_COMPLETE
- phase: <identifier>
- section: <revised section>
- evidence: <the incoming problem or test-report reference>
```

The orchestrator passes those details back to build or test so blocked work can
resume. Interactive runs report the same resume instruction in prose.

## 6. Phases

Phases are ordered. Each has a fixed identifier, a display name, a spec section
heading of the form `## Phase: <identifier>`, and exit criteria recorded as
numbered success criteria in that section. The identifier is the contract: the
display name is for people reading the plan, and the sibling skills match on
`prototype`, `slice`, `scale`, and `publish` only.

| Phase | Name | Question it settles | Planning path | Exit when |
| --- | --- | --- | --- | --- |
| `prototype` | Gameplay Prototype | Does the core of this game work, and is it worth building? | Provisional creative direction → the player promise and the one action that delivers it → the reward that action earns → what makes it unique to VR and the affordance behind that → smallest scene that can carry all four → one or two hypotheses | The core action delivers the promise and its reward in play, what makes it unique to VR is evident rather than argued, every hypothesis has a recorded outcome, and unresolved mood, pacing, or representative-design questions are named for Vertical Slice |
| `slice` | Vertical Slice | What is the production design for one complete, representative segment? | Resolve and lock the opening experience → style, mood, and sensory direction → segment pacing and session shape → repeated activity, goals, failure, recovery → reward cadence → narrative and content if in scope | The segment establishes its intended style, mood, pacing, sensory direction, reward cadence, and representative design as evidence-backed decisions; a first-time player completes it unaided, and in-scope narrative or content lands as designed |
| `scale` | Production | Does it survive volume, duration, and breadth? | Planned content breadth and variation → development over time → progression and rewards if in scope → optional modules if any | Planned content meets the slice's creative bar, variation holds attention across repeated sessions, and in-scope progression and rewards behave as designed over a representative span of play |
| `publish` | Release/Publish | Is the creative design frozen and ready for build-owned release planning? | Final creative pass → unresolved criteria → design freeze → complete handoff notes | The creative design has no open creative questions, every unresolved item is named in *Handoff notes*, `BUILD-PLAN: required` is present, and exactly one nontechnical `BUILD-PLAN: publish` handoff task is queued for build to replace with the release plan |

Gameplay Prototype proves the center, not a small version of the whole game,
and may carry provisional creative hypotheses. Vertical Slice is the decision
gate that resolves the production bar for style, mood, pacing, sensory
direction, reward cadence, and representative design; it raises one complete
segment to that bar rather than widening scope. Production takes the established
bar across the planned breadth and defines the intended variation and player
progression. Release/Publish adds
no content and emits exactly one nontechnical handoff task whose `task` is
`BUILD-PLAN: publish`. It also writes `BUILD-PLAN: required` in the publish
phase's *Handoff notes*. Build replaces that task with the first technical
release task, appends the rest of its release plan, and replaces the GDD marker
with `BUILD-PLAN: complete`. The sentinel ensures task-based orchestrators invoke
build instead of treating an empty queue as complete.

The design spec's *Optional Modules* table is authoritative for build scope:
phase names never opt narrative, progression, economy, monetization, combat,
social, or live-operations systems in by themselves. Publish-phase outcomes are
recorded under `## Phase: publish` in *Verification evidence*.

Exit criteria are stated in player-visible terms. Build supplies any
implementation-specific verification details needed to evaluate them.

### Prerequisites and carry-forward

Before planning any phase after `prototype`:

- Inspect the preceding phase's active tasks and verification evidence. Before
  Vertical Slice, if prototype work is incomplete or unevaluated, say: "I
  recommend building and evaluating the Gameplay Prototype before planning the
  Vertical Slice." Offer to stop after prototype planning and hand its tasks to
  build. Continue interactively only if the user chooses to proceed with the
  evidence gaps named; unattended, emit the planning-blocked signal. An `all`
  invocation pauses here after prototype and resumes only after build evidence
  is available.

Then apply these carry-forward rules:

1. The previous phase's `## Phase:` section must exist in the spec. If it does
   not, say so and offer to plan that phase first; unattended, emit the
   planning-blocked signal.
2. Every success criterion in the previous phase must have a final recorded
   outcome: `met`, `not met`, or `waived` with a reason. `blocked` evidence is
   recorded but remains unresolved. For each unresolved criterion, add a
   carry-forward verification task to the new phase whose `verify` names that
   criterion, and note the gap in the new section's *Assumptions*. Missing
   evidence never silently disappears, and it does not block planning.
3. Reuse verified work. Before writing a task, check whether a passed task
   already delivers the capability. If so, the new task extends it and names it
   in its text. Do not instruct a rewrite of work that passed unless a recorded
   hypothesis was disconfirmed; then state which one, and scope the rework to
   what that result invalidates.

## 7. Build tasks

Tasks are the handoff to the build and test skills. Field definitions, the
stage vocabulary, and identifier allocation are in
[references/spec-format.md](references/spec-format.md).

Design emits **creative and content tasks**: what the player should be able to
do, see, hear, earn, or understand. Each is small enough for one build iteration.
Build chooses the implementation, adds scene targets and technical execution or
verification metadata, and may split a task only when implementation analysis
shows that one iteration cannot complete it. A design task names the
player-visible outcome and the rule that decides it; it does not prescribe the
implementation. The rules that govern planning:

- **Size.** One task is one capability that a single build-and-check iteration
  can finish. If its verification depends on three other unfinished tasks, split
  it.
- **Verification is incremental.** Each task carries its own check; verification
  is not deferred to a batch at the end of the phase.
- **Criterion linkage is mandatory.** Begin every ordinary `verify` value with
  the criterion or criteria the task contributes to, for example `SC-012:` or
  `SC-012, SC-013:`. The identifiers refer to the selected phase's numbered
  criteria and survive build enrichment, task archival, and test reporting. The
  exact `BUILD-PLAN: publish` handoff task is the sole exception because build
  replaces it before implementation.
- **`verify` must be able to fail.** Name what is observed and the rule that
  decides. "Feels good", "works correctly", and "is polished" are rejected; a
  count, a duration, a completion without assistance, or a visible state change
  is accepted. Write the observation in player-visible terms and let build add
  the technical method and target it verifies against.
- **`passes` is always `false` at creation.** This skill never marks a task
  passed; the skill that verifies it does.
- **Every task belongs to a phase already present in the spec.** Gameplay
  Prototype, Vertical Slice, and Production never write a phase section without
  at least one task or an explicit statement that its work is entirely
  carry-forward. Release/Publish is the deliberate exception: design writes the
  frozen `## Phase: publish` section, `BUILD-PLAN: required` in *Handoff notes*,
  and exactly one `publish` task whose `stage` is `systems`, whose `task` is
  exactly `BUILD-PLAN: publish`, whose `verify` says build must replace it with a
  technical release queue, and whose `passes` is `false`. Build consumes that
  sentinel rather than implementing it as game content.
- **Creative content produces tasks like anything else.** Tone, the opening
  experience, a reward, a structural change, and in-scope narrative delivery
  are built and verified, not merely described: each one the phase is
  establishing carries at least one task whose `verify` observes it. A
  statement in a creative section that no phase ever turns into a task is
  either premature or decoration — say which.

For `prototype`, `slice`, or `scale`, a requested phase with no tasks ends with
tasks or the planning-blocked signal — never with no way forward. For
`publish`, the exact `BUILD-PLAN: publish` sentinel plus `BUILD-PLAN: required`
is the explicit handoff state described in §6; report that build must replace
the sentinel with the technical release queue.

## 8. Unattended runs and the planning-blocked signal

This skill may run with no human available. It must never wait indefinitely, and
it must never write project files to escape a blocked decision.

When a required decision, input, or approval cannot be obtained, stop and emit,
as the last lines of the response:

```
SIGNAL:PLANNING_BLOCKED
- blocked: <the decision or input that is unavailable>
- needed from: <who or what can supply it>
- resume with: <the exact invocation to rerun>
```

This is a terminal blocked result, not the build skill's
`SIGNAL:PHASE_PLANNING_NEEDED` request to start planning. No further file is
created or modified after this result. If earlier phases of an `all` invocation
were already written, they remain and are named in the signal.

## 9. Reporting a completed run

After writing, report in a few lines: the mode and phase; the spec sections
added or changed; the identifier range of tasks added and their stages; the
success criteria carried forward; and every open question that still blocks a
criterion. Do not paste the artifacts back; they are on disk.

## 10. Optional modules

Narrative, progression, economy, monetization, retention mechanics, combat,
social features, and live operations are optional. None of them is assumed, and
none is added because games usually have one. Include a module only when the
user's concept calls for it or it demonstrably advances a stated player goal,
and then give it its own hypothesis and success criterion like any other design
decision. Record the ones that are out of scope so a later phase does not
rediscover the question.

Narrative in scope is written into the spec's global *Narrative and World*
section; out of scope, that section does not exist and the reason lives in
*Optional Modules*. Rewards are not an optional module: every game gives the
player something back for acting, so *Player Motivation and Rewards* is always
present. An economy, a currency, or a progression system is a module and is
included only on the terms above — a reward is not a reason to build one.

## 11. References

- [references/design-brief.md](references/design-brief.md) — the one-at-a-time
  intake protocol, the three mandatory questions, the five-question defaults
  checkpoint, the per-phase question groups, and the creative context a design
  decision depends on: intended players, single-player or multiplayer,
  embodiment, play mode, session setting and length, social context, desired
  outcome, content constraints, optional-module decisions, and what to do with
  unresolved fields.
- [references/creative-design.md](references/creative-design.md) — creative
  direction and the opening experience, player motivation and rewards,
  gameplay structure, optional narrative and world, and the shape each takes
  as a spec section.
- [references/spec-format.md](references/spec-format.md) — exact structure of
  `game_design_spec.md` and `build_tasks.md`, global and phase section rules,
  hypothesis and criterion formats, stage vocabulary, identifier rules.

Technical implementation guidance belongs to `hz-unity-vr-game-build` and is
not duplicated here.
