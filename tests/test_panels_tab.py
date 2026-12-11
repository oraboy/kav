#!/usr/bin/env python3
"""Regression check for the Story Tool's Panels tab against a real chapter.

The fixture is a copy of a real story (nero1000: chapter 1, ten panels on one page, phone
lettering specs, a panel picked in an earlier batch with no line of its own). It is test data
kept outside the repo; pass its path, or set KAV_PANELS_FIXTURE.

  python3 tests/test_panels_tab.py /path/to/nero1000-fixture.zip

Passes when the tab shows the ten panels in reading order, s1p1 first as the wide strip, laid
out in the page's rows, with no text under the panels.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
WANT = ["s1p1", "s2p1", "s3p1", "s4p1", "s5p1", "s6p1", "s7p1", "s8p1", "s9p1", "s9p2"]
ROWS = [[3], [1, 2], [1, 1, 1], [2, 1], [1, 2]]


def main():
    src = Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("KAV_PANELS_FIXTURE", ""))
    if not src.is_file():
        print("skip: no fixture (pass the nero1000 fixture zip)")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp) / "kav"
        shutil.copytree(REPO, repo, ignore=shutil.ignore_patterns(".git", "stories"))
        (repo / "stories").mkdir()
        with zipfile.ZipFile(src) as z:
            z.extractall(repo / "stories")
        slug = next(p.name for p in (repo / "stories").iterdir() if p.is_dir())
        subprocess.run([sys.executable, "tools/build_map.py", "--story", slug], cwd=repo, check=True,
                       capture_output=True)
        page = (repo / "stories" / slug / "package" / "story-map.html").read_text(encoding="utf-8")
    tab = page[page.index('id="tab-panels"'):]
    tab = tab[: tab.index("</section>")]
    ids = re.findall(r'class="pcell[^"]*" type="button" data-id="ch01-([^"]+)"', tab)
    assert ids == WANT, f"panel order {ids}"
    rows = [[int(x) for x in re.findall(r"span (\d)", r)] for r in re.findall(r'<div class="crow">(.*?)</div>', tab)]
    assert rows == ROWS, f"rows {rows}"
    assert "Chapters</h2>" not in tab, "a separate Chapters heading is back"
    assert 'class="name"' not in tab, "text under the panels is back"
    print("ok: 10 panels in reading order, rows match the page")
    return 0


if __name__ == "__main__":
    sys.exit(main())
