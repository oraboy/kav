#!/usr/bin/env python3
"""Draw a starter look's reference plates, once, with the author's own image model.

Kav ships five starter looks (styles/ink, bold, linocut, gouache, retro-anime) as recipes:
a medium.txt line and two plate prompts in recipe.json. This draws the plates that are
missing into the pack folder, so the look can be picked and used like any pack.

  python3 tools/starter_style.py --list             the starters, drawn or not
  python3 tools/starter_style.py ink [--dry-run]    draw ink's missing plates (about 2 images)
  python3 tools/starter_style.py --all [--dry-run]  draw every starter's missing plates

Uses the cheapest configured lane unless --lane/--provider is given. No story needed.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402
import lanes  # noqa: E402

STYLES = REPO / "styles"


def starters():
    return {p.name: json.loads((p / "recipe.json").read_text()) for p in sorted(STYLES.iterdir())
            if (p / "recipe.json").is_file()}


def missing(pack, recipe):
    return [pl for pl in recipe["plates"] if not (STYLES / pack / pl["file"]).is_file()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("pack", nargs="?")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--lane")
    ap.add_argument("--provider")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    all_ = starters()
    if a.list or not (a.pack or a.all):
        for k, r in all_.items():
            todo = missing(k, r)
            print(f"{k:12} {r['name']:28} {'drawn' if not todo else f'{len(todo)} plate(s) to draw'} · {r['about']}")
        return
    names = list(all_) if a.all else [a.pack]
    for k in names:
        if k not in all_:
            sys.exit(f"{k!r} is not a starter look. Starters: {', '.join(all_)}")
    work = [(k, pl) for k in names for pl in missing(k, all_[k])]
    if not work:
        print("Nothing to draw: every plate is already there.")
        return
    if a.dry_run:
        lane, provider, price = a.lane or "seedream", a.provider or "(cheapest configured)", None
    elif a.lane:
        lane, provider, price = a.lane, lanes.resolve(a.lane, a.provider), None
    else:
        best = lanes.cheapest()
        if not best:
            sys.exit("No image provider is set up. Run: python3 tools/check_setup.py")
        lane, provider, price = best
        provider = a.provider or provider
    cost = f" (about ${price * len(work):.2f})" if price else ""
    print(f"{len(work)} plate(s) on {lane} via {provider}{cost}")
    for k, pl in work:
        medium = (STYLES / k / "medium.txt").read_text().strip()
        prompt = f"{pl['prompt']} Render the entire image as {medium}"
        out = STYLES / k / pl["file"]
        if a.dry_run:
            print(f"- {out.relative_to(REPO)} ({pl['ar']}): {prompt}")
            continue
        data, used = lanes.generate(prompt, lane=lane, ar=pl["ar"], provider=provider)
        if not data[:3] == b"\xff\xd8\xff":  # store as JPEG whatever the lane returns
            import io
            from PIL import Image
            buf = io.BytesIO()
            Image.open(io.BytesIO(data)).convert("RGB").save(buf, "JPEG", quality=92)
            data = buf.getvalue()
        out.write_bytes(data)
        print(f"- {out.relative_to(REPO)} drawn via {used}")


if __name__ == "__main__":
    main()
