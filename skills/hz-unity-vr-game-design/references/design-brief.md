# Design brief fields

The creative context a design decision depends on: who plays, in what setting,
alongside whom, and under what content constraints. Resolve only what the current
phase needs before proposing content; it lands in the spec's *Project Context*
section.
What the game *is* — direction, motivation, structure, narrative — is settled
separately, in the skill's creative design reference.

Implementation context is outside this brief. Record only the creative need;
the build skill chooses and validates the implementation.

## Table of Contents

- [Progressive intake](#progressive-intake) — the one-at-a-time protocol, the
  three mandatory questions, the five-question checkpoint, and the per-phase
  question groups
- [Intended players](#intended-players)
- [Embodiment and play mode](#embodiment-and-play-mode)
- [Session setting and length](#session-setting-and-length)
- [Social context](#social-context)
- [Desired outcome](#desired-outcome)
- [Content constraints](#content-constraints)
- [Optional modules](#optional-modules)
- [Landing the brief](#landing-the-brief)

## Progressive intake

This is a checklist of fields, not an interview script. Take answers already
present in the concept, infer defensible defaults as labeled assumptions, and
ask only when an answer would change the current phase.

Each phase asks its own questions when that phase's planning begins. Never
front-load a later phase's questions to make the document feel complete, and
never expect the user to settle the whole game before the prototype is planned.

### Ask one question at a time

A list of questions in one message is not an intake; it is a form, and it
swamps the person answering it. So:

- Ask **one** question, wait for the answer, then ask the next. Never present a
  phase's questions as a block, a numbered list, or a "quick set of N".
- Skip any question the concept already answers, and say what was taken as
  answered so a wrong reading can be corrected.
- A question may bundle two tightly coupled details when that makes it *easier*
  to answer in one breath. It counts as one question.
- Count only the questions actually asked. Skipped ones do not advance the
  count.
- Follow the phase's order below. It runs most-constraining first, so an early
  answer can retire later questions.

### The three mandatory questions

These are asked first, in this order, at the start of Gameplay Prototype
planning:

1. **What is the game?** A basic description: who the player is and what the
   game offers them.
2. **Single-player or multiplayer?**
3. **Hands, controllers, or both?**

They are never defaulted, never folded into a proposal bundle, and never
skipped — unless the concept already states them outright, in which case repeat
the understanding back for confirmation rather than asking cold. Every other
question in this reference may be answered by the agent on the user's behalf;
these three may not. They decide scope, social design, and the whole interaction
model, and a wrong default on any of them invalidates the phase.

### The five-question checkpoint

After every fifth question asked in a phase — at the 5th, 10th, 15th — stop and
offer two ways forward:

1. keep answering the remaining questions one at a time; or
2. have the agent propose every remaining answer as one labeled bundle for a
   single review.

Because the mandatory three occupy questions 1 through 3, the first checkpoint
can never arrive before they are settled. That ordering is what makes them
mandatory in practice, so do not reorder them to fit a concept that seems to
answer something else first.

When the bundle is chosen, present one concise, internally consistent set of
proposed answers, mark each as an assumption, and ask for one confirmation or
correction. Do not resume question-by-question intake for that phase afterward;
corrections to the bundle are handled as edits to it. If the user answers only
part of a question, ask the missing half once, then move on.

### Check the spec before asking

At the start of each phase, read `game_design_spec.md` and look for that
phase's `## Phase: <identifier>` section:

- **Section present with design decisions and success criteria.** The phase is
  already specified. Do not re-ask its questions. Confirm what is recorded,
  resolve only what is listed in its *Open questions*, and continue.
- **Section absent, or present but without design decisions or criteria.** Ask
  that phase's questions below, then use the answers to write the phase section
  into the GDD and derive its entries in `build_tasks.md`. A phase whose
  questions were just answered always ends with both updated — answers that do
  not reach the spec and the build plan were a conversation, not planning.

The global creative sections follow the same rule: a question whose answer
belongs in *Creative Direction*, *Player Motivation and Rewards*, *Gameplay
Structure*, or *Project Context* updates that section in place, and the change
is noted under the current phase's *Design decisions*.

### Gameplay Prototype questions

The prototype proves the core works and is worth building. Ask about basic
mechanics, what drives the player, what makes it VR, whether it is fun, and the
basic reward loop. Do not ask about style, mood, pacing, or scene breakdown
here — those belong to later phases.

1. **What is the game?** (mandatory — basic description, player and promise)
2. **Single-player or multiplayer?** (mandatory)
3. **Hands, controllers, or both?** (mandatory)
4. What does the player do moment to moment — the one action the prototype must
   make worth repeating?
5. What drives this player: gaining skill, exploring and discovering, or
   something else this concept serves? Name it in the concept's own terms.
6. **What makes this game unique to VR?** What would be lost on a flat display?
7. What does the player earn for that core action, and what behavior should the
   reward reinforce?
8. What makes the loop fun on the tenth repetition rather than only the first?
9. Who is it for — players who seek out games and expect game conventions,
   players who are mainly there to be with other people, players new to VR, or
   another audience this concept assumes?
10. What is the smallest prototype that could prove the idea, and what result
    would justify continuing?

### Vertical Slice questions

The slice raises one complete, representative segment to the production bar.
Ask about mood, style, and how play runs through a single scene.

1. What is the one scene or segment the slice builds, and why is it
   representative?
2. What mood should the player feel in it, and what would break that feeling?
3. What style does the game use — its creative language, and which conventions
   it adopts or subverts?
4. How do style and mood become concrete: light and color, shape and material,
   sound and music or their absence, density, response speed?
5. How does intensity rise and fall across the segment, and where are the rest
   periods that make the peaks land?
6. Is play self-directed free play, competitive or goal-based, or a deliberate
   mix — and what tells the player which mode they are in?
7. What makes the player accept an objective, and what draws them back into
   free play afterward?
8. What is the reward cadence across the segment?
9. What happens from launch through the player's first self-directed action?
10. Is narrative or other optional content in scope for this segment, and what
    must it carry?

### Production questions

Production takes the established bar across the planned breadth. Ask about
scale, scene decomposition, and how challenge develops.

1. How much content is planned, and what is the unit it is counted in?
2. How is the game broken into scenes or segments, and what distinguishes one
   from the next?
3. What carries across every scene, and what is allowed to vary?
4. How does challenge change over the course of the game, and how does that
   change serve the player motivation settled in the prototype — harder
   versions, new kinds, combinations, or player-set difficulty?
5. What governs when variation and new challenge arrive?
6. What develops across sessions — skill, capability, content, understanding —
   if anything?
7. Is progression, economy, or any other optional module in scope at this
   breadth, and what player goal does it serve?
8. What keeps attention across repeated sessions once novelty is gone?

### Release/Publish

Confirm the creative freeze, unresolved decisions, and handoff notes. Ask no new
design questions and invent no new content or design-authored publish tasks.

For every field below: infer only when the concept supports it and label the
inference. Fields that remain unresolved become open questions naming the
decision they block and the provisional value in use. Never stall a whole plan
on a field that affects only one task.

## Intended players

- What kind of player is this for? Players who seek out games and read game
  conventions fluently, players who are mainly there for the company and treat
  the game as the occasion, players new to VR entirely, or another audience this
  concept assumes. These are illustrative starting points, not a taxonomy to
  classify into: name the audience in the concept's own terms. The answer
  changes how much the design must explain and how much it can assume.
- Who is this for, and how much VR have they used before? First-session players
  and habitual players tolerate very different amounts of instruction, and the
  difference shows up in how much the design can leave unexplained.
- What do they already expect from a game like this, and which of those
  expectations is the design meeting, subverting, or ignoring?
- Which players must be able to reach the core promise, and which assumptions
  about the player could unintentionally exclude them? State the intended
  outcome here; build owns the implementation.
- What would make someone in this audience stop early — boredom, confusion,
  self-consciousness, having nothing to show for the time?

## Embodiment and play mode

- Does the game assume hands, controllers, or both? Which player actions depend
  on that choice?
- Is play seated, standing, moving through a room, or a supported combination?
  How does that choice shape the game's actions and spaces?
- Are these fixed creative commitments or options the player can choose? Record
  the intended experience only; build owns implementation and validation.

## Session setting and length

- How long is one session meant to last, and how often is it repeated? This
  shapes pacing, escalation, and the natural stopping point.
- Where does play happen — a private room, a shared living space, or another
  social setting? Being observed can change what the player is willing to do or
  say, which changes the experience.
- Is audio usable? Headphones, open speakers, or muted play change what the
  feedback and mood design may rely on.
- Is play likely to be interrupted, and what should the design let a player
  walk away from?

## Social context

- **Single-player or multiplayer?** This is one of the three mandatory
  questions and is settled before any other social decision, because it governs
  scope, session shape, and whether competitive or cooperative play is even
  available to the design. Record it in *Project Context* as a stated decision,
  never as an inference.
- Is anyone else present — spectators in the room, co-located players, remote
  players? Each changes what the player is willing to do and say.
- What does a spectator see, and is that part of the experience or incidental?
- If other people are in the session, what is the relationship the design wants
  between them: cooperative, competitive, parallel, an audience?

## Desired outcome

State the outcome as observable player behavior: who acts, what they do, and
what would count as success. Internal feelings without an observable sign are
not checkable. The creative sections say what the experience is; this says how
you will know it landed.

## Content constraints

- Intended audience maturity, and any content that would move it.
- Subject matter that is off the table for the intended audience or project.
- Licensed, culturally specific, or sensitive material the design leans on, and
  what has to be true for it to be used well.
- Localization intent: what the design would have to avoid if the text and
  audio must carry into other languages.

## Optional modules

Narrative, progression, economy, monetization, social features, and live
operations are off by default. For each one the user raises, record the player
goal it serves and the hypothesis that would show it working. If neither can be
stated, record it as out of scope with the reason, and move on. This decision
is what switches the spec's optional narrative section on or off.

## Landing the brief

Write resolved fields into *Project Context*. Write inferred values into
*Assumptions* with the word "assumed" and what would confirm them. Write
unresolved fields into *Open questions* with the decision each one blocks. A
brief with honest gaps is usable; a brief with invented certainty is not.

A field is landed only when a build task or success criterion could be written
from it. Push each answer to that level or record what is still missing. Where
an answer implies technical work, record the player-visible need and leave the
technique to build.
