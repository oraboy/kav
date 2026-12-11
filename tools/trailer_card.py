#!/usr/bin/env python3
"""The trailer: one image, sized for Instagram and the like, that sells the story.

    python3 tools/trailer_card.py --story <slug> --hero <image> --line "<one-liner>" [--size post|story|square]

A hero image (a panel without lettering, usually), the story's title, a one-liner that hooks
without giving away the ending, and a small "Made with Kav" footer. Text is real text rendered by
Chrome, so Hebrew and Arabic come out right. Writes stories/<slug>/package/trailer.png
(and trailer.html, the page it was rendered from), plus package/download/index.html: the page to
publish as the trailer artifact, with download buttons (a plain file link does nothing in an
artifact). Publish it with the files printed on the "publish:" line and declare `downloads`.

Sizes: post 1080x1350 (4:5, the Instagram feed, default) · story 1080x1920 (9:16) · square 1080x1080.
"""
import argparse
import html as H
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402
import chrome  # noqa: E402

SIZES = {"post": (1080, 1350), "story": (1080, 1920), "square": (1080, 1080)}
RTL = {"he", "ar", "fa", "ur", "yi"}
FOOTER = {"he": "נוצר עם Kav", "en": "Made with Kav"}


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--story", required=True)
    ap.add_argument("--hero", required=True, help="the hero image (a panel without lettering)")
    ap.add_argument("--line", default="", help="the one-liner, in the book's language (default: the intention)")
    ap.add_argument("--title", default="", help="default: story.json title")
    ap.add_argument("--size", choices=SIZES, default="post")
    ap.add_argument("--footer", default="Made with Kav")
    ap.add_argument("--out", default="", help="default: stories/<slug>/package/trailer.png")
    a = ap.parse_args(argv)

    sd = REPO / "stories" / a.story
    try:
        meta = json.loads((sd / "story.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    lang = meta.get("lang", "en")
    direction = meta.get("dir") or ("rtl" if lang in RTL else "ltr")
    title = a.title or meta.get("title") or a.story
    line = a.line
    if not line and (sd / "story.md").is_file():
        m = re.search(r"(?m)^\*\*Intention:\*\*\s*(.+)$", (sd / "story.md").read_text(encoding="utf-8"))
        line = m.group(1).strip() if m else ""
    hero = Path(a.hero) if Path(a.hero).is_absolute() else (REPO / a.hero)
    if not hero.is_file():
        hero = sd / a.hero
    if not hero.is_file():
        sys.exit(f"no hero image at {a.hero}")
    w, h = SIZES[a.size]
    out = Path(a.out) if a.out else sd / "package" / "trailer.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    page = f"""<!doctype html><html lang="{H.escape(lang)}" dir="{direction}"><head><meta charset="utf-8">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Karantina:wght@700&family=Rubik:wght@400;500&display=swap">
<style>
*{{box-sizing:border-box}}
html,body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:#0f1720}}
.card{{position:relative;width:{w}px;height:{h}px;color:#f4ecd6;font-family:'Rubik','Arial Hebrew',sans-serif}}
.hero{{position:absolute;inset:0 0 {int(h * .22)}px 0;background:url("{hero.resolve().as_uri()}") center/cover no-repeat}}
.fade{{position:absolute;inset:0;background:linear-gradient(to bottom,rgba(15,23,32,0) 45%,rgba(15,23,32,.85) 68%,#0f1720 78%)}}
.txt{{position:absolute;left:64px;right:64px;bottom:{int(h * .085)}px;text-align:center}}
h1{{font-family:'Karantina','Rubik',sans-serif;font-weight:700;font-size:{int(w * .13)}px;line-height:.9;margin:0 0 22px;unicode-bidi:plaintext}}
p{{font-size:{int(w * .036)}px;line-height:1.45;margin:0 auto;max-width:30ch;color:#e6dcc2;unicode-bidi:plaintext}}
.foot{{position:absolute;left:0;right:0;bottom:{int(h * .03)}px;text-align:center;font-size:{int(w * .022)}px;letter-spacing:.06em;color:#cfc2a3;opacity:.8;direction:ltr}}
</style></head><body><div class="card"><div class="hero"></div><div class="fade"></div>
<div class="txt"><h1 dir="auto">{H.escape(title)}</h1>{f'<p dir="auto">{H.escape(line)}</p>' if line else ''}</div>
<div class="foot">{H.escape(a.footer)}</div></div></body></html>"""
    page_file = out.with_suffix(".html")
    page_file.write_text(page, encoding="utf-8")
    chrome.screenshot(page_file, out, w, h, scale=1)
    print(f"wrote {out} ({w}x{h})")
    if not a.out:  # the trailer page: the image with download buttons (and the PDF, once made)
        import make_pdf
        files = make_pdf.download_page(sd)
        print("publish: " + json.dumps({"files": files, "capabilities": {"downloads": True}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
