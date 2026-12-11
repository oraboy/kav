#!/usr/bin/env python3
"""The book as one PDF: the trailer as its cover, then every page in reading order.

    python3 tools/make_pdf.py --story <slug> [--chapters ch01 ch02] [--max-mb 19] [--no-cover]

Pages come from stories/<slug>/chapters/chNN/pages/pNN.png (assemble them first). Chrome does the
work, not Pillow, so it runs on any install that letters panels: each page is re-encoded as JPEG
inside Chrome and printed one picture per PDF page, at the page's own shape. If the file comes out
over --max-mb (default 19, under the 20 MB attachment limit) it is redone smaller, up to five tries.

Right-to-left books (story.json dir/lang) keep page 1 first and are marked right-to-left, so a
viewer that shows two pages side by side puts them in Hebrew/Arabic order (needs pypdf; without it
the order is still right, only the side-by-side hint is missing).

Writes stories/<slug>/package/<slug>.pdf and package/download/index.html: the trailer page with
"Download the trailer" and "Download the PDF". A plain link to a file does nothing inside an
artifact, so publish that page with the files it names (printed at the end) and declare the
`downloads` capability on it.
"""
import argparse
import base64
import html as H
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402
import chrome  # noqa: E402

RTL = {"he", "ar", "fa", "ur", "yi"}
WIDTH_CSS = 816  # 8.5in at 96 css px/in: a normal page width in a PDF viewer
# The buttons only work for the author (people with the link get no downloads), so they are
# Story Tool interface: always English, whatever the book's language.
LABELS = ("Download the trailer", "Download the PDF", "The download didn't go through.")


def png_size(p):
    with open(p, "rb") as f:
        head = f.read(24)
    if head[:8] == b"\x89PNG\r\n\x1a\n":
        return int.from_bytes(head[16:20], "big"), int.from_bytes(head[20:24], "big")
    from PIL import Image  # reading a size needs no JPEG encoder
    with Image.open(p) as im:
        return im.size


def page_files(d):
    return sorted((p for p in (d / "pages").glob("p*.png") if re.fullmatch(r"p\d+", p.stem)),
                  key=lambda p: int(p.stem[1:]))


def book_html(images, quality, max_px):
    css, body = [], []
    for i, (src, (w, h)) in enumerate(images):
        hh = round(WIDTH_CSS * h / w)
        css.append(f"@page p{i}{{size:{WIDTH_CSS}px {hh}px;margin:0}}"
                   f".p{i}{{page:p{i};width:{WIDTH_CSS}px;height:{hh}px}}")
        data = base64.b64encode(Path(src).read_bytes()).decode()
        mime = "image/jpeg" if src.suffix.lower() in (".jpg", ".jpeg") else "image/png"
        body.append(f'<div class="pg p{i}"><img src="data:{mime};base64,{data}"></div>')
    # On load (every picture decoded), redraw each one as a JPEG, synchronously: no await, so Chrome
    # cannot see the page as idle and print it before the swap.
    js = f"""
window.addEventListener("load", () => {{
  for (const img of Array.from(document.images)) {{
    const s = Math.min(1, {max_px} / Math.max(img.naturalWidth, img.naturalHeight));
    const c = document.createElement("canvas");
    c.width = Math.round(img.naturalWidth * s); c.height = Math.round(img.naturalHeight * s);
    const g = c.getContext("2d"); g.fillStyle = "#fff"; g.fillRect(0, 0, c.width, c.height);
    g.drawImage(img, 0, 0, c.width, c.height);
    img.src = c.toDataURL("image/jpeg", {quality});
  }}
  document.title = "ready";
}});"""
    return ("<!doctype html><html><head><meta charset='utf-8'><style>"
            "html,body{margin:0;padding:0}.pg{break-after:page;overflow:hidden}.pg:last-child{break-after:auto}"
            "img{display:block;width:100%;height:100%;object-fit:contain}" + "".join(css)
            + f"</style></head><body>{''.join(body)}<script>{js}</script></body></html>")


def print_pdf(html_file, out):
    cmd = [chrome.find_chrome(), "--headless=new", f"--print-to-pdf={Path(out).resolve()}",
           "--no-pdf-header-footer", "--print-to-pdf-no-header", "--disable-gpu", "--no-first-run",
           "--no-default-browser-check", "--virtual-time-budget=60000", Path(html_file).resolve().as_uri()]
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        cmd.insert(2, "--no-sandbox")
    if Path(out).exists():
        Path(out).unlink()
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    if not Path(out).exists():
        sys.exit(f"Chrome could not print the PDF ({r.returncode}):\n{r.stderr[-800:]}")


def mark_rtl(pdf):
    try:
        from pypdf import PdfReader, PdfWriter
    except ImportError:
        return False
    import logging
    logging.getLogger("pypdf").setLevel(logging.ERROR)  # Chrome's PDFs trip a harmless xref warning
    w = PdfWriter(clone_from=PdfReader(str(pdf)))
    w.create_viewer_preferences().direction = "/R2L"
    tmp = pdf.with_suffix(".tmp.pdf")
    with open(tmp, "wb") as f:
        w.write(f)
    tmp.replace(pdf)
    return True


