---
name: hz-panel-designer
license: Apache-2.0
description: "Guides UI design for 2D panel apps on Meta VR and Horizon OS: panel sizing, readability, contrast, hit targets, hover and focus states, and navigation. Use when designing or reviewing an Android, React Native, or PWA panel interface. For immersive apps, use hz-immersive-designer."
---

# Panel Designer

Design guidance for 2D panel apps on Meta Horizon OS — apps that render into a
floating rectangular window rather than an immersive 3D scene.

This skill covers **what the interface should look like and how it should
behave**. It does not cover manifest configuration, build setup, or input
plumbing.

## When to use

- Designing the interface of a new 2D panel app
- Reviewing an existing panel app's UI before store submission
- Choosing type sizes, contrast ratios, hit target sizes, or breakpoints
- Deciding a navigation pattern that survives a resizable window
- Diagnosing "it looks fine on my laptop but wrong on the device"

Use `hz-immersive-designer` instead for immersive VR/MR experiences — world-space
UI, comfort, locomotion, and spatial layout follow different rules.

## The panel as a medium

Four properties of the medium generate nearly every rule below.

1. **The canvas is a range, not a size.** Users resize the panel freely, so the
   layout has to hold anywhere between the minimum and the maximum. Design the
   narrow case first; it constrains everything else.

2. **Text is read at arm's length, through the device's optics.** Fine detail
   resolves imperfectly — thin strokes lose contrast, tight letterspacing fills
   in, and subtle greys disappear. Size and weight both have to carry more than
   a desktop mockup suggests.

3. **Input feedback depends on the modality.** Controller and hand rays, and
   mouse pointers, can deliver app hover events. On devices where Look and Pinch
   is the default input, the system renders hover and the app receives no hover
   events. Keep hover and focus feedback for modalities that deliver those
   events, but keep every flow, control, and required piece of information
   accessible without hover. An optional OS-rendered gaze tooltip does not
   require an app hover event. There is no multitouch.

4. **The system owns the window chrome.** The panel's title and its close,
   minimize, and theater actions live in a Control Bar outside your surface, so
   the app draws none of them.

## What is required vs recommended

Items graded **Requirement** are required for publishing an Android app on
Horizon OS. Treat them as pass/fail; treat the rest as strong defaults.

| Area | Requirement |
|---|---|
| Back navigation | A system back button is **not** available across all input modalities. Supply your own when users need one. |
| Hit targets | At least **48 × 48dp**; at least **60 × 60dp** for primary controls. |
| Hit slop | Add invisible hit slop when a visible asset is smaller than the minimum. |
| Spacing | Leave room so adjacent hit areas do not overlap. |
| Hover and focus | Supply hover and focus states for modalities that deliver those events. When Look and Pinch is the default input, the system renders hover. Keep all flows, controls, and required information accessible without app hover. |
| Contrast | **4.5:1** for regular text, **3:1** for headlines and non-text elements. |
| Type size | At least **14sp** to be legible, **18sp or larger** for comfortable reading (px for web and PWA panels). |

Recommended, not gating: avoiding pure white and black, Inter as the typeface,
weight choices, and icon grid sizing.

Accessibility VRCs are **recommended, not required** — an app is not rejected for
missing them, but they are the difference between usable and unusable for many
people.

## The numbers

**Panel canvas** — the viewport your layout must survive.

| | Width | Height |
|---|---|---|
| Default | 1024dp | 640dp |
| Minimum | 320dp | 500dp |
| Maximum | 1600dp | 960dp |
| Theater view | matches the original panel size | |

The minimum and maximum are resize limits, not recommended sizes. On Meta VR Glasses, 800 × 500dp is the recommended size and 1024 × 640dp the largest recommended size; see [Panel canvas](references/panel-canvas.md).

**Type** — sizes are in `sp`, never hard-coded `dp`.

| | Value |
|---|---|
| Legibility floor | 14sp |
| Comfortable reading | 18sp+ |
| Typeface | Inter, or any sans-serif with high x-height and large counters |
| Weight | Black, Bold, Medium, Regular. Avoid Light and Thin; if used, increase size |
| Italics | Never — they do not render well |

**Color**

| | Value |
|---|---|
| Regular text contrast | 4.5:1 |
| Large text (18pt+, or 14pt+ bold) and UI elements | 3:1 |
| Lightest usable background | `#DADADA` — never pure `#FFFFFF` |
| Darkest usable background | `#1A1A1A` — never pure `#000000` |
| Appearance modes | Support both light and dark; do not simply invert |

**Targets and icons**

| | Value |
|---|---|
| Minimum hit target | 48 × 48dp |
| Primary controls | 60 × 60dp |
| Visible artwork inside the target | 32 × 32dp or larger |
| Icon display grid | 24 × 24dp |
| Icon source grid | 192 × 192px |

## Read what you need

This page is the map. Load the one reference that matches the decision in front
of you.

- **[references/panel-canvas.md](references/panel-canvas.md)** — the panel as a
  medium: the size range, breakpoint thinking, what the system draws for you, and
  the single/hinged/theater configurations. Read when deciding layout structure.
- **[references/readability.md](references/readability.md)** — type scale,
  hierarchy, weight, line length, and density at panel viewing distance. Read
  when choosing text sizes or diagnosing "too small on the device".
- **[references/color-and-contrast.md](references/color-and-contrast.md)** —
  surfaces, light and dark modes, contrast floors, passthrough backdrops, and
  color-independent signaling. Read when choosing a palette or theme.
- **[references/interaction-and-navigation.md](references/interaction-and-navigation.md)**
  — pointer affordances, target sizing, hover/focus/press states, navigation
  patterns, and accessibility. Read when wiring up interaction or choosing a
  navigation shell.

## Design practices

The practices the tables above do not capture as a number.

- Fill the panel edge to edge — no letterboxing, and no fixed-width column
  stranded in the middle.
- Size with constraints rather than hard-coded pixels, and do not lock
  orientation.
- Keep the type scale to a few consistent steps rather than ad-hoc sizes.
- Pair any status color with an icon, label, or pattern; never let color carry
  meaning on its own.
- Keep the whole app operable with a controller alone.
- Give every interactive element a content description.
- Give images alternative text, or mark them decorative.
- Match focus order to visual order, and never trap focus in a region.

## Sources

Every number on this page comes from the public Meta Horizon OS design
guidelines. When guidance here and the docs disagree, the docs win. Pull the
current text with `metavr docs search "<topic>"` (or `metavr docs fetch <url>`
for one of the pages below) instead of trusting memory.

- [Design requirements for Android apps](https://developers.meta.com/vr/documentation/android-apps/design-requirements) — the Requirement/Recommended grading
- [Layouts](https://developers.meta.com/vr/design/styles_layouts/) — panel size range
- [Panels](https://developers.meta.com/vr/design/panels/) — panel anatomy and configurations
- [Typography](https://developers.meta.com/vr/design/styles_typography/)
- [Color](https://developers.meta.com/vr/design/styles_color/)
- [Inputs and hit targets](https://developers.meta.com/vr/design/styles_inputs_hit_targets/)
- [Accessibility checklist](https://developers.meta.com/vr/design/accessibility-checklist/)
