#!/usr/bin/env python3
"""Bring Pocket Kav's styles into Kav as ready-made packs.

Pocket Kav (Kav's one-hour workshop app) has a gallery of looks: the ones it ships with
and the ones its participants shared. This copies each of them into styles/<id>/ as a
normal Kav pack: the two pictures (01-scenery.jpg, 02-characters.jpg), the medium line
exactly as Pocket Kav wrote it (medium.txt), and a README naming who made it. No image
is generated and nothing costs money; it needs an internet connection.

  python3 tools/pocket_styles.py            bring in every Pocket Kav look not here yet
  python3 tools/pocket_styles.py --list     show Pocket Kav's looks and which are here
  python3 tools/pocket_styles.py --project <id>   read through an existing Pocket Kav
                                            project (the 12 letters in its address)
                                            instead of opening a new one

Pocket Kav lists its looks only inside a project, so without --project this opens one
small project named "Kav style import" there, once.
"""
import argparse
import json
import re
import sys
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402

import os

BASE = os.environ.get("KAV_POCKET_URL", "https://kav.ember.day")
STYLES = REPO / "styles"
UA = {"User-Agent": "kav-pocket-styles", "Content-Type": "application/json"}


def call(path, body=None):
    req = urllib.request.Request(BASE + path, data=None if body is None else json.dumps(body).encode(),
                                 headers=UA, method="GET" if body is None else "POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def packs(project=None):
    state = json.loads(call(f"/api/p/{project}/state") if project else call("/api/projects", {"name": "Kav style import"}))
    if not state or state.get("closed"):
        sys.exit("Pocket Kav is closed to new projects right now. Try --project <id> with one you have.")
    out = []
    for p in state.get("style", {}).get("packs", []):
        if p.get("mine") and not p.get("sample"):
            continue  # an upload in progress in that project, not a gallery look
        if len(p.get("images") or []) < 2 or not p.get("medium"):
            continue
        out.append(p)
    return out


def slug(p):
    s = re.sub(r"[^a-z0-9]+", "-", p["name"].lower()).strip("-")
    return s or p["id"]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--project")
    a = ap.parse_args()
    try:
        found = packs(a.project)
    except OSError as e:
        sys.exit(f"Could not reach Pocket Kav ({BASE}): {e}")
    if not found:
        sys.exit("Pocket Kav returned no styles.")
    for p in found:
        d = STYLES / slug(p)
        here = (d / "medium.txt").is_file() and len(list(d.glob("0[12]-*.jpg"))) == 2
        by = p.get("by") or "Pocket Kav"
        if a.list:
            print(f"{slug(p):32} {'here' if here else 'not here yet':13} by {by}")
            continue
        if here:
            continue
        d.mkdir(parents=True, exist_ok=True)
        for name, key in zip(("01-scenery.jpg", "02-characters.jpg"), p["images"]):
            (d / name).write_bytes(call("/img/" + urllib.request.quote(key)))
        (d / "medium.txt").write_text(p["medium"].strip() + "\n")
        (d / "README.md").write_text(
            f"# {p['name']}\n\nA look from Pocket Kav's gallery, made by {by}. Brought in with `tools/pocket_styles.py`.\n\n"
            f"- `01-scenery.jpg`: a place in this look\n- `02-characters.jpg`: people in this look\n- `medium.txt`: Pocket Kav's own line for it, unchanged\n")
        print(f"{slug(p)}: {p['name']} (by {by})")
    if not a.list:
        print("Done. Pick one with /kav-style <name>.")


if __name__ == "__main__":
    main()
