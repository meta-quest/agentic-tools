# Artifact formats

Both files live at the project root. Both are read by other skills, so their
structure is contract, not style. Files use LF line endings and end with a
newline.

- [game_design_spec.md](#game_design_specmd)
- [Hypotheses](#hypotheses)
- [Success criteria](#success-criteria)
- [build_tasks.md](#build_tasksmd)
- [Stage vocabulary](#stage-vocabulary)
- [Identifier rules](#identifier-rules)

## game_design_spec.md

Cumulative Markdown. Phases append; nothing is removed as the project advances.

```markdown
# Game Design Spec — <project name>

## Overview
<the concept in a few lines, ending with the observable outcome it aims for>

## Creative Direction
<player role and promise, style, mood and tone with their concrete expression,
distinctive identity, the value of being in XR, and the opening experience>

## Player Motivation and Rewards
<why the next action, why the rest of the session, why return; whether play is
self-directed, objective-driven, or mixed; what makes objectives worth
accepting; what rewards reinforce and which player goal each serves>

## Gameplay Structure
<moment to moment, the shape of one session, development over time; what
changes, how challenge varies, progress, failure, recovery>

<when narrative is in scope, add a `## Narrative and World` section as defined
in the creative design reference; otherwise omit it>

## Project Context
| Field | Value | Source |
| --- | --- | --- |
| Intended players | ... | brief |
| Players: single-player or multiplayer | ... | brief |
| Embodiment: hands, controllers, or both | ... | brief |
| Play mode: seated, standing, moving, or a supported combination | ... | brief |
| Session length and setting | ... | brief |
| Social context | ... | brief |
| Desired outcome | ... | brief |
| Content constraints | ... | brief |

## Optional Modules
<for each of narrative, progression, economy, monetization, retention, combat,
social, and live operations: in scope with the player goal and hypothesis it
carries, or out of scope with the reason>

## Phase: prototype
### Goal
### Design decisions
### Hypotheses
### Success criteria
### Assumptions
### Open questions
### Verification evidence
### Handoff notes

## Phase: slice
...
```

Rules:

- `## Phase: <identifier>` is the stable heading other skills match on. The
  identifier is exactly `prototype`, `slice`, `scale`, or `publish`.
- All eight phase subsections are always present, even when one reads "none
  this phase".
- *Creative Direction*, *Player Motivation and Rewards*, *Gameplay Structure*,
  *Project Context*, and *Optional Modules* are global and revised in place.
  *Narrative and World* is global too, and present only when that module is in
  scope. When a value changes, update it in place and add a line under the
  current phase's *Design decisions* saying what changed and why.
- The three required creative sections are written before the first phase and
  never left as placeholders; *Narrative and World* follows the same rule when
  narrative is in scope. A phase is planned against these sections. Anything
  still undecided goes in that phase's *Open questions* naming what it blocks,
  not into the global section as vague text. Every statement in them is written
  so a task or criterion could be derived from it; an entry nobody could build
  or observe is an open question wearing a decision's clothes.
- The game's basic description, the single-player or multiplayer decision, and
  the embodiment row are answered by the user and never inferred, defaulted, or
  filled from a proposal bundle. They are present and non-provisional before the
  prototype phase section is written.
- Gameplay Prototype may mark creative rows as provisional when they are not
  needed to test the core promise. Vertical Slice replaces every provisional
  mood, style, pacing, sensory-direction, reward-cadence, and
  representative-design row with an evidence-backed decision or names the unresolved blocker; Production
  does not begin with those fields still provisional.
- *Verification evidence* records outcomes against criterion identifiers,
  including failures, and links to where the data lives. Use these exact shapes:
  `- SC-NNN — implementation verified — T-NNN — <evidence path>` for build
  evidence and `- SC-NNN — met|not met|blocked — <test IDs> — <report path>` for
  the latest test outcome. Build records task-level implementation evidence;
  test records the final criterion outcome without changing criterion text.
- *Handoff notes* tell the build and test skills what to watch: fragile
  assumptions, ordering constraints, anything a task cannot express, and every
  creative decision whose delivery depends on a technical choice build owns.
- The publish phase uses a nontechnical sentinel rather than an empty queue. Its
  *Handoff notes* contain `BUILD-PLAN: required`, and its one design-authored
  task has `phase: publish`, `stage: systems`, `task: BUILD-PLAN: publish`, a
  `verify` value directing build to replace it with a technical release queue,
  and `passes: false`. Build reuses the sentinel's ID for the first release task,
  appends the rest, and changes the marker to `BUILD-PLAN: complete`. The
  sentinel is the sole task exempt from an `SC-NNN` prefix.
- *Project Context* carries creative context only. Implementation details are
  recorded by build, not here.
- Progression, economy, monetization, retention, and combat content appears
  only when that module is in scope. Put it under the current phase's *Design
  decisions* as `#### Module: <name>`; its hypotheses and criteria stay in the
  standard *Hypotheses* and *Success criteria* subsections. Narrative in scope
  uses the global *Narrative and World* section, with per-phase narrative work
  recorded the same way.

The four creative sections — *Creative Direction*, *Player Motivation and
Rewards*, *Gameplay Structure*, and the optional *Narrative and World* — define
their fields and columns in the skill's creative design reference, which
SKILL.md links. They are not repeated here.

## Hypotheses

A hypothesis carries six parts, on one line or as a short block:

`H-NNN` — **population and context** · **behavior or manipulation** ·
**observable measure** · **expected direction** · **threshold or decision
rule** · **follow-up action**.

Template:

> **H-&lt;next&gt;** — &lt;population and context&gt;, given &lt;behavior or
> manipulation&gt;, will show &lt;observable measure&gt; in &lt;expected direction&gt;;
> adopt, revise, or reject it using &lt;project-defined decision rule&gt;, then take
> &lt;follow-up action&gt;.

A claim that cannot take this shape is an open question, not a design decision.

## Success criteria

`SC-NNN` — one sentence, measurable, and tied to a creative decision or project
context row. Criteria are numbered sequentially across the whole project and
never renumbered. Later phases refer to earlier criteria by identifier when they
carry evidence forward.

## build_tasks.md

The whole file is one JSON array and nothing else: no prose, no headings, no
code fence, so a consumer can parse the file directly. Preserve extra keys on
existing elements and append or revise elements without reformatting unrelated
entries.

Each element has these six keys, in this order:

| Key | Type | Content |
| --- | --- | --- |
| `id` | string | `T-NNN`, zero-padded to at least three digits |
| `phase` | string | `prototype`, `slice`, `scale`, or `publish` |
| `stage` | string | one value from the stage vocabulary below |
| `task` | string | one imperative sentence: the capability to build |
| `verify` | string | starts with every `SC-NNN` this task supports, followed by the player-visible observation and decision rule |
| `passes` | boolean | `false` when written by this skill |

Preserve all extra keys and text another tool has added to an existing element.

Design writes ordinary `verify` values as `SC-NNN:` (or a comma-separated list
of criteria), then the player-visible outcome and decision rule. The exact
`BUILD-PLAN: publish` sentinel is exempt. Build preserves criterion prefixes,
chooses the implementation, and may add technical verification detail plus
optional `design_intent`, `build_ready`, and `source_problem` keys. When design
revises an active task's intent or criterion linkage, it updates `design_intent`, restores the
creative `task` and `verify` values, and removes `build_ready` and `blocked` when
present; build then re-enriches and reselects it. Other downstream additions
remain untouched.

When materializing an entry, serialize those six required keys in that order.
Use the next real project identifier and one of the phase and stage values; do
not copy a sample task or threshold. Build may append optional keys, but neither
build nor design removes the required six.

## Stage vocabulary

`stage` says what kind of work the task is, independent of its phase.

Design emits creative and content tasks using `space`, `interaction`, `systems`,
and `feedback`. Playtest needs live in success criteria and build-generated test
plans rather than the build queue. Preserve any other stage values added by
downstream tools; this skill does not define or emit them.

| Design-authored stage | Covers |
| --- | --- |
| `space` | environment layout, objects, and spatial presentation |
| `interaction` | player actions and responses |
| `systems` | rules, state, progression, and any optional module in scope |
| `feedback` | player-visible and audible response |

## Identifier rules

- `T-NNN` task identifiers are sequential across the whole project, never
  reused, and never renumbered. Before allocating, read both `build_tasks.md`
  and `completed_build_tasks.md`, take the highest numeric suffix across them,
  and continue from it. Both files empty or missing starts at `T-001`.
- `H-NNN` hypotheses and `SC-NNN` criteria follow the same rule in their own
  sequences.
- Never allocate `P-NNN` or `TP-NNN` identifiers in either file, and never
  create `docs/problem_log.md`. Other skills own those namespaces.
- A task that is wrong is superseded by a new task naming it, not deleted or
  renumbered. A task that has passed is never edited.
