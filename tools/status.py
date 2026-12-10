#!/usr/bin/env python3
"""Say what Kav is doing, on the Story Tool, live.

    python3 tools/status.py <slug> "Drawing panel 4 of 10: Nero at the door" --state drawing --panel ch01-s4p1
    python3 tools/status.py <slug> "Panel 4 kept: faces match, the cat is there" --state done --panel ch01-s4p1
    python3 tools/status.py <slug> "Panel 5: redrawing, Maya came out with two left hands" --state redo --panel ch01-s5p1
    python3 tools/status.py <slug> "Your turn: pick A or B for panel 1" --state waiting
    python3 tools/status.py <slug> "Done for now" --state idle

Appends one line to stories/<slug>/status.jsonl (the Story Tool shows the latest lines when it is
built) and prints the db_write call that shows it on the open Story Tool at once, without a
republish: in Claude, send that op with the artifacts db_write tool to the story's Story Tool
(story-state.md → Links → Story Tool). Each line is a new document, so no version is needed.

States: drawing (a panel is being drawn: its square shows "Drawing…"), done (a panel landed and
Kav checked it), redo (Kav's own check failed and it draws again, say why), step (any other step:
lettering, pages, a cold read), waiting (Kav needs the author: say what to do), idle (finished).
"""
import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATES = ("drawing", "done", "redo", "step", "waiting", "idle")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("say", help="one plain sentence, in the author's words, about what is happening")
    ap.add_argument("--state", choices=STATES, default="step")
    ap.add_argument("--panel", default="", help="the panel's Story Tool id, chNN-sNpM, when it is about one panel")
    ap.add_argument("--stories", default=str(ROOT / "stories"))
    a = ap.parse_args(argv)
    sd = Path(a.stories) / a.slug
    if not sd.is_dir():
        sys.exit(f"no story folder {sd}")
    now = time.time()
    doc = {"at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(now)), "say": a.say.strip(), "state": a.state}
    if a.panel:
        doc["panel"] = a.panel
    with open(sd / "status.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(doc, ensure_ascii=False) + "\n")
    path = f"status/{int(now * 1000)}"
    print(json.dumps({"ops": [{"op": "set", "path": path, "data": doc}]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
