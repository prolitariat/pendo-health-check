#!/usr/bin/env python3
"""Render Chrome Web Store screenshots from the real v5.0.0 popup UI.

Uses a fresh headless Chrome profile and fixture data. It never reads the user's
Chrome profile, installs the extension, or calls Pendo/network diagnostics.
Output is three opaque 1280x800 PNG files under store-screenshots/v5.0.0.
All visitor and account IDs are made-up samples.

Run with --chrome /path/to/chrome or set CHROME_BIN when Chrome is not detected.
Use --html-dir /path/to/scratch to generate the same self-contained fixture HTML
for a browser automation runner. All styles and renderers come from the repository;
fixture startup excludes extension APIs, telemetry and diagnostic execution.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import os
import shutil
import subprocess
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
CHROME = Path(os.environ.get("CHROME_BIN") or shutil.which("google-chrome") or shutil.which("chromium") or shutil.which("chromium-browser") or "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
OUT = ROOT / "store-screenshots" / "v5.0.0"

HEALTHY = [
    {"status": "pass", "label": "Pendo Agent Loaded"},
    {"status": "pass", "label": "Pendo Ready"},
    {"status": "pass", "label": "Visitor ID"},
    {"status": "pass", "label": "Account ID"},
]
SAMPLE_VALUES = {"pendoLoaded": True, "ready": True, "visitorPresent": True, "visitorAnonymous": False,
                 "accountPresent": True, "visitorFieldCount": 6, "accountFieldCount": 4,
                 "version": "2.348.0_prod-io", "realm": "US"}

SCENES = [
    {
        "name": "01-main",
        "title": "Your Pendo checks,<br>on one screen.",
        "intro": "See the install grade, open the Pendo Debugger, and copy the visitor and account IDs from one view.",
        "features": [
            ("A clear starting point", "An A-to-F grade and a plain-language status."),
            ("The debugger, one click away", "Toggle Pendo's on-page debugger without the console."),
            ("IDs you can copy, never kept", "Shown while the popup is open. Never stored or sent.")
        ],
        "values": SAMPLE_VALUES,
        "ids": {"visitorId": "visitor_demo_42", "accountId": "account_demo_17"},
        "checks": HEALTHY,
        "setup": None,
        "ask": False, "declined": True
    },
    {
        "name": "02-issues",
        "title": "Every issue,<br>with the fix.",
        "intro": "Each finding says what is wrong, why it matters, and how to fix it, with a link to Pendo's docs.",
        "features": [
            ("One box, one copy", "Copy every issue and fix for a ticket or a chat."),
            ("Grades that mean something", "An A means there is nothing left to fix."),
            ("IDs in the copy, nowhere else", "Copied issues include the visitor and account IDs. Never stored or sent.")
        ],
        "values": dict(SAMPLE_VALUES, version="1.9.0", accountPresent=False, visitorFieldCount=3, accountFieldCount=0),
        "ids": {"visitorId": "visitor_demo_42", "accountId": None},
        "checks": [
            {"status": "pass", "label": "Pendo Agent Loaded"},
            {"status": "pass", "label": "Pendo Ready"},
            {"status": "pass", "label": "Visitor ID"},
            {"status": "warn", "label": "Account ID", "detail": "No account ID found"},
            {"status": "warn", "label": "Agent Version", "detail": "Pre-2.x agent"},
        ],
        "setup": None,
        "ask": False, "declined": True, "full": True
    },
    {
        "name": "03-auto-check",
        "title": "Automatic checks.<br>Asked once.",
        "intro": "Allow it and Health Check checks each Pendo page in the background, with the issue count on the toolbar icon.",
        "features": [
            ("Your choice, once", "Allow or No thanks. You can turn it on later from the footer."),
            ("Permission only when you allow it", "Chrome asks for website access when you press Allow."),
            ("Counts only", "Background checks keep issue counts, never IDs or metadata.")
        ],
        "values": SAMPLE_VALUES,
        "ids": {"visitorId": "visitor_demo_42", "accountId": "account_demo_17"},
        "checks": HEALTHY,
        "setup": None,
        "ask": True, "declined": False
    }
]


def build_page(scene):
    markup = (ROOT / "popup.html").read_text().split("<body>", 1)[1].split('<script src="popup.js"></script>', 1)[0]
    css = (ROOT / "popup.css").read_text()
    source = (ROOT / "popup.js").read_text()
    # Reuse actual score + UI renderers, excluding extension startup, telemetry,
    # tool event handlers and page-injected diagnostic functions.
    renderers = source[source.index("function computeGrade("):source.index("// --- Wireup: refresh, footer")]
    features = "".join('<div class="feature"><span class="dot"></span><div><h2>' + title + '</h2><p>' + body + '</p></div></div>' for title, body in scene["features"])
    fixture = """
      window.__lastValues = VALUES;
      v5Ids = IDS;
      document.getElementById('loading').classList.remove('is-active');
      document.getElementById('content').style.display = 'block';
      var checks = CHECKS;
      var issues = v4BuildIssues(checks, null, window.__lastValues);
      v4RenderIdentity(window.__lastValues);
      v4RenderIssuesList(issues);
      renderGradeCard(computeGrade(checks, []));
      document.getElementById('auto-check-ask').style.display = ASK ? '' : 'none';
      document.getElementById('auto-check-later').style.display = DECLINED ? '' : 'none';
      requestAnimationFrame(function () {
        var shell = document.querySelector('.ui-shell');
        // Show the whole popup for this scene instead of a scrolled view,
        // so no row is cut at the edge of the scroll area.
        if (FULL) Array.prototype.forEach.call(document.querySelectorAll('.ph-body'), function (b) { b.style.maxHeight = 'none'; b.style.overflow = 'visible'; });
        var h = shell.offsetHeight, k = Math.min(1.30, 720 / h);
        shell.style.transform = 'scale(' + k + ')';
        shell.style.left = Math.round(960 - 192 * k) + 'px';
        shell.style.top = Math.round((800 - h * k) / 2) + 'px';
        document.documentElement.dataset.ready = 'true';
      });
    """.replace("VALUES", json.dumps(scene["values"])).replace("IDS", json.dumps(scene["ids"])).replace("CHECKS", json.dumps(scene["checks"])).replace("ASK", json.dumps(scene["ask"])).replace("DECLINED", json.dumps(scene["declined"])).replace("FULL", json.dumps(scene.get("full", False)))
    composition = """
      body { width:1280px; height:800px; overflow:hidden; background:#F7F8FB; font-family:var(--sans); }
      .stage { position:relative; width:1280px; height:800px; overflow:hidden; }
      .glow { position:absolute; width:740px; height:740px; left:600px; top:40px; background:radial-gradient(circle, #FDE9F0 0%, #F7F8FB 69%); }
      .identity { position:absolute; left:76px; top:63px; display:flex; align-items:center; gap:12px; font-weight:750; font-size:21px; color:#1A1A24; }
      .identity-mark { width:31px; height:31px; display:flex; align-items:center; justify-content:center; background:#EB4778; color:white; }
      .identity-mark svg { display:block; }
      .release { position:absolute; top:113px; left:76px; font-size:11px; font-weight:750; letter-spacing:2px; color:#C9335F; }
      .copy { position:absolute; left:76px; top:181px; width:548px; }
      .copy h1 { margin:0 0 24px; color:#1A1A24; font-size:51px; letter-spacing:-1.8px; line-height:1.07; font-weight:800; }
      .intro { width:500px; margin:0; font-size:19px; line-height:1.52; color:#585965; }
      .features { margin-top:34px; display:flex; flex-direction:column; gap:23px; }
      .feature { display:flex; gap:13px; align-items:flex-start; }
      .dot { flex:0 0 8px; width:8px; height:8px; background:#EB4778; margin-top:7px; }
      .feature h2 { margin:0 0 5px; color:#252630; font-size:16px; letter-spacing:-.15px; font-weight:700; }
      .feature p { margin:0; color:#696A76; font-size:14px; line-height:1.45; max-width:475px; }
      .ui-shell ::-webkit-scrollbar { display:none; }
      .ui-shell { position:absolute; left:711px; top:80px; width:384px; transform:scale(1.30); transform-origin:top left; border:1px solid #E1E1E8; background:white; overflow:hidden; box-shadow:0 20px 55px #3432471A,0 4px 12px #3432470C; }
      .legal { position:absolute; left:76px; bottom:54px; color:#767783; font-size:11px; line-height:1.7; }
      .legal b { color:#50515B; font-weight:600; }
    """
    return '<!doctype html><html><head><meta charset="utf-8"><style>' + css + composition + '</style></head><body><main class="stage"><div class="glow"></div><div class="identity"><span class="identity-mark"><svg width="21" height="21" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M10 5h4v5h5v4h-5v5h-4v-5H5v-4h5z"/></svg></span>Pendo Health Check</div><div class="release">VERSION 5.0.0</div><section class="copy"><h1>' + scene["title"] + '</h1><p class="intro">' + scene["intro"] + '</p><div class="features">' + features + '</div></section><div class="ui-shell">' + markup + '</div><div class="legal"><b>Independent tool. Not affiliated with or endorsed by Pendo.</b><br>Example data shown. Available fields and findings vary by page.</div></main><script>' + renderers.replace('</script', '<\\/script') + fixture + '</script></body></html>'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--chrome', type=Path, default=CHROME)
    parser.add_argument('--html-dir', type=Path, help='Write offline fixture HTML only, for another browser test renderer')
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    if args.html_dir:
        args.html_dir.mkdir(parents=True, exist_ok=True)
        for scene in SCENES:
            html = args.html_dir / (scene['name'] + '.html')
            html.write_text(build_page(scene))
            print(str(html))
        return
    if not args.chrome.is_file():
        parser.error("Chrome was not found. Supply --chrome /path/to/chrome or CHROME_BIN.")
    with TemporaryDirectory(prefix='pendo-store-render-') as tmp:
        temp = Path(tmp)
        for scene in SCENES:
            html = temp / (scene['name'] + '.html')
            html.write_text(build_page(scene))
            png = OUT / (scene['name'] + '.png')
            command = [str(args.chrome), '--headless', '--no-first-run', '--no-default-browser-check', '--disable-extensions', '--disable-background-networking', '--disable-component-update', '--disable-sync', '--metrics-recording-only', '--hide-scrollbars', '--force-device-scale-factor=1', '--window-size=1280,800', '--virtual-time-budget=1200', '--user-data-dir=' + str(temp / ('profile-' + scene['name'])), '--screenshot=' + str(png), html.as_uri()]
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=45)
            if result.returncode:
                raise RuntimeError("Chrome exited " + str(result.returncode) + ": " + result.stderr.decode(errors='replace')[-2500:])
            with Image.open(png) as image:
                if image.size != (1280, 800):
                    raise RuntimeError('Unexpected screenshot size: ' + str(image.size))
                image.convert('RGB').save(png)
            print(str(png))

if __name__ == '__main__':
    main()
