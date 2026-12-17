#!/usr/bin/env python3
"""ai-receipts: render the weekly infographic card (1080 x 1350, LinkedIn portrait) to PNG.

  python3 render_card.py --data card.json --out card.png [--theme theme.json]

card.json  the week's numbers and words (see references/card-schema.md)
theme.json optional brand: colours, font files, backdrop photo. Without it the card uses a
           neutral theme and system fonts, so it works on any machine.

Rendering needs Google Chrome or Chromium (headless). Every number is set as real type, never
painted by an image model, so the card can be checked line by line against the report.
"""
import argparse, base64, html, json, os, shutil, subprocess, sys, tempfile

DEFAULT_THEME = {
    "ground": "#FFFFFF", "panel": "#F7F8FA", "ink": "#0B1215", "muted": "#5B6472", "border": "#E5E7EB",
    "label": "#0B6E78", "you_bar": "#22C3B5", "people_bar": "#D5DAE0",
    "segments": ["#22C3B5", "#F6B73C", "#FF6B5A", "#0B1215", "#9AA4B2", "#D5DAE0", "#5B6472"],
    "deep": "#08262A", "deep_label": "#7FE3D4", "font_sans": None, "font_mono": None, "backdrop": None,
}

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome", "chromium", "chromium-browser", "chrome",
    os.path.join(os.environ.get("PROGRAMFILES", r"C:\Program Files"), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("PROGRAMFILES(X86)", r"C:\Program Files (x86)"), "Google", "Chrome", "Application", "chrome.exe"),
    os.path.join(os.environ.get("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"),
]


def b64(path, mime):
    with open(os.path.expanduser(path), "rb") as f:
        return f"data:{mime};base64," + base64.b64encode(f.read()).decode()


def esc(x):
    return html.escape(str(x))


def build(d, t):
    fonts = ""
    if t.get("font_sans"):
        fonts += f"@font-face{{font-family:'CardSans';src:url({b64(t['font_sans'],'font/woff2')}) format('woff2');font-weight:100 900}}"
    if t.get("font_mono"):
        fonts += f"@font-face{{font-family:'CardMono';src:url({b64(t['font_mono'],'font/woff2')}) format('woff2');font-weight:100 900}}"
    sans = "'CardSans', 'Inter', -apple-system, 'Helvetica Neue', Arial, sans-serif"
    mono = "'CardMono', ui-monospace, 'SF Mono', Menlo, monospace"
    bg = f"background-image:linear-gradient(180deg, {t['deep']}4D, {t['deep']}99 45%, {t['deep']}E0 100%), url({b64(t['backdrop'],'image/jpeg')});" if t.get("backdrop") else ""

    rows = d["compare"]
    top = max(r["hours"] for r in rows) or 1
    bars = ""
    for r in rows:
        w = max(r["hours"] / top * 100, 1.2)
        colour = t["you_bar"] if r.get("you") else t["people_bar"]
        bars += f"""<div class="row"><div class="rl"><div class="rn">{esc(r['name'])}</div><div class="rs">{esc(r['sub'])}</div></div>
        <div class="track"><div class="bar" style="width:{w:.1f}%;background:{colour}"></div></div>
        <div class="rv{' you' if r.get('you') else ''}">{esc(r['value'])}</div></div>"""

    segs, legend = "", ""
    for i, (name, pct) in enumerate(d["categories"]):
        c = t["segments"][i % len(t["segments"])]
        segs += f'<div style="width:{pct}%;background:{c}"></div>'
        legend += f'<div class="lg"><span class="sw" style="background:{c}"></span>{esc(name)} <b>{pct}%</b></div>'

    status = "".join(f'<div class="st"><div class="sn">{esc(n)}</div><div class="sl">{esc(l)}</div></div>' for n, l in d["status"])

    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>{fonts}
