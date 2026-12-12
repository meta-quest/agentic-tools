# Device & Application Integrity API

- **Unity Package**: `com.meta.xr.sdk.platform`
- **Documentation**: https://developers.meta.com/vr/documentation/unity/ps-attestation-api/
- **Namespace**: `Oculus.Platform`

## Overview

The Device & Application Integrity API returns an attestation token for your backend to verify and evaluate. Receiving a token does not establish that the app or device has a favorable integrity verdict. It provides one operation:

1. **`DeviceApplicationIntegrity.GetIntegrityToken(challengeNonce)`** -- Returns a signed JWT (PS256) for your backend to send to Meta's token verification service and evaluate the returned claims

> For setup, initialization, and common patterns, see [common-setup.md](common-setup.md).

## Prerequisites

1. **Backend that issues nonces and verifies tokens through Meta's verification service** -- keep the app access token server-side and evaluate the verified claims before authorizing a protected request.

> **Critical**: Do not authorize from a client-side decode or from `GetIntegrityToken` success. Follow the [server verification flow](https://developers.meta.com/vr/documentation/unity/ps-attestation-api/#token-verification); a valid signature alone is not a favorable app/device verdict.

## API Usage

#### Request an Integrity Token

The backend issues a one-time challenge for a specific operation. The client passes that challenge to the SDK, then submits the unverified token with the same operation for backend verification.

```csharp
public async Task<string> RequestIntegrityToken(string nonce)
{
    if (!Core.IsInitialized() || string.IsNullOrEmpty(nonce)) return null;

    var request = DeviceApplicationIntegrity.GetIntegrityToken(nonce);
    if (request == null) return null;
    var msg = await request;
    if (msg.IsError)
    {
        Debug.LogError($"GetIntegrityToken failed: {msg.GetError().Message}");
        return null;
    }
    return msg.Data; // Unverified; send it to your backend with the operation.
}
```

**Parameters**: `challengeNonce: string` -- a server-issued, single-use nonce, encoded as a non-wrapping Base64URL string of 22–172 characters

**Return type**: `Request<string>` -- a JWT (PS256) signed by the platform

#### Backend Verification (Pseudocode)

```text
function attestRequest(authenticated_session, operation):
    require session may request a challenge for operation
    nonce = base64url_without_padding_or_line_breaks(secure_random_bytes(32))
    store_unused_challenge(nonce, authenticated_session, canonicalize(operation), expiry=60s)
    return nonce

function verifyToken(authenticated_session, operation, jwt, nonce):
    expected_operation = canonicalize(operation)
    require unexpired_unused_challenge_matches(nonce, authenticated_session, expected_operation)
    response = call_meta_token_verification_service(jwt, server_app_access_token)
    require response.data has exactly one result
    result = response.data[0]
    require result.message == "success" and result.claims is present
    claims = decode_base64url_json(result.claims)
    require claims.request_details.nonce == nonce
    require claims.request_details.exp > now()
    require claims.request_details.timestamp is recent under the backend policy
    require atomically_consume_unexpired_challenge(nonce, authenticated_session, expected_operation) == true
    require claims.app_state.package_id == EXPECTED_PACKAGE_NAME
    require claims.app_state.package_cert_sha256_digest matches EXPECTED_SIGNING_CERTIFICATES
    require claims.app_state.app_integrity_state == "StoreRecognized"
    require claims.device_state.device_integrity_state in BACKEND_ALLOWED_DEVICE_VERDICTS
    return claims
```

`operation` includes the action and its security-relevant parameters (for example, submit-score, leaderboard and score). Derive the session from server authentication and canonicalize the same fields when issuing the challenge and receiving the write. The atomic consume must recheck the binding, expiry and unused state before allowing any side effect. Once a fresh verified claim matches, consume the challenge even if application or device policy later rejects it; a failed attempt never authorizes the operation. Use a new challenge for a new attempt.

`BACKEND_ALLOWED_DEVICE_VERDICTS` is a server-owned policy, such as `Advanced` only, or `Advanced` and `Basic`. Do not accept `NotTrusted` or missing/unknown verdicts for the protected operation. Reject invalid responses and failed claim checks. The helpers above are application pseudocode, not SDK methods. Use the documented verification service, not an invented public-key endpoint.

> The verification service and full claim set are documented at [developers.meta.com/vr/documentation/unity/ps-attestation-api](https://developers.meta.com/vr/documentation/unity/ps-attestation-api/). Keep app credentials out of Unity and logs.

#### Gate Backend Endpoints with Attestation

A typical pattern for a leaderboard write that should be cheat-resistant. Each call below spends one attestation request from the device quota (see [Rate limits](#rate-limits)), so reserve it for writes that matter, such as a final tournament score, not every intermediate update:

```csharp
public async Task<bool> SubmitVerifiedScore(string leaderboard, long score)
{
    if (!Core.IsInitialized()) return false;

    // 1) Ask for a one-time challenge for this exact write in the authenticated session.
    string nonce = await FetchScoreChallengeFromBackend(leaderboard, score);
    if (string.IsNullOrEmpty(nonce)) return false;

    // 2) Pass the challenge to the SDK. The resulting token is not a verdict.
    string integrityJwt = await RequestIntegrityToken(nonce);
    if (string.IsNullOrEmpty(integrityJwt)) return false;

    // 3) The backend verifies and consumes the challenge before writing this score.
    return await PostScoreToBackend(leaderboard, score, integrityJwt, nonce);
}
```

The sample's `FetchScoreChallengeFromBackend` and `PostScoreToBackend` are application helpers. Both send the leaderboard and score over the authenticated session; the first requests the challenge, and the second submits the write for verification. A generic nonce endpoint that never receives the operation parameters does not provide this binding.

## Data Types

### Methods

| Method | Returns | Description |
|--------|---------|-------------|
| `DeviceApplicationIntegrity.GetIntegrityToken(challengeNonce)` | `Request<string>` | Returns a JWT (PS256) signed by the platform with the nonce embedded in claims |

### JWT Format

- **Header**: `{"alg":"PS256","typ":"JWT"}`
- **Verified claims**: read the challenge in `request_details.nonce` and identify the app by `app_state.package_id` and `app_state.package_cert_sha256_digest`, not by an app ID claim. Evaluate `device_state` separately.
- **Use cases**: anti-cheat, anti-fraud, protecting backend endpoints for paid features, leaderboards anti-tamper

## Common Mistakes

| Mistake | Fix |
|---------|-----|
| Verifying the JWT in Unity | Defeats the purpose. Always verify server-side. |
| Generating the nonce client-side | The nonce must come from your backend so it can be stored and matched. Client-side nonces don't prove anything. |
| Reusing the same nonce across requests | One nonce per request. Backend should expire after ~60s. |
| Minting a token for every backend call | Reserve the device quota for transactions that require fresh attestation. For lower-value requests only, the backend can reuse a verified session verdict for a bounded window. |
| Resubmitting a token after its nonce was consumed | Each token is bound to one single-use nonce. When a new attestation is needed, issue a new nonce and mint a new token. Throttling never justifies skipping verification or replaying a consumed challenge. |
| Reusing a session verdict for a high-value transaction | Require a fresh request-bound token for IAP fulfillment, tournament score submission, and account changes. |
| Treating token receipt or a valid signature as a favorable verdict | The backend must validate the nested request, app and device claims before authorizing. |
| Logging the JWT | It contains user/device claims. Treat as sensitive. |

## Important Notes

1. **The integrity check is only meaningful when verified server-side.** Client-side verification is theatre.

2. **The nonce must be issued by your backend**, bound to the session and protected request, matched in `request_details.nonce`, and atomically consumed after verification. Use Meta's documented token verification service.

3. **Design around the device quota.** Each token request consumes one attestation from a fixed device budget, so choose which operations require a new token instead of minting one for every backend call. Treat the JWT as sensitive -- don't log it.

4. **When to use attestation**: high-value endpoints like leaderboard writes that affect tournaments, IAP fulfillment, account changes, anti-cheat. Low-stakes telemetry doesn't need it.

5. **Pair with `Users.GetUserProof`** -- `GetUserProof` gives your backend a nonce to verify who the user is; `GetIntegrityToken` gives it a token whose verified `app_state` and `device_state` claims it must evaluate. Neither result establishes anything until the backend verifies it, and token receipt is never a favorable device verdict. High-trust flows usually need both checks.

## Rate limits

The [documented rate limit](https://developers.meta.com/vr/documentation/unity/ps-attestation-api/#rate-limit) is **100 requests per hour and 200 requests per day for each device**. An integration that attests every protected request can exhaust that budget and block legitimate operations.

A quota-aware policy:

- **Attest per transaction class, not per call.** Require a new token for the operations where a fresh verdict matters (IAP fulfillment, tournament score submission, account changes), not for routine reads or frequent intermediate writes.
- **Reuse verified results on the server.** After the backend verifies a token and its claims, it may record that verdict for the session and accept lower-value requests in that session for a bounded window that does not outlive the token's `exp`. The client never asserts its own attestation state.
- **Keep every check when you attest.** Each new token still gets a fresh server-issued nonce, full claim validation, request binding and atomic single-use nonce consumption. A rate-limited client defers or rejects the protected operation; it never skips verification or replays a consumed challenge.
- **Throttle on the client.** Avoid retry loops around `GetIntegrityToken`; back off on errors so retries don't spend the remaining budget.

## Useful Links

- [Meta VR Attestation API Documentation (Unity)](https://developers.meta.com/vr/documentation/unity/ps-attestation-api/)
- [Meta Horizon Developer Dashboard](https://developers.meta.com/horizon/manage/)
- [Platform SDK Overview](https://developers.meta.com/vr/documentation/unity/ps-platform-intro/)
