# Data Use Checkup — platform feature access

Read this when a platform call fails or returns incomplete user data. Start with the current
[Data Use Checkup guide](https://developers.meta.com/vr/resources/publish-data-use/) and
the app's feature approvals in the Meta Horizon Developer Dashboard.

## Before integrating a feature

1. Identify the user data and platform features the app actually needs.
2. Follow the public API documentation and complete the corresponding dashboard requirements.
3. Confirm approval and availability for the app, account, SDK version, and distribution channel.
4. Test the app through its intended distribution path before treating a development result as
   evidence of production access.

Feature approval is part of the app's release requirements. A successful development call or an
empty field does not establish whether a feature is approved.

## Troubleshooting missing data

- Confirm that the SDK initialized with the correct app ID and that the account can access the app.
- Check the dashboard's approvals for the requested user data and platform feature.
- Capture the SDK error code and message. Interpret them using the current public API reference;
  a numeric code alone may not identify the cause.
- A zero user ID, empty profile field, or missing session field can indicate unavailable access.
  Check the grant and app-access state before deciding whether the result is an application bug.
- Handle denied or unavailable data explicitly in the UI. Do not substitute another user's data
  or assume a development account represents every supported account type.

## Public API references

| Feature | Read alongside this check |
| --- | --- |
| User identity and profile | `users.md` |
| User age category | `user-age-category.md` |
| Purchases and subscriptions | `iap.md` |
| Friends and invites | `group-presence.md` |

Use the feature requirements shown by the current dashboard and documentation. Do not rely on
undocumented grant identifiers, test-account exemptions, or assumptions about review timing.
