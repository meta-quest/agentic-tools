# Preparing the APK

Check these before sharing: each one otherwise costs a full upload to discover, and a first share
that the server rejects still leaves a new, empty app behind. metavr 1.10 and later catch only a
missing v2 signature and an `.aab` before creating anything.

## An APK, not an App Bundle

`store share` takes an `.apk`. Gradle's `assembleRelease` or `assembleDebug` tasks produce one; a
`bundleRelease` `.aab` is refused (`APK_INVALID` on 1.10 and later). To turn a bundle into one APK:

```bash
bundletool build-apks --bundle=app.aab --output=app.apks --mode=universal \
  --ks=<keystore> --ks-key-alias=<alias>
unzip -p app.apks universal.apk > app-universal.apk
```

Both 2D Android apps and immersive apps can be shared. If the app has native code, include
`arm64-v8a` libraries: Meta VR devices run 64-bit ARM. Only the APK is uploaded: an app that needs
an OBB or other asset files has to use `metavr store dist upload` instead.

## Signed with APK Signature Scheme v2

Every upload needs a v2 signature. A v1-only or v3-only APK is refused (`APK_UNSIGNED` on 1.10 and
later, a server rejection before that); a v3 signature alongside v2 is fine. `apksigner` signs with
v2 by default, and Gradle's signing configs do too. Check:

```bash
apksigner verify -v --print-certs app.apk
# Verified using v2 scheme (APK Signature Scheme v2): true
```

A build signed with the Android debug key is accepted.

## The same key for every build

The server refuses a build whose signing certificate differs from the app's previous build, and
devices won't install an update signed with another key. The Android debug key is different on every
machine (`~/.android/debug.keystore`), so a build from another computer or a fresh CI runner fails
for an app first shared from a laptop. Pick one keystore before the first share and use it for every
build of that app.

## A higher `versionCode` every time

The server refuses a `versionCode` the app already has. A lower one uploads, but testers who already
have a higher one never get it: devices install the highest `versionCode` they're offered. So raise
it for every share. Check it:

```bash
aapt2 dump badging app.apk | grep -o "versionCode='[0-9]*'"
```

## The package name

- The first app to upload a build with a package name owns it on the platform, and an app can't
  switch to another package after its first build. Choose the team and app before the first share.
- A failed create, or an APK refused before upload, doesn't claim the name: retry with the same APK.
- Names starting `com.oculus.`, `com.facebook.`, `com.meta.` or `com.android.`, and placeholders such
  as `com.YourCompany.`, are refused. Throwaway test apps need their own package names.

## Manifest and scan

- `android:debuggable="true"` is a warning on a shared link, not a rejection. It's refused on public
  Store channels.
- Every build gets a server-side security scan, which can take up to an hour; the build installs
  only after it passes. A critical finding blocks the build everywhere until a fixed build is
  uploaded.
- With an uploader that reports details, other manifest problems come back in `error.details` on
  `PREVALIDATION_FAILED`. With the published uploader they arrive as `UPLOAD_TOOL_TERMINATED`, with
  the server's reason in the `Uploader:` lines on stderr.
