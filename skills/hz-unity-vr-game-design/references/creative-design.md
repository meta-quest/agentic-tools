# Creative design fields

What the game is. These areas become global sections of
`game_design_spec.md`, written before the first phase and revised in place.

Take what the concept states, infer and label what it implies, and ask only
where the answer changes the plan. These are decision-driven fields, not an
interview, and the questions that fill them are asked one at a time as each
phase begins — see the design brief for the per-phase order.

Each phase owns different rows. Gameplay Prototype settles the core: the player
role and promise, the repeated action, what drives the player, the value of
being in XR, and the basic reward loop; it may record provisional answers
elsewhere. Vertical Slice resolves style, mood, pacing and its rest periods,
sensory direction, reward cadence, the free-play/objective relationship, and
the representative design into the production bar. Production settles breadth,
scene decomposition, and how challenge develops. Do not ask for a style or mood
decision during prototype planning; record it as provisional and let the slice
resolve it.

An answer is landed only when a task or criterion could be written from it. A
mood label by itself is not landed; name the sensory choices that make it
buildable.

- [Creative Direction](#creative-direction)
- [Player Motivation and Rewards](#player-motivation-and-rewards)
- [Gameplay Structure](#gameplay-structure)
- [Narrative and World](#narrative-and-world)
- [Section shapes](#section-shapes)

## Creative Direction

| Field | What to settle |
| --- | --- |
| Player role and promise | Who the player is and what the game offers, in the player's terms. Later phases surface any promise the design does not deliver. |
| Mood and tone | How the experience should feel, and what would break that feeling if it appeared. |
| Style | What creative language the game uses — for example steampunk, arcade, realistic, or project-specific — and which conventions it adopts or subverts. Examples are illustrative, not a taxonomy. |
| Sensory means | How style, mood, and tone become concrete through light and color, shape and material, sound and music or their absence, language, pacing, density, and response speed. Labels without these choices are not buildable. |
| Distinctive identity | What makes this one particular rather than an adequate instance of its kind: which element, removed, would be missed most, and is the design spending its effort there? If nothing distinguishes it yet, record an open question rather than invent a hook. |
| Value of being in XR | **What makes this game unique to VR?** Which embodied or spatial capability does it depend on, and what is lost on a flat display with a gamepad? |
| Opening experience | The beats from launch to the first self-directed action: first perception, affordance, interaction, next invitation, and what survives skipped guidance. Set a project-owned span, never one taken from convention. |

"Little would be lost" in XR is a permitted answer — it changes what the
Gameplay Prototype must prove — and is never left blank. One success criterion
covers the opening experience, one the row this phase establishes.

## Player Motivation and Rewards

Three horizons: a design can answer one well and the others not at all.

| Horizon | What to settle |
| --- | --- |
| The next action | Why act rather than stop or wander: an unresolved state, reachable possibility, repeatable result, or question the space raised. |
| The rest of the session | What sustains attention after novelty fades and carries the player from first success toward competence. |
| Returning later | What is waiting, unfinished, improvable, or shared. A design with no answer says so rather than adding retention it does not need. |

**Freedom and objectives.** Is play primarily self-directed free play,
goal-driven objectives, or a deliberate mix? What tells the player which mode
they are in, what makes them choose or accept an objective, and what draws them
back into free play afterward? Record the intended relationship, not a genre
label.

**What drives this player.** Curiosity and exploration, mastery and visible
skill growth, discovery, self-expression, connection with other people,
competition, completion — illustrative examples only, not a set to choose from
and not a classification to fit. Name what this concept serves, in your own
terms, and what it does not.

**What the rewards reinforce.** Every reward encourages more of a behavior;
name it and check it is wanted. Settle what confirms an action, what is earned —
capability, access, knowledge, expression, recognition, or resources — what the
design withholds, reward cadence, and the player goal each reward advances. A
reward that only extends play or makes stopping costly is recorded as such,
then cut or justified.

All three horizons are always present: "nothing yet" for returning is a
decision with a reason, not an omitted row. A row that cannot name a reinforced
behavior is an effect, not a reward. Rewards are named, not numbered.

## Gameplay Structure

Three scales, each answering a different question and failing differently.

| Scale | What to settle |
| --- | --- |
| Moment to moment | What the player does in any given minute: the recurring decision and the actions that carry it out, in the player's words. If a minute cannot be described concretely, nothing built on it holds. |
| One session | What a sitting contains from arrival to a natural stop: where it builds, where it lets up, what makes it feel finished rather than interrupted, and what differs on the second visit. |
| Across sessions | What accumulates — skill, capability, content, understanding, standing among players — if anything. "Complete within one session" is valid, recorded so a later phase does not add progression by default. |

Across all three: **what changes** as play continues; if little changes, why
repetition is the intended value rather than an unexamined default; **what the
player learns** by the end, and how the game taught it without telling them;
**how challenge and content vary** — harder versions, new kinds, combinations,
or player-set difficulty — what governs when variation arrives, and how that
development serves the player motivation settled in the prototype: challenge
that escalates against a motivation the design never claimed is difficulty for
its own sake, and is recorded as such or cut; and
**progress, failure, recovery** — what counts as progress and how the player
sees it, what failure means or whether it exists, and the deliberate path back.

A scale whose change entry is unclear remains an open question. Failure may
legitimately not exist. A full restart may also be intentional, but its cost and
how it serves the design are recorded rather than assumed.

## Narrative and World

Resolve **only when narrative is in scope** in the spec's *Optional Modules*
table; otherwise the section does not exist and the reason lives there. Take it
as far as the play requires and no further: no act count, beat template, or
structural shape is prescribed. A short premise the activity expresses beats a
treatment nobody reaches.

| Element | What to settle |
| --- | --- |
| Role and premise | Who the player is in the fiction, and the situation at the start. |
| Stakes | What stands to be gained or lost, and why the player cares before they are invested. |
| Opposition | What resists: an environment, a deadline, a system, scarcity, or the player's own limits, so long as the resistance is felt in play. |
| World rules | What is true here that is not elsewhere, and the limits of that truth. Rules broken inconsistently cost more than rules never claimed. |
| Characters and factions | Only as many as the play needs, each with a reason the player will encounter and a relationship that can change. |
| Delivery | What the activity carries, what the environment carries, what dialogue, text, or audio carries. Prefer what the player can act on and walk through; say what can be missed without losing the thread. |
| Agency and consequence | What the player decides, what it changes, and how they see it changed. A choice with no observable consequence is set dressing; say so. |
| Change and closure | How understanding or situation differs by the end, and what a player who stops partway takes away. |

Every row states how the player encounters it: narrative the player cannot
reach is not in the build. Rows are named, not numbered; hypotheses and
criteria use the ordinary `H-NNN` and `SC-NNN` sequences.

## Section shapes

As they appear in `game_design_spec.md`, one row per field named above;
separator rows omitted for brevity.

```markdown
## Creative Direction
| Field | Statement | How it is expressed in the build |
### Opening experience
| # | Beat | What the player perceives | What it affords | Evidence |

## Player Motivation and Rewards
| Horizon | What drives it | What the player perceives | Evidence |
### Rewards
| Reward | Behavior it reinforces | What the player gets | When and how often | Player goal it serves |

## Gameplay Structure
| Scale | What the player does | What changes | How it is observed |
### Progress, failure, recovery
| Aspect | Decision | Player-visible signal | Cost |

## Narrative and World   <only when narrative is in scope>
| Element | Decision | How the player encounters it |
### Agency and consequence
| Decision the player makes | What it changes | How the change is visible |
```

Prose subsections not shown: *Motivations served*, *Variation*, *What the
player learns*, *Delivery*, *Change and closure*.
