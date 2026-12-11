#!/usr/bin/env python3
"""Pages never cut lettering, and a short row leaves no hole.

Builds a throwaway chapter in a temporary story: 4:5 panels with a caption at the very top, a
wide 8:5 panel whose caption runs edge to edge set in one cell, and a last row of two. Then
checks that every panel's words appear whole on the page and that the last row fills the width.

    python3 tests/test_pages_lettering.py
"""
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))


def main():
    from PIL import Image, ImageDraw
    slug = "zz-pages-test-" + next(tempfile._get_candidate_names())
    sd = REPO / "stories" / slug
    pn = sd / "chapters" / "ch01" / "panels"
    (pn / "lettering").mkdir(parents=True)
    try:
        def panel(pid, w, h):
            raw = Image.new("RGB", (w, h), (70, 90, 120))
            ImageDraw.Draw(raw).ellipse((w // 3, h // 4, 2 * w // 3, h // 2), fill=(200, 160, 120))
            raw.save(pn / f"raw-{pid}.png")
            lettered = raw.copy()
            ImageDraw.Draw(lettered).rectangle((20, 20, w - 20, 160), fill=(250, 240, 210), outline=(0, 0, 0), width=6)
            lettered.save(pn / f"{pid}.png")
            (pn / "lettering" / f"{pid}.json").write_text(json.dumps({"panel": f"chapters/ch01/panels/raw-{pid}.png"}))
        for i in range(1, 9):
            panel(f"a{i}", 800, 1000)
        panel("wide", 1600, 1000)
        rows = [[["a1", 1], ["a2", 1], ["a3", 1]], [["a4", 1], ["wide", 1], ["a5", 1]], [["a6", 1], ["a7", 1], ["a8", 1]],
                [["a1", 1], ["a2", 1]]]
        layout = sd / "chapters" / "ch01" / "pages" / "layout.json"
        layout.parent.mkdir(parents=True)
        layout.write_text(json.dumps({"story": slug, "chapter": "ch01", "pages": [{"id": "p01", "rows": rows}]}))
        out = subprocess.run([sys.executable, str(REPO / "tools" / "assemble.py"), str(layout)],
                             capture_output=True, text=True)
        if out.returncode:
            print("FAIL: assemble.py failed\n" + out.stderr)
            sys.exit(1)
        page = Image.open(layout.parent / "p01.png").convert("RGB")
        def pixels(im):
            return im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata()
        cream = sum(1 for px in pixels(page) if px[0] > 240 and px[1] > 230 and 195 < px[2] < 225)
        bad = []
        if "wide: its lettering would be cut" not in out.stdout:
            bad.append("the wide panel in one cell was not kept whole (no scale-to-fit)")
        W = page.width
        last = page.crop((0, page.height - 60, W, page.height - 40))
        dark = sum(1 for px in pixels(last) if px == (17, 21, 28)) / (last.width * last.height)
        if dark > 0.2:
            bad.append(f"the last row leaves a hole ({dark:.0%} of it is page background)")
        if cream < 1000:
            bad.append("captions missing from the page")
        if bad:
            print("FAIL:\n  " + "\n  ".join(bad))
            sys.exit(1)
        print("ok: lettering kept whole (wide panel scaled to fit), short row fills the width")
    finally:
        shutil.rmtree(sd, ignore_errors=True)


if __name__ == "__main__":
    main()