*{{box-sizing:border-box;margin:0;padding:0}}
html,body{{width:1080px;height:1350px;background:{t['ground']};color:{t['ink']};font-family:{sans}}}
.card{{width:1080px;height:1350px;display:flex;flex-direction:column}}
.top{{padding:64px 72px 0}}
.label{{font-family:{mono};font-size:20px;letter-spacing:.08em;text-transform:uppercase;color:{t['label']};font-weight:500}}
h1{{font-size:64px;line-height:1.04;letter-spacing:-.045em;font-weight:600;margin-top:22px}}
.lede{{font-size:24px;line-height:1.45;color:{t['muted']};margin-top:18px;max-width:900px}}
.stats{{display:flex;gap:16px;margin-top:38px}}
.st{{flex:1;border:1px solid {t['border']};border-radius:14px;padding:20px 22px;background:{t['ground']}}}
.st:first-child{{background:{t['panel']}}}
.sn{{font-size:52px;font-weight:600;letter-spacing:-.04em;line-height:1}}
.sl{{font-size:19px;color:{t['muted']};margin-top:8px}}
.sec{{padding:0 72px;margin-top:40px}}
.h2{{font-family:{mono};font-size:18px;letter-spacing:.08em;text-transform:uppercase;color:{t['muted']};margin-bottom:18px}}
.row{{display:grid;grid-template-columns:250px 1fr 210px;align-items:center;gap:20px;margin-bottom:16px}}
.rn{{font-size:24px;font-weight:600;letter-spacing:-.02em}}
.rs{{font-size:17px;color:{t['muted']};margin-top:2px}}
.track{{height:30px;background:{t['panel']};border-radius:8px;overflow:hidden;border:1px solid {t['border']}}}
.bar{{height:100%;border-radius:7px}}
.rv{{font-size:24px;font-weight:600;letter-spacing:-.02em;text-align:right}}
.rv.you{{color:{t['label']}}}
.stack{{display:flex;height:30px;border-radius:8px;overflow:hidden;gap:3px}}
.legend{{display:flex;flex-wrap:wrap;gap:10px 26px;margin-top:16px}}
.lg{{font-size:20px;display:flex;align-items:center;gap:9px;color:{t['ink']}}}
.lg b{{font-weight:600}}
.sw{{width:16px;height:16px;border-radius:4px;display:inline-block}}
.close{{margin-top:auto;background:{t['deep']};{bg}background-size:cover;background-position:center 40%;color:#fff;padding:150px 72px 44px}}
.cl{{font-family:{mono};font-size:19px;letter-spacing:.08em;text-transform:uppercase;color:{t['deep_label']}}}
.ct{{font-size:40px;font-weight:600;letter-spacing:-.035em;line-height:1.12;margin-top:14px;max-width:900px}}
.cf{{display:flex;justify-content:space-between;font-family:{mono};font-size:16px;color:rgba(255,255,255,.78);margin-top:30px;letter-spacing:.03em}}
</style></head><body><div class="card">
<div class="top"><div class="label">{esc(d['label'])}</div><h1>{esc(d['headline'])}</h1><div class="lede">{esc(d['lede'])}</div>
<div class="stats">{status}</div></div>
<div class="sec"><div class="h2">{esc(d['compare_title'])}</div>{bars}</div>
<div class="sec"><div class="h2">{esc(d['categories_title'])}</div><div class="stack">{segs}</div><div class="legend">{legend}</div></div>
<div class="close"><div class="cl">{esc(d['close_label'])}</div><div class="ct">{esc(d['close_text'])}</div>
<div class="cf"><span>{esc(d.get('footnote',''))}</span><span>{esc(d.get('credit',''))}</span></div></div>
</div></body></html>"""


def find_chrome():
    for c in CHROME_CANDIDATES:
        if os.path.exists(c) or shutil.which(c):
            return c if os.path.exists(c) else shutil.which(c)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--theme")
    a = ap.parse_args()
    d = json.load(open(a.data))
    t = dict(DEFAULT_THEME)
    if a.theme:
        t.update(json.load(open(a.theme)))
    page = build(d, t)
    html_path = os.path.splitext(a.out)[0] + ".html"
    open(html_path, "w").write(page)
    chrome = find_chrome()
    if not chrome:
        print(f"No Chrome found. Open {html_path} in a browser at 1080x1350 and screenshot it.")
        sys.exit(2)
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([chrome, "--headless", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                        "--force-device-scale-factor=1", "--window-size=1080,1350",
                        f"--screenshot={os.path.abspath(a.out)}", "file://" + os.path.abspath(html_path)],
                       check=True, capture_output=True, timeout=60)
    print(a.out)


if __name__ == "__main__":
    main()
