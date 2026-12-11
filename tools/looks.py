#!/usr/bin/env python3
"""Kav's built-in looks: copy each one into styles/ only when it is missing there.

Built-in looks ship in looks/<pack>/ (tracked). styles/ belongs to the author: nothing in it is
tracked, so an update can never write over a pack there. Git overwrites *ignored* files without
asking, and a tracked look under styles/ once replaced an author's own pack with a placeholder
(Dec 2026). This copy is the only way a built-in look reaches styles/, and it never writes into a
folder that already exists, whatever is in it.

    python3 tools/looks.py            # install the missing ones, say what was copied
    python3 tools/looks.py --list     # list the built-in looks and whether styles/ has them
"""
import argparse
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def builtin(repo=REPO):
    """Names of the looks that ship with Kav."""
    base = Path(repo) / "looks"
    return sorted(p.name for p in base.iterdir() if p.is_dir()) if base.is_dir() else []


def install(repo=REPO, quiet=False):
    """Copy each built-in look into styles/<pack>/ when styles/<pack> does not exist at all.

    An existing folder (or file, or link) of that name is the author's and is never touched.
    Returns the names copied."""
    repo = Path(repo)
    styles = repo / "styles"
    copied = []
    for name in builtin(repo):
        dest = styles / name
        if dest.exists() or dest.is_symlink():
            continue
        styles.mkdir(exist_ok=True)
        tmp = styles / f".{name}.installing"
        if tmp.exists():
            shutil.rmtree(tmp)
        shutil.copytree(repo / "looks" / name, tmp)
        if dest.exists() or dest.is_symlink():  # appeared meanwhile: keep the author's
            shutil.rmtree(tmp)
            continue
        tmp.rename(dest)
        copied.append(name)
    if copied and not quiet:
        print("Built-in looks added to styles/: " + ", ".join(copied))
    return copied


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="list built-in looks and whether styles/ has them")
    a = ap.parse_args()
    if a.list:
        for n in builtin():
            print(f"{n}: {'in styles/' if (REPO / 'styles' / n).exists() else 'missing (run without --list to add it)'}")
        return
    if not install():
        print("All built-in looks are already in styles/; nothing copied, nothing changed.")


if __name__ == "__main__":
    sys.exit(main())
