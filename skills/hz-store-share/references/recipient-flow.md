# What testers do with the link

A tester has two steps, and the first one looks like the end: someone who joins and stops there sees
nothing until a background sync, and may never notice the app arrive. Send these steps with the link.

- [The steps to send](#the-steps-to-send)
- [Who can join](#who-can-join)
- [When the app doesn't arrive](#when-the-app-doesnt-arrive)
- [Updates and taking access back](#updates-and-taking-access-back)

## The steps to send

1. **Join.** Open the link in a browser, sign in with the **same Meta account** the Meta VR device
   uses, and select the join button.
2. **Install.** After joining, select **Install on headset** on the same page and choose the device.
   The device installs the app the next time it's on and connected to Wi-Fi.

The app then appears in the device's Library like any other app. Only devices signed in to the
tester's own account are offered; a borrowed or shared device signed in to someone else won't show.

## Who can join

The page checks these when the tester opens it, and the CLI can't change them:

| Tester sees | Cause | Fix |
|---|---|---|
| The link has expired | The channel has no build, or its last upload is more than 90 days old | Share a new build (`store share <APK> --app-id <id>`); the same link works again |
| The link is invalid | It was rotated, or it was copied incompletely | Send the current link from `store share url --app-id <id>` |
| The channel is full | 200 people have joined (2,500 for apps approved for the Store; test users don't count) | Nothing from the CLI; remove inactive members on the `manage_url` page |
| Asked to confirm an email address | The tester's Meta account email isn't confirmed | The tester confirms it, then uses the link again |
| Not eligible | The tester is under 18, or in a region whose content-rating rules the app doesn't meet (South Korea) | Nothing from the CLI |
| Asked to sign in | Joining needs a Meta account | Sign in, then use the link again |

A tester who reports "the link doesn't work" almost always hits one of these. **Rotating the link
fixes none of them**: read the link with `store share url` and check the app's latest build with
`store dist channels --app-id <id>` first.

## When the app doesn't arrive

- **Joined, but never selected Install on headset.** Joining alone adds the app to the tester's
  Library, where they can install it, after the device's next background sync (30 minutes or more).
  Install on headset installs it directly.
- **Selected Install, nothing happened.** The device picks up the install the next time it's awake
  on Wi-Fi with enough battery; a phone hotspot or a low battery can delay it. A queued install
  expires after a week. Don't promise a time window.
- **Still nothing.** Restarting the device makes it refresh its app list.
- **The device isn't offered, or the install fails.** The server holds back a build when the
  device's Horizon OS is older than the build needs, when the build doesn't match the device, when
  the app needs a parent app that isn't installed, or when a policy blocks the app or the account.
- **The build is still in its security scan.** Right after an upload, the build can take up to an
  hour to become installable.

## Updates and taking access back

Everyone who joined gets each new build as an update: share the next build with the same `--app-id`
and the link doesn't change. A tester in several channels of the same app gets the highest
`versionCode` among them.

Nothing takes a build back from someone who already joined:

- **Rotating the link** (`store share rotate-link`) stops new joins only.
- **Removing a member** on the `manage_url` page doesn't uninstall the app or revoke it.

So treat sending the link as giving the build away. If a link leaks, tell the user: rotating it
(with their go-ahead) stops further joins, and the testers who still need it get the new link.
