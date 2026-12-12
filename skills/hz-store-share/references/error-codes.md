# `metavr store share` failure codes

Match on `error.code`; the message is prose. An app ID the command found rides at the envelope
**root** as `app_id`. `error.action_url` is the page that fixes the problem; with table output the
CLI opens it for `NO_HORIZON_PROFILE`, `NO_DEVELOPER_TEAM` and `DDA_UNSIGNED`. `error.next_command`,
when present, is always `metavr store share url --app-id <id>`: it reads the existing link and says
nothing about whether this build reached it. `error.error_types` and `error.details` repeat the
server's own reasons: show them to the user, but branch only on `code`.

- [Account](#account)
- [Team](#team)
- [App](#app)
- [APK and upload](#apk-and-upload)
- [Link](#link)
- [Contract breaks](#contract-breaks)

## Account

| Code | Meaning | Do |
|---|---|---|
| `NOT_AUTHENTICATED` | Not signed in | Ask the user to run `metavr auth login` |
| `NO_HORIZON_PROFILE` | The Meta account has no Horizon profile | The user creates one at the `action_url`, then signs in again |
| `NO_DEVELOPER_TEAM` | No team that can hold the app (none, or only the personal one) | The user completes the quick setup page at the `action_url`, then re-run |
| `DDA_UNSIGNED` | The team hasn't signed the Developer Distribution Agreement | The user signs it at the `action_url`, then re-run |
| `NOT_ENTITLED` | This account can't share | Stop and tell the user; there is no workaround |
| `NOT_AUTHORIZED` | The app doesn't exist, or the account can't manage it | Check the `--app-id` and that the user is in the owning team |
| `REAUTH_REQUIRED` | Changing the link needs identity confirmation, and no terminal could ask for it | Nothing changed. Ask the user to run the same command in a terminal and confirm their identity |
| `REAUTH_FAILED` | Identity confirmation could not finish: the code was rejected, none was entered, the account has no confirmation method, the challenge carried nothing to confirm or the server refused without one, or the server asked again after a confirmed code | Nothing changed. Ask the user to run the same command again and confirm their identity |

## Team

| Code | Meaning | Do |
|---|---|---|
| `ORG_ID_REQUIRED` | No prompt was possible and no `--org-id` was given (also with `--app-id`) | Pass `--org-id`; ask the user which team (`store share orgs --json` on 1.9+) |
| `ORG_ID_INVALID` | Not a positive decimal ID | Fix the value |
| `ORGANIZATION_UNAVAILABLE` | No such team, or the user isn't a member | Check the ID. Right after creating a team, wait a minute and retry |
| `DEFAULT_ORG_UNSUPPORTED` | That's the personal team, which can't hold the app | Use a developer team (setup: `first-share-setup.md`) |

## App

| Code | Meaning | Do |
|---|---|---|
| `APP_ID_REQUIRED` | `url` and `rotate-link` need `--app-id` | Pass it |
| `APP_ID_INVALID` | Not a positive decimal ID | Fix the value |
| `APP_NAME_INVALID` | Empty name | Pass a non-empty `--app-name` |
| `APP_CREATION_NOT_ALLOWED` | The user's role can't create apps in this team | Ask a team admin, or share into an existing app with `--app-id` |
| `APP_ORG_MISMATCH` | The app belongs to another team | Re-run with that app's team as `--org-id`, or use an app from this team |
| `APP_PLATFORM_UNSUPPORTED` | The app isn't a Meta Quest app | Share into a Meta Quest app, or let the command create one |
| `APP_NAME_CONFLICT` | The team already has an app with that name | The usual second run without `--app-id`. The root `app_id`, when present, is the app holding the name: confirm with the user it's theirs, then re-run with it. Without one (several apps share the name), use `store dist apps --org <id> --json` |
| `APP_CREATE_REJECTED` | The server refused the details, and metavr couldn't confirm which app holds the name: the lookup failed or found none | Check `store dist apps --org <id> --json` for an app with that name first; ask the user before trying another `--app-name` |
| `APP_CREATE_FAILED` | The server failed to create the app. Older builds also return this for a name already in use | Check `store dist apps --org <id> --json` before trying again |
| `APP_CREATE_INDETERMINATE` | The create timed out; the app almost certainly exists | Never retry under a new name. Find it (`store dist apps`, or on 1.9+ re-run the identical command once for `APP_NAME_CONFLICT`), then re-run with `--app-id` |
| `INTERACTION_FAILED` | A prompt couldn't complete | Re-run non-interactively with every answer as a flag |

## APK and upload

| Code | Meaning | Do |
|---|---|---|
| `APK_NOT_FOUND` | Not a readable file | Fix the path |
| `APK_INVALID` | Not an APK, e.g. an `.aab` (1.10+, before anything is created) | Build an APK (`preparing-the-apk.md`) |
| `APK_UNSIGNED` | No v2 signature: unsigned, v1-only or v3-only (1.10+, before anything is created) | Sign with `apksigner` (v2 by default), then re-run |
| `UPLOAD_TOOL_MISSING` | metavr couldn't install the uploader | Run `metavr tools install platform-utils` to see why (often a network or proxy problem) |
| `PREVALIDATION_FAILED` | The server rejected the APK before upload (uploaders that report details only) | Read `error.details`: a reused `versionCode`, a changed signing key, a package name another app owns, or a manifest problem |
| `UPLOAD_FAILED` | The transfer failed (uploaders that report details only) | Re-run, adding `--app-id <root app_id>` if this run created the app |
| `NETWORK_ERROR` | A request didn't complete, at any step | Re-run, adding `--app-id <root app_id>` if this run created the app. From `rotate-link`, nothing rotated and a re-run is safe |
| `UPLOAD_TOOL_TERMINATED` | The uploader exited without a result metavr could read. With the published uploader, every uploader failure arrives as this code | Find out whether the build landed first: see below |
| `SCAN_PENDING` | The scan hasn't finished | Don't re-upload. The link is live; the build installs once the scan passes |
| `SCAN_FAILED` | The security scan rejected the build | Fix the build and upload a new `versionCode` |
| `SCAN_INDETERMINATE` | The scan verdict couldn't be read | Don't re-upload; open the `action_url` |
| `CANCELLED` | Cancelled (Ctrl-C or a declined prompt) | Keep any root `app_id`; check what exists before re-running |

**`UPLOAD_TOOL_TERMINATED`.** Some older metavr builds report even a landed upload this way. The
build landed if the envelope has a root `binary_id`, or if
`metavr store dist channels --app-id <id> --json` shows your `versionCode` as the `shared-link`
channel's latest build: read the link with `store share url` and don't re-upload. Otherwise the
`Uploader:` lines on stderr say what failed (re-run with `-v` for all of its output); fix that, check
the APK against `preparing-the-apk.md`, and upload again with `--app-id`. `metavr tools update
platform-utils` installs the newest uploader.

`PREVALIDATION_FAILED`, `UPLOAD_FAILED` and the `SCAN_*` codes need an uploader that reports its
results; the published one doesn't, so its failures arrive as `UPLOAD_TOOL_TERMINATED`. A success with
`scan_status: "unknown"` and no `binary_id` is not a failure either: the published uploader doesn't
report the scan verdict.

## Link

| Code | Meaning | Do |
|---|---|---|
| `CHANNEL_NOT_FOUND` | The app has no share link yet | Share a build first |
| `CHANNEL_NAME_CONFLICT` | A channel named `shared-link` exists with other settings (not join-by-link) | Rename that channel on the developer dashboard, or set it to let anyone with the link join |
| `CHANNEL_URL_CAP` | The app already has its maximum of link-invite channels | Turn link invites off on an unused channel, or delete it |
| `CHANNEL_CREATE_INDETERMINATE` | The link's channel may exist | Re-run with `--app-id`: an existing channel is reused |
| `LINK_ROTATION_INDETERMINATE` | The link may have rotated | Never rotate again; read it with `store share url` |
| `ROTATION_COMMITTED_URL_UNAVAILABLE` | It rotated, but the new URL couldn't be read | The old link is dead; read the new one with `store share url` |

## Contract breaks

`UPLOAD_PROTOCOL_CHANGED` (the uploader's output changed) and `TRANSPORT_SHAPE_CHANGED` (a sharing or
identity-confirmation response changed) are metavr bugs. Don't parse around them: tell the user to update metavr
and report the error.
