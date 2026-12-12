# Pre-Submission Checklist

Quick-reference checklist for Meta Horizon Store submission. Complete all items before clicking **Submit for Review**.

## Build

- [ ] APK is release-signed (not debug-signed)
- [ ] Target SDK version 34 (34-37 for a 2D-only app; an app created before Jan 15, 2027 can also target 32 or 33); min SDK version 29-34
- [ ] Architecture: ARM64 only
- [ ] Version code is higher than any previously uploaded build
- [ ] `com.oculus.intent.category.VR` intent category declared in manifest (immersive applications)
- [ ] All required permissions declared and no disallowed permissions present
- [ ] App launches successfully on Meta VR Glasses, Quest 3, and Quest 3S

## Performance

- [ ] Immersive apps maintain at least 60 rendered fps, subject to the [VRC.Quest.Performance.1 exceptions](https://developers.meta.com/vr/resources/vrc-quest-performance-1/#exceptions). Higher rendering rates are quality targets.
- [ ] Immersive apps must use an [allowed display refresh rate](https://developers.meta.com/vr/resources/vrc-quest-performance-1/#criteria). The listed interactive rates apply to interactive apps; media apps may use 60 Hz on devices that support it.
- [ ] No thermal throttling within 5 minutes of normal use
- [ ] Load time under 15 seconds from launch to interactive content
- [ ] No crash or ANR during 15-minute play session
- [ ] No memory leaks (monitor memory over extended session)

## Store Readiness

- [ ] Reviewed every store-readiness area (packaging, functional, performance, security/permissions, assets)
- [ ] No crashes during any core user flow
- [ ] Comfort rating appropriate for the experience type
- [ ] All Meta VR-specific permissions are justified and functional

## Store Assets

- [ ] App icon: 1024 x 1024 px, PNG/JPEG
- [ ] Hero art: 2560 x 1440 px, text within inner 80% safe area
- [ ] Exactly five unique, unedited screenshots for immersive Quest apps: 2560 x 1440 px, captured from the actual app; other app types follow the Dashboard's screenshot requirements
- [ ] Trailer video (recommended): 30-60 seconds, 1080p or 1440p

## Metadata

- [ ] App name (30 chars max)
- [ ] Short description (150 chars max)
- [ ] Long description (4000 chars max)
- [ ] Category selected
- [ ] IARC content rating questionnaire completed
- [ ] Privacy policy URL provided
- [ ] Support URL or email provided
- [ ] Pricing configured (free or paid with MSRP)

## Data Use Checkup

- [ ] Request every Data Use Checkup approval the app needs on its DUC page at
      `https://developers.meta.com/horizon/manage/applications/<APP_ID>/data-use-checkup/`.
- [ ] Update the checkup before submitting if the app added a platform feature since
      its last checkup.
- [ ] Follow the current requirements in
      [Complete data use checkup](https://developers.meta.com/vr/resources/publish-data-use/).

## Final Verification

- [ ] All dashboard sections show green checkmarks
- [ ] No errors or warnings on the Submission tab
- [ ] Submitted at least 2 weeks before target launch date
