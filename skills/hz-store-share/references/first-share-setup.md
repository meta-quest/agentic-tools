# First share: account and team setup

Sharing a build needs, in this order: a Meta account with a Horizon profile, a registered and
verified Meta VR developer account, a developer team (not a personal team), and the Developer
Distribution Agreement (DDA) signed for that team. Every step happens in a browser and some are legal
agreements, so **the user does them, not the agent**. Your job is to say which step is missing and
hand over the right page.

## The steps

| Step | Where | How you know it's missing |
|---|---|---|
| Horizon profile | https://quest.meta.com/profile_setup/nux/ (skips ahead if one exists) | `NO_HORIZON_PROFILE` |
| Register and verify as a developer | https://developers.meta.com/vr/ | `metavr auth login` is denied |
| A developer team | The quick setup page, https://developers.meta.com/vr/manage/onboarding/share/ (the `NO_DEVELOPER_TEAM` error links it) | `NO_DEVELOPER_TEAM` when there's no team other than a personal one, even if you passed the personal team's ID; `DEFAULT_ORG_UNSUPPORTED` when you passed a personal team and another team exists |
| DDA for that team | The team's Legal Documents page (the `DDA_UNSIGNED` error links it) | `DDA_UNSIGNED` |
| Sign in to metavr | `metavr auth login`, run by the user | `NOT_AUTHENTICATED` |

Then share. Store business and identity verification are **not** needed to share a build; they gate
Store submission only.

## Signing in

`metavr auth login` prints a URL and a code, then waits until the user finishes signing in in a
browser. Ask the user to run it in their own terminal: an agent's command timeout can cut it off.

metavr signs in only Meta VR developer accounts: the account must be verified (two-factor
authentication or a verified payment method are the usual ways) and belong to a developer team.
metavr 1.10 and later say so when sign-in is denied; older builds show a generic denial. Either way,
the fix is to register and verify at https://developers.meta.com/vr/ and sign in again.

## Teams

- A **personal team**, which some accounts have (for example one created through Horizon Worlds),
  can't hold the app. Sharing needs a developer team; the team owns the app and decides who can
  manage it.
- For an account with no developer team, use the quick setup page rather than the dashboard's
  create-team page, which sends such accounts into the full onboarding first.
- The quick setup page that `NO_DEVELOPER_TEAM` opens creates a team and records the developer terms,
  but not the DDA: expect a `DDA_UNSIGNED` on the next run, then sign it and run once more.
- Verify the account **before** creating a team. An unverified account can fill in the team form and
  be refused at the end.
- Right after creating a team, the CLI can report `ORGANIZATION_UNAVAILABLE` for about a minute.
  Wait and retry.

## Finding which step is missing

- **metavr 1.9 and later:** `metavr store share orgs --json` lists every team with `usable` and,
  for each unusable one, every reason with the page that fixes it:

  ```json
  {"schema_version": 1, "command": "orgs", "organizations": [
    {"id": "<TEAM_ID>", "name": "Playtest Team", "usable": true, "unusable_reasons": [], "is_test": false},
    {"id": "<PERSONAL_ID>", "name": "Personal Team", "usable": false, "is_test": false,
     "unusable_reasons": [
       {"code": "DEFAULT_ORG_UNSUPPORTED", "action_url": "https://developers.meta.com/vr/manage/organizations/create/"},
       {"code": "DDA_UNSIGNED", "action_url": "https://developers.meta.com/vr/manage/organizations/<PERSONAL_ID>/legal-documents/"}]}]}
  ```

  An upload stops at a team's first reason, so that's the code it would fail with. `usable` doesn't
  check the user's role in the team: a usable team can still refuse to create an app
  (`APP_CREATION_NOT_ALLOWED`). Offer the usable teams and let the user choose; never pick one
  yourself.
- **Every version:** run the share. It stops at the first missing step with the code and an
  `action_url`, and with table output it opens the page for a missing profile, team or DDA. These
  checks run before anything is created, so a run that stops here leaves nothing behind.
