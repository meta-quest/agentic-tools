---
name: hz-store-share
license: Apache-2.0
description: "Shares a Meta VR and Horizon OS build or APK with testers or friends through one unlisted `metavr store share` link: uploads or updates an APK, reads the link, and explains tester install. Use to set up a playtest or beta testing link, or to replace a leaked link. Not for Store release (hz-store-submit)."
allowed-tools: Bash(metavr:*)
---

# Share a build through one unlisted link

`metavr store share` uploads an APK to a release channel that accepts link invites and returns one
unlisted link. Anyone who opens the link, signs in with their Meta account and joins can install the
build on their Meta VR device. No Store submission, no review, no per-tester invite.

| Command | What it does | Safe to re-run |
|---|---|---|
| `metavr store share <APK>` | Upload the APK (creating the app on its first share) and return the link | Yes, with `--app-id` |
| `metavr store share url --app-id <id>` | Print the current link | Yes |
| `metavr store share rotate-link --app-id <id>` | Kill the current link and mint a new one | **No: destructive** |
| `metavr store share orgs` | List your teams and whether each can share (1.9 and later) | Yes |
| `metavr store dist apps --org <id>` | List a team's apps and their IDs | Yes |
| `metavr store dist channels --app-id <id>` | Show an app's channels and their latest builds | Yes |

## Step 0: version and sign-in

Run `metavr --version`. Team listing (`store share orgs`) needs 1.9 or later, and the local APK
checks that refuse a bad file before anything is created need 1.10 or later. For everything else,
act on what each JSON envelope contains, not on the version number.

Sharing needs a signed-in Meta VR developer account; check with `metavr auth status`. Sign-in prints
a URL and a code and waits until the user finishes in a browser, so ask the user to run
`metavr auth login` in their own terminal. If sign-in is denied, the account isn't a registered,
verified developer yet: [`references/first-share-setup.md`](references/first-share-setup.md).

If `store share` is reported as an unrecognized subcommand, update metavr: `metavr update` for the
standalone install, `npm update -g metavr` for npm.

## Before the first share

- **The account:** a verified developer account, a developer team, and the Developer Distribution
  Agreement signed for that team. The command names the missing step and links to the page that
  fixes it: [`references/first-share-setup.md`](references/first-share-setup.md).
- **The APK:** an `.apk` (not an `.aab`) with an APK Signature Scheme v2 signature, signed with the
  same key every time, with a `versionCode` above every build already uploaded to the app:
  [`references/preparing-the-apk.md`](references/preparing-the-apk.md).
- **Only the APK is uploaded.** An app that needs OBB or other asset files can't be shared this way;
  use `metavr store dist upload`.

The uploader (`ovr-platform-util`) installs itself on first use.

## Share a build

From a terminal, the first build of a new app:

```bash
metavr store share ./build/app-release.apk
```

It asks for the team, the app name and a confirmation, creates the app, uploads, and prints the link.

### Without a terminal: agents, CI, piped output

Prompts appear only with table output and a terminal on both stdin and stderr. `--json`,
`--format plain` or a missing terminal turn them off, so every answer must arrive as a flag:

```bash
# First share: creates the app. Give it a distinctive name.
metavr store share ./build/app-release.apk --org-id <TEAM_ID> \
  --app-name "My Game Playtest" --json

# Every share after that: the same app, the same link.
metavr store share ./build/app-release.apk --org-id <TEAM_ID> \
  --app-id <APP_ID> --json
```

- `--org-id` is required on every non-interactive run, including one with `--app-id`.
- `--app-id` can't be combined with `--app-name` or `--yes`: argument parsing refuses the pair with
  exit 2. Don't carry `--yes` from the first command into the second.
- Without `--app-name`, the app is named after the APK file (`app-release`), which a teammate's app
  may already use. Pick a name that identifies this app.

**The team.** `metavr store share orgs --json` lists each team with `usable` and every
`unusable_reasons` entry, each with the page that fixes it. `usable` doesn't check the user's role,
so a usable team can still refuse to create an app (`APP_CREATION_NOT_ALLOWED`). If the output's
`command` isn't `"orgs"`, this metavr can't list teams: ask the user. They can read team IDs from
the team pages at https://developers.meta.com/vr/manage, or from the picker that
`metavr store share <APK>` shows in their own terminal. Never pick a team yourself: the team owns
the app from then on.

**The app.** Leaving out `--app-id` always creates a new app; there's no lookup by name. Record the
`app_id` from the first run, a failed run included, and pass it on every later run. If it's lost,
`metavr store dist apps --org <TEAM_ID> --json` lists the team's apps, as does the team's app list
on the developer dashboard.

### Run it in the background

An upload takes its transfer time, plus up to 10 minutes of scan wait when the uploader supports
it. Agent harnesses cap foreground commands (Claude Code at 10 minutes), so start the command in the
background and read its output after it exits. If a run is killed anyway, it prints no result and
the uploader can keep going on its own (macOS and Linux): wait until no `ovr-platform-util` process
is left, then check `store dist channels` before running it again. More for agents and CI:
[`references/agents-and-ci.md`](references/agents-and-ci.md).

### Success

