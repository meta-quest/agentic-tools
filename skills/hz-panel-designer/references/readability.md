# Readability

Text sizing is the most common design failure in 2D Horizon OS apps, and the
easiest to prevent. Panels are read at arm's length through VR optics, so
the floor is higher than a design tool suggests.

- [The floor and the target](#the-floor-and-the-target)
- [Why text in VR is different](#why-text-in-vr-is-different)
- [A working type scale](#a-working-type-scale)
- [Weight](#weight)
- [Typeface](#typeface)
- [Line length and density](#line-length-and-density)
- [Text scaling](#text-scaling)

## The floor and the target

| | Size |
|---|---|
| Minimum for legibility | **14sp** |
| Comfortable reading | **18sp or larger** |

Sizes are in Android `sp`; on web and PWA panels use the same values in CSS `px`.

Both are graded **Requirement** for publishing on Horizon OS, and they do
different jobs: 14sp is the floor for text a user *can* read — a label, a count,
a timestamp — while 18sp is the target for text a user *will* read. The exact
size varies with the font; a small x-height needs more.

## Why text in VR is different

VR optics resolve fine detail imperfectly. Thin strokes lose contrast,
tight letterspacing fills in, and low-contrast greys that look subtle on a
monitor disappear.

A bigger panel does not fix it — users can scale down too, so the floor has to
hold at the minimum size. **Validate type on device, not in a desktop preview**,
which systematically overestimates legibility.

## A working type scale

Use a small number of steps applied consistently. A representative scale, drawn
from the Meta Horizon OS UI Set:

| Role | Size / line height | Weight |
|---|---|---|
| Headline 1 | 32 / 36sp | Bold, or Light at this size |
| Headline 2 | 24 / 28sp | Bold, or Light at this size |
| Headline 3 | 20 / 24sp | Bold, or Light at this size |
| Body 1 | 14 / 20sp | Regular, Bold for emphasis |

The UI Set also ships a Body 2 at 11sp. That is below the floor, so do not use
it for text — step up to Body 1.

Body 1 sits *at* the floor, not at the reading target. For a screen whose
purpose is reading, step up to 18sp or more.

Pick a role by what the text *is*, not by the size you want, which is what keeps
hierarchy consistent as the panel resizes.

## Weight

Heavier weights read more reliably through VR optics.

- **Use** Black, Bold, Medium, and Regular.
- **Avoid** Light and Thin. If a design calls for one, increase the size.
- **Never use italics.** They do not render well in immersive contexts.

Weight is also the cheapest hierarchy: a Bold 14sp label and a Regular 14sp
value read as clearly distinct without adding a size.

## Typeface

Choose a sans-serif with a **high x-height** and **large counters** — the open
interior spaces in letters like `a`, `e`, and `o`. Both keep a face legible at
small sizes and through the optics.

**Inter** is the recommended choice and gives a native look. Any face with the
same characteristics is acceptable.

## Line length and density

- **Cap the measure.** Let margins absorb extra width at 1600dp rather than
  stretching a text column.
- **Give lines room.** The scale above runs a line height around 1.35–1.45×;
  tighter leading closes up through the optics.
- **Do not shrink type to fit a small panel.** At 320dp wide the answer is fewer
  elements and a single column. The floor does not move.

## Text scaling

Set text in **`sp`, not `dp`**, so it honors the system text size setting.

Test at both the minimum and maximum system text sizes. Common failures are
truncated labels, clipped buttons, and two-line text in a single-line container.
