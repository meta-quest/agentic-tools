# Uploading to the Meta Horizon Store (ovr-platform-util)

Use Meta's `ovr-platform-util`. The same command works for 2D and WebXR builds.
`metavr store dist upload` can also push an APK to a release channel with your
`metavr auth login` session, but it has no `--age-group` option.

## Get the tool

The user downloads `ovr-platform-util` for their platform from Meta's developer site and
confirms it runs. Don't fetch and run it on their behalf: it receives the app secret. Once
it's in the project directory, check it:

```bash
./ovr-platform-util version
```

## Authentication

Auth is either:

- the app's **App Secret** — Dashboard → app → **API tab**, passed as
  `--app-secret`, or
- a **user token** — Dashboard → Account → Generate token, passed as `--token`.

Ask the user for the secret/token; never invent it.

## Upload

```bash
./ovr-platform-util upload-quest-build \
  --app-id <HORIZON_APP_ID> --app-secret <SECRET> \
  --apk app-release-signed.apk \
  --channel ALPHA --age-group MIXED_AGES \
  --notes "…" --disable-progress-bar
```

Required flags: `--app-id`, `--apk`, `--channel`, `--age-group`
(`TEENS_AND_ADULTS | MIXED_AGES | CHILDREN`), and one of `--app-secret` / `--token`.

Channels: `ALPHA` / `BETA` / `RC` for testing, `STORE` for production. A successful
upload prints a **Build ID** plus a `…/test-results/` URL.

## Likely first-time blocker: Developer Distribution Agreement

The first upload often fails with:

> must first agree to our Developer Distribution Agreement

An **org admin** must sign it once at:

```
https://developers.meta.com/horizon/manage/organizations/<ORG_ID>/legal-documents/
```

This is a legal action only the user can do — PAUSE, ask the user to sign, then
retry the same command. (A "Quest 1 unsupported" warning during upload is harmless.)
