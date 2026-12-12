# In-App Purchases (IAP) API

- **Kotlin Package**: `horizon.platform.iap`
- **Documentation**: https://developers.meta.com/vr/documentation/android-apps/ps-iap/
- **Minimum OS**: HzOS v81
- **Maven Coordinate**: `com.meta.horizon.platform.sdk:iap-kotlin`

> For setup, initialization, and common status codes, see [common-setup.md](common-setup.md).

## Contents
- [API Usage](#api-usage)
- [Data Types](#data-types)
- [Error Handling](#error-handling)
- [Important Notes](#important-notes)

## API Usage

Most methods are suspend functions on `horizon.platform.iap.Iap` and throw `IapException` on failure. The one paged method, `getProductsBySku()`, takes a `CoroutineScope` first, returns `PagedResults` immediately, and surfaces fetch failures as `PageFetchException` (cause = `IapException`); read it with the `collectAll()` helper from [common-setup.md](common-setup.md#paged-results). Products are **durable** (one-time), **consumable** (re-purchasable after consumption), or **subscription** (recurring billing with optional trials); see `ProductType`.

```kotlin
import horizon.platform.iap.Iap
import horizon.platform.iap.IapException
import horizon.core.android.common.pagination.PageFetchException
import horizon.platform.iap.models.*
import kotlinx.coroutines.CoroutineScope

val iap = Iap()
```

#### `getProductsBySku(coroutineScope: CoroutineScope, skus: List<String>): PagedResults<Product>`

Retrieve `Product` info for a list of case-sensitive SKUs (must match the Developer Dashboard).

```kotlin
try {
    val products: List<Product> =
        iap.getProductsBySku(scope, listOf("sword_01", "shield_02", "gem_pack_100")).collectAll()
} catch (e: PageFetchException) {
    val code = (e.cause as? IapException)?.code
}
```

#### `getViewerPurchases(): List<Purchase>`

All purchases (consumable and non-consumable) made by the logged-in user. A suspend function; throws `IapException`.

```kotlin
val purchases: List<Purchase> = iap.getViewerPurchases()
```

#### `getViewerPurchasesDurableCache(): List<Purchase>`

**Fallback** when `getViewerPurchases()` fails. Returns only durable purchases from the device cache; may be stale.

```kotlin
val durablePurchases: List<Purchase> = iap.getViewerPurchasesDurableCache()
```

#### `consumePurchase(sku: String): Unit`

Consume a consumable so it can be purchased again. `sku` is case-sensitive.

```kotlin
iap.consumePurchase("gem_pack_100")
```

#### `launchCheckoutFlow(sku: String): Purchase`

Launch the system checkout UI (system handles payment and errors); suspends until the user completes or cancels. Returns the completed `Purchase`.

```kotlin
try {
    val purchase: Purchase = iap.launchCheckoutFlow("sword_01")
    val purchaseId = purchase.purchaseId
} catch (e: IapException) {
    if (e.message?.contains("user_canceled") == true) {
        // User cancelled -- expected, not an error
    } else {
        // Handle other errors -- see Error Handling
    }
}
```

**User Cancellation**: on cancel, the exception message contains a JSON object with `"category": "user_canceled"` -- an expected flow, not a true error.

## Data Types

### `Product` (returned by `getProductsBySku()`)

`name: String` (`""`, display name); `sku: String` (`""`, case-sensitive ID); `type: ProductType` (`Unknown`; `Durable`/`Consumable`/`Subscription`); `price: Price`; `formattedPrice: String` (`""`, e.g. "$0.99"); `description: String?` (`null`); `shortDescription: String?` (`null`); `iconUrl: String?` (`null`, icon URI); `coverUrl: String?` (`null`, cover image URI); `contentRating: ContentRating?` (`null`, IARC rating); `billingPlans: List<BillingPlan>?` (`null`, subscription plans; `null` or empty for non-subscriptions).

### `Purchase` (returned by `getViewerPurchases()`, `getViewerPurchasesDurableCache()`, `launchCheckoutFlow()`)

`sku: String` (`""`, case-sensitive); `purchaseId: String` (`""`, unique purchase ID; 0 for shared entitlements); `grantTime: LocalDateTime` (when entitlement was granted); `expirationTime: LocalDateTime?` (`null`, subscription expiration; `null` or the Unix epoch means no expiration); `type: ProductType?` (`null`; `Durable`/`Consumable`/`Subscription`); `developerPayload: String?` (`null`, unimplemented); `reportingId: String?` (`null`, not implemented).

### Nested models

- **`Price`** (nested in `Product` / `PaidOffer` / `TrialOffer`): `amountInHundredths: Long` (`0`, price in hundredths, e.g. 99 = $0.99); `currency: String` (`""`, ISO 4217 code e.g. "USD", "GBP", "JPY"); `formatted: String` (`""`, e.g. "$0.99").
- **`ContentRating`** (nested in `Product`, all `String?`/`List<String>?`, default `null`): `ageRatingImageUri` (age rating image URI); `ageRatingText` (IARC age rating text); `descriptors` (`List<String>?`, e.g. "Blood and Gore", "Intense Violence"); `interactiveElements` (`List<String>?`, e.g. "In-App Purchases"); `ratingDefinitionUri` (URI to IARC rating definitions).
- **`BillingPlan`** (nested in `Product`): `paidOffer: PaidOffer`; `trialOffers: List<TrialOffer>?` (`null`, optional free-trial/intro offers).
- **`PaidOffer`** (nested in `BillingPlan`): `price: Price`; `subscriptionTerm: OfferTerm` (`Unknown`, billing period e.g. `Weekly`, `Monthly`, `Annual`).
- **`TrialOffer`** (nested in `BillingPlan`): `maxTermCount: Int?` (`null`, max terms the trial is valid); `price: Price`; `trialTerm: OfferTerm` (`Unknown`, trial term duration); `trialType: OfferType` (`Unknown`, `FreeTrial` or `IntroOffer`).

### Enums

- **`ProductType`**: `Unknown`=0; `Durable`=1 (one-time purchase, cannot be consumed); `Consumable`=2 (can be consumed and re-purchased); `Subscription`=3 (recurring payment subscription).
- **`OfferTerm`** (billing/trial period): `Unknown`=0; `Weekly`=1 (one week); `Biweekly`=2 (two weeks); `Monthly`=3 (one month); `Quarterly`=4 (three months); `Semiannual`=5 (six months); `Annual`=6 (one year); `Biannual`=7 (two years).
- **`OfferType`**: `Unknown`=0; `IntroOffer`=1 (introductory promo offer for new customers); `FreeTrial`=2 (free trial period).

## Error Handling

All IAP suspend methods throw `IapException` (extends `HzPlatformSdkException`) on failure; read the status code from `e.code`. `getProductsBySku()` fetch failures throw `PageFetchException` with the `IapException` as its cause. Compare `e.code` with `IapStatusCode.<Name>.value` (`horizon.platform.iap.enums.IapStatusCode`), or with the number for a code SDK 0.2.2 has no constant for.

### IAP-Specific Status Codes

| Status Code | Value | Description | Recommended Action |
|-------------|-------|-------------|---------------------|
| `IapCheckoutFailure` | 2001 | Checkout process failed | Retry or show error; check payment method |
| `IapGetViewerPurchasesFailure` | 2002 | Failed to retrieve purchase history | Retry; fall back to `getViewerPurchasesDurableCache()` |
| `IapPurchasesUnknownHostException` | 2003 | Network request hit an unknown host | Check connectivity; retry later |
| `IapPurchasesInternalError` | 2004 | Internal error during IAP operations | Retry or contact support |
| `IapPurchasesAuthenticationException` | 2005 | Authentication failure during IAP operations | Re-authenticate; verify credentials |
| `IapPurchasesPackagesNotInLibraryException` | 2006 | Requested packages not found in library | Verify SKUs match Developer Dashboard |

`consumePurchase()` on a purchase the user does not own fails with 2007 on HzOS v202 and later, raw 100 on v200 and v201, and 1005 (`ProviderGraphApiError`) on v85 and earlier; all three carry Graph `error_subcode` 1891065 (`e.additionalProperties["error_subcode"]`). SDK 0.2.2 has no constant for 2007.

For common status codes, see [common-setup.md](common-setup.md).

## Important Notes

- **SKUs are case-sensitive** -- must match the Developer Dashboard exactly, or products are not found / operations fail.
- **`getViewerPurchasesDurableCache()` is a fallback only** -- returns only durable purchases from a possibly-stale cache; try `getViewerPurchases()` first.
- **Consume before re-purchase** -- a consumable must be consumed via `consumePurchase()` before it can be bought again.
- **Network required except the durable cache** -- treat 6 (`NetworkUnavailable`) and 18 (HzOS v208 and later) as offline (see Network required in [common-setup.md](common-setup.md)); `getViewerPurchasesDurableCache()` is the offline fallback.
- **Requires HzOS v81+** -- a call the OS doesn't have fails with 1 (`InternalError`), not 1003 (`ProviderOperationNotSupported`); 1 also covers other failures, so require the minimum OS version in `AndroidManifest.xml` (see [Minimum OS Versions](https://developers.meta.com/vr/documentation/android-apps/min-os-versions/)) rather than branching on it.