```json
{
  "schema_version": 1,
  "command": "share",
  "status": "ready",
  "app_id": "9876543210987654",
  "binary_id": "1122334455667788",
  "channel": { "id": "...", "name": "shared-link", "reused": true },
  "share_url": "https://...",
  "scan_status": "passed",
  "manage_url": "https://developers.meta.com/vr/manage/..."
}
```

- `channel.reused: true` means the app already had a link: the URL is unchanged, and everyone who
  joined gets this build as an update. `false` means this share created the link.
- `scan_status: "unknown"` with no `binary_id` is **a success**: the published uploader doesn't
  report the security scan's verdict. The build becomes installable once the scan passes, which can
  take up to an hour; don't re-upload. If testers still can't install it after that, the build's
  page on the developer dashboard shows whether the scan failed.
- `manage_url` is the page listing the members. Removing someone there takes back nothing they
  already have (see the recipient reference).

## Read or rotate the link

`metavr store share url --app-id <id> --json` prints `share_url` (with `channel_id` and
`channel_name`). It says nothing about whether a build is installable.

`metavr store share rotate-link --app-id <id> --json` invalidates the old URL and returns a new
`share_url`, with `previous_url_invalidated: true` and `existing_members_revoked: false`. People who
already joined keep the app and its updates; only the URL dies. **Confirm with the user first**: it
can't be undone, and everyone who hasn't joined yet needs the new link. Rotate only a leaked link,
never one that "doesn't work" (see the recipient reference).

## What comes back

| Stream | Contents |
|---|---|
| stdout | One JSON envelope, nothing else |
| stderr | `Error: <CODE>` on failure; `Uploader: …` lines with the uploader's warnings and errors (all of its output with `-v`); progress (JSON lines with `"type": "progress"` under `--json`) |

Exit 0 is success and 1 a failure with an envelope on stdout. Exit 2 is a refused command line and
130 an interrupted `url` or `rotate-link`; neither prints JSON. Read stdout on its own; never merge
stderr into it.

## Handling failures

Every failure has a stable `error.code` and a `status` (`failed`, `scan_pending`,
`scan_indeterminate` or `cancelled`). Act on the code; never retry blindly.

1. **`error.next_command` reads the link; it isn't a fix.** It's always
   `metavr store share url --app-id <id>`, and it shows the link exists, not that this build reached
   it. Use it after `SCAN_PENDING`, `SCAN_INDETERMINATE` and the `*_INDETERMINATE` link codes. After
   any other upload failure, fix the cause and upload again with `--app-id`.
2. **Look for `app_id` at the envelope root,** beside `status`, not inside `error`. If you passed no
   `--app-id`, it's the app this run created: fix the cause and re-run with `--app-id <id>`. If it
   arrived with `APP_NAME_CONFLICT`, it's an existing app this flow didn't create: confirm with the
   user that it's theirs before uploading into it.
3. **`APP_CREATE_INDETERMINATE` means the app was almost certainly created.** It's common: the
   server often times out right after creating the app. Never re-run under a different name, which
   makes another app. Find it with `store dist apps` (match the name), or re-run the identical
   command once and take the root `app_id` from its `APP_NAME_CONFLICT`: that's the app the timed-out
   create made, since a name already in use fails at once rather than timing out. An
   `APP_CREATE_REJECTED` or `APP_CREATE_FAILED` on that re-run means the lookup failed, not that the
   name is free: check `store dist apps` and ask the user before trying another name.
4. **`UPLOAD_TOOL_TERMINATED`: find out whether the build landed before anything else.** The
   uploader exited without a result metavr could read. With the published uploader, every uploader
   failure arrives as this code, server rejections and network drops included, and some older metavr
   builds report even a landed upload this way. The build landed if the envelope has a root
   `binary_id`, or if `metavr store dist channels --app-id <id> --json` shows your `versionCode` as
   the `shared-link` channel's latest build. Then read the link with `store share url` and don't
   re-upload. Otherwise fix what the `Uploader:` lines on stderr report (re-run with `-v` to see all
   of the uploader's output) and upload again with `--app-id`.
5. **Never repeat a rotation.** After `LINK_ROTATION_INDETERMINATE` or
   `ROTATION_COMMITTED_URL_UNAVAILABLE`, read the link with `store share url`.
6. **`SCAN_PENDING` and `SCAN_INDETERMINATE` already have a live link.** Don't re-upload; the
   `action_url` opens the build's results page.

Every code, what it means and what to do:
[`references/error-codes.md`](references/error-codes.md).

## Tell the testers what to do

A tester who joins and stops there sees nothing until a background sync, and may never notice the
app. Send the steps and the limits in [`references/recipient-flow.md`](references/recipient-flow.md)
along with the link.

## Handle the link as a secret

The URL is a bearer link: whoever has it can join, with no approval step. Send it privately. Never
paste it into a commit, an issue, a pull request, CI logs, a wiki or any other durable, widely
readable place. If it leaks, tell the user and offer to rotate it.

## Not this skill

- **A public Store release** (submission, review, store assets): use `hz-store-submit`.
- **Named release channels, per-tester email invites, or OBB files:** `metavr store dist` and the
  developer dashboard. `store share` manages exactly one link per app.
- **Installing on your own connected device:** `metavr app install ./app.apk`.
