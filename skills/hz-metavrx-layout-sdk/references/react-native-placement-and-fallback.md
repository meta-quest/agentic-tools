# Placement & fallback (React Native) — when the scene is out of room

Placement is asynchronous and the platform caps how many child windows can be
placed at once; beyond that it rejects the placement. This page covers contention,
preemption, and the capacity cap (which is never terminal).

This is a compatibility SDK because the same component tree works whether or not
the platform can create child windows. A promotable child becomes a platform
window when placement is available. Off-platform, the native placement layer is
not invoked and every `<SpatialWindow>` applies its configured React Native
fallback: render children inline (the default), or unmount them with `fallback="drop"`.

## Window promotion — whether the window competes for a slot

- **`true`** (default) — the window enters the native promotion-slot registry,
  competes for a slot, and is promoted into its own spatial window once one is
  free. While it holds no slot it uses its configured fallback.
- **`false`** — the window never competes and emits no placement events. It uses
  its configured fallback: inline content or no mounted content with `drop`.

`promotable` may flip at runtime: `false → true` makes the window a candidate on
its next render; `true → false` demotes it back to its fallback if it holds a slot.

## Fallback strategy: inline or drop

`fallback="inline"` renders children at the call site whenever the window is not
spatial. It is the default unless you pass another fallback to `createWindowScene`
from `@metavr/layout-window-compat`. For example, pass
`createWindowScene({fallback: 'drop'})` as the `initializer` of
`<SpatialSceneProvider>` to make drop the scene default.
`fallback="drop"` unmounts children whenever the window is not spatial; effects
clean up and content returns as a fresh mount after promotion. On flat Android,
iOS, and web, a dropped window remains absent.

Set `fallback` on an individual `SpatialWindow` to override the scene default.
A dropped window stays eligible for promotion unless `promotable` is false.
Do not gate essential cross-platform UI behind `drop`.

## Priority & preemption

`priority` (a `number`, default `0`) decides who gets slots when more windows are
declared than the scene can place. Higher wins; equal priorities are
first-come-first-served; the value is truncated to `Int` natively.

Priority is opt-in: while every window is at `0` the SDK reorders nothing and
capacity stays platform-governed. Set a non-zero priority on any window and the
SDK switches to priority placement — the highest-priority windows fill the slots,
a lower-priority window that doesn't fit waits (using its fallback meanwhile) and is
promoted once it wins a slot, and a higher-priority newcomer can preempt the
lowest-priority placed window. Preemption and the capacity cap are never terminal.

Renumber by 10s (`0, 10, 20`) so future insertions don't require touching
siblings (fractional values are truncated away).

## Retrying failed promotions

Genuine promotion failures (not waits for a slot) are retried according to
`retryConfig` (`attempts`, `holdoffMs`) in `createWindowScene({retryConfig})`.
Pass the returned initializer as `<SpatialSceneProvider initializer={windowScene}>`.
Use `useSpatialWindowState` to observe placement, not retry attempts.
