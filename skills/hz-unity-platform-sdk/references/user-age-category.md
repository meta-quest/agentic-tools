# User Age Category API

- **Unity Package**: `com.meta.xr.sdk.platform`
- **Documentation**: https://developers.meta.com/vr/documentation/unity/ps-get-age-category-api/
- **Namespace**: `Oculus.Platform`

## Overview

The User Age Category API is part of the Horizon Platform SDK. It exposes the platform's age classification of the signed-in user through **`UserAgeCategory.Get()`** (Child, Teen, Adult). Do not call `UserAgeCategory.Report`.

> For setup, initialization, and common patterns, see [common-setup.md](common-setup.md).

## Prerequisites

1. **Request the User Age Group approval in Data Use Checkup (DUC)** on your app's DUC page at `https://developers.meta.com/horizon/manage/applications/<APP_ID>/data-use-checkup/`. Without it, `UserAgeCategory.Get` fails. See [Complete data use checkup](https://developers.meta.com/vr/resources/publish-data-use/) for the review process.

## Why This Matters

| | |
|---|---|
| **COPPA/COPRA compliance** | Apps must not collect data from children under 13 without verifiable parental consent. Knowing the user's age category lets you gate features automatically. |
| **Age-appropriate content** | Tune voice chat, social features, content rating based on age. |

## API Usage

#### Get the User's Account Age Category

```csharp
public async Task<AccountAgeCategory> GetUserAgeCategory()
{
    if (!Core.IsInitialized()) return AccountAgeCategory.Unknown;

    var msg = await UserAgeCategory.Get();
    if (msg.IsError)
    {
        Debug.LogError($"UserAgeCategory.Get: {msg.GetError().Message}");
        return AccountAgeCategory.Unknown;
    }
    return msg.Data.AgeCategory;
}
```

**Return type**: `Request<UserAccountAgeCategory>`

#### Gate Features Based on Age

```csharp
public async Task ConfigureFeaturesByAge()
{
    var age = await GetUserAgeCategory();

    switch (age)
    {
        case AccountAgeCategory.Ch:
            DisableVoiceChat();
            DisableUserGeneratedContent();
            DisableTargetedAds();
            UseChildSafeContentFilter();
            break;
        case AccountAgeCategory.Tn:
            EnableVoiceChat();
            DisableUserGeneratedContent();   // or apply moderation
            EnableLimitedSocialFeatures();
            break;
        case AccountAgeCategory.Ad:
            EnableAllFeatures();
            break;
        case AccountAgeCategory.Unknown:
        default:
            // Default to most restrictive -- safer for unknown users
            UseConservativeDefaults();
            break;
    }
}
```

> **When `Unknown`, default to the most restrictive setting.** It's safer to assume "could be a minor" than to expose age-restricted features by accident.

## Complete Age Gate Manager

```csharp
using Oculus.Platform;
using Oculus.Platform.Models;
using System;
using System.Threading.Tasks;
using UnityEngine;

public class AgeGateManager : MonoBehaviour
{
    [SerializeField] private string appId = "YOUR_APP_ID";

    public AccountAgeCategory CurrentCategory { get; private set; } = AccountAgeCategory.Unknown;
    public bool IsChild => CurrentCategory == AccountAgeCategory.Ch;
    public bool IsAdult => CurrentCategory == AccountAgeCategory.Ad;

    public event Action<AccountAgeCategory> AgeCategoryDetermined;

    private bool isInitialized;

    async void Start()
    {
        var msg = await Core.AsyncInitialize(appId);
        if (msg.IsError) { Debug.LogError(msg.GetError().Message); return; }
        isInitialized = true;

        await Refresh();
    }

    public async Task Refresh()
    {
        if (!isInitialized) return;
        var msg = await UserAgeCategory.Get();
        CurrentCategory = msg.IsError ? AccountAgeCategory.Unknown : msg.Data.AgeCategory;
        AgeCategoryDetermined?.Invoke(CurrentCategory);
    }
}
```

## Data Types

### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `UserAgeCategory.Get()` | `Request<UserAccountAgeCategory>` | Get the platform's classification of the signed-in user |

### Models

| Type | Key Fields |
|------|------------|
| `UserAccountAgeCategory` | `AgeCategory` (`AccountAgeCategory`) |

### Enums

| Enum | Values |
|------|--------|
| `AccountAgeCategory` | `Ch`, `Tn`, `Ad`, `Unknown` |

### AccountAgeCategory Values (Platform to App)

| Value | Meaning |
|-------|---------|
| `Ch` | Child (10-12 in most regions) |
| `Tn` | Teen (13-17 in most regions) |
| `Ad` | Adult (18+ in most regions) |
| `Unknown` | Not determinable |

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Defaulting to "Adult" when category is Unknown | Default to most restrictive. "Could be a minor" is the safe assumption. |
| Treating `AccountAgeCategory.Tn` like `Ad` | Teens get a different feature set per regulation. Don't enable adult-only features for them. |
| Storing the age category in PlayerPrefs and not refreshing | The user's age can change (birthday, account migration). Re-query at app start. |

## Important Notes

1. **When category is `Unknown`, default to the most restrictive feature set.** Don't risk exposing age-restricted features. Re-query age category at every app start; don't cache long-term.

2. **Feature gating by category**: Use `Ch` to disable voice chat, UGC, targeted ads, and apply child-safe content filtering. Use `Tn` to enable a limited social feature set (per regulatory requirements in your region). Use `Ad` for the full feature surface.

3. **COPPA/COPRA and similar regulations** require careful handling. Consult your legal/compliance team for your specific feature set. Always restrict, never enable, based on age signals.

4. **Often paired with the Consent API** -- age-gating and consent flows frequently work together.

## Useful Links

- [Meta VR User Age Category Documentation (Unity)](https://developers.meta.com/vr/documentation/unity/ps-get-age-category-api/)
- [Meta Horizon Developer Dashboard](https://developers.meta.com/horizon/manage/)
- [Platform SDK Overview](https://developers.meta.com/vr/documentation/unity/ps-platform-intro/)
