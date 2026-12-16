# Interaction and navigation

Controller and hand rays can deliver hover to the app. On devices where Look
and Pinch is the default input, the system renders hover without sending hover
events to the app. Preserve hover and focus feedback where those events are
delivered, but keep every flow, control, and required piece of information
accessible without hover. Apps can supply optional text for OS-rendered gaze
tooltips without receiving app hover events.

- [Target sizing](#target-sizing)
- [Spacing and hit slop](#spacing-and-hit-slop)
- [The four states](#the-four-states)
- [Input modalities](#input-modalities)
- [Back navigation](#back-navigation)
- [Navigation patterns](#navigation-patterns)
- [Accessibility](#accessibility)

## Target sizing

| | Size |
|---|---|
| Minimum hit target | **48 × 48dp** |
| Primary controls | **60 × 60dp** |
| Visible artwork inside a target | 32 × 32dp or larger |

48dp is the floor and is graded **Requirement**. 60dp exists because hand
tracking is less precise than a controller — a target that is comfortable with a
ray can be frustrating with a pinch. "Primary control" means the actions the app
is built around: the main call to action, primary navigation, media transport.

The **hit target** and the **visible element** are different rectangles. A 24dp
icon is fine as artwork provided its target is at least 48dp.

## Spacing and hit slop

**Hit slop** is invisible interactive area extending past a visible element to
reach the minimum. Small icon buttons need it, as do actionable icons in lists
and toolbars.

Because it is invisible, controls that look adequately spaced can have
overlapping targets, making the wrong one respond. Space small controls so their
*targets* do not collide, not just their artwork. Both are graded **Requirement**.

## The four states

Every interactive element needs a visible, distinct treatment for:

1. **Rest** — clearly interactive without being active.
2. **Hover** — the pointer is over it. Users aim before they commit, and hover
   is the feedback that confirms aim.
3. **Focus** — reachable by the current input, driven by controller navigation
   rather than pointer position.
4. **Pressed** — the action is being taken.

Hover and focus are both **Requirement**, and they are **not the same state**. A
focus treatment that only appears on hover fails controller-only navigation; a
hover treatment doubling as focus leaves controller users with no idea where
they are.

Where Look and Pinch is the default input, the system supplies the hover treatment: the app
receives no hover events. Match selection affordances to the system treatment;
do not wait for `onHoverEvent` or a Compose hover state before enabling an action.
Keep app-owned hover and distinct focus treatments for controller/hand/mouse
modalities that deliver those events.

Distinguish interactive from non-interactive by more than color — shape, border,
elevation, or a consistent container also survives color vision deficiency.

## Input modalities

Design for the least precise input the app supports.

| Modality | Implications |
|---|---|
| Controller ray | The common case. Precise, with real hover. Scrolling is thumbstick, not swipe. |
| Hand tracking | Less precise. Drives the 60dp primary-control size. Hand-ray hover remains valid where delivered. |
| Look and Pinch (default input) | System renders hover; no app hover events. Keep every flow usable without app hover. Match selection feedback to the system hover treatment. |
| Bluetooth keyboard and mouse | Supported. Keep focus order sane and shortcuts non-conflicting. |

There is **no multitouch**. Pinch-to-zoom, two-finger pan, and rotate have no
equivalent through a single ray, so any function relying on one needs explicit
controls — zoom buttons, a slider, a reset action.

Swipe-to-reveal and long-press-only actions are nearly invisible with a pointer.
Give every gesture-only action a visible alternative.

## Back navigation

**There is no system back button across all input modalities**, and supplying
one where users need it is graded **Requirement**.

- Any view a user can navigate *into* needs a visible way out.
- Put the affordance in a consistent place across the app.
- A dialog needs an explicit dismiss control; do not rely on a click outside it.

## Navigation patterns

The panel is small and resizable, which rules out some familiar shells.

| Pattern | Verdict |
|---|---|
| Side navigation rail | Good default. Survives narrow panels, always visible, easy to hit. |
| Navigation drawer | Poor at 320dp wide — the drawer covers nearly everything. Acceptable only if it collapses to a rail. |
| Top tabs | Workable for a few destinations. Watch target height. |
| Bottom navigation bar | Collides with the Control Bar, which appears on hover below the bottom-center edge. |
| Floating action button | No fixed anchor in a freely resizable panel. Prefer an explicit toolbar action. |
| Standard dialog | Good for focused decisions. Always give it an explicit dismiss. |
| Full-screen overlay | Avoid. Covering the entire panel reads as broken rather than modal. |
| Bottom sheet | Avoid, for the same reason as bottom navigation. |

Keep primary navigation and actions toward the center rather than pinned to far
corners, so nothing important sits where a user has to turn their head.

## Accessibility

Recommended rather than required for store submission, but they decide whether
large groups of people can use the app at all.

- Every interactive element carries a content description.
- Images have alternative text, or are marked decorative.
- Focus order matches visual order, and focus is never trapped in a region.
- The whole app is operable with a controller alone.
- Interactions needing precise timing have an alternative or an extension.
- Test with the screen reader on, at minimum and maximum text size, with color
  correction on, and with controller-only navigation.
