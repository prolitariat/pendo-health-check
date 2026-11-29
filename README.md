# Pendo Health Check

A Chrome extension for inspecting the Pendo agent on the current web page. It brings an installation grade, debugger toggle, identity checks, and diagnostic report into one popup, without reading visitor, account or metadata values.

**Independent side project built by a Pendo user. It is not an official Pendo product and is not affiliated with or endorsed by Pendo.** Report extension issues here rather than opening a Pendo support ticket.

[Chrome Web Store](https://chromewebstore.google.com/detail/pendo-health-check/clcjdjkhbhigpbcfliedfdielpjfjcmo) | [Report an issue](https://github.com/prolitariat/pendo-health-check/issues) | [Privacy](PRIVACY.md) | [Changelog](CHANGELOG.md)

## Current version: 5.0.0

The popup is one screen. It shows the grade, **Toggle Pendo Debugger**, and **Identity checks** (Visitor ID as Set, Anonymous or Missing; Account ID as Set or Missing; metadata as field counts). **Copy Issues to Clipboard** appears when actionable warnings or errors exist. The badge and optional automatic-check settings are at the bottom, and the footer contains the version and **Send feedback**.

Version 5.0.0 removed Quick Copy IDs, the IDs tab and JSON export. The in-page checks return yes/no answers and counts only, so no ID or metadata value reaches the extension.

## Install and test

Install the published version from the [Chrome Web Store](https://chromewebstore.google.com/detail/pendo-health-check/clcjdjkhbhigpbcfliedfdielpjfjcmo). A store update becomes available after Google's review and publication; a package upload alone does not update installed copies.

To test the source:

1. Clone this repository, or extract the release ZIP into a folder.
2. Open `chrome://extensions` and enable Developer mode.
3. Choose **Load unpacked** and select the folder containing `manifest.json`.
4. Disable older copies of Pendo Health Check while testing, and pin the test copy.
5. Confirm the extension card and popup both show **5.0.0**.
6. Open a page with Pendo installed, such as `https://help.splunk.com/`, and open the extension.

After replacing files, click **Reload** on the extension card and reopen the popup. The extension itself has no build step or runtime npm dependencies.

## What each view does

| View | Available actions |
| --- | --- |
| Main view | Review the grade and findings; toggle Pendo's debugger; see whether visitor, account and metadata are set; copy actionable findings; open **Why this grade?** for details. |
| Settings (bottom of main view) | Toggle the issue-count badge and opt in to a smaller automatic check after page loads. |

On pages without Pendo, the popup displays **Pendo Not Detected**. Chrome's internal pages and other restricted pages cannot be inspected.

### Validation commands

Opening the popup runs this extension's `runPendoHealthCheck()` and `runPendoSetupAssistant()` functions in the page's main JavaScript context. The grade uses those checks.

Version 5.0.0 no longer calls `pendo.validateInstall()`, because its console output includes the visitor ID and metadata values. The extension does not call `pendo.validateEnvironment()` either.

The debugger action calls Pendo's `enableDebugging()` or `disableDebugging()` methods. It does not install or initialize the Pendo agent.

## Checks and limits

| Area | Signals inspected |
| --- | --- |
| Agent and identity | Agent presence, readiness, version, whether Visitor ID and Account ID are set, and duplicate agent scripts or objects. |
| Hosting and network | Pendo-related resource timing, readiness, configured hosts, and custom-domain/CNAME clues. |
| Configuration | Disabled-feature flags and available visitor/account metadata, including naming, types, and potentially sensitive field names. |
| Setup | Framework clues, snippet placement/loading, CSP headers or meta tags, and supported consent-manager signals. |

Network checks are diagnostic clues. They do not prove that Pendo accepted an event or stored it on the server. Consent findings prompt an implementation review; they are not a legal compliance determination. Some private agent properties and consent-manager APIs vary across versions and deployments.

Anonymous prefixes such as `_PENDO_T_` and `VISITOR-` are recognized. Some identifier findings are grouped into an informational note for anonymous contexts. Raw missing-ID checks can still affect the grade, so a public or anonymous page is not guaranteed a green status.

### Grade and color

The score starts at 100. Each failed/error check deducts 10 points and each warning deducts 3. Informational notes and tips do not deduct points. Scores are limited to 0 through 100.

| Grade | Score |
| --- | --- |
| A | 90 or higher |
| B | 75 through 89 |
| C | 60 through 74 |
| D | 40 through 59 |
| F | Below 40 |

The hero color and status text follow issue severity as well as the grade. A grade of A can appear orange when a warning exists. A critical finding produces the red state. These are the extension's local rules, not Pendo's official validation verdict or a live availability check.

The extension fetches Pendo's public status summary for context in copied reports. Vendor incidents do not determine the grade.

## Optional automatic checks

**Auto-check pages on load** is off by default. Turning it on requests the optional `<all_urls>` permission. With access granted, the background service worker runs a smaller readiness-and-identity probe after page loads to update the badge. Opening the popup runs the fuller analysis.

Turning automatic checks off requests removal of that optional access. Chrome restrictions and permission choices can prevent inspection of a page.

## Privacy and data handling

Diagnostic analysis runs in the browser. Badge and auto-check preferences are stored in `chrome.storage.local`; per-tab badge results are held by the service worker.

The extension also sends usage events to the publisher's Cloudflare Worker. These contain event names and extension version, with basic context such as the Pendo-detected flag or check counts. The usage-event payload does not include inspected page URLs, ID values, page contents, cookies, or authentication tokens. This version has no analytics opt-out control.

**Copy Issues** writes to your clipboard. A report contains the page origin and path (no query string or hash), the findings, and metadata field names. It has no ID or metadata values. Review it before sharing.

**Send feedback** opens a GitHub issue composition page containing extension and agent versions, realm, grade/status, issue severity counts, and browser user agent. It does not send page URLs or visitor/account IDs in that context and does not submit the issue for you. Text you add on GitHub is your responsibility to review.

See [PRIVACY.md](PRIVACY.md) for the data inventory and external services. The analytics Worker source is in `analytics/`; that directory is not included in the extension package.

## Permissions

| Permission | Use |
| --- | --- |
| `activeTab` | Inspect the active page after you invoke the extension. |
| `scripting` | Run the health/setup checks and requested Pendo commands in the page. |
| `storage` | Save badge and automatic-check preferences locally. |
| `tabs` | Read the current URL, respond to navigation/tab changes for badge state, and open the feedback page. |
| Optional `<all_urls>` | Run the smaller automatic probe after page loads when the user opts in. |

## Development and packaging

| File | Purpose |
| --- | --- |
| `manifest.json` | Manifest V3 configuration and version. |
| `popup.html`, `popup.css` | Popup structure and styles. |
| `popup.js` | UI, diagnostic extraction, scoring, Pendo command handlers, clipboard export, and usage events. |
| `background.js` | Badge handling and opt-in automatic checks. |
| `icons/` | Packaged extension icons. |
| `test-harness.html`, `tests/` | Development fixtures and legacy diagnostic test tooling. |
| `scripts/package-cws.js` | Create a versioned extension ZIP. |
| `STORE_LISTING.txt`, `CHROMEWEBSTORE.md` | Store copy, metadata, permissions, and release notes. |
| `store-screenshots/v4.6.1/` | Store screenshots for 4.6.1. Version 5.0.0 needs a new set. |

With Node.js installed, run `npm run package` to build `pendo-health-check-v5.0.0.zip`. The packaging script excludes development files and old ZIPs.

`test-harness.html` provides eight Pendo/CSP/consent/framework scenarios. The legacy Puppeteer suite needs its expectations updated to match the current diagnostic return shape; it is not evidence that this release passed a full browser regression suite.

When adding checks, keep `v4BuildIssues()` explanations, scoring, and the report output consistent. Test on a live Pendo page and representative fixtures, and inspect the actual popup before release.

## License

[MIT](LICENSE)
