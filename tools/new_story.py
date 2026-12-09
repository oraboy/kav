#!/usr/bin/env python3
"""Set up a new story's folder in one step, so no folder is made by hand.

Creates stories/<slug>/ with cast/, locations/, objects/, storyboard/, style/moodboard/,
chapters/ and package/, plus story.json, an empty briefs.json, and story-state.md and
pitch-inbox.md from docs/templates.md. Refuses to touch a story that exists, and warns
when a story with a very similar slug is already there.

  python3 tools/new_story.py <slug> [--title "The Last Bus"] [--lang en] [--rtl] [--playground]
"""
import argparse
import datetime
import difflib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402

DIRS = ("cast", "locations", "objects", "storyboard", "style/moodboard", "chapters", "package")
BRIEFS = {"characters": {}, "mugshot_direction": {}, "locations": {}, "location_words": {},
          "objects": {}, "object_words": {}, "briefs": []}


def template(name):
    """The fenced block under '## <name>' in docs/templates.md."""
    text = (REPO / "docs" / "templates.md").read_text(encoding="utf-8")
    m = re.search(rf"^## {re.escape(name)}\s*$.*?^```markdown\n(.*?)^```\s*$", text, re.S | re.M)
    if not m:
        sys.exit(f"docs/templates.md has no template for {name}")
    return m.group(1)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug", help="lowercase-kebab, e.g. the-last-bus")
    ap.add_argument("--title", help="the story's name; default: from the slug")
    ap.add_argument("--lang", default="", help="story language, e.g. en or he")
    ap.add_argument("--rtl", action="store_true", help="the story reads right to left")
    ap.add_argument("--playground", action="store_true", help="a playground: characters and places only")
    ap.add_argument("--start", default="", help="full story | outline then chapter 1 | chapter 1 only")
    a = ap.parse_args()

    slug = re.sub(r"[^a-z0-9]+", "-", a.slug.lower()).strip("-")
    if not slug:
        sys.exit("Give a slug, e.g. the-last-bus")
    root = REPO / "stories"
    sd = root / slug
    if sd.exists():
        sys.exit(f"stories/{slug} already exists. Open it with /kav-story {slug}.")
    others = [d.name for d in root.iterdir() if d.is_dir()] if root.is_dir() else []
    near = difflib.get_close_matches(slug, others, n=3, cutoff=0.75)
    if near:
        print(f"NOTE  similar stories already exist: {', '.join(near)}. Make sure the author wants a new one.")

    title = a.title or slug.replace("-", " ").title()
    today = datetime.date.today().isoformat()
    start = "playground" if a.playground else (a.start or "<full story | outline then chapter 1 | chapter 1 only>")
    for d in DIRS:
        (sd / d).mkdir(parents=True, exist_ok=True)
    rtl = a.rtl or a.lang[:2] in ("he", "ar", "fa", "ur", "yi")
    meta = {"title": title, "lang": a.lang, "dir": "rtl" if rtl else "ltr"}
    if a.playground:
        meta["kind"] = "playground"
    (sd / "story.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (sd / "briefs.json").write_text(json.dumps(BRIEFS, indent=1) + "\n", encoding="utf-8")

    def fill(t):
        t = t.replace("<Story name>", title).replace("<slug>", slug).replace("updated: <date>", f"updated: {today}")
        t = re.sub(r"start: <[^>]*>", f"start: {start}", t, count=1)
        t = t.replace("panel format: <instagram-master | ...>", "panel format: instagram-master")
        if a.lang:
            t = re.sub(r"story language: <[^>]*>", f"story language: {a.lang}", t, count=1)
        return t

    (sd / "story-state.md").write_text(fill(template("story-state.md")), encoding="utf-8")
    (sd / "pitch-inbox.md").write_text(
        fill(template("pitch-inbox.md")).split("\n- **<id>", 1)[0].rstrip() + "\n", encoding="utf-8")
    print(f"stories/{slug}/ is ready: {', '.join(DIRS)}, story.json, briefs.json, story-state.md, pitch-inbox.md")


if __name__ == "__main__":
    main()