def story_meta(sd):
    try:
        meta = json.loads((sd / "story.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        meta = {}
    lang = meta.get("lang", "en")
    return meta.get("title") or sd.name, lang, meta.get("dir") or ("rtl" if lang in RTL else "ltr")


def download_page(sd):
    """package/download/index.html: the trailer page, with a download button for the trailer and,
    once it exists, the PDF. Written by trailer_card.py and by this tool. Returns the files to
    publish with it, as publish_files entries."""
    title, lang, direction = story_meta(sd)
    trailer = sd / "package" / "trailer.png"
    pdf = sd / "package" / f"{sd.name}.pdf"
    has_trailer, pdf_name = trailer.is_file(), (pdf.name if pdf.is_file() else "")
    out_dir = sd / "package" / "download"
    lab = LABELS
    btns = ((f'<button data-f="trailer.png" data-n="{H.escape(sd.name)}-trailer.png">{lab[0]}</button>'
             if has_trailer else "")
            + (f'<button data-f="{H.escape(pdf_name)}" data-n="{H.escape(pdf_name)}">{lab[1]}</button>' if pdf_name else ""))
    pic = '<img src="trailer.png" alt="">' if has_trailer else f"<h1>{H.escape(title)}</h1>"
    page = f"""<!DOCTYPE html>
<html lang="{H.escape(lang)}" dir="{direction}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{H.escape(title)}</title>
<style>body{{margin:0;background:#0f1520;display:flex;flex-direction:column;align-items:center;gap:16px;padding:16px;font-family:system-ui,sans-serif;color:#f4ecd6}}
img{{max-width:100%;max-height:85vh;box-shadow:0 4px 24px #0008}}
button{{color:#f4ecd6;background:#2a3446;padding:10px 18px;border-radius:8px;border:0;font-size:15px;cursor:pointer;margin:4px}}
#btns{{display:none}}#msg{{font-size:13px;opacity:.7;min-height:1em}}</style></head>
<body>{pic}
<div id="btns">{btns}</div>
<div id="msg"></div>
<script>
(async () => {{
  const dl = await claude.use("downloads");
  if (!dl) return;
  const btns = document.getElementById("btns"), msg = document.getElementById("msg");
  btns.style.display = "block";
  btns.querySelectorAll("button").forEach(b => b.addEventListener("click", async () => {{
    msg.textContent = "…";
    try {{
      const data = await (await fetch(b.dataset.f)).blob();
      await dl.save({{filename: b.dataset.n, data}});
      msg.textContent = "";
    }} catch (e) {{ if (!e || e.code !== "declined") msg.textContent = {json.dumps(lab[2], ensure_ascii=False)}; else msg.textContent = ""; }}
  }}));
}})();
</script></body></html>
"""
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "index.html").write_text(page, encoding="utf-8")
    files = [{"as": "index.html", "path": str((out_dir / "index.html").resolve())}]
    if pdf_name:
        files.append({"as": pdf_name, "path": str(pdf.resolve())})
    if has_trailer:
        files.append({"as": "trailer.png", "path": str(trailer.resolve())})
    return files


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--story", required=True)
    ap.add_argument("--chapters", nargs="*", default=None, help="default: every chapter with pages")
    ap.add_argument("--max-mb", type=float, default=19.0)
    ap.add_argument("--no-cover", action="store_true", help="leave the trailer off the front")
    ap.add_argument("--out", default="", help="default: stories/<slug>/package/<slug>.pdf")
    a = ap.parse_args(argv)

    sd = REPO / "stories" / a.story
    if not sd.is_dir():
        sys.exit(f"no story at stories/{a.story}")
    title, lang, direction = story_meta(sd)
    chs = sorted(d for d in (sd / "chapters").glob("ch[0-9]*") if d.is_dir()) if (sd / "chapters").is_dir() else []
    if a.chapters:
        chs = [d for d in chs if d.name[:4] in {c[:4] for c in a.chapters}]
    pages = [p for d in chs for p in page_files(d)]
    if not pages:
        sys.exit("No pages yet. Assemble the chapter's pages first (tools/assemble.py).")
    trailer = sd / "package" / "trailer.png"
    images = ([trailer] if trailer.is_file() and not a.no_cover else []) + pages
    sized = [(p, png_size(p)) for p in images]

    out = Path(a.out) if a.out else sd / "package" / f"{a.story}.pdf"
    out.parent.mkdir(parents=True, exist_ok=True)
    limit = a.max_mb * 1024 * 1024
    quality, max_px = 0.88, 2200
    with tempfile.TemporaryDirectory() as td:
        page = Path(td) / "book.html"
        for attempt in range(5):
            page.write_text(book_html(sized, quality, max_px), encoding="utf-8")
            print_pdf(page, out)
            size = out.stat().st_size
            print(f"  try {attempt + 1}: {size / 1048576:.1f} MB (quality {quality:.2f}, up to {max_px}px)")
            if size <= limit:
                break
            shrink = (limit / size) ** 0.5
            max_px = max(1000, int(max_px * min(0.9, shrink * 1.05)))
            quality = max(0.6, quality - 0.08)
        else:
            print(f"  still over {a.max_mb:g} MB after five tries; sending it as it is")
    rtl = direction == "rtl" and mark_rtl(out)
    files = download_page(sd) if out == sd / "package" / f"{a.story}.pdf" else []

    n_cover = 1 if images and images[0] == trailer else 0
    print(f"wrote {out} ({out.stat().st_size / 1048576:.1f} MB, {len(pages)} pages"
          + (", trailer as cover" if n_cover else "") + (", marked right-to-left" if rtl else "") + ")")
    if files:
            print("publish: " + json.dumps({"files": files, "capabilities": {"downloads": True}}, ensure_ascii=False))


if __name__ == "__main__":
    main()
