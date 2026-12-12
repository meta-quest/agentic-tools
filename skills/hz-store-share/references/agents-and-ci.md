# Sharing from an agent or CI

How to run `metavr store share` unattended and read its result reliably.

## The command

```bash
metavr store share <APK> --org-id <TEAM_ID> --app-id <APP_ID> --json
```

`--json` makes the run non-interactive, so every answer comes from flags: `--org-id` always, and
`--app-id` for every share after the app's first. Leave out `--app-id` (and pass `--app-name`) only
for the very first share, which creates the app.

## Running it

- **Run it in the background.** An upload takes its transfer time, plus up to 10 minutes of scan
  wait when the uploader supports it. Agent harnesses cap foreground commands (Claude Code at 10
  minutes), so start it in the background and wait for the process to exit.
- **A killed run leaves work behind.** A harness timeout, SIGTERM or SIGKILL prints no result, can
  leave the app created, and on macOS and Linux leaves the uploader running on its own. Wait until no
  `ovr-platform-util` process is left before checking what landed or running the share again.
- **Read stdout only after exit.** It carries exactly one JSON envelope. stderr isn't JSON: it
  carries `Error: <CODE>` on failure, `Uploader: …` lines with the uploader's warnings and errors,
  and progress lines, which under `--json` look like
  `{"schema_version":1,"type":"progress","bytes_transferred":...,"total_bytes":...,"percent":...}`.
- **Branch on the exit code first.** 0: success. 1: failure, with the envelope on stdout. 2: the
  command line was refused (a bad or conflicting flag, or an unrecognized subcommand). 130: an
  interrupted `url` or `rotate-link`. Neither 2 nor 130 prints JSON.
- **Interrupt with Ctrl-C (SIGINT) only.** During app creation the command lets the create finish,
  then reports `CANCELLED` with the new app's `app_id` at the root: keep it. During the upload it
  stops the uploader.
- **One share per app at a time.** Two concurrent uploads of the same build race, and one fails.

## Keep the IDs, not the link

- Save the team and app IDs where later runs find them, such as the project's config or CI
  variables, with the user's agreement. They aren't secret.
- Never write `share_url` to the repository, an issue, a pull request or a CI log. It's a bearer
  link: anyone holding it can join. In CI, capture stdout into a file or variable instead of letting
  it print, and mask the link like a secret.
- If the app ID is lost: `metavr store dist apps --org <TEAM_ID> --json`, or the team's app list on
  the developer dashboard.

## Confirm what happened

- The app's builds: `metavr store dist channels --app-id <APP_ID> --json` lists each channel with its
  latest builds (`id`, `version`, `version_code`). The `shared-link` channel's newest `version_code`
  shows whether an upload landed.
- The link: `metavr store share url --app-id <APP_ID> --json`.

Use these before uploading again after any run whose outcome is unclear: an interrupted run, a
timeout, or `UPLOAD_TOOL_TERMINATED` on any version.

## In CI

- The runner must be signed in with `metavr auth login`, which is an interactive browser sign-in;
  metavr has no separate CI credential for sharing. A machine a developer signs in to works; an
  ephemeral runner usually doesn't.
- Raise `versionCode` on every build, for example from the CI build number.
- Sign every build with the same keystore, stored as a CI secret. A runner's own debug key differs
  from the one the app was first shared with, and the server refuses the build.
- Treat exit 1 as a failure to report, not to retry blindly: look up the code in
  [`error-codes.md`](error-codes.md). `NETWORK_ERROR` and `UPLOAD_FAILED` are the only ones worth an
  automatic retry, adding `--app-id <root app_id>` if the failed run created the app.
