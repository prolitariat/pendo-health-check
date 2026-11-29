// Pendo Health Check — Background Service Worker
//
// Handles:
//  - Clearing stale badge on navigation (prevents misleading leftover data)
//  - Receiving full-analysis badge updates from popup
//  - Tab switching (badge reflects active tab's cached results)
//  - Optional proactive checking on every page load. v5: the popup asks
//    once; auto-check is on exactly when the user has granted the optional
//    <all_urls> host permission. No ID or metadata value is read into, or
//    kept by, this worker: tabResults holds counts only.

// Cache full-analysis results per tab (set by popup after analysis completes)
var tabResults = {};

// Restricted URL prefixes skipped by the proactive checker.
var RESTRICTED_URL_PREFIXES = [
  "chrome://",
  "chrome-extension://",
  "chrome-search://",
  "about:",
  "edge://",
  "https://chrome.google.com/webstore"
];

// --- Message listener: popup full-analysis results + preference changes ---
chrome.runtime.onMessage.addListener(function (msg, sender) {
  // Popup sends full analysis results after health check + setup analysis
  if (msg.type === "pendo-badge-update" && msg.tabId) {
    tabResults[msg.tabId] = {
      issues: msg.issues || 0,
      criticals: msg.criticals || 0,
      warnings: msg.warnings || 0,
      source: "popup",
    };
    updateBadge(msg.tabId);
  }

  // Proactive auto-check toggled in popup. Refresh our listener state so we
  // start (or stop) injecting on tab updates without needing a reload.
  if (msg.type === "auto-check-pref-changed") {
    refreshAutoCheckListener();
  }
});

// --- Clear badge when tab navigates to a new page ---
chrome.tabs.onUpdated.addListener(function (tabId, changeInfo) {
  if (changeInfo.status === "loading") {
    // Page is navigating — cached results are stale
    delete tabResults[tabId];
    // Clear badge if this is the active tab
    chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
      if (tabs[0] && tabs[0].id === tabId) {
        chrome.action.setBadgeText({ text: "" });
      }
    });
  }
});

// --- Show correct badge when switching tabs ---
chrome.tabs.onActivated.addListener(function (activeInfo) {
  updateBadge(activeInfo.tabId);
});

// --- Clean up when tab closes ---
chrome.tabs.onRemoved.addListener(function (tabId) {
  delete tabResults[tabId];
});

// --- Badge rendering ---
function updateBadge(tabId) {
  // v5: the badge is always on.
  var data = tabResults[tabId];
  if (!data || data.issues === 0) {
    chrome.action.setBadgeText({ text: "" });
    return;
  }

  chrome.action.setBadgeText({ text: String(data.issues) });
  chrome.action.setBadgeBackgroundColor({
    color: data.criticals > 0 ? "#FF6B6B" : "#FEF484",
  });
  chrome.action.setBadgeTextColor({ color: "#000000" });
}

// ===========================================================================
// v4.1: Proactive auto-check on page load (opt-in)
// ===========================================================================

// Lightweight Pendo detection injected into the page's MAIN world. Returns
// {detected, criticals, warnings, issues}. Intentionally narrower than the
// popup's runPendoHealthCheck — the proactive badge is a fast preview, and
// the popup's full analysis still updates the badge with higher fidelity
// when the user opens it.
function v4AutoCheckProbe() {
  try {
    if (typeof window.pendo === "undefined" || !window.pendo) {
      return { detected: false, criticals: 0, warnings: 0, issues: 0 };
    }
    var criticals = 0, warnings = 0;
    // Ready state
    try {
      var ready = typeof pendo.isReady === "function" && pendo.isReady();
      if (!ready) warnings++;
    } catch (_) { criticals++; }
    // Visitor ID present (anonymous prefixes are intentional, not a problem)
    try {
      // v5: presence check only. The value is never returned or stored.
      var visitor =
        (pendo.getVisitorId && pendo.getVisitorId()) ||
        (pendo.get && pendo.get("visitor") && pendo.get("visitor").id) ||
        pendo.visitorId || null;
      if (!visitor) criticals++;
      var anonymous = !!visitor && (String(visitor).indexOf("VISITOR-") === 0 || String(visitor).indexOf("_PENDO_T_") === 0);
      visitor = null;
    } catch (_) { criticals++; }
    // Account ID present
    try {
      var account =
        (pendo.getAccountId && pendo.getAccountId()) ||
        (pendo.get && pendo.get("account") && pendo.get("account").id) ||
        pendo.accountId || null;
      // An anonymous visitor has no account by design (matches the popup).
      if (!account && !anonymous) warnings++;
      account = null;
    } catch (_) {}
    return { detected: true, criticals: criticals, warnings: warnings, issues: criticals + warnings };
  } catch (e) {
    return { detected: false, criticals: 0, warnings: 0, issues: 0, error: e.message };
  }
}

function isRestrictedUrl(url) {
  if (!url) return true;
  for (var i = 0; i < RESTRICTED_URL_PREFIXES.length; i++) {
    if (url.indexOf(RESTRICTED_URL_PREFIXES[i]) === 0) return true;
  }
  return false;
}

// Bound listener reference so we can add/remove the same function instance.
function autoCheckOnTabUpdate(tabId, changeInfo, tab) {
  if (changeInfo.status !== "complete") return;
  if (!tab || isRestrictedUrl(tab.url)) return;

  // Don't clobber a popup-source result — its fidelity is higher.
  var existing = tabResults[tabId];
  if (existing && existing.source === "popup") return;

  chrome.scripting.executeScript({
    target: { tabId: tabId },
    func: v4AutoCheckProbe,
    world: "MAIN"
  }).then(function (results) {
    var r = results && results[0] && results[0].result;
    if (!r) return;
    if (!r.detected) {
      // No Pendo on this page → clear any prior auto-check result for this tab.
      if (tabResults[tabId] && tabResults[tabId].source !== "popup") {
        delete tabResults[tabId];
        chrome.tabs.query({ active: true, currentWindow: true }, function (tabs) {
          if (tabs[0] && tabs[0].id === tabId) chrome.action.setBadgeText({ text: "" });
        });
      }
      return;
    }
    tabResults[tabId] = {
      issues: r.issues || 0,
      criticals: r.criticals || 0,
      warnings: r.warnings || 0,
      source: "auto",
    };
    updateBadge(tabId);
  }).catch(function () {
    // Silently ignore injection failures (sandboxed iframes, restricted pages,
    // page navigated away mid-injection, etc.). Proactive badge is best-effort.
  });
}

// v5: auto-check runs exactly when the optional host permission is granted.
// The popup's one-time ask (or its footer link) is the only way to grant it,
// and the user can revoke it from Chrome's extension settings.
function refreshAutoCheckListener() {
  chrome.permissions.contains({ origins: ["<all_urls>"] }, function (granted) {
    var hasListener = chrome.tabs.onUpdated.hasListener(autoCheckOnTabUpdate);
    if (granted) {
      if (!hasListener) chrome.tabs.onUpdated.addListener(autoCheckOnTabUpdate);
    } else {
      if (hasListener) chrome.tabs.onUpdated.removeListener(autoCheckOnTabUpdate);
    }
  });
}

// React to the user revoking the host permission via Chrome's settings.
if (chrome.permissions && chrome.permissions.onRemoved) {
  chrome.permissions.onRemoved.addListener(refreshAutoCheckListener);
}
if (chrome.permissions && chrome.permissions.onAdded) {
  chrome.permissions.onAdded.addListener(refreshAutoCheckListener);
}

// Initial state on service worker startup.
refreshAutoCheckListener();
