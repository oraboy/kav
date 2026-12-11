#!/usr/bin/env python3
"""Assemble lettered panels into (a) classic pages and (b) a phone carousel.

Page format: a cell is 4:5; a panel spans 1, 2 or 3 cells; a page is 3 columns of cells,
as many rows as the layout lists. A panel is centre-cropped to its slot only when its lettering
stays whole; else its phone lettering, else the whole panel scaled to fit. A row of fewer than
three cells fills the width at the panels' own shape (taller, never cropped). For
the carousel every panel becomes one 1080x1350 JPEG, wide panels cropped to their centre
4:5 (the safe zone the lettering was placed in); <panel>.phone.png is used instead of
<panel>.png when present. Rows run right to left by default (layout "dir": "ltr" flips).

Reads stories/<story>/chapters/<chapter>/panels/<panel-id>.png and writes
.../pages/<page-id>.png plus .../pages/carousel/<seq>-<panel-id>.jpg (the carousel folder
is wiped first). See tools/examples/layout.example.json.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO, resolve  # noqa: E402


def lettering_box(panels, pid, lettered):
    """Where the words are on a lettered panel: the box of pixels that differ from the picked,
    unlettered take its lettering spec names. None when that cannot be told."""
    from PIL import Image, ImageChops
    spec = panels / "lettering" / f"{pid}.json"
    try:
        src = json.loads(spec.read_text(encoding="utf-8")).get("panel", "")
        # letter.py roots a relative panel path in the story folder (chapters/chNN/panels/..)
        raw = next(p for p in ([Path(src)] if Path(src).is_absolute() else
                               [panels.parents[2] / src, panels.parent / src, panels / src]) if p.is_file())
        base = Image.open(raw).convert("RGB").resize(lettered.size)
    except Exception:
        return None
    diff = ImageChops.difference(lettered, base).convert("L").point(lambda v: 255 if v > 48 else 0)
    return diff.getbbox()


def crop_box(size, w, h):
    W, H = size
    r = w / h
    nw, nh = (round(H * r), H) if W / H > r else (W, round(W / r))
    x0, y0 = (W - nw) // 2, (H - nh) // 2
    return (x0, y0, x0 + nw, y0 + nh)


def inside(box, crop):
    return box is None or (box[0] >= crop[0] and box[1] >= crop[1] and box[2] <= crop[2] and box[3] <= crop[3])


def place(panels, pid, w, h, bg):
    """The panel for a w x h slot without ever cutting its lettering: the centre crop when the
    words stay whole; else the phone lettering (placed for the centre crop); else the whole
    panel scaled to fit, on the page colour (a stretched row once cut captions and heads, Dec 2026)."""
    from PIL import Image
    src = Image.open(panels / f"{pid}.png").convert("RGB")
    crop = crop_box(src.size, w, h)
    if inside(lettering_box(panels, pid, src), crop):
        return fit(src, w, h)
    phone = panels / f"{pid}.phone.png"
    if phone.exists():
        ph = Image.open(phone).convert("RGB")
        if inside(lettering_box(panels, pid, ph), crop_box(ph.size, w, h)):
            return fit(ph, w, h)
    print(f"  {pid}: its lettering would be cut in a {w}x{h} slot, so the whole panel is scaled to fit")
    k = min(w / src.width, h / src.height)
    small = src.resize((round(src.width * k), round(src.height * k)), Image.Resampling.LANCZOS)
    out = Image.new("RGB", (w, h), bg)
    out.paste(small, ((w - small.width) // 2, (h - small.height) // 2))
    return out


def fit(im, w, h):
    """Resize + centre-crop to exactly w x h."""
    from PIL import Image
    r = w / h
    W, H = im.size
    if W / H > r:
        nw, nh = round(H * r), H
    else:
        nw, nh = W, round(W / r)
    x0, y0 = (W - nw) // 2, (H - nh) // 2
    return im.crop((x0, y0, x0 + nw, y0 + nh)).resize((w, h), Image.Resampling.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("layout", help="layout JSON (usually stories/<slug>/chapters/chNN/pages/layout.json)")
    a = ap.parse_args()
    from PIL import Image
    spec = json.loads(resolve(a.layout).read_text(encoding="utf-8"))
    ch = REPO / "stories" / spec["story"] / "chapters" / spec["chapter"]
    panels = ch / "panels"
    out = ch / "pages"
    # Wipe the carousel folder: files are named <seq>-<panel>.jpg, so a layout change
    # leaves the previous numbering behind and the reader would show a panel twice.
    if (out / "carousel").is_dir():
        for stale in (out / "carousel").glob("*.jpg"):
            stale.unlink()
    (out / "carousel").mkdir(parents=True, exist_ok=True)
    PW, G = spec.get("page_width", 2400), spec.get("gutter", 36)
    cw = (PW - 4 * G) // 3
    chh = round(cw * 5 / 4)
    bg = tuple(spec.get("background", (17, 21, 28)))
    rtl = spec.get("dir", "rtl") != "ltr"

    missing = [pid for page in spec["pages"] for row in page["rows"] for pid, _ in row
               if not (panels / f"{pid}.png").exists()]
    if missing:
        sys.exit(f"Missing lettered panels in {panels}: {', '.join(missing)}")

    def row_height(row):
        # A row whose cells add up to less than three fills the width at the panels' own shape,
        # so it is taller, never cropped: a page has no hole and no panel loses its words.
        total = sum(c for _, c in row)
        if total >= 3:
            return chh, None
        room = PW - (len(row) + 1) * G
        aspects = []
        for pid, _ in row:
            with Image.open(panels / f"{pid}.png") as s_:
                aspects.append(s_.width / s_.height)
        h = round(room / sum(aspects))
        return h, [round(h * a) for a in aspects]

    seq = 0
    for page in spec["pages"]:
        rows = page["rows"]
        heights = [row_height(r) for r in rows]
        PH = G + sum(h + G for h, _ in heights)
        im = Image.new("RGB", (PW, PH), bg)
        y = G
        for row, (rh, widths) in zip(rows, heights):
            # Right-to-left books: the first panel of a row sits at the right edge. Rows in
            # the layout are always listed in reading order.
            x = PW - G if rtl else G
            for i, (pid, cells) in enumerate(row):
                w = widths[i] if widths else cells * cw + (cells - 1) * G
                if rtl:
                    x -= w
                src = Image.open(panels / f"{pid}.png").convert("RGB")
                im.paste(place(panels, pid, w, rh, bg), (x, y))
                x = x - G if rtl else x + w + G
                seq += 1
                # A wide panel can carry a second lettering pass for the phone: balloons that
                # hug the frame edge must hug the centre-crop edge there, not the page edge.
                phone = panels / f"{pid}.phone.png"
                psrc = Image.open(phone).convert("RGB") if phone.exists() else src
                fit(psrc, 1080, 1350).save(out / "carousel" / f"{seq:02d}-{pid}.jpg", quality=92)
            y += rh + G
        im.save(out / f"{page['id']}.png")
        print(f"{page['id']}: {im.size}, {sum(len(r) for r in rows)} panels")
    print(f"carousel: {seq} images in {out / 'carousel'}")


if __name__ == "__main__":
    main()
