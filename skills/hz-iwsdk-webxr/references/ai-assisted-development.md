# AI-Assisted Development

This reference covers practical workflows for developing IWSDK applications with a
coding agent, remote backend, or other AI-assisted tooling.

## Contents

- [Why IWSDK Fits Agent Workflows](#why-iwsdk-fits-agent-workflows)
- [Recommended Closed Loop](#recommended-closed-loop)
- [IWSDK MCP Readiness](#iwsdk-mcp-readiness)
- [Quest Browser Testing Notes](#quest-browser-testing-notes)
- [Host Agent and Thin Client Split](#host-agent-and-thin-client-split)
- [Docs-first Verification](#docs-first-verification)

## Why IWSDK Fits Agent Workflows

IWSDK has a tight web-native loop:

- source edits are local text changes
- the dev server reloads quickly
- Quest Browser can load the preview URL directly
- desktop emulation is available through IWER

That makes it much easier to run a closed loop of edit, reload, observe, and fix
than in APK-first workflows.

## Recommended Closed Loop

For feature work or debugging:

1. Verify the current Meta docs before depending on an API or behavior
2. Edit the source files
3. Run or restart the Vite dev server
4. Reload the app in IWER or Quest Browser
5. Inspect console logs and runtime behavior
6. Capture screenshots or other observations if needed
7. Iterate until the behavior matches the goal

This pattern is often more reliable than trying to reason entirely from source
code and memory.

## IWSDK MCP Readiness

This sequence matches the `iwsdk-runtime` MCP server in current IWSDK releases. Run it
before the first `xr_*`, `browser_*`, `scene_*`, `ui_*`, or `ecs_*` tool call.

1. Start the managed workspace with `npx iwsdk dev up` or the project's
   `npm run dev`. Do not pass `--no-open`: with no managed browser, every
   `iwsdk-runtime` tool call fails. Keep the `--ai-mode` the developer chose.
   Reuse an existing managed session; ask before interrupting the developer's
   foreground session.
2. Run `npx iwsdk dev status`. Wait until both `state.browserCommandReady` and
   `state.session.browser.commandReady` are `true`. A reachable dev server
   alone is not readiness. Use the **startup wait** until the session first
   reports both fields true after its launch or restart, including a reused
   session that is still starting. Check every 10 seconds until ready or an
   explicit launch failure. On an explicit launch failure or if still pending
   after three minutes, report status and `npx iwsdk dev logs --tail 100` and
   stop; do not restart a slow cold launch. If prior
   readiness is unknown, use this startup wait. ECS and runtime-scene tools
   additionally require the IWSDK runtime
   bridge; check runtime-readiness diagnostics in `scene_get_state` first.
3. Read the installed schema before calling a tool for the first time:
   `npx iwsdk mcp inspect --tool <name>`, or the schema your MCP client lists.
   Do not reuse remembered arguments; `browser_screenshot` has no `target`.
4. For scene authoring, call `scene_get_capabilities({full: true})` first.
   Read validation, dirty, conflict, and runtime-readiness diagnostics from
   `scene_get_state`, not from screenshot pixels. Call `scene_render_file`
   for each changed module and the composed root, fix every diagnostic, then
   call `scene_flatten_file` once and `scene_open` only on the flattened path.
5. For pose and input tools such as `xr_look_at`, `xr_select`, and
   `xr_set_transform`, call `xr_get_session_status` first. Call
   `xr_accept_session` only when a session is offered and not active, then
   set the session's input mode with `xr_set_input_mode` (`controller` or
   `hand`). Call `xr_set_connected` with `connected: true` for each input
   device the interaction needs. For `xr_look_at`, locate the live target with
   `scene_get_runtime_hierarchy`, then get its XR-relative position with
   `scene_get_object_transform`; use that position for a connected controller
   or hand.
6. After a session restart, repeat the startup wait in step 2. After
   `browser_reload_page`, use the applicable readiness wait below. A routine
   reload is not an error episode and does not consume a recovery allowance.
   Pass `expectedTab` only
   when current state has returned an identity for the current tab; do not
   infer one or carry an old identity across a reload.

### Recovering From Tool Errors

An error opens an episode for the blocked operation, including an unmet
runtime precondition. Errors from any tool call while the episode is open
belong to it, whatever their class; switching calls grants no new allowance.
The episode ends when the original call succeeds or you stop and report.
A successful readiness probe does not end it. Stopping ends the workflow
until the user directs continuation. A later status change, including a
restart or reload you started finishing, does not permit automatic resumption.

Each episode allows **one argument fix and one state-changing recovery**.
The recovery includes a session restart, an error-driven reload, a config or
XR-offer edit with its required reload/restart, adapter sync, or an application
code fix with its reload. A routine step 6 reload outside an episode and
schema inspection consume neither allowance. After each corrective action,
retry the original call once when ready. After a failed retry, use an unused
step only when the error table prescribes it for the reported cause;
otherwise stop and report.

For read-only polling, use the **startup wait** from step 2 while a session
has not yet reported both readiness fields true since launch, including a
reused session and any session restart. Use the **reload wait** for readiness
in a previously command-ready session, including a page reload: at most
three rounds, 10 seconds apart, reading `npx iwsdk dev status` and, when
needed, `scene_get_state`. If prior readiness is unknown, use the startup
wait. Reloads and restarts reset the applicable wait, not either allowance.
If the reload wait fails or expires, report status and
`npx iwsdk dev logs --tail 100` and stop, including after a routine reload.

When resolving a readiness or connection error, a wait or status probe that
establishes readiness permits one retry without spending either allowance;
this is allowed at most once per episode. A wait following a corrective
action permits that action's single retry, not an additional retry.

Ask before restarting the developer's foreground session or changing the
app's intended XR entry behavior. If the error table offers no applicable
step for the reported cause, the developer declines a prescribed restart or
XR-entry change, recovery or its readiness wait fails, or no unused applicable
step remains after a failed retry, stop and report status and
`npx iwsdk dev logs --tail 100`.

| Tool error | Next step |
| --- | --- |
| No running IWSDK runtime, or browser not ready | If status says the browser was not launched, restart the session without `--no-open`. Otherwise use the applicable wait for both readiness fields and read `npx iwsdk dev logs --tail 100`. |
| Scene Editor still starting | Poll `scene_get_state` within the applicable wait before any other `scene_*` call. If it is still starting, stop and report status and logs. |
| Runtime bridge not ready | Poll runtime-readiness diagnostics in `scene_get_state` within the applicable wait. Hold `ecs_*` and runtime-scene calls until ready; otherwise report the diagnostics and dev logs. |
| Render stats report `available: false` | Record that measurement evidence is unavailable and continue. Do not treat it as zero work or infer that the ECS runtime bridge is unavailable. |
| No session has been offered | Confirm the intended XR entry behavior with the developer. If an offer change is authorized, set `world.xr.offer` (`"once"` or `"always"`) in `iwsdk.config.json` and restart in the same mode. For a project without a manifest, change `xr.offer` in `World.create` options and reload. Wait for readiness, then check `xr_get_session_status` once. |
| Connection lost | Check status. If the browser is no longer command-ready, restart the session in the same mode and wait for readiness. If it is still command-ready, use this episode's one retry after a status probe; if already used, stop and report. |
| `runtime_error` | Capture `browser_get_console_logs` when the browser is command-ready and `npx iwsdk dev logs --tail 100`. The identified application fix and its reload together consume this episode's one recovery. Wait for readiness and retry the original call once; another `runtime_error` requires stopping and reporting. If the logs show the call's arguments caused the error, treat it as Invalid input. If they identify no application-code cause, do not edit source; stop and report the console logs and dev logs. |
| Invalid input | Run `npx iwsdk mcp inspect --tool <name>`, fix the arguments to match the schema, and retry once. |
| IWSDK tools missing from the MCP client | Run `npx iwsdk adapter status`, then `npx iwsdk adapter sync` if the entry is missing or stale. If tools still do not appear, ask the developer to restart the AI tool; this is needed only when it does not reload project-local MCP configuration automatically. |

## Quest Browser Testing Notes

Real-device WebXR testing usually needs:

- an HTTPS dev server or tunnel
- a URL the device can reach from the local network or public internet
- acceptance of any local-development certificate warnings if applicable

If the page loads but `Enter VR` does not work, check secure-origin and network
reachability first.

## Host Agent and Thin Client Split

If you add a native Meta VR shell app around an IWSDK workflow, keep the split clean:

- **Meta VR shell or browser surface**: preview, prompt input, transcript review,
  status, diff approval
- **Host-side coding agent**: repository access, patching, build/test commands,
  documentation lookup, metavr calls, and any runtime inspection bridge

This keeps the on-device app simple and avoids duplicating the host development
environment inside the on-device app.

## Docs-first Verification

For Quest Browser, IWSDK, and Horizon OS details, prefer Meta docs over generic
web search.

A good workflow is:

```bash
metavr docs search "iwsdk plane detection"
metavr docs fetch https://developers.meta.com/horizon/documentation/...
```

Use this before implementing:

- platform-specific XR features
- build and deploy assumptions
- browser capabilities
- policy-sensitive behavior

If you wrap this in an MCP tool, prefer a verify-first tool description and return
citations, canonical URLs, and timestamps. This helps the agent treat the result as
the current source of truth instead of optional background reading.
