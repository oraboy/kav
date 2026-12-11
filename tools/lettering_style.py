#!/usr/bin/env python3
"""The story's lettering styles: how captions and balloons look, and how the text is split
between them. Kept in stories/<slug>/style/lettering.json; tools/letter.py reads it for every
panel of the story.

    python3 tools/lettering_style.py <slug> show
    python3 tools/lettering_style.py <slug> set <name> '<json>' [--use]   create or change a style
    python3 tools/lettering_style.py <slug> use <name>                     the story's default style
    python3 tools/lettering_style.py <slug> rename <name> <new-name>
    python3 tools/lettering_style.py <slug> remove <name>

"default" is Kav's own lettering: it is never set or changed, only chosen (use default). Every
style the author asks for gets its own name.
    python3 tools/lettering_style.py <slug> sample [<name>] [--panel <image>] [--lang he]

A style (all keys optional; what is left out keeps Kav's default):
    {"strategy": "mix" | "captions" | "balloons",
     "balloon": "classic" | "oval" | "box", classic: oval talk, cloud thought, burst shout, with a
                                             pointer; oval: the same shapes, no pointer; box: a plain
                                             box beside the speaker, no pointer
     "caption": {"fill": "#fdf6d8", "stroke": "black", "stroke_w": 7, "color": "black",
                 "font": "serif" | "sans" | "round" | "comic" | <CSS font-family>,
                 "size": 100, "weight": "bold", "radius": 0,
                 "layout": "band" (across the panel) | "compact" (a box around the words, centred),
                 "ornament": "flower" | "leaf" | "star" | "dot", "ornament_color": "#7a4a2a"},
     "speech":  {"fit": true, "size": 44, ...}  fit: an oval or box balloon hugs its words
     "speech":  {...same keys...}, "thought": {..., "dash": "18 10"}, "shout": {...},
     "note": "one line, in the author's words, of what they asked for"}

Strategy is how Kav writes the lettering: "captions" puts everything in captions (dialogue
quoted inside them), "balloons" uses no captions (the narration goes into what characters say
or think), "mix" (default) is narration in captions and speech in balloons.

A story can keep several named styles (a flashback in another style, a narrator's box): the
lettering spec of a panel names one with "lettering_style"; otherwise the active one is used.
`sample` letters one panel with a caption, a talk balloon and a thought in the style and writes
style/lettering-<name>-sample.png, to show the author before any panel is lettered, and the
square close-up the Story Tool's tile shows (style/lettering-<name>-tile.png; `tile` remakes it).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402

KEYS = {"strategy", "balloon", "caption", "speech", "thought", "shout", "note"}
SAMPLE = {"he": {"caption": "באותו ערב, הכול השתנה.", "speech": "אתה בא?", "thought": "אולי מחר..."},
          "en": {"caption": "That evening, everything changed.", "speech": "Are you coming?", "thought": "Maybe tomorrow..."}}


def path(slug):
    return REPO / "stories" / slug / "style" / "lettering.json"


def load(slug):
    try:
        return json.loads(path(slug).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {"active": "default", "styles": {}}


def save(slug, data):
    f = path(slug)
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def merge(a, b):
    out = dict(a)
    for k, v in b.items():
        out[k] = merge(out.get(k, {}), v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def pick_panel(slug):
    """A picked, unlettered panel of the story to letter the sample on."""
    sd = REPO / "stories" / slug
    for f in sorted((sd / "chapters").glob("ch*/panels/candidates/s*p*-*.png")):
        return f
    return None


def sample(slug, name, panel, lang):
    from PIL import Image
    data = load(slug)
    name = name or data.get("active") or "default"
    sd = REPO / "stories" / slug
    out_dir = sd / "style"
    out_dir.mkdir(parents=True, exist_ok=True)
    img = Path(panel) if panel else pick_panel(slug)
    if not img or not img.is_file():
        img = out_dir / "lettering-sample-bg.png"
        Image.new("RGB", (1600, 2000), (196, 200, 208)).save(img)
    im = Image.open(img)
    if im.width < 1600 or im.height < 1200:  # small or wide: a 4:5 crop, sized like a real panel
        side = min(im.width, round(im.height * .8))
        im = im.crop(((im.width - side) // 2, 0, (im.width - side) // 2 + side, im.height))
        im = im.convert("RGB").resize((1600, 2000))
        img = out_dir / "lettering-sample-bg.png"
        im.save(img)
    w, h = im.size
    style = (data.get("styles") or {}).get(name, {})
    strat = style.get("strategy", "mix")
    words = SAMPLE.get(lang, SAMPLE["en"])
    u = w / 1600
    ov = []
    if strat != "balloons":
        cap_ov = {"type": "caption", "y": round(40 * u), "lang": lang, "lines": [words["caption"]]}
        if (style.get("caption") or {}).get("layout") == "compact":
            cap_ov.update(x=round(48 * u), anchor="left") if lang not in ("he", "ar") else cap_ov.update(x=w - round(48 * u), anchor="right")
        ov.append(cap_ov)
    if strat != "captions":
        low = 0.08 if ((style.get("caption") or {}).get("layout") == "compact" and strat != "balloons") else 0
        ov.append({"type": "balloon", "kind": "speech", "cx": round(w * .3), "cy": round(h * (.38 + low)), "rx": round(300 * u),
                   "ry": round(150 * u), "tail": [round(w * .42), round(h * .62)], "lang": lang, "lines": [words["speech"]]})
        ov.append({"type": "balloon", "kind": "thought", "cx": round(w * .7), "cy": round(h * (.24 + low)), "rx": round(300 * u),
                   "ry": round(150 * u), "tail": [round(w * .6), round(h * .5)], "lang": lang, "lines": [words["thought"]]})
    else:
        ov.append({"type": "caption", "y": round(h - 360 * u), "lang": lang,
                   "lines": [f"“{words['speech']}”"]})
    spec = {"story": slug, "panel": str(img.resolve()), "size": [w, h], "lettering_style": name, "overlays": ov}
    spec_f = out_dir / f"lettering-{name}-sample.json"
    spec_f.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    out = out_dir / f"lettering-{name}-sample.png"
    subprocess.run([sys.executable, str(Path(__file__).with_name("letter.py")), str(spec_f), str(out)], check=True)
    return out


def tile(slug, name, lang):
    """A square close-up for the Story Tool's lettering tile: big enough to read at tile size.

    The full sample is a whole 4:5 panel; shrunk to a tile its words are specks. This letters a
    square crop of the same picture with one or two pieces, in large type."""
    from PIL import Image
    data = load(slug)
    name = name or data.get("active") or "default"
    sd = REPO / "stories" / slug
    out_dir = sd / "style"
    out_dir.mkdir(parents=True, exist_ok=True)
    src = pick_panel(slug) or out_dir / "lettering-sample-bg.png"
    im = Image.open(src).convert("RGB") if Path(src).is_file() else Image.new("RGB", (800, 800), (196, 200, 208))
    side = min(im.size)
    im = im.crop(((im.width - side) // 2, 0, (im.width - side) // 2 + side, side)).resize((800, 800))
    bg = out_dir / "lettering-tile-bg.png"
    im.save(bg)
    style = (data.get("styles") or {}).get(name, {})
    strat = style.get("strategy", "mix")
    words = SAMPLE.get(lang, SAMPLE["en"])
    ov = []
    if strat != "balloons":
        cap_ov = {"type": "caption", "y": 22, "lang": lang, "size": 46, "lines": [words["caption"]]}
        if (style.get("caption") or {}).get("layout") == "compact":
            cap_ov.update(x=30, anchor="left") if lang not in ("he", "ar") else cap_ov.update(x=770, anchor="right")
        ov.append(cap_ov)
    if strat == "captions":
        ov.append({"type": "caption", "y": 560, "lang": lang, "size": 52, "lines": [f"“{words['speech']}”"]})
    else:
        top = 470 if strat == "mix" else 520
        ov.append({"type": "balloon", "kind": "speech", "cx": 330, "cy": top, "rx": 250, "ry": 125,
                   "tail": [400, 770], "lang": lang, "size": 64, "lines": [words["speech"]]})
        if strat == "balloons":
            ov.append({"type": "balloon", "kind": "thought", "cx": 560, "cy": 200, "rx": 220, "ry": 115,
                       "tail": [470, 380], "lang": lang, "size": 52, "lines": [words["thought"]]})
    spec = {"story": slug, "panel": str(bg.resolve()), "size": [800, 800], "lettering_style": name, "overlays": ov}
    spec_f = out_dir / f"lettering-{name}-tile.json"
    spec_f.write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
    out = out_dir / f"lettering-{name}-tile.png"
    subprocess.run([sys.executable, str(Path(__file__).with_name("letter.py")), str(spec_f), str(out)], check=True)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("action", choices=["show", "set", "use", "rename", "remove", "sample", "tile"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("style", nargs="?", help="for set: the style as JSON (merged into the existing one); for rename: the new name")
    ap.add_argument("--use", action="store_true", help="for set: make it the story's default style")
    ap.add_argument("--replace", action="store_true", help="for set: replace the style instead of merging")
    ap.add_argument("--panel", help="for sample: the image to letter (default: a panel of the story)")
    ap.add_argument("--lang", help="for sample: he, en… (default: story.json lang)")
    a = ap.parse_args(argv)
    if not (REPO / "stories" / a.slug).is_dir():
        sys.exit(f"no story {a.slug}")
    data = load(a.slug)
    data.setdefault("styles", {})
    if a.action == "show":
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return
    if a.action in ("sample", "tile"):
        lang = a.lang
        if not lang:
            try:
                lang = json.loads((REPO / "stories" / a.slug / "story.json").read_text(encoding="utf-8")).get("lang", "en")
            except (OSError, ValueError):
                lang = "en"
        if a.action == "sample":
            print(f"wrote {sample(a.slug, a.name, a.panel, lang)}")
        print(f"wrote {tile(a.slug, a.name, lang)}")
        return
    if not a.name:
        sys.exit("name the style")
    if a.action == "set":
        if a.name == "default":
            sys.exit("\"default\" is Kav's own lettering and is never changed: give the new style a name of its own "
                     "(it becomes the selected one with --use)")
        try:
            new = json.loads(a.style or "{}")
        except ValueError as e:
            sys.exit(f"style is not JSON: {e}")
        bad = set(new) - KEYS
        if bad:
            sys.exit(f"unknown keys: {', '.join(sorted(bad))} (allowed: {', '.join(sorted(KEYS))})")
        if new.get("strategy") not in (None, "mix", "captions", "balloons"):
            sys.exit("strategy is mix, captions or balloons")
        if new.get("balloon") not in (None, "classic", "oval", "box"):
            sys.exit("balloon is classic (with a pointer), oval (no pointer) or box (no pointer)")
        cap = new.get("caption") or {}
        if cap.get("layout") not in (None, "band", "compact"):
            sys.exit("caption layout is band (across the panel) or compact (a box around the words, centred)")
        for k in ("caption", "speech", "thought"):
            if (new.get(k) or {}).get("ornament") not in (None, "none", "flower", "leaf", "star", "dot"):
                sys.exit("ornament is flower, leaf, star, dot or none")
        data["styles"][a.name] = new if a.replace else merge(data["styles"].get(a.name, {}), new)
        if a.use or not data.get("active") or data["active"] not in data["styles"]:
            data["active"] = a.name
    elif a.action == "rename":
        new_name = a.style
        if not new_name or new_name == "default" or new_name in data["styles"]:
            sys.exit("rename <old> <new>: the new name must be new, and not \"default\"")
        if a.name not in data["styles"]:
            sys.exit(f"no style {a.name}: {', '.join(data['styles']) or 'none yet'}")
        data["styles"] = {(new_name if k == a.name else k): v for k, v in data["styles"].items()}
        if data.get("active") == a.name:
            data["active"] = new_name
        sd = REPO / "stories" / a.slug / "style"
        for f in sorted(sd.glob(f"lettering-{a.name}-*")):
            f.rename(sd / f.name.replace(f"lettering-{a.name}-", f"lettering-{new_name}-", 1))
        for spec in sorted((REPO / "stories" / a.slug / "chapters").glob("ch*/panels/lettering/*.json")):
            txt = spec.read_text(encoding="utf-8")
            if f'"lettering_style": "{a.name}"' in txt:
                spec.write_text(txt.replace(f'"lettering_style": "{a.name}"', f'"lettering_style": "{new_name}"'),
                                encoding="utf-8")
    elif a.action == "use":
        if a.name == "default":
            data["active"] = "default"  # Kav's own lettering
            save(a.slug, data)
            print(json.dumps(data, ensure_ascii=False, indent=2))
            return
        if a.name not in data["styles"]:
            sys.exit(f"no style {a.name}: {', '.join(data['styles']) or 'none yet'}")
        data["active"] = a.name
    elif a.action == "remove":
        data["styles"].pop(a.name, None)
        if data.get("active") == a.name:
            data["active"] = "default"
    save(a.slug, data)
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
