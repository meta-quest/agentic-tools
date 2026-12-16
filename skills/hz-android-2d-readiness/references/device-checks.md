# Device Checks

- [Setup](#setup)
- [Install and Cold Start](#install-and-cold-start)
- [Panel Size and Resize](#panel-size-and-resize)
- [Back Navigation](#back-navigation)
- [Offline Launch](#offline-launch)
- [Language](#language)
- [Input Passes](#input-passes)
- [Submission Checklist Items](#submission-checklist-items)

## Setup

```bash
metavr device list          # with more than one (a device and the simulator), pass -d <serial> to every metavr command
metavr device os            # record OS version and build for the report
metavr device health-check
```

Clear the crash buffer once before the first step with `metavr adb logcat -b crash --clear`, so crashes from earlier runs or installs can't count. Take screenshots with `metavr capture screenshot -o <name>.png`, then read each image. Check the crash buffer after every step with `metavr adb logcat -b crash -n 200`, and count a crash only if it names the package and happened after that step started.

## Install and Cold Start

```bash
metavr app install app.apk
metavr app launch <package> --cold-start --measure-launch-time --verify
metavr capture screenshot -o launch.png
```

| Result | Severity | Requirement |
|---|---|---|
| `--verify` fails, or the crash buffer shows the package | Blocker | VRC.Quest.Functional.1 |
| Over 4,000 ms and the screenshot shows no content or loading indicator | Major | VRC.Quest.Performance.3 (Recommended for 2D) |
| Content doesn't fill the panel, is clipped, or shows phone-only UI | Major | 2D design |

`--measure-launch-time` stops when the window is focused, not when content appears. If the window is focused but blank, take a second screenshot a few seconds later before judging.

## Panel Size and Resize

Read the app's size in dp: in `metavr adb shell dumpsys activity activities`, find the ActivityRecord for the package and read `w<width>dp h<height>dp` from its last reported configuration.

At launch expect 1024x640dp for an app that declares a landscape orientation, 400x640dp otherwise (Major: narrow panel), or the app's declared `<layout>` default. On Meta VR Glasses, an app that declares 1024x640dp reads 800x500dp. The system doesn't detect whether an app adapts: every app's window opens with fewer dp on Meta VR Glasses and at larger Display sizes, never below its declared `<layout>` minimum, and an app can't opt out.

Ask the developer to drag a panel corner to the smallest size, then back to about 1024x640dp, then to the largest. After each resize:

1. Read the size again and take a screenshot.
2. Check that nothing is clipped, overlapping, or unreachable.
3. Check that state survived: scroll position, selection, form input, and playback position.

| Result | Severity |
|---|---|
| The panel scaled like a zoom and the reported size didn't change | Major (`resizeableActivity="false"`) |
| A core control is unreachable at a size the user can reach | Blocker |
| Clipping or overlap at some sizes | Major |
| The app reloaded or lost state | Major |
| The developer couldn't resize | Not evaluated: "resize not exercised" |

**For Meta VR Glasses on a Meta Quest device**, run `metavr device fov-sim enable`, check that the panel still fits and stays usable, then `metavr device fov-sim disable`. This simulates the field of view only, not gaze; run the Look and Pinch checks below in Meta Spatial Simulator.

## Back Navigation

Reaching a second-level screen is app-specific, so ask the developer to open one first. Then run `metavr input key back` and take a screenshot: the app should go back one level. If the developer can't do this, report Back as Not evaluated; a back press from the launch screen proves nothing.

Then check that the screens where back matters have an on-screen back control. Hands have no Back gesture, so a missing control strands hands-only users: Major (Blocker if they can't leave a core flow).

## Offline Launch

This changes device state: ask first. Run it only over USB adb. If `metavr adb devices` shows an `IP:port` serial, skip it with Not evaluated, because turning Wi-Fi off would cut the connection.

```bash
metavr app stop <package>
metavr adb shell svc wifi disable
metavr app launch <package> --verify
metavr capture screenshot -o offline.png
metavr adb shell svc wifi enable          # always, even if a step failed
metavr adb shell cmd wifi status          # confirm Wi-Fi is back
```

| Result | Severity | Requirement |
|---|---|---|
| Crash | Blocker | VRC.Quest.Functional.1 |
| Hangs, freezes, or stays unresponsive | Blocker | VRC.Quest.Functional.1 |
| Blank screen with no message, but still responsive | Major | VRC.Quest.Functional.7 (Recommended) |
| Clear message that a connection is needed, or offline content works | Pass | |

## Language

This changes device state: ask first. Skip it with N/A if the app has no translations.

```bash
metavr adb shell cmd locale get-app-locales <package>                       # prints "... are [<tags>]"; record the tags
metavr adb shell cmd locale set-app-locales <package> --locales es-ES       # a language the app supports
metavr app launch <package> --cold-start
metavr capture screenshot -o locale.png
metavr adb shell cmd locale set-app-locales <package> --locales <recorded tags>   # restore
```

Record only the tags inside the brackets. If they were empty, the app followed the system language: restore that by running `set-app-locales <package>` with no `--locales` argument. Restore even if a step failed.

If the UI stays in English for a language the app ships, report Major (VRC.Quest.Functional.13, Recommended).

## Input Passes

The controller and hand passes need the developer wearing the device. Record what the developer reports, take screenshots at key moments, and check the crash buffer after each pass.

Test Look and Pinch in Meta Spatial Simulator's Look and Pinch mode, and on a Meta VR Glasses device if you have one. To run it in the simulator:

```bash
metavr ssim download        # once, if `metavr ssim status` shows it isn't installed
metavr ssim start
metavr ssim status          # note the emulator's serial
metavr -d <serial> app install app.apk
metavr -d <serial> app launch <package>
```

Look and Pinch mode is on by default, but its toggles have no CLI. Ask the developer to open Settings (the gear at the top left), confirm Look and Pinch is on, turn on **Show Interactive Elements**, and close Settings, which hides the overlay while open. The simulator has no Google Play services and runs Android 14 (API level 34), so it can't install an app whose `minSdkVersion` is above 34; if the app fails to launch there for either reason, report the Look and Pinch pass Not evaluated with that reason. Only a crash on the device counts against VRC.Quest.Functional.1.

**Controller**
- Hover feedback appears on interactive elements
- The trigger selects; the thumbstick scrolls every scrolling list; B or Y goes back

**Hands only** (controllers put down)
- Pinch selects; pinch and drag scrolls
- Every critical flow completes, including sign-in and text entry with the system keyboard

**Look and Pinch** (Meta Spatial Simulator or a Meta VR Glasses device; required when Meta VR Glasses is targeted)
- Every interactive element shows the system highlight, and nothing static does
- No menu, tooltip, or control appears only on hover
- The highlight matches each element's shape; a card highlights as one target
- Targets are at least 48dp

A pass not run is Not evaluated, never assumed. Missing Look and Pinch evidence while Meta VR Glasses is targeted makes the verdict Incomplete at best.

## Submission Checklist Items

This skill can't evaluate these, so they don't affect the verdict. List them with their VRC IDs in the report's Submission Checklist, marked confirmed by the developer or still to check:

- Multiple entitled users on one device (VRC.Quest.Functional.12)
- No lost user data across restarts and updates (VRC.Quest.Functional.4)
- Store assets, privacy policy, ads, and content rules (Asset, Privacy, Ads, Content, and Publishing VRCs)
