#!/usr/bin/env python3
"""Draw a place (or an object) from its card's prompt, in the story's look, with no people.

For the places and objects Kav read out of the story that have no photo. Reads the card's
**Prompt (from the read)** (else its briefs.json description), draws it with the story's
style pack (defaults.style_pack), and saves it as the place's first reference:

  locations/<name>/<name>-NN.png   (a place, 8:5)   and registers it in briefs.json
  objects/<name>/<name>-NN.png     (an object, 1:1, alone on a plain ground)

  python3 tools/draw_place.py --story <slug> --place village [--seed 7] [--dry-run]
  python3 tools/draw_place.py --story <slug> --object statuette
  python3 tools/draw_place.py --story <slug> --place village --prompt "<a new description>"

Each run adds a new picture (-01, -02, ...); the author keeps one, and Kav removes the rest.
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_refs import (default_style_pack, load_spec, root, set_story,  # noqa: E402
                      spec_path, style_medium, style_pack_images)
import lanes  # noqa: E402
import ledger  # noqa: E402


def card_prompt(md):
    if not md.is_file():
        return ""
    m = re.search(r"\*\*Prompt \(from the read\):\*\*\s*(.+)", md.read_text())
    return m.group(1).strip() if m and not m.group(1).strip().startswith("<") else ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--story", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--place")
    g.add_argument("--object", dest="obj")
    ap.add_argument("--prompt", help="draw from this description instead of the card's")
    ap.add_argument("--pack", help="style pack (default: the story's defaults.style_pack)")
    ap.add_argument("--lane", default="seedream")
    ap.add_argument("--provider")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    set_story(a.story)
    sd = root()
    spec = load_spec()
    place = bool(a.place)
    name = a.place or a.obj
    folder = "locations" if place else "objects"
    reg = spec.get(folder, {}) or {}
    desc = a.prompt or card_prompt(sd / folder / f"{name}.md") or (reg.get(name) or {}).get("description", "")
    if not desc:
        sys.exit(f"No prompt for {name!r}: write **Prompt (from the read):** in {folder}/{name}.md, or pass --prompt.")
    pack = a.pack or default_style_pack(spec)
    medium = (style_medium(pack) if pack else "") or "illustration"
    # Only the pack's scenery plates: a plate with people in it (02-characters) put that woman
    # into award halls and onto studio walls (Dec 2026). Fall back to one plate if none is named.
    plates = style_pack_images(pack) if pack else []
    refs = [p for p in plates if not re.search(r"charact|people|person|face|portrait", Path(p).stem, re.I)]
    refs = (refs or plates[:1])[:2]
    if place:
        prompt = (f"A view of this place: {desc.rstrip('.')}. If the description is of a building "
                  f"people go inside (a hall, a cinema, a studio, a room, a shop), show its interior, from "
                  f"inside. Empty of people: no people, no figures, no faces, no portraits or posters of "
                  f"people, and no animals anywhere; no text, no signs with writing. Drawn as a {medium.rstrip('.')}. The style images are references "
                  f"for rendering technique only (line, shading, palette): none of their people, places "
                  f"or props appear.")
        ar = "8:5"
    else:
        prompt = (f"This object alone, centred, whole and in full view: {desc.rstrip('.')}. Plain, empty, "
                  f"flat very light neutral grey background; no people, no hands, no other objects, no text "
                  f"unless the description names lettering on it. Drawn as a {medium.rstrip('.')}. The "
                  f"style images are references for rendering technique only.")
        ar = "1:1"
    out_dir = sd / folder / name
    n = 1 + max([int(m.group(1)) for p in out_dir.glob(f"{name}-*.png")
                 if (m := re.match(rf"{re.escape(name)}-(\d+)$", p.stem))] or [0])
    out = out_dir / f"{name}-{n:02d}.png"
    if a.dry_run:
        print(f"{out.relative_to(sd)} ({ar}, {len(refs)} style refs, pack {pack or 'none'})\n{prompt}")
        return
    out_dir.mkdir(parents=True, exist_ok=True)
    img, via = lanes.generate(prompt, refs, lane=a.lane, ar=ar, seed=a.seed, provider=a.provider)
    out.write_bytes(img)
    ledger.record(a.story, stage=f"{folder}:{name}", tool="draw_place.py", provider=via, lane=a.lane,
                  seed=a.seed, file=out, line=desc)
    # register it so panels bind it: the picture, the description, and the words that call it
    sp = spec_path()
    data = json.loads(Path(sp).read_text())
    entry = data.setdefault(folder, {}).setdefault(name, {})
    entry.setdefault("description", desc)
    photos = entry.setdefault("photos", [])
    rel = str(out.relative_to(sd))
    if rel not in photos:
        photos.append(rel)
    if place:
        data.setdefault("location_words", {}).setdefault(name, [name.replace("-", " ")])
    else:
        data.setdefault("object_words", {}).setdefault(name, [name.replace("-", " ")])
    Path(sp).write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
    print(f"{rel} via {via}")


if __name__ == "__main__":
    main()
