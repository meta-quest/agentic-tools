---
name: hz-android-2d-readiness
license: Apache-2.0
description: "Audits an Android 2D app's Meta VR and Horizon OS readiness before Store submission against the public 2D VRCs and Look and Pinch requirements. Use when asked whether a phone, tablet, or ported Android app is ready for Meta Quest or Meta VR Glasses. For fixes, use hz-android-2d-porting."
allowed-tools: Bash(metavr:*), Bash(aapt2:*), Bash(apksigner:*), Bash(apkanalyzer:*), Bash(bundletool:*), Bash(unzip:*), Bash(grep:*)
---

# Android 2D App Readiness Audit

Decide whether an Android 2D app is ready to ship on Meta VR devices, and report every finding with its evidence, the requirement it rests on, and the fix. This skill finds and grades problems; `hz-android-2d-porting` explains how to fix them. It does not change the app's code.

## Ground Rules

- **No evidence, no pass.** A check passes only when this session produced evidence for it: command output, a screenshot you read, or a log line. Anything unobserved is **Not evaluated**, with the reason. A layout that looked right at its launch size is not a resize pass.
- **Grade against public requirements only**: the [Store requirements](https://developers.meta.com/vr/resources/publish-quest-req/) (use the 2D column), the Look and Pinch launch requirements, the 2D design requirements, and the media requirements. These pages change; re-read one with `metavr docs fetch <url>` when a verdict depends on it.
- **Ask before changing device state** (Wi-Fi, app language, clearing data, uninstalling), and restore it afterwards, including when a step fails.
- **A black screenshot of a protected video is expected.** Secure output is excluded from capture; confirm playback on the device instead.

## Inputs

Work out what you have. The audit scales to it:

| Input | Enables |
|---|---|
| APK, AAB, or split APKs | APK checks (convert an AAB or split set first; see APK Checks) |
| Source tree | Code scan (more precise than scanning the APK's classes) |
| A device in `metavr device list` | Automated device checks |
| The developer wearing the device | Back, resize, controller, and hand checks |
| Meta Spatial Simulator on the developer's desktop, or a Meta VR Glasses device | Look and Pinch checks |

For an installed app with no APK file, find it with `metavr app path <package>` and copy it with `metavr adb pull`.

Read `com.oculus.supportedDevices` from the manifest to scope the audit. If it lists `vrglasses`, or the developer targets Meta VR Glasses, the Look and Pinch launch requirements become blockers.

## Workflow

### 1. Triage the Build

Run `aapt2 dump badging <apk>` (Android SDK build-tools) on an APK; convert an AAB or split set to a universal APK first, as APK Checks describes. Stop with a single finding if the build is the wrong kind:

- **Android TV build**: `android.software.leanback` is required, or the only entry point is `LEANBACK_LAUNCHER`. Horizon OS sends pointer events, so this UI ignores every click. Blocker; ask for the phone or tablet build.
- **Immersive app**: the launcher activity has `com.oculus.intent.category.VR`. Out of scope for this skill.
- **Web app wrapper** (Trusted Web Activity): use `hz-store-pwa` instead.

Engine libraries such as `libunity.so`, `libUnreal.so`, or `libopenxr_loader.so` don't decide scope on their own. They mean the app may be a hybrid (a 2D launcher with an immersive activity) or a 2D app embedding Unity as a library, so read the activities: if the launcher is a 2D activity, audit the 2D experience and apply the hybrid rules in APK Checks.

### 2. APK Checks

Manifest, SDK levels, ABI, signing, size, permissions, and device targeting. See [APK Checks](references/apk-checks.md).

### 3. Code Scan

Google Play Services dependencies, sign-in and purchase paths, hover-only UI, custom scrolling, framework versions, and media pitfalls. See [Code Scan](references/code-scan.md).

### 4. Device Checks

Install, cold start, crash scan, launch time, panel size, offline launch, and language run automatically. Back, resize, controller, and hand passes need the developer wearing the device. Test Look and Pinch in Meta Spatial Simulator's Look and Pinch mode, and on a Meta VR Glasses device if you have one. See [Device Checks](references/device-checks.md).

### 5. Report

Grade each finding, decide the verdict, and write the report below.

## Severity

| Severity | Meaning |
|---|---|
| **Blocker** | Fails a Required 2D VRC or a Store manifest rule; fails an applicable [media requirement](https://developers.meta.com/vr/documentation/android-apps/media-requirements/) marked **Requirement**; fails a Look and Pinch launch requirement while Meta VR Glasses is targeted; or blocks a core flow (crash, can't sign in, can't reach content, dead input) |
| **Major** | Fails a Recommended VRC or requirement, or degrades a core flow (panel zooms instead of reflowing, state lost on resize, no on-screen back) |
| **Minor** | Polish: design recommendations and edge cases |

Impact can raise a severity, never lower it. A one-line fix that blocks a core flow is still a Blocker.

## Verdict

| Verdict | When |
|---|---|
| **Not ready** | Any Blocker |
| **Incomplete** | No Blocker, but a check that could produce one is Not evaluated (no device, input passes not run, resize not exercised) |
| **Ready with issues** | Only Major or Minor findings, with everything that could block evaluated |
| **Ready** | No findings, with everything that could block evaluated |

Never report Ready or Ready with issues when the device checks did not run.

Manual review items (multi-user entitlement, data persistence, Store listing, privacy, ads, and content rules) don't affect the verdict, because this skill can't evaluate them. List them in the report's Submission Checklist.

## Report Format

```markdown
# Readiness: <app> <versionName> (<versionCode>): <verdict>

Tested: <APK file and SHA-256>, <device and OS from `metavr device os`>,
targets <supportedDevices value>, <date>

## Summary
<Two to four sentences: the verdict, the blockers, and what was not evaluated.>

## Findings
| # | Severity | Area | Finding | Evidence | Requirement | Fix |
|---|---|---|---|---|---|---|
| 1 | Blocker | Input | Launcher is a Leanback UI | `aapt2` shows `android.software.leanback` required | Core flow | Ship the phone build (porting: Common Port Failures) |

## Checks
| Check | Result | Evidence |
|---|---|---|
| Cold start | Pass | 2,140 ms, no crash (`launch.png`) |
| Resize | Not evaluated | Developer did not resize the panel |

## Not Evaluated
<Each check with its reason and what would complete it.>

## Submission Checklist
<Manual review items and their VRC IDs, marked confirmed by the developer or still to check.>
```

Results are Pass, Fail, N/A (with the reason it doesn't apply), or Not evaluated (with the reason). A failed check becomes a finding graded Blocker, Major, or Minor; there is no separate warning grade. Name the `hz-android-2d-porting` reference that holds each fix. State sizes in dp and times in ms; "clipped at 320x500dp" is actionable, "layout broken" is not.

## References

- [APK Checks](references/apk-checks.md): manifest and package checks, with the rule each one enforces
- [Code Scan](references/code-scan.md): source and class patterns that predict failures on Horizon OS
- [Device Checks](references/device-checks.md): on-device procedures, restore steps, and the developer checklist
