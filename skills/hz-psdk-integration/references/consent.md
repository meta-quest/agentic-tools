# Consent API

| Field | Value |
|-------|-------|
| **Kotlin Package** | `horizon.platform.consent` |
| **Documentation** | https://developers.meta.com/vr/documentation/android-apps/ps-platform-sdk-consent |
| **Minimum OS** | HzOS v83 |
| **Maven Coordinate** | `com.meta.horizon.platform.sdk:consent-kotlin` |

> For setup, initialization, and client instantiation, see [common-setup.md](common-setup.md).

## Contents
- [Overview](#overview)
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Examples](#examples)
- [Important Notes](#important-notes)

## Overview

- **`getConsentStatus()`** -- check the current status of a specific consent for the user
- **`launchConsentIfRequired()`** -- launch a consent flow UI if the user has not yet completed it

## API Usage

#### Check Consent Status

```kotlin
import horizon.platform.consent.Consent
import horizon.platform.consent.ConsentException
import horizon.platform.consent.models.ConsentStatusResult
import horizon.platform.consent.enums.ConsentStatus

val consent = Consent()

try {
    val results: List<ConsentStatusResult> = consent.getConsentStatus(
        consentFlowName = "tos_for_feature_x",
        version = null,       // Optional: specific consent version
        extraParams = null,   // Optional: additional parameters as Map<String, String>
    )

    for (result in results) {
        val status = result.status        // ConsentStatus enum value
        val type = result.consentType     // Type of the consent
        val time = result.decisionTime    // Timestamp of last status update
        val ver = result.version          // Optional consent version
    }

} catch (e: ConsentException) {
    // Handle error -- see Error Handling section
}
```

**Parameters**:
- `consentFlowName: String` -- Name identifying the consent flow to check
- `version: String?` -- Optional consent version (some consents support multiple versions)
- `extraParams: Map<String, String>?` -- Optional extra parameters for consents that require additional context (e.g., target app)

**Return type**: `List<ConsentStatusResult>` -- a list of consent status results for the queried consent.

#### Launch Consent Flow If Required

Presents the consent UI if the user has not yet completed the consent flow.

```kotlin
import horizon.platform.consent.Consent
import horizon.platform.consent.ConsentException
import horizon.platform.consent.models.ConsentLaunchResult
import horizon.platform.consent.enums.ConsentLaunchOutcome

val consent = Consent()

try {
    val result: ConsentLaunchResult = consent.launchConsentIfRequired(
        consentFlowName = "tos_for_feature_x",
        version = null,
        extraParams = null,
    )

    when (result.outcome) {
        ConsentLaunchOutcome.Approved -> { /* User agreed -- proceed with the feature */ }
        ConsentLaunchOutcome.Denied -> { /* User declined -- do not enable the feature */ }
        ConsentLaunchOutcome.Dismissed -> { /* Dismissed dialog without making a choice */ }
        ConsentLaunchOutcome.NotRequired -> { /* No UI shown; not a grant -- check getConsentStatus() for ConsentStatus.Consented */ }
    }

} catch (e: ConsentException) {
    // Handle error -- see Error Handling section
}
```

**Parameters**: same as `getConsentStatus()`. **Return type**: `ConsentLaunchResult` (contains `outcome`).

## Data Types

### `ConsentStatusResult` Model (returned by `getConsentStatus()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `status` | `ConsentStatus` | -- | Current status of the consent |
| `consentType` | `String` | `""` | Type identifier for the consent |
| `decisionTime` | `Long` | `0` | Timestamp of the last status update |
| `version` | `String?` | `null` | Optional version of the consent |

### `ConsentLaunchResult` Model (returned by `launchConsentIfRequired()`)

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `outcome` | `ConsentLaunchOutcome` | -- | Outcome of the consent launch request |

### `ConsentStatus` Enum

| Value | Ordinal | Description |
|-------|---------|-------------|
| `DefaultNotSeen` | 0 | User has not seen the consent yet |
| `Seen` | 1 | User has seen the consent but has not approved or declined |
| `Withdrawn` | 2 | User declined or later withdrew consent |
| `Consented` | 3 | User has agreed to the consent |

### `ConsentLaunchOutcome` Enum

| Value | Ordinal | Description |
|-------|---------|-------------|
| `NotRequired` | 0 | Flow already completed (the user previously dismissed, consented, or withdrew); no UI was shown |
| `Dismissed` | 1 | User dismissed the consent dialog without choosing |
| `Denied` | 2 | User declined the consent |
| `Approved` | 3 | User agreed to the consent |

## Error Handling

Both methods throw `ConsentException` (extends `HzPlatformSdkException`) on failure. Always wrap calls in try/catch.

### Package-Specific Status Codes (`ConsentStatusCode`)

For common status codes, see [common-setup.md](common-setup.md).

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `LaunchFailed` | 2001 | Consent flow launch failed | Retry the launch; check that HzPlatformService is running |
| `UnsupportedConsentFlowType` | 2002 | Consent flow name is not recognized | Verify the consent flow name is correct and supported |
| `NoConsentStatusFound` | 2004 | No consent status results returned | The consent may not exist or may not apply to this user |

## Examples

### Example: Ensure Consent (check, then launch if needed)

```kotlin
import horizon.platform.consent.Consent
import horizon.platform.consent.ConsentException
import horizon.platform.consent.enums.ConsentStatus
import horizon.platform.consent.enums.ConsentLaunchOutcome

suspend fun ensureConsent(consentFlowName: String): Boolean {
    val consent = Consent()
    return try {
        val statuses = consent.getConsentStatus(consentFlowName, null, null)
        if (statuses.any { it.status == ConsentStatus.Consented }) return true
        // Versioned/contextual flows: pass version + mapOf("target_app" to id) instead of nulls
        when (consent.launchConsentIfRequired(consentFlowName, null, null).outcome) {
            ConsentLaunchOutcome.Approved -> true
            ConsentLaunchOutcome.NotRequired -> false  // status checked above: not Consented
            else -> false
        }
    } catch (e: ConsentException) {
        false
    }
}
```

## Important Notes

1. **`launchConsentIfRequired()` presents UI** -- may launch a system consent dialog and suspends until the user interacts or the flow determines consent is not required.
2. **`getConsentStatus()` returns a list** -- `List<ConsentStatusResult>`, not a single result, to allow flows with multiple consent types. Always iterate/query the list.
3. **Consent flow names must be valid** -- an invalid/unsupported `consentFlowName` returns status code 2002 (`UnsupportedConsentFlowType`).
4. **Handle `NotRequired`** -- the flow was already completed, so no UI was shown; the user may have dismissed, consented, or withdrawn. Not an error and not a grant -- check `getConsentStatus()` for `ConsentStatus.Consented`.
5. **`version`/`extraParams` are optional** -- pass `null` unless the specific consent flow requires them.
6. **Requires HzOS v83+** -- a call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.
