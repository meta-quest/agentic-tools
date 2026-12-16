# Panel canvas

The panel is the medium. Its size is a range, not a number, and the system owns
its edges.

- [The size range](#the-size-range)
- [Designing across the range](#designing-across-the-range)
- [What the system draws](#what-the-system-draws)
- [Panel configurations](#panel-configurations)

## The size range

| | Width | Height |
|---|---|---|
| Default | 1024dp | 640dp |
| Minimum | 320dp | 500dp |
| Maximum | 1600dp | 960dp |
| Theater view | matches the original panel size | |

The default applies to an app that declares a landscape orientation; an app
with no `<layout>` default and no landscape orientation opens at 400 × 640dp.
The resize limits are the same on Meta Quest and Meta VR Glasses, and they are
limits, not recommended sizes.

On Meta VR Glasses, design your main layout at 800 x 500dp and declare 1024 x 640dp, the largest recommended size.
See https://developers.meta.com/vr/documentation/android-apps/features-overview#window-sizes.

The default is a 1.6:1 landscape rectangle. The minimum is a portrait
rectangle — the shape most layouts fail at, since a two-column design
tuned to the default has no room at 320dp wide.

## Designing across the range

**Design the narrow case first.** 320 × 500dp is the hard constraint; a layout
built at 1024dp and then squeezed usually loses its navigation first.

Think in three states rather than a continuum:

| State | Roughly | Shape |
|---|---|---|
| Narrow | 320–700dp wide | Single column. Navigation collapses to a rail or menu. |
| Default | ~1024dp wide | Two panes, or one column with persistent navigation. |
| Wide | up to 1600dp wide | Multi-pane, or a bounded content column with generous margins. |

At the wide end, cap the text measure and let the margins grow rather than
stretching a column to 1600dp.

**Resize is a state, not an event.** Users drag corners while the app is running,
so layout changes have to be non-destructive — scroll position, selection, and
in-progress input all survive a resize.

**Content fills the panel**, edge to edge and top to bottom. Letterboxing a
fixed-size layout inside it, or stranding a column with dead space either side,
reads as broken rather than deliberate.

## What the system draws

The panel carries no app UI of its own. Horizon OS provides the affordances
around it:

- **Control Bar** — a pill appearing on hover below the bottom-center edge,
  holding the panel title and the close, minimize, and theater actions.
- **Edge handles** — appear on hover outside the four edges; used to reposition.
- **Resize handles** — appear on hover at the corners; drag to resize from the
  center.
- **Display bar** — repositions a whole group of windows together.

So: draw no title bar, close button, or window border. There is no top chrome to
leave room for, and content starts at the top edge. Avoid putting content that
matters against the bottom-center edge, where the Control Bar appears.

## Panel configurations

- **Single** — one panel, positioned freely. Moved by grabbing any edge or the
  Control Bar, resized from a corner.
- **Hinged** — two or three panels joined at their edges and moved as a group.
- **Theater** — one panel presented for focused viewing with the surrounding
  environment darkened. Entered from the Control Bar.

Theater matches the original panel size, so a layout that works at your panel's
size works there too. The difference is attention rather than dimensions:
surroundings dim, so a theater-appropriate view leans on primary content and
de-emphasizes chrome.
