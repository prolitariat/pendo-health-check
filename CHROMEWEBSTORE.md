# Chrome Web Store release metadata

Last checked: November 29, 2026. Source version: **5.0.0** (not uploaded). The package details below are for 4.6.1, the last uploaded version.

## Package

- Extension ID: `clcjdjkhbhigpbcfliedfdielpjfjcmo`.
- Publisher ID: `d2505d7b-95bf-4809-baa0-f344774e23e2`.
- Package: `pendo-health-check-v4.6.1.zip`.
- Uploaded package SHA-256: `5b45ef5e7286250cd644b18af9841ee30ee424845416927f6a8b7b47eaba93e1`.
- The publisher confirmed uploading this package on November 11. The dashboard state has not been independently verified during this documentation update.
- The package's runtime files match version 4.6.1 in this repository. This metadata update does not change or replace that uploaded ZIP.

[Developer Dashboard](https://chrome.google.com/webstore/devconsole/d2505d7b-95bf-4809-baa0-f344774e23e2/clcjdjkhbhigpbcfliedfdielpjfjcmo/edit)

## Listing fields

Use the exact field blocks in [STORE_LISTING.txt](STORE_LISTING.txt).

| Field | Value |
| --- | --- |
| Name from package | Pendo Health Check |
| Summary from package | Side project, not an official Pendo product. A-F install grade, one-click Pendo debugger, optional auto-check badge. |
| Category | Developer Tools |
| Language | English |
| Homepage | https://github.com/prolitariat/pendo-health-check |
| Support | https://github.com/prolitariat/pendo-health-check/issues |
| Privacy policy | https://github.com/prolitariat/pendo-health-check/blob/main/PRIVACY.md |

The 5.0.0 package summary is 116 characters. It is derived from `manifest.json`, so changing it requires a package update. The current detailed description is 2,614 characters after trimming outer whitespace and fits the 16,000-character field.

## Screenshot order

The 5.0.0 set is in `store-screenshots/v5.0.0/`, made with `scripts/render-store-screenshots.py`. Do not reuse the 4.6.1 set; it shows Quick Copy IDs, the IDs tab and JSON export, which 5.0.0 removed.

1. `01-main.png`: grade in the header bar, Toggle Pendo Debugger, and Identity checks with visitor and account IDs and copy buttons.
2. `02-issues.png`: a B grade with the issues box (why, fix, docs link, copy all).
3. `03-auto-check.png`: the one-time automatic-check offer.

Visitor and account IDs in the screenshots are made-up samples.

Each screenshot is 1280 by 800 pixels, opaque RGB PNG. Screenshots use sample data and the extension's actual popup structure and styles. They are illustrations of the product, not diagnostic evidence from a customer's environment. Replace the old v2.2 screenshots when updating the listing.

## Single purpose

Inspect the Pendo agent on a web page, show an installation grade and diagnostic findings, copy a diagnostic report, and toggle Pendo debugging. Optional automatic checks update the toolbar badge after page loads.

## Permission justifications

| Permission | Justification |
| --- | --- |
| `activeTab` | Inspect the Pendo agent and related setup signals on the page the user invokes the extension on. |
| `scripting` | Execute health/setup diagnostic functions and the user-requested Pendo debugger command in that page's main JavaScript context. |
| `storage` | Save two yes/no preferences locally in Chrome: whether automatic checks are on, and whether the user declined the offer. |
| `tabs` | Read the current page URL for diagnostic context, respond to navigation and tab changes to keep badge state current, and open the user-requested GitHub feedback page. |
| Optional host permission `<all_urls>` | Allow an opt-in, smaller Pendo readiness-and-identity probe after website page loads. This access is requested only when the user presses Allow on the one-time offer or the footer link. It is not required for the default popup-only workflow. |

## Privacy-practices evidence

Do not reuse a blanket "no data handled" or "nothing leaves the extension" declaration. [PRIVACY.md](PRIVACY.md) describes the current source behavior.

| Data | Current use |
| --- | --- |
| Visitor ID and account ID | Read and shown in the popup, with a copy button each. Held in memory only while the popup is open. Never stored, logged, sent, added to feedback, or shown on the badge. Put on the clipboard only when the user presses a copy button. |
| Metadata values | Not collected. In-page code returns only field counts, and field names and types. |
| Current URL and page resources | The URL (origin and path only), script elements, resource timing and CSP headers are inspected locally for the requested diagnostics. |
| Extension interactions and check counts | Sent as usage-event payloads to the publisher's Cloudflare Worker. No inspected URL, ID value, page content, cookie, or token is included in those payloads. |
| Copied issues and IDs | Written to the user's clipboard only when requested. Copied issues contain the page origin and path, grade, visitor and account IDs, and findings, with no metadata values. An ID copy button copies that one ID. |
| Technical feedback context | Sent to GitHub in the issue-composition URL when the user clicks Send feedback. The issue is not submitted automatically. |
| Automatic-check preferences | Two booleans saved locally with `chrome.storage.local`. |

Map this evidence to the dashboard's current category wording. For 5.0.0 keep "Personally identifiable information" selected, because the popup reads and displays visitor and account IDs, even though it never stores or sends them. Local handling of website content (scripts and CSP headers) and extension usage activity still apply. The form's certifications and saved selections must be reviewed in the actual dashboard; this document is not evidence they were changed or accepted.

## Submission state

Package upload, listing edits, review submission, and public release are separate steps. The publisher confirmed the package upload. Saved listing fields, privacy selections, and review status still need verification in the authenticated Developer Dashboard. No public release should be inferred from the package upload or this file.

For ordinary publication, keep automatic publishing after review enabled. The release becomes public only after Google's review and publication.

## Publishing through the API

`.github/workflows/chrome-web-store.yml` runs by hand from the repository's Actions tab. It uses the Chrome Web Store API (v2) with a service account.

| Action | What it does |
| --- | --- |
| `status` | Reads the item's current review and publish state. Changes nothing. |
| `upload` | Builds the ZIP from the chosen commit with `scripts/package-cws.js` and uploads it as a draft. Does not submit. |
| `upload-and-submit` | Uploads, then submits the current draft for review. Listing edits saved in the dashboard go in the same submission. |

One-time setup:

1. In Google Cloud, enable the Chrome Web Store API and create a service account with no roles. Create a JSON key for it.
2. In the Developer Dashboard, add the service account's email on the Account page. One service account per publisher.
3. In this repository, add a secret `CWS_SERVICE_ACCOUNT_KEY` holding the whole JSON key, and a variable `CWS_PUBLISHER_ID` holding the publisher ID from the dashboard's publisher settings. Delete the downloaded key file afterwards.

The API can't change screenshots, descriptions or privacy answers. Make those edits in the dashboard and save them as a draft before running `upload-and-submit`.
