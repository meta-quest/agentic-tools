# Color and contrast

A panel is an opaque surface floating in front of a real room or a virtual
environment. Its palette has to hold up against a backdrop you do not control.

- [Contrast floors](#contrast-floors)
- [Never pure black or white](#never-pure-black-or-white)
- [Support both appearance modes](#support-both-appearance-modes)
- [Designing against an unknown backdrop](#designing-against-an-unknown-backdrop)
- [Never signal with color alone](#never-signal-with-color-alone)

## Contrast floors

| Content | Minimum ratio |
|---|---|
| Regular text | **4.5:1** |
| Large text (18pt+, or 14pt+ bold) | **3:1** |
| Non-text UI elements — button fills, borders, icons carrying meaning | **3:1** |

WCAG 2.1 AA, and graded **Requirement** for publishing.

These are floors, not targets — immersive contexts may need more, so err high.
Check each appearance mode separately; the same color pair scores differently
when the surrounding context inverts.

## Never pure black or white

Pure `#FFFFFF` and `#000000` are harsh through VR optics and cause eye
strain.

| | Bound |
|---|---|
| Lightest background | no brighter than `#DADADA` |
| Darkest background | no darker than `#1A1A1A` |

Applies to text, backgrounds, and large fills alike. Default themes usually sit
at the extremes, so expect to adjust rather than accept them.

## Support both appearance modes

Horizon OS provides light and dark modes. Follow the system setting; hard-coding
one ignores the user's choice.

The second mode is not an inversion of the first:

- Dark mode wants slightly less saturated colors; light mode tolerates vivid ones.
- Brand colors need per-mode adjustment to hold contrast and visual weight.
- Re-check every contrast ratio in both modes.

## Designing against an unknown backdrop

The panel sits over the user's real room — a bright wall, or a dark room at
night, changing during a session.

- Put content on opaque surfaces. Anything near-transparent becomes unreadable
  when the backdrop shifts.
- Bright rooms wash out subtle colors; dark rooms make bright ones read as
  intense. A palette tuned for one fails in the other.
- Use a few well-separated surface levels, not many near-identical greys — fine
  distinctions that read on a monitor collapse against a busy backdrop.

## Never signal with color alone

To support color vision deficiency, any color that carries meaning needs a
second cue — an icon, a label, or a pattern. Typical failures: red and green
status dots, validation shown only by a red border, chart series separated only
by hue, selection indicated only by a tint.

Keep color meaning consistent — if a color means "interactive" in one place it
cannot mean "selected" in another — and keep the learned associations: green for
success, red for error, yellow for warning.
