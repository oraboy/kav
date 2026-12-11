#!/usr/bin/env python3
"""Bring a Pocket Kav project's cast and places into a Kav story.

For each character in the Pocket Kav project: a card (cast/<name>.md) with who they are
and Pocket Kav's look line as the prompt, their photos as cast/<name>/source-NN.jpg, and
the look in briefs.json. For each place: a card with Pocket Kav's look line as the prompt
and a briefs.json entry. Place pictures stay behind by default: Pocket Kav draws them in
its own looks, which would pull panels away from the story's style (--plates brings the
ones drawn in a given Pocket Kav look, if you want them anyway).

  python3 tools/pocket_cast.py --story <slug> --project <id>          import what's missing
  python3 tools/pocket_cast.py --story <slug> --project <id> --list   show what it would do

<id> is the 12 letters in the Pocket Kav project's address. Existing cards are kept
unless --overwrite. Free; needs internet.
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402

BASE = os.environ.get("KAV_POCKET_URL", "https://kav.ember.day")


def call(path, body=None):
    req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(),
                                 headers={"User-Agent": "kav-pocket-cast", "Content-Type": "application/json"},
                                 method="GET" if body is None else "POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def key_of(x):
    s = re.sub(r"[^a-z0-9]+", "-", (x.get("en") or x.get("id") or "").lower()).strip("-")
    return s or x.get("id", "x")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--story", required=True)
    ap.add_argument("--project", required=True)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--overwrite", action="store_true")
    ap.add_argument("--plates", metavar="POCKET_LOOK_ID")
    a = ap.parse_args()
    sd = REPO / "stories" / a.story
    if not sd.is_dir():
        sys.exit(f"No story {a.story!r}. Start it with /kav-story first.")
    try:
        state = json.loads(call(f"/api/p/{a.project}/state"))
    except OSError as e:
        sys.exit(f"Could not reach Pocket Kav: {e}")
    if not state:
        sys.exit("Pocket Kav has no project with that id.")
    bp = sd / "briefs.json"
    briefs = json.loads(bp.read_text()) if bp.is_file() else {}
    chars = briefs.setdefault("characters", {})
    locs = briefs.setdefault("locations", {})
    words = briefs.setdefault("location_words", {})
    lang = (state.get("board") or {}).get("lang", "")
    for c in state.get("cast", []):
        k = key_of(c)
        card = sd / "cast" / f"{k}.md"
        photos = [p for p in c.get("photos", []) if p]
        look = " ".join(x for x in (c.get("look", ""), c.get("note", "")) if x).strip()
        if a.list:
            print(f"cast      {k:16} {c.get('name', '')} · {len(photos)} photo(s){' · card exists' if card.exists() else ''}")
            continue
        if card.exists() and not a.overwrite:
            continue
        d = sd / "cast" / k
        d.mkdir(parents=True, exist_ok=True)
        for i, key in enumerate(photos, 1):
            (d / f"source-{i:02d}.jpg").write_bytes(call("/img/" + urllib.request.quote(key)))
        made = " Its photo was drawn by Pocket Kav from the description, not taken." if c.get("made") else ""
        card.write_text(
            f"# {c.get('name') or k}\n*Status: from Pocket Kav project {a.project}.{made}*\n\n"
            f"**Who they are:** {c.get('who', '')}\n**Role:** recurring\n"
            f"**Prompt (from the read):** {look}\n"
            f"**Look (ref canon):** {look} · reference set: `cast/{k}/`\n")
        chars[k] = look
        print(f"cast      {k}: {len(photos)} photo(s)")
    for p in state.get("places", []):
        name = p.get("name", "")
        k = key_of({"en": name, "id": p.get("id")}) if re.search(r"[a-z]", name.lower()) else key_of({"id": p.get("id")})
        card = sd / "locations" / f"{k}.md"
        plate = ((p.get("plates") or {}).get(a.plates) or {}) if a.plates else {}
        if a.list:
            print(f"place     {k:16} {p.get('name', '')}{' · card exists' if card.exists() else ''}")
            continue
        if card.exists() and not a.overwrite:
            continue
        card.parent.mkdir(parents=True, exist_ok=True)
        card.write_text(f"# {p.get('name') or k}\n*Status: from Pocket Kav project {a.project}, no picture yet.*\n\n"
                        f"**Prompt (from the read):** {p.get('look', '')}\n**What it is:** {p.get('name', '')}\n")
        entry = locs.setdefault(k, {})
        entry["description"] = p.get("look", "")
        words.setdefault(k, [p.get("name", "")] if p.get("name") else [])
        if plate.get("key"):
            d = sd / "locations" / k
            d.mkdir(parents=True, exist_ok=True)
            f = d / f"{k}-01.jpg"
            f.write_bytes(call("/img/" + urllib.request.quote(plate["key"])))
            entry["photos"] = [str(f.relative_to(sd))]
        print(f"place     {k}{' + picture' if plate.get('key') else ''}")
    if not a.list:
        bp.write_text(json.dumps(briefs, ensure_ascii=False, indent=2) + "\n")
        print(f"Done{' (' + lang + ')' if lang else ''}. Rebuild the Story Tool to see them on Cast & Places.")


if __name__ == "__main__":
    main()
