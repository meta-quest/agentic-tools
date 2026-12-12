# Rate and Review API

- **Unity Package**: `com.meta.xr.sdk.platform`
- **Documentation**: https://developers.meta.com/vr/documentation/unity/ps-rate-and-review/
- **Namespace**: `Oculus.Platform`

## Overview

Use `RateAndReview.RateAndReviewLauncher()` to request the system rating and review UI from a Meta VR Unity app on Horizon OS. Initialize the Platform SDK first. The Store decides whether to open the dialog, using criteria your app cannot read, and gives no reason when it declines.

`RateAndReview.CanLaunchRateAndReview()` is deprecated and is not a reliable eligibility check for all apps. Do not use a `false` result to suppress a launcher request.

## Request the Rating UI

```csharp
using Oculus.Platform;
using System.Threading.Tasks;
using UnityEngine;

public async Task<bool> RequestReview()
{
    if (!Core.IsInitialized()) return false;

    var message = await RateAndReview.RateAndReviewLauncher();
    if (message.IsError)
    {
        Debug.LogWarning("Unable to open the rating and review prompt: "
            + message.GetError().Message);
        return false;
    }
    return true;
}
```

The returned `Request` has no review payload. A successful request does not confirm that the dialog appeared or that the user submitted a rating or review. A failed request means no prompt this time: continue without blocking gameplay, show no error, and do not retry right away.

## Integration Checklist

- Initialize the Platform SDK before requesting the prompt.
- Call `RateAndReviewLauncher()` directly, without gating it on `CanLaunchRateAndReview()`.
- Choose a natural transition point that does not interrupt gameplay. Do not prompt only users who say they like the app, and do not offer rewards for a rating.
- Avoid repeated requests in the same session.
- Verify the system UI and failure handling on a device; a compile check cannot verify these.

## Useful Links

- [Rate and Review Documentation (Unity)](https://developers.meta.com/vr/documentation/unity/ps-rate-and-review/)
- [Meta Horizon Developer Dashboard](https://developers.meta.com/horizon/manage/)
- [Platform SDK Overview](https://developers.meta.com/vr/documentation/unity/ps-platform-intro/)
