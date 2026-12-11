#!/usr/bin/env python3
"""The sheet's close-up check on real drawings.

    python3 tests/test_face_check.py --bad <face.png>... --good <face.png>...

--bad: face views that are NOT close-ups (whole figure, cut at the knees, seen from above);
--good: real close-ups. Every bad one must be caught and no good one flagged. The standing real
cases live in the project's shared folder (tenzin-face.png, student-face.png: high angle, full
length and to the knees), not in the repository.
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import build_mugshots as bm  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bad", nargs="*", default=[])
    ap.add_argument("--good", nargs="*", default=[])
    a = ap.parse_args()
    missed = [f for f in a.bad if not bm._not_closeup(f)]
    flagged = [f for f in a.good if bm._not_closeup(f)]
    if missed or flagged:
        print("FAIL:\n  missed (not close-ups that passed): " + ", ".join(missed)
              + "\n  wrongly flagged close-ups: " + ", ".join(flagged))
        sys.exit(1)
    print(f"ok: {len(a.bad)} non-close-ups caught, {len(a.good)} close-ups passed")


if __name__ == "__main__":
    main()
