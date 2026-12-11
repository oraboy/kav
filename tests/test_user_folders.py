#!/usr/bin/env python3
"""An update must never write into the author's own folders.

Git overwrites *ignored* files without asking. styles/ and stories/ are ignored, so any file the
repository tracks there can replace an author's file on the next pull: a tracked look under
styles/ once replaced an author's own packs with placeholders (Dec 2026).

Checks:
  1. the repository tracks nothing under styles/ but its README, and nothing under stories/
     but .gitkeep;
  2. every built-in look in looks/ is real (two pictures over 20 KB, a medium line);
  3. tools/looks.py copies a missing look into styles/ and never writes into an existing pack.

    python3 tests/test_user_folders.py
"""
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "tools"))
import looks  # noqa: E402

ALLOWED = {"styles/README.md", "stories/.gitkeep"}


def main():
    bad = []
    tracked = subprocess.run(["git", "-C", str(REPO), "ls-files", "styles", "stories"],
                             capture_output=True, text=True, check=True).stdout.split()
    extra = [f for f in tracked if f not in ALLOWED]
    if extra:
        bad.append("tracked inside the author's folders (a pull would overwrite theirs): " + ", ".join(extra))

    names = looks.builtin(REPO)
    if not names:
        bad.append("no built-in looks in looks/")
    for n in names:
        d = REPO / "looks" / n
        pics = [p for p in d.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp")]
        small = [p.name for p in pics if p.stat().st_size < 20_000]
        if len(pics) < 2 or small:
            bad.append(f"looks/{n}: needs two real pictures (placeholder or missing: {small or 'fewer than two'})")
        med = d / "medium.txt"
        if not med.is_file() or len(med.read_text(encoding="utf-8").strip()) < 40:
            bad.append(f"looks/{n}: medium.txt missing or a placeholder")

    with tempfile.TemporaryDirectory() as t:
        root = Path(t)
        (root / "looks" / "alpha").mkdir(parents=True)
        (root / "looks" / "alpha" / "medium.txt").write_text("built-in alpha", encoding="utf-8")
        (root / "looks" / "beta").mkdir(parents=True)
        (root / "looks" / "beta" / "medium.txt").write_text("built-in beta", encoding="utf-8")
        (root / "looks" / "beta" / "01-scenery.jpg").write_bytes(b"built-in")
        mine = root / "styles" / "beta"
        mine.mkdir(parents=True)
        (mine / "medium.txt").write_text("the author's own", encoding="utf-8")
        copied = looks.install(root, quiet=True)
        if copied != ["alpha"] or not (root / "styles" / "alpha" / "medium.txt").is_file():
            bad.append(f"looks.install did not add the missing look (copied {copied})")
        if (mine / "medium.txt").read_text(encoding="utf-8") != "the author's own" or (mine / "01-scenery.jpg").exists():
            bad.append("looks.install wrote into the author's existing pack")
        if looks.install(root, quiet=True):
            bad.append("looks.install copied again on a second run")

    if bad:
        print("FAIL:\n  " + "\n  ".join(bad))
        sys.exit(1)
    print(f"ok: nothing tracked in styles/ or stories/, {len(names)} built-in looks real, install never overwrites")


if __name__ == "__main__":
    main()
