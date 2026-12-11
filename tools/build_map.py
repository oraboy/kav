#!/usr/bin/env python3
"""Render a story's Story Tool: one page with a tab for each part of the work.

Tabs: Story (the author's story as Kav understands it: summary, the curve, intention and
obstacle, Kav's review and the changes it made), Storyboard (each chapter's scenes, links
and panel splits), Style, Cast & Places, Panels (chapters and the playground), Production, Cost
(brief, readers, trailer, Instagram) and Notes (the pitch inbox, plus a box to pin a new
one). A playground has no Storyboard or Production tab. Open a tab directly with #story,
#storyboard, #style, #cast, #panels, #produce or #notes (#ideas and #overview still work).

On the Style, Cast & Places and Panels tabs a square shows a piece and its name, green
check when ready, grey when not, with two counts: reference images the author gave
(white) and images Kav made (dark). Hover says why a grey square isn't ready; click for a
short description, what to do next as copyable commands, the images, links, and the file.

story-map.json beside the page lists every piece's images in the order they're shown,
so "the second photo of Oren" resolves to a real file.

  python3 tools/build_map.py --story <slug | path/to/stories/slug> [--out <file.html>]
"""
import argparse
import hashlib
import html
import json
import time
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO, jpeg_data_uri  # noqa: E402
from build_ideas import COPY_ICON, cmdbox, ideas_section  # noqa: E402
import story_page  # noqa: E402

IMG = (".png", ".jpg", ".jpeg", ".webp")
SHOTS = ("face", "front", "three-quarter", "side", "smile", "full-body")  # the sheet, then 2.0-beta leftovers
IMAGES, DESCRIPTION, PENDING = "Reference images missing", "Description missing", "Kav processing pending"
_thumbs, _hashes = {}, {}


# --- small readers -------------------------------------------------------------

def read(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def heading(text, fallback):
    m = re.search(r"^#\s+(.+)$", text, re.M)
    return re.split(r"\s+[—–-]\s+", m.group(1).strip())[0].replace("`", "").strip() if m else fallback


def clean(s):
    """Markdown and working notes off, for display: no **, no > quotes, no (draft) tags, bullets as ·."""
    s = re.sub(r"\*?\((?:draft|the author'?s?\b|[^)]*verbatim)[^)]*\)\*?", "", s, flags=re.I)
    s = s.replace("**", "").replace("__", "").replace("*", "")
    s = re.sub(r"(^|\n)\s*>\s?", r"\1", s)
    s = re.sub(r"\n\s*[-•]\s+", " · ", s)
    s = re.sub(r"^\s*[-•]\s+", "", s)
    return re.sub(r"\s+", " ", s).strip(" ·-—>:")


def field_raw(text, label):
    m = re.search(r"\*\*" + re.escape(label) + r"[^*\n]*\*\*\s*:?(.*?)(?=\n\s*\*\*[^*\n]+\*\*|\n#|\Z)", text, re.S)
    return m.group(1) if m else ""


def field(text, label):
    raw = field_raw(text, label).strip()
    if raw.lstrip("-•*( \n").lower().startswith(("open", "omitted")) or raw.lstrip("-• ").startswith("<"):
        return ""
    return clean(raw)


def made_from(sd, path, depth=0):
    """(scene line, full prompt) from the generation sidecar beside an image, if there is one."""
    path = Path(path)
    for cand in (Path(str(path) + ".json"), path.with_suffix(".json")):
        try:
            j = json.loads(cand.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            continue
        if isinstance(j, dict) and (j.get("line") or j.get("prompt")):
            return str(j.get("line") or ""), str(j.get("prompt") or "")
        if isinstance(j, dict) and j.get("panel") and depth == 0:
            return made_from(sd, sd / j["panel"], 1)
    return "", ""


def section(text, word):
    m = re.search(r"^(#{2,4})[^\n]*" + re.escape(word) + r"[^\n]*\n(.*?)(?=^#{1,4}\s|\Z)", text, re.M | re.S | re.I)
    return m.group(2).strip() if m else ""


def pitch_line(story):
    m = re.search(r"Pitch line\**\s*(?:[—–:-]\s*)?(.*?)(?:\n\s*\n|\n\d+\.)", story, re.S | re.I)
    return re.sub(r"\s+", " ", m.group(1)).strip(" *—-") if m else ""


def images(folder):
    folder = Path(folder)
    if not folder.is_dir():
        return []
    return sorted(p for p in folder.iterdir() if p.is_file() and p.suffix.lower() in IMG and not p.name.startswith("."))


def digest(p):
    if p not in _hashes:
        try:
            _hashes[p] = hashlib.sha1(Path(p).read_bytes()).hexdigest()
        except OSError:
            _hashes[p] = None
    return _hashes[p]


def unique(paths):
    seen, out = set(), []
    for p in paths:
        h = digest(p) or str(p)
        if h not in seen:
            seen.add(h)
            out.append(p)
    return out


def thumb(path, px):
    key = (str(path), px)
    if key not in _thumbs:
        try:
            _thumbs[key] = jpeg_data_uri(path, max_px=px, quality=72)
        except Exception:
            _thumbs[key] = None
    return _thumbs[key]


def links_in(text, want=None):
    out = []
    for line in text.splitlines():
        if want and not re.search(want, line, re.I):
            continue
        for m in re.finditer(r"([A-Za-z][\w-]*)\s*(?:\([^)]*\))?\s*:?\s*(https://[^\s)>`\"'·]+)", line):
            out.append((m.group(1).lower(), m.group(2).rstrip(".,")))
    latest = {}
    for label, url in out:
        latest[label] = url
    return list(latest.items())


def need(reason, text, cmd=None, *alts):
    return {"reason": reason, "text": text, "cmd": cmd, "alts": list(alts)}


def piece(row, pid, name, *, needs=(), state=None, refs=(), gens=(), pages=(), face=None, text="", source=None,
          links=(), extra="", about=(), extras=(), tile_text="", placeholder="+", draft_cmd=None):
    needs = list(needs)
    if state is None:
        reasons = [n["reason"] for n in needs]
        state = next((r for r in (IMAGES, DESCRIPTION, PENDING) if r in reasons), reasons[0] if reasons else "ready")
    refs, gens, pages = list(refs), list(gens), list(pages)
    face = face or (gens[0] if gens else None) or (refs[0] if refs else None) or (pages[0] if pages else None)
    return {"row": row, "id": pid, "name": name, "state": state, "needs": needs, "refs": refs, "gens": gens,
            "pages": pages, "face": face, "text": text, "source": source, "links": list(links), "extra": extra,
            "about": [(k, v) for k, v in about if v], "extras": list(extras), "tile_text": tile_text,
            "placeholder": placeholder, "draft_cmd": draft_cmd}


# --- cast ------------------------------------------------------------------------

def cast_row(sd, briefs, pack):
    chars = briefs.get("characters", {}) or {}
    mds = sorted((sd / "cast").glob("*.md"))
    stems = {m.stem for m in mds}
    out, claimed = [], set()
    for md in mds:
        text = read(md)
        keys = [md.stem] if md.stem in chars else []
        keys += [k for k in chars if k not in stems and k not in keys
                 and re.search(r"[-/_]" + re.escape(k) + r"\.(jpe?g|png|webp)", text, re.I)]
        claimed.update(keys)
        out.append(cast_piece(sd, md.stem, text, keys, chars, pack, md))
    for k in chars:
        if k not in claimed and k not in stems:
            out.append(cast_piece(sd, k, "", [k], chars, pack, sd / "briefs.json"))
    # the protagonist first, then main and recurring characters, then the rest
    prot = (field(read(sd / "story.md"), "Protagonist") or "").strip().lower()
    def rank(p):
        t = p["text"]
        if prot and (p["name"].strip().lower() == prot or p["id"] == f"cast-{prot}"):
            return 0
        return 1 if re.search(r"role:\**\s*main|class:\**\s*principal", t, re.I) else (
            2 if re.search(r"role:\**\s*recurring", t, re.I) else 3)
    return sorted(out, key=rank)


def done(folder):
    """An approved sheet in this look: its face close-up, or an older set's front."""
    return (folder / "face.png").is_file() or (folder / "front.png").is_file()


def change_extras(c, has_picture, prompt, pron):
    """How to change a character's or place's picture, said plainly, each with what to type."""
    out = [("Upload a photo: copy this into the chat, then drop the photo in", c)]
    if has_picture:
        out.append((f"Change the picture you have: say what to change", f"{c} change: <what to change, e.g. older, shorter hair>"))
    out.append((f"Start over from a new description: Kav draws {pron} again from it",
                f"{c} new prompt: <how {pron} should look>"))
    return out


def cast_piece(sd, stem, text, keys, chars, pack, src):
    # Kav 2.0 cards say "Role: main | recurring | background"; 1.x files said "Character class: principal".
    principal = bool(re.search(r"class:\**\s*principal|role:\**\s*(main|recurring)", text, re.I))
    as_is = bool(re.search(r"complete as is", text, re.I))
    refs, gens = [], []
    for k in keys or [stem]:
        d = sd / "cast" / k
        refs += sorted(p for p in d.glob("source*") if p.suffix.lower() in IMG) if d.is_dir() else []
        gens += [d / pack / f"{s}.png" for s in SHOTS if pack and (d / pack / f"{s}.png").is_file()]
        gens += [d / f"{s}.png" for s in SHOTS if (d / f"{s}.png").is_file()]
    refs += [sd / r for r in re.findall(r"cast/images/[\w.\-]+", text) if (sd / r).is_file()]
    refs, gens = unique(refs), unique(gens)
    # A sheet Kav drew and the author hasn't approved yet: shown first, with Kav's own notes on it.
    drafts = [sd / "cast" / k / pack / "draft" / f"{s}.png" for k in keys or [stem] for s in SHOTS
              if pack and (sd / "cast" / k / pack / "draft" / f"{s}.png").is_file()
              and not done(sd / "cast" / k / pack)]
    draft_notes = "\n".join(read(sd / "cast" / k / pack / "draft" / "notes.md").strip() for k in keys or [stem] if pack)
    gens = drafts + gens
    # sheets in the story's other looks (an added look keeps its own sheet beside the main one)
    try:
        added_looks = (json.loads(read(sd / "briefs.json") or "{}").get("defaults") or {}).get("extra_style_packs") or []
    except ValueError:
        added_looks = []
    other = []
    for k in keys or [stem]:
        d = sd / "cast" / k
        for sub in sorted(d.iterdir()) if d.is_dir() else []:
            if sub.is_dir() and sub.name in added_looks and sub.name != pack and (sub / "front.png").is_file():
                other.append((sub.name, [sub / f"{x}.png" for x in SHOTS if (sub / f"{x}.png").is_file()]))

    name = heading(text, stem)
    one_liner = field(text, "Who they are") or field(text, "What they are") or field(text, "Bio")
    look = next((chars[k] for k in keys if k in chars), "") or field(text, "Look (ref canon)") or field(text, "Appearance")
    about = [("", one_liner)] if one_liner else [("", clean(look))]

    c = f"/kav-cast {name}"
    skip = ("To skip this step", f"{c} complete as is")
    needs = []
    prompt = field(text, "Prompt (from the read)")
    if drafts and draft_notes.strip():
        about.append(("Kav's notes on the sheet", clean(draft_notes)))
    if not refs and not drafts and not gens and prompt:
        needs.append(need(IMAGES, "No picture yet. Kav draws their sheet in the story's look from the prompt" if pack
                          else "No picture yet. Let Kav draw them from the prompt", f"{c} use the prompt"))
    elif not refs and not drafts and not gens:
        needs.append(need(IMAGES, "To complete this character, run this and drop a few photos in the chat, or any picture that shows the look", c))
    if not as_is:
        if not one_liner and (text or not look):
            needs.append(need(DESCRIPTION, "To complete this character, add a line on who they are",
                              f"{c} <who they are, in one line>", skip))
    if refs and not keys:
        needs.append(need(PENDING, "Kav still has to set them up for drawing", c))
    elif pack and drafts:
        needs.insert(0, need(PENDING, f"Waiting for your approval: their character sheet in the {pack} look: a face close-up "
                             "and three poses (front, mid angle, side). Approving makes "
                             "this their fixed look in every panel. Approve it, or change it (below)", f"{c} approve"))
    elif principal and pack and keys and refs and not all(done(sd / "cast" / k / pack) for k in keys):
        needs.append(need(PENDING, "Next: Kav draws their sheet in the story's look", c))
    elif principal and refs and not pack and not gens:
        # portraits are drawn in the story's style, so they wait for one
        needs.append(need(PENDING, "Kav draws their portraits once the story has a visual style. Choose the style next",
                          "/kav-style <name>"))
    extras = change_extras(c, bool(refs or gens), prompt, "them")
    face = next((g for g in drafts + gens if g.name == "face.png"), None) or \
        next((g for g in gens if g.name == "front.png" and pack and g.parent.name == pack), None) or \
        next((g for g in drafts + gens if g.name == "front.png"), None)
    drawn_from = "" if refs or not (prompt or look) else (
        f'<h4>Drawn from this prompt</h4><p class="prompt" dir="auto">{esc(prompt or clean(look))}</p>')
    looks = "".join(f'<h4>In the {esc(look.replace("-", " ").title())} look</h4><div class="imgs">'
                    + "".join(f'<img alt="{esc(name)}, {esc(look)} look" src="{thumb(f, 260)}">' for f in fs) + "</div>"
                    for look, fs in other)
    return piece("cast", f"cast-{stem}", name, needs=needs, refs=refs, gens=gens, face=face, text=text, source=src,
                 about=about, extras=extras, draft_cmd=None, extra=drawn_from + looks)


# --- locations and objects -------------------------------------------------------

def place_row(sd, briefs, section_key, folder):
    reg = briefs.get(section_key, {}) or {}
    mds = sorted((sd / folder).glob("*.md"))
    stems = {m.stem for m in mds}
    reg_photos = {k: [sd / p for p in (v or {}).get("photos", []) if (sd / p).is_file()] for k, v in reg.items()}
    out, claimed = [], set()
    for md in mds:
        text = read(md)
        own = [sd / r for r in re.findall(rf"{folder}/images/[\w.\-]+", text) if (sd / r).is_file()]
        own += [p for p in (sd / folder).glob(f"{md.stem}*") if p.suffix.lower() in IMG]
        own_hashes = {digest(p) for p in own} - {None}
        tokens = [t for t in re.split(r"[-_]", md.stem) if len(t) >= 4]
        keys = [k for k in reg if k == md.stem]
        for k in reg:
            if k in keys or k in stems or k in claimed:
                continue
            if (re.search(r"\b" + re.escape(k) + r"\b", text) or any(t in k for t in tokens)
                    or own_hashes & {digest(p) for p in reg_photos[k]}):
                keys.append(k)
        claimed.update(keys)
        out.append(place_piece(sd, section_key, md.stem, text, keys, reg, reg_photos, own, md))
    for k in reg:
        if k not in claimed and k not in stems:
            out.append(place_piece(sd, section_key, k, "", [k], reg, reg_photos, [], sd / "briefs.json"))
    return out


def place_piece(sd, section_key, stem, text, keys, reg, reg_photos, own, src):
    photos = unique([p for k in keys for p in reg_photos.get(k, [])] + own)
    gens = [p for p in photos if re.search(r"ch\d\d", p.stem)]
    refs = [p for p in photos if p not in gens]
    name = heading(text, stem)
    what = field(text, "What it is") or next(((reg.get(k) or {}).get("description", "") for k in keys if reg.get(k)), "")
    turf = field(text, "Whose turf")
    as_is = bool(re.search(r"complete as is", text, re.I))
    loc = section_key == "locations"
    c = f"/kav-cast {name}"
    needs = []
    prompt = field(text, "Prompt (from the read)")
    if not refs and prompt:
        needs.append(need(IMAGES, "No picture yet. Let Kav draw it from its prompt", f"{c} use the prompt"))
    elif not refs:
        needs.append(need(IMAGES, "To complete this place, run this and drop its photos in the chat" if loc
                          else "To complete this object, run this and drop a photo of it, alone, in the chat", c))
    if not (text or what) and not as_is:
        needs.append(need(DESCRIPTION, "Add a line on what it is", f"{c} <what it is, in one line>",
                          ("To skip this step", f"{c} complete as is")))
    if refs and not keys:
        needs.append(need(PENDING, "Kav still has to set it up for drawing", c))
    row = "location" if loc else "object"
    extras = change_extras(c, bool(refs or gens), prompt, "it")
    return piece(row, f"{row}-{stem}", name, needs=needs, refs=refs, gens=gens, face=refs[0] if refs else None, extras=extras,
                 text=text, source=src, about=[("", clean(what)), ("Whose turf", turf), ("Kav's prompt", prompt)])


# --- styles ----------------------------------------------------------------------

def shipped(repo):
    """The built-in looks (looks/<pack>/), copied into styles/ when missing."""
    try:
        import looks
        looks.install(repo, quiet=True)
        return set(looks.builtin(repo))
    except Exception:
        return set()


def style_row(sd, repo, briefs, principals, playground=False):
    active = (briefs.get("defaults", {}) or {}).get("style_pack", "")
    style = read(sd / "style" / "style.md")
    builtin = shipped(repo)
    packs = {}
    for base in (repo / "styles", sd / "styles"):
        if base.is_dir():
            for p in sorted(base.iterdir()):
                if p.is_dir() and images(p):
                    packs.setdefault(p.name, p)
    out = []
    added = [x for x in (briefs.get("defaults", {}) or {}).get("extra_style_packs", []) or [] if x != active]
    for gone in [x for x in [active] + added if x and x not in packs]:
        # the story names a look that is not on this machine (an update or a move removed it)
        out.append(piece("style", f"style-{gone}", gone.replace("-", " ").capitalize(), placeholder="!",
                         needs=[need(IMAGES, f"This story's look \u201c{gone}\u201d is missing from your looks "
                                     f"folder, so Kav can't draw in it. Put its pictures back in styles/{gone}/, "
                                     f"or pick another look", "/kav-style")],
                         tile_text="Missing"))
    for name, p in sorted(packs.items(), key=lambda kv: (kv[0] != active, kv[0] not in added, kv[0] in builtin, kv[0])):
        refs = images(p)
        kind = "built in" if name in builtin else "custom"
        readme = read(p / "README.md")
        title = re.match(r"#\s+(.+)", readme)
        maker = re.search(r"Pocket Kav's gallery, made by (.+?)\.", readme)
        if maker:
            kind = "Pocket Kav" if maker.group(1) == "Pocket Kav" else f"by {maker.group(1)}"
        label = title.group(1).strip() if title else name
        medium = read(p / "medium.txt").strip()
        if name in added:
            missing = [k for k in principals if not done(sd / "cast" / k / name)]
            needs = [need(PENDING, f"Character sheets still to draw in this look: {', '.join(missing)}", "/kav-cast")] if missing else []
            out.append(piece("style", f"style-{name}", label, needs=needs, refs=refs, text=medium, source=p / "medium.txt",
                             about=[("", medium), ("Used for", "the panels Kav marks for this look; the main look for the rest")],
                             tile_text=f"✓ Added · {kind}"))
            continue
        if name != active:
            out.append(piece("style", f"style-{name}", label, state="available",
                             extra=pick_buttons([("use this look", "style", name, f"/kav-style {name}"),
                                                 ("add this look", "style", f"add {name}", f"/kav-style {name} add")]),
                             refs=refs, text=medium, source=p / "medium.txt", about=[("", medium)], tile_text=kind))
            continue
        samples = [s for s in images(sd / "style" / "samples") if "old" not in s.stem]
        needs = []
        # Locked when style.md carries a "Locked:" line (the author's approval, or the tested lock),
        # or says so near the top. "Not locked" is not locked.
        head = style.lower()[:600]
        locked = bool(re.search(r"^\**locked\b", style, re.I | re.M)) or (
            "locked" in head and not re.search(r"not (yet )?locked|unlocked", head))
        if not locked and playground:
            needs.append(need(PENDING, "Tell Kav when you are happy with this look", f"/kav-style {name} approved"))
        elif not locked:
            needs.append(need(PENDING, "Next, the cast: Kav draws your first character in this look, and you decide "
                              "from there (change them, try another style, or go on)", "/kav-cast",
                              ("Want to see a sample scene in this look first?", f"/kav-style {name} sample")))
        missing = [k for k in principals if not done(sd / "cast" / k / name)]
        if missing and locked:
            needs.append(need(PENDING, f"Characters still to draw in this look: {', '.join(missing)}", "/kav-cast"))
        look = field(style, "The look") or medium
        out.append(piece("style", f"style-{name}", label, needs=needs, refs=refs, gens=samples,
                         face=samples[0] if samples else (refs[0] if refs else None), text=style,
                         source=sd / "style" / "style.md", about=[("", clean(look))], tile_text=f"✓ Selected · {kind}"))
    if not out:
        out.append(piece("style", "style-none", "Style",
                         needs=[need(IMAGES, "Pick one of Pocket Kav's looks, or add 2–5 images of your own", "/kav-style")]))
    return out


# --- story and chapters ------------------------------------------------------------

def state_text(sd):
    """story-state.md (Kav 2.0), else a 1.x kickoff-state.md."""
    return read(sd / "story-state.md") or read(sd / "kickoff-state.md")


def chapter_face(sd, ch):
    for pat in (f"style/samples/brief-{ch}.*", f"storyboard/{ch}-concept*", f"style/samples/{ch}-concept*"):
        hits = [p for p in sorted(sd.glob(pat)) if p.suffix.lower() in IMG and "old" not in p.stem]
        if hits:
            return hits[0]
    panels = sd / "chapters" / ch / "panels"
    for p in (panels / f"p01-panel1.png", *sorted(panels.glob("p01-panel*.png"))):
        if p.is_file():
            return p
    pages = images(sd / "chapters" / ch / "pages")
    return next((p for p in pages if re.match(r"p\d+\.", p.name)), None)


def storyboard_html(sd, story, ch_ids):
    parts = []
    for label, body in (("Shape", section(story, "Shape")), ("Intention and obstacle", section(story, "I/O"))):
        prose = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", esc(body[:1400]))
        parts.append(f"<h4>{label}</h4>" + (f'<div class="prose" dir="auto">{prose}</div>' if body else
                                             '<p class="missing">Not written yet</p>'))
    board = read(sd / "storyboard" / "storyboard.md")
    if board:
        parts.append(f'<details><summary>The whole storyboard</summary><pre dir="auto">{esc(board[:5000])}</pre></details>')
    for ch in ch_ids:
        card = read(sd / "storyboard" / f"{ch}.md")
        m = re.search(r"^#\s*Ch\s*\d+\s*[—–-]\s*(.+)$", card, re.M)
        title = m.group(1).strip() if m else ""
        art = chapter_face(sd, ch)
        src = thumb(art, 480) if art else None
        rows = [("Intention", field(card, "Intention") or field(card, "Chapter I/O")), ("Obstacle", field(card, "Obstacle"))]
        body = "".join(f'<p dir="auto"><b>{k}:</b> {esc(v)}</p>' if v else f'<p class="missing">{k}: not written yet</p>'
                       for k, v in rows)
        img = f'<img alt="" loading="lazy" src="{src}">' if src else '<p class="missing">No concept art yet</p>'
        head = f'<h5 dir="auto">{esc(ch[2:])}{" · " + esc(title) if title else ""}</h5>'
        parts.append(f'<div class="card">{head}{img}{body}</div>' if card else
                     f'<div class="card">{head}<p class="missing">Not planned yet</p></div>')
    return "".join(parts)


def story_row(sd, slug, ch_ids, playground=False, cast_names=(), pack=""):
    story = read(sd / "story.md")
    state_md = state_text(sd)
    concept_text = story.split("## Pitch")[0]
    line = pitch_line(story) or field(story, "Intention")
    synopsis = section(concept_text, "Synopsis") or field(concept_text, "Synopsis") or field(story, "Obstacle")
    k = f"/kav-story {slug}"
    if playground:
        # A playground has no pitch, storyboard or chapters: say what it is, and nothing is missing.
        who = ", ".join(cast_names) or "your photos"
        what = clean(line or synopsis) or f"A Kav playground: comics from photos of {who}" + (f" in the {pack} style." if pack else ".")
        return [piece("story", "concept", "Story", text=concept_text, source=(sd / "story.md") if story else None,
                      about=[("", what), ("", "This is a playground, so there is no storyboard to develop. "
                                              "Every panel you make is in the Playground row.")], tile_text=what)]
    needs = []
    if not line and not synopsis:
        needs.append(need(DESCRIPTION, "Tell Kav the story in a line, and roughly what happens", k))
    elif not (re.search(r"\*\*Status:\*\*\s*(accepted|reviewed)", story, re.I) or
              re.search(r"locked", story.split("## Pitch", 1)[1][:600] if "## Pitch" in story else "", re.I)):
        needs.append(need("In progress", "The story's shape isn't settled yet", k))
    brief = [("brief", u) for _, u in links_in(state_md, r"brief")][-1:]
    cover = sd / "package" / "cover.png"
    out = [piece("story", "concept", "Story", needs=needs, gens=[cover] if cover.is_file() else [], face=None,
                 text=concept_text, source=sd / "story.md", links=brief,
                 about=[("", clean(line)), ("", clean(synopsis))], tile_text=clean(line or synopsis))]

    cards = sorted((sd / "storyboard").glob("ch[0-9]*.md"))
    missing = [c for c in ch_ids if not (sd / "storyboard" / f"{c}.md").is_file()]
    needs = []
    if not cards:
        needs.append(need("Not started", "Plan the chapters", k))
    elif missing:
        needs.append(need("In progress", f"{len(missing)} chapter{'s' if len(missing) > 1 else ''} still to plan", k))
    arts = [a for a in (chapter_face(sd, c) for c in ch_ids) if a]
    out.append(piece("story", "storyboard", "Storyboard", needs=needs, gens=arts,
                     source=(sd / "storyboard" / "storyboard.md") if (sd / "storyboard" / "storyboard.md").is_file() else None,
                     extra=storyboard_html(sd, story, ch_ids)))
    return out


def next_reader(d):
    """The 'continue reading' link at the end of a chapter's swipe reader: the next chapter's reader."""
    page = read(d / "pages" / "reader-story.html") if d else ""
    for url, label in re.findall(r'href="(https://[^"]+)"[^>]*>\s*([^<]{1,80})', page):
        if re.search(r"[←→]", label):
            return url
    return None


def chapter_row(sd, n_hint):
    cards = {c.stem for c in (sd / "storyboard").glob("ch[0-9]*.md")}
    dirs = {d.name: d for d in (sd / "chapters").glob("ch[0-9]*") if d.is_dir()} if (sd / "chapters").is_dir() else {}
    ids = sorted(cards | set(dirs) | {f"ch{i:02d}" for i in range(1, n_hint + 1)})
    linked_from_prev = {ids[i + 1]: next_reader(dirs.get(ids[i])) for i in range(len(ids) - 1)}
    out = []
    for ch in ids:
        card = read(sd / "storyboard" / f"{ch}.md")
        d = dirs.get(ch)
        pages = [p for p in images(d / "pages") if re.match(r"p\d+\.", p.name)] if d else []
        drawn = d and ((d / "panels" / "candidates").is_dir() or list((d / "panels").glob("p*-panel*.png")))
        planned = d and ((d / "panels" / "plan.md").is_file() or (d / "script.md").is_file())
        readers = d and (d / "pages" / "reader-story.html").is_file()
        c = f"/kav-panels {ch[2:]}"
        if readers and pages:
            needs = []
        elif pages:
            needs = [need(PENDING, "Pages are drawn; Kav still has to build the reader", "/kav-produce readers")]
        elif drawn:
            needs = [need("Being drawn", "Panel by panel: pick each one, or say \"run with it\" for the rest", c)]
        elif planned:
            needs = [need("Being written", "Scenes are planned; drawing hasn't started", c)]
        elif card and re.search(r"\*\*Status:\*\*\s*approved", card, re.I):
            needs = [need("Not started", "The storyboard is approved. Next: panel 1 in two options, for you to pick", c)]
        elif card:
            needs = [need("Not started", "The storyboard is waiting for your approval", f"/kav-story {sd.name} {ch}")]
        else:
            needs = [need("Not started", "Not planned yet", f"/kav-story {sd.name} {ch}")]
        m = re.search(r"^#\s*Ch\s*\d+\s*[—–-]\s*(.+)$", card, re.M)
        links = (links_in(read(d / "chapter-state.md")) if d else []) + \
            links_in(read(sd / "story-state.md"), rf"\b{ch}\b")
        links = [(lbl, u) for lbl, u in links if lbl in ("classic", "carousel", "story", "comic", "reader", "published", "site")]
        if readers and not any(lbl in ("story", "carousel") for lbl, _ in links) and linked_from_prev.get(ch):
            links.insert(0, ("story", linked_from_prev[ch]))
        face = chapter_face(sd, ch)
        out.append(piece("chapter", ch, ch[2:], needs=needs, pages=pages, face=face,
                         gens=[face] if face and face not in pages else [], text=card,
                         source=(sd / "storyboard" / f"{ch}.md") if card else None, links=links,
                         about=[("", m.group(1).strip() if m else ""), ("Intention", field(card, "Intention") or field(card, "Synopsis"))],
                         placeholder=ch[2:]))
    return out, ids


def panel_pieces(d, row, prefix, cmd, ch_num=None):
    """One square per panel in a panels/ folder, in reading order, from its batches, candidates
    and picks. A panel drawn and not picked shows its takes (A and B, named) waiting for the
    author, with one-tap answers: everything Kav waits on is on the Story Tool, not only in chat."""
    if not d.is_dir():
        return []
    import sys as _sys
    _sys.path.insert(0, str(Path(__file__).resolve().parent))
    try:
        from panel_batch import option_of
    except Exception:  # pragma: no cover
        def option_of(panel, k):
            return ("A" if k % 2 else "B") if panel.get("line_b") else None
    spec_of, order, picked = {}, [], {}
    for bf in sorted(d.glob("batch-*.json"), key=lambda f: f.stat().st_mtime):
        try:
            spec = json.loads(read(bf) or "{}")
        except ValueError:
            continue
        for pn in spec.get("panels", []):
            if pn["id"] not in spec_of:
                order.append(pn["id"])
            if spec.get("mode") == "run":
                pn = {**pn, "_run": True}
            spec_of[pn["id"]] = {**spec_of.get(pn["id"], {}), **pn}
            if pn.get("picked"):
                picked[pn["id"]] = str(pn["picked"])
    for r in sorted((d / "reviews").glob("*.json")) if (d / "reviews").is_dir() else []:
        try:
            for pid, st in (json.loads(read(r) or "{}").get("panels") or {}).items():
                if st.get("pick") and not st.get("reroll"):
                    picked[pid] = str(st["pick"])
        except (ValueError, AttributeError):
            continue
    takes = {}
    for f in sorted((d / "candidates").glob("*-*.png")) if (d / "candidates").is_dir() else []:
        pid, _, k = f.stem.rpartition("-")
        if k.isdigit():
            takes.setdefault(pid, []).append(f)
    done = {f.stem: f for f in d.glob("*.png") if not f.stem.endswith(".phone") and "-" not in f.stem[-3:]}

    def key(pid):  # s1p2 -> (1, 2): reading order
        m = re.match(r"s(\d+)p(\d+)", pid)
        return (int(m.group(1)), int(m.group(2))) if m else (999, 0)

    def letter(pn, f):
        k = int(f.stem.rsplit("-", 1)[1])
        return option_of(pn, k) or str(k)

    out = []
    drawing_marked = False
    ids = sorted(set(order) | set(takes) | set(done), key=key)
    for pid in ids:
        pn = spec_of.get(pid, {})
        final = done.get(pid)
        tk = takes.get(pid, [])
        pk = picked.get(pid)
        pick = next((f for f in tk if f.stem.rsplit("-", 1)[1] == pk or letter(pn, f) == pk), None)
        where = f"ch{ch_num} " if ch_num else ""
        extra, tile_text = "", ""
        if final:
            needs, gens = [], [final]
        elif pick:
            needs = [need(PENDING, f"Picked {letter(pn, pick)}. Kav still has to add the text", cmd)]
            gens = [pick]
        elif tk and pn.get("_run"):
            # run with it: one image per panel, Kav's own; the other option on request
            needs, gens = [], tk
            extra = pick_buttons([("Draw the other option", "panel", f"{where}{pid} other", f"{cmd} other option for {pid}")])
        elif tk:
            needs = [need("Waiting for your pick", f"Pick {' or '.join(letter(pn, f) for f in tk)}, or tell Kav what "
                          f"to change. Then: next panel, or run with it and Kav draws the rest", f"{cmd} pick {pid} A")]
            gens = tk
            tile_text = "Waiting for your pick"
            btns = [(f"Pick {letter(pn, f)}", "panel", f"{where}{pid} {letter(pn, f)}", f"{cmd} pick {pid} {letter(pn, f)}")
                    for f in tk]
            if ch_num:
                btns += [("Next panel", "panel", f"{where}next", f"{cmd} next panel"),
                         ("Run with it", "panel", f"{where}run", f"{cmd} run with it")]
            extra = pick_buttons(btns)
        elif pn.get("_run") and not drawing_marked:
            # run with it: the first panel not drawn yet is the one being drawn now
            drawing_marked = True
            needs, gens = [need("Being drawn now", "Kav is drawing this panel now. It shows here when it's ready", None)], []
            tile_text = "Drawing now…"
        else:
            needs, gens = [need("Not drawn", "Not drawn yet" + (", next in the run" if pn.get("_run") else ""), cmd)], []
        caption = re.sub(r"(?im)^\s*caption\s*:\s*", "", pn.get("text", "")).strip()
        about = [("Caption", caption), ("Option A", pn.get("idea_a", "")),
                 ("Option B", pn.get("idea_b", "")), ("Scene", pn.get("line", "") if not pn.get("idea_a") else "")]
        pc = piece(row, f"{prefix}{pid}", pid, needs=needs, gens=gens, about=about, extra=extra,
                   tile_text=tile_text, placeholder=pid)
        if tile_text:  # the two options, labelled under each picture
            pc["labels"] = [f"{letter(pn, f)}" + (f" · {pn.get('idea_' + letter(pn, f).lower())}"
                                                  if pn.get('idea_' + letter(pn, f).lower()) else "") for f in tk]
        out.append(pc)
    return out


def play_row(sd):
    """Panels made outside a chapter (chapters/play/panels/): one square per panel."""
    return panel_pieces(sd / "chapters" / "play" / "panels", "play", "play-", "/kav-panels panel")


def _short(line, n=110):
    line = re.sub(r"\{([^}]+)\}", r"\1", line or "").strip()
    first = re.split(r"(?<=[.;])\s", line)[0]
    return (first[: n - 1] + "…") if len(first) > n else first


CELLS = {"4:5": 1, "8:5": 2, "12:5": 3}
SPARK = ('<svg class="spark" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5c.7 5.2 3.3 7.8 8.5 8.5'
         '-5.2.7-7.8 3.3-8.5 8.5-.7-5.2-3.3-7.8-8.5-8.5 5.2-.7 7.8-3.3 8.5-8.5z" fill="currentColor"/></svg>')


def storyboard_plan(d):
    """The chapter's panels as the approved storyboard plans them, before anything is drawn:
    {plan id: {"cells", "caption", "see"}} in reading order. Scene S<n> with N panels gives
    s<n>p1..p<N>; a one-panel scene marked wide (two or three cells) keeps that shape."""
    sb = d.parent.parent / "storyboard" / f"{d.name[:4]}.md"
    out = {}
    for m in re.finditer(r"(?ms)^###\s*S(\d+)\b(.*?)(?=^###\s|^##\s|\Z)", read(sb)):
        n, body = int(m.group(1)), m.group(2)
        field = lambda k: (re.search(rf"(?m)^\*\*{k}:\*\*\s*(.+)$", body) or [None, ""])[1].strip()  # noqa: E731
        pl = field("Panels")
        cnt = int((re.match(r"\d+", pl) or [1])[0]) if pl else 1
        cells = 1
        if cnt == 1 and re.search(r"three cells|שלושה תאים|panoram|פנורמ", pl, re.I):
            cells = 3
        elif cnt == 1 and re.search(r"wide|two cells|רחב|שני תאים", pl, re.I):
            cells = 2
        for k in range(1, max(cnt, 1) + 1):
            out[f"s{n}p{k}"] = {"cells": cells, "caption": field("Caption"), "see": field("What we see")}
    return out


def chapter_model(d):
    """A chapter's panels as the comic: pages of rows of (panel, cells), every panel tied to its
    plan id, its takes, the chosen take and its lettered file.

    One source of truth, in this order: the page layout (pages/layout.json) gives the reading
    order and the shapes; each lettered panel is tied to its plan id by its lettering spec ("plan",
    else the sNpM-K in its "panel" path), else by panels/manifest.md, else by position. Panels of
    the plan not yet on a page follow, shaped by their batch "ar". Before any layout, the plan
    alone is laid out in rows of three cells."""
    pdir = d / "panels"
    try:
        from panel_batch import option_of
    except Exception:  # pragma: no cover
        def option_of(panel, k):
            return ("A" if k % 2 else "B") if panel.get("line_b") else None
    spec_of, order, picked, run = {}, [], {}, set()
    for bf in sorted(pdir.glob("batch-*.json"), key=lambda f: f.stat().st_mtime) if pdir.is_dir() else []:
        try:
            spec = json.loads(read(bf) or "{}")
        except ValueError:
            continue
        for pn in spec.get("panels", []):
            pid = pn.get("id")
            if not pid:
                continue
            if pid not in spec_of:
                order.append(pid)
            spec_of[pid] = {**spec_of.get(pid, {}), **{k: v for k, v in pn.items() if v not in (None, "")}}
            if pn.get("picked"):
                picked[pid] = str(pn["picked"])
            if spec.get("mode") == "run" and not pn.get("picked"):
                run.add(pid)
    for r in sorted((pdir / "reviews").glob("*.json")) if (pdir / "reviews").is_dir() else []:
        try:
            for pid, st in (json.loads(read(r) or "{}").get("panels") or {}).items():
                if st.get("pick") and not st.get("reroll"):
                    picked[pid] = str(st["pick"])
        except (ValueError, AttributeError):
            continue
    takes = {}
    for f in sorted((pdir / "candidates").glob("*-*.png")) if (pdir / "candidates").is_dir() else []:
        m = re.fullmatch(r"(s\d+p\d+)-(\d+)", f.stem)
        if m:
            takes.setdefault(m.group(1), {})[int(m.group(2))] = f
    # the pages, as laid out
    lay = d / "pages" / "layout.json"
    pages, rtl = [], True
    try:
        lj = json.loads(read(lay) or "{}")
        rtl = lj.get("dir", "rtl") != "ltr"
        for pg in lj.get("pages", []):
            pages.append([[(c[0], int(c[1])) for c in row] for row in pg.get("rows", [])])
    except (ValueError, AttributeError, IndexError, TypeError):
        pages = []
    # lettered stem -> (plan id, take)
    link = {}
    for js in sorted((pdir / "lettering").glob("*.json")) if (pdir / "lettering").is_dir() else []:
        try:
            spec = json.loads(read(js) or "{}")
        except ValueError:
            continue
        m = re.search(r"(s\d+p\d+)-(\d+)", str(spec.get("panel", "")))
        plan = spec.get("plan") or (m.group(1) if m else None)
        if plan:
            link[js.stem] = (plan, int(m.group(2)) if m and m.group(1) == plan else None)
    manifest = read(pdir / "manifest.md")
    for stem in [c[0] for pg in pages for row in pg for c in row]:
        if stem in link:
            continue
        for line in manifest.splitlines():
            if re.search(rf"\b{re.escape(stem)}\b", line):
                m = re.search(r"\b(s\d+p\d+)\b", line)
                if m:
                    m2 = re.search(rf"{m.group(1)}-(\d+)", line)
                    link[stem] = (m.group(1), int(m2.group(1)) if m2 else None)
                    break

    def key(pid):
        m = re.match(r"s(\d+)p(\d+)", pid)
        return (int(m.group(1)), int(m.group(2))) if m else (999, 0)

    plan_ids = sorted(set(order) | set(takes), key=key)
    # last resort: laid-out panels with no link take the unlinked plan ids in reading order
    linked = {v[0] for v in link.values()}
    spare = [i for i in plan_ids if i not in linked]
    for stem in [c[0] for pg in pages for row in pg for c in row]:
        if stem not in link and spare and (pdir / f"{stem}.png").is_file():
            link[stem] = (spare.pop(0), None)

    plan = storyboard_plan(d)
    plan_ids += [i for i in plan if i not in plan_ids]  # still to come: from the storyboard
    plan_ids.sort(key=key)

    def panel(pid, stem=None, cells=None):
        pn = spec_of.get(pid, {})
        if pid in plan:
            pn = {**{"_caption": plan[pid]["caption"], "_see": plan[pid]["see"]}, **pn}
            if pid not in spec_of and not cells:
                cells = plan[pid]["cells"]
        tk = takes.get(pid, {})
        letter = lambda k: option_of(pn, k) or "A"  # noqa: E731
        cur = link.get(stem, (None, None))[1] if stem else None
        if cur is None and pid in picked:
            pk = picked[pid]
            cur = int(pk) if pk.isdigit() else next((k for k in tk if letter(k) == pk.upper()), None)
        if cur is None and pid in run and tk:
            cur = min(tk)
        if cur is None and stem and tk and len(tk) == 1:
            cur = min(tk)
        lettered = pdir / f"{stem}.png" if stem and (pdir / f"{stem}.png").is_file() else None
        state = "done" if (lettered or (cur is not None and cur in tk)) else "pick" if tk else "todo"
        return {"pid": pid or stem, "state": state, "stem": stem, "pn": pn, "takes": tk, "cur": cur, "lettered": lettered,
                "cells": cells or CELLS.get(pn.get("ar", "4:5"), 1), "run": pid in run, "letter": letter}

    out_pages, seen = [], set()
    for pg in pages:
        rows_ = []
        for row in pg:
            cells_ = []
            for stem, n in row:
                pid = link.get(stem, (None, None))[0] or stem
                seen.add(pid)
                cells_.append(panel(pid, stem, n))
            rows_.append(cells_)
        out_pages.append(rows_)
    rest = [panel(pid) for pid in plan_ids if pid not in seen]
    for p in [p for pg in out_pages for row in pg for p in row] + rest:
        if p["run"] and p["state"] == "todo":
            p["state"] = "drawing"
            break
    if rest:  # not on a page yet: rows of three cells, in reading order
        rows_, row, w = [], [], 0
        for p in rest:
            if w + p["cells"] > 3 and row:
                rows_.append(row)
                row, w = [], 0
            row.append(p)
            w += p["cells"]
        if row:
            rows_.append(row)
        out_pages.append(rows_)
    return out_pages, rtl


def panel_detail(p, idx, total, ids, ch, n):
    """The drill-down for one panel: large, lettering on/off, previous/next, the other option, re-roll."""
    pn, tk, cur, letter = p["pn"], p["takes"], p["cur"], p["letter"]
    pid = p["pid"]
    cmd = f"/kav-panels {n}"
    where = f"{n} {pid}"
    name = f"Panel {idx + 1}"
    cur_img = tk.get(cur) if cur else None
    cur_opt = letter(cur) if cur else None
    two = bool(pn.get("line_b"))
    alt_opt = ("B" if cur_opt == "A" else "A") if cur_opt and two else None
    alt_k = next((k for k in sorted(tk) if k != cur and letter(k) == alt_opt), None) if alt_opt else None
    alt_img = tk.get(alt_k) if alt_k else None
    idea = lambda o: pn.get(f"idea_{o.lower()}") or _short(pn.get("line" if o == "A" else "line_b", ""))  # noqa: E731
    prev_id = f"{ch}-{ids[idx - 1]}" if idx > 0 else ""
    next_id = f"{ch}-{ids[idx + 1]}" if idx + 1 < total else ""
    nav = ('<div class="pvnav">'
           + (f'<button type="button" class="pvgo" data-go="{esc(prev_id)}">‹ Previous</button>' if prev_id else "<span></span>")
           + f'<span>{esc(name)} of {total}</span>'
           + (f'<button type="button" class="pvgo" data-go="{esc(next_id)}">Next ›</button>' if next_id else "<span></span>")
           + "</div>")
    needs, face, extra = [], p["lettered"] or cur_img, ""
    look_line = (f'<p class="meta">Look: {esc(str(pn.get("style") or "main").replace("-", " ").title())}'
                 + (f' · lettering: {esc(pn["lettering_style"])}' if pn.get("lettering_style") else "") + "</p>"
                 if pn.get("style") or pn.get("lettering_style") else "")
    nav = nav + look_line
    if p["lettered"] or cur_img:
        if not p["lettered"]:
            needs = [need(PENDING, "Chosen. Kav still has to add the text", None)]
        main_l = thumb(p["lettered"], DETAIL_PX) if p["lettered"] else None
        main_c = thumb(cur_img, DETAIL_PX) if cur_img else None
        where_txt = f"{name} of {total}, chapter {int(n)}"
        imgs = (f'<img class="pvl" alt="{esc(where_txt)}, lettered" src="{main_l}">' if main_l else "") + \
               (f'<img class="pvc" alt="{esc(where_txt)}, without lettering" src="{main_c}"{" hidden" if main_l else ""}>' if main_c else "")
        toggle = ('<label class="pvtog"><input type="checkbox" class="pvtoggle" checked> Show the lettering</label>'
                  if main_l and main_c else "")
        alt = ""
        if alt_img:
            alt = (f'<h4>The other option</h4><div class="pvalt"><img alt="The other option" src="{thumb(alt_img, 260)}">'
                   f'<div><p dir="auto"><b>Option {esc(alt_opt)}:</b> {esc(idea(alt_opt))}</p>'
                   + pick_buttons([("use the other option", "panel", f"{where} use {alt_opt}", f"{cmd} use {alt_opt} for {pid}")])
                   + "</div></div>")
        elif alt_opt and idea(alt_opt):
            alt = (f'<h4>The other option</h4><p dir="auto"><b>Alternative option:</b> {esc(idea(alt_opt))}</p>'
                   + pick_buttons([("draw the other option", "panel", f"{where} draw {alt_opt}", f"{cmd} draw the other option for {pid}")]))
        reroll = '<p class="howto">\U0001F4AC To draw it again, comment on the picture with the change, e.g. \u201ccloser on his face\u201d.</p>'
        extra = nav + f'<div class="imgs pvbig">{imgs}</div>{toggle}' + alt + reroll
    elif tk:
        face = tk[min(tk)]
        needs = [need("Waiting for your pick", "Pick A or B, or tell Kav what to change. Then: next panel, or run with it", None)]
        figs = "".join(f'<figure class="opt"><img alt="" src="{thumb(f, DETAIL_PX // 2 + 40)}"><figcaption dir="auto">'
                       f'{esc(letter(k))} · {esc(idea(letter(k)))}</figcaption></figure>' for k, f in sorted(tk.items()))
        btns = [(f"Pick {letter(k)}", "panel", f"{where} {letter(k)}", f"{cmd} pick {pid} {letter(k)}") for k in sorted(tk)]
        btns += [("Next panel", "panel", f"{n} next", f"{cmd} next panel"),
                 ("Run with it: one option each", "panel", f"{n} run one", f"{cmd} run with it, one option"),
                 ("Run with it: two options, Kav picks", "panel", f"{n} run two", f"{cmd} run with it, two options")]
        extra = nav + f'<div class="imgs">{figs}</div>' + pick_buttons(btns)
    else:
        drawing = p.get("state") == "drawing"
        needs = [need("Being drawn now" if drawing else "Not drawn",
                      "Kav is drawing this panel now. It shows here when it's ready" if drawing
                      else "Still to come. Kav draws it in reading order", None)]
        coming = ""
        if pn.get("_caption"):
            coming += f'<h4>Caption</h4><p dir="auto">{esc(pn["_caption"])}</p>'
        see = pn.get("_see") or idea("A")
        if see:
            coming += f'<h4>What we see</h4><p dir="auto">{esc(see)}</p>'
        extra = nav + (f'<div class="coming">{coming}</div>' if coming else "")
    return piece(f"panels-{ch}", f"{ch}-{pid}", name, needs=needs, face=face, extra=extra, placeholder=str(idx + 1))


def chapter_view(sd, ch_piece):
    """One chapter on the Panels tab: the comic as its pages (rows and cell widths from the layout,
    right to left for an RTL book), each panel a clickable cell with no text on or under it."""
    ch = ch_piece["id"]
    n = ch[2:]
    d = sd / "chapters" / ch
    if not d.is_dir():
        d = next((x for x in (sd / "chapters").glob(f"{ch}*") if x.is_dir()), d) if (sd / "chapters").is_dir() else d
    pages, rtl = chapter_model(d) if d.is_dir() else ([], True)
    flat = [p for pg in pages for row in pg for p in row]
    ids = [p["pid"] for p in flat]
    pieces = [panel_detail(p, i, len(flat), ids, ch, n) for i, p in enumerate(flat)]
    by_id = {pc["id"]: pc for pc in pieces}
    title = ch_piece["about"][0][1] if ch_piece["about"] and not ch_piece["about"][0][0] else ""
    status = ""
    if ch_piece["needs"]:
        nd = ch_piece["needs"][0]
        status = f'<p class="meta">{esc(nd["text"])}</p>'
    reads = "".join(f'<a class="rd" href="{esc(u)}" target="_blank" rel="noopener">{esc(READ_LABELS.get(l, l))}</a>'
                    for l, u in ch_piece["links"])
    drawn = sum(1 for p in flat if p.get("state") == "done")
    count = f'<span class="count">{drawn} of {len(flat)} panels drawn</span>' if flat else ""
    html_ = [f'<section class="chap"><h2>Chapter {int(n)}{" · " if title else ""}<span dir="auto">{esc(title)}</span>{count}</h2>'
             + status + (f'<p class="reads">{reads}</p>' if reads else "")]
    for pg in pages:
        rows_html = []
        for row in pg:
            cells = []
            for p in row:
                pc = by_id[f"{ch}-{p['pid']}"]
                src = thumb(pc["face"], 900) if pc["face"] else None
                num = flat.index(p) + 1
                inner = (f'<img alt="Panel {num} of {len(flat)}, chapter {int(n)}" src="{src}">' if src
                         else f'<span class="num" aria-hidden="true">{num}</span>')
                wait = pc["needs"] and pc["needs"][0]["reason"] == "Waiting for your pick"
                drawing = p.get("state") == "drawing" and not src
                badge = ('<span class="dot"></span><span class="tag" dir="ltr">Your pick</span>' if wait else
                         f'<span class="tag live" dir="ltr">{SPARK}Drawing…</span>' if drawing else "")
                cls = "pcell" + (" wait" if wait else "") + (" empty" if not src else "") + (" drawing" if drawing else "")
                cells.append(f'<button class="{cls}" type="button" data-id="{esc(pc["id"])}" data-num="{num}" '
                             f'style="grid-column:span {p["cells"]}" '
                             f'aria-label="{esc(pc["name"])}">{inner}{badge}</button>')
            # A row of fewer than three cells is stretched to the full width, as the page is: never a hole.
            span = sum(p["cells"] for p in row)
            # (taller, at the panels' own shape, as assemble.py lays the page: never a cropped panel)
            fill = (f' style="grid-template-columns:repeat({span},1fr);aspect-ratio:{span * 0.8:.2f}/1"'
                    if 0 < span < 3 else "")
            rows_html.append(f'<div class="crow"{fill}>{"".join(cells)}</div>')
        html_.append(f'<div class="cpage" dir="{"rtl" if rtl else "ltr"}">{"".join(rows_html)}</div>')
    if not pages:
        html_.append('<p class="none">No panels yet.</p>')
    html_.append("</section>")
    return "".join(html_), pieces


def cost_tab(sd):
    """The Cost tab: what this story has cost so far, from ledger.jsonl (every paid generation is
    recorded the moment it is requested: redraws, touch-ups and takes nobody picked included)."""
    rows_ = []
    for line in read(sd / "ledger.jsonl").splitlines():
        try:
            rows_.append(json.loads(line))
        except ValueError:
            continue
    ok = [r for r in rows_ if r.get("outcome") == "ok"]
    if not ok:
        return ('<section><h2>Cost</h2><p class="none">Nothing paid for yet. Every image Kav draws for this story '
                'is counted here as it is made.</p></section>')

    def step(stage):
        st = stage or ""
        if st.startswith(("mugshots:", "touch-up:")):
            return "Cast"
        if st.startswith(("locations:", "objects:", "plate:")):
            return "Places & objects"
        m = re.match(r"ch(\d+)", st)
        if m:
            return f"Panels · chapter {int(m.group(1))}"
        if st.startswith(("style", "sample", "welcome")):
            return "Style"
        if st.startswith("playground"):
            return "Playground"
        return "Other"

    def item(stage):
        parts = (stage or "").split(":")
        return parts[1] if len(parts) > 1 else (parts[0] or "?")

    def money(x):
        return f"${x:,.2f}"

    total = sum(r.get("price") or 0 for r in ok)
    by_step, by_item, by_model = {}, {}, {}
    for r in ok:
        pr = r.get("price") or 0
        st = step(r.get("stage"))
        for d, k in ((by_step, st), (by_item, (st, item(r.get("stage")))),
                     (by_model, r.get("lane") or "?")):
            e = d.setdefault(k, [0, 0.0])
            e[0] += 1
            e[1] += pr

    def table(head, data, label):
        body = "".join(f'<tr><td dir="auto">{esc(label(k))}</td><td>{n}</td><td>{money(c)}</td></tr>'
                       for k, (n, c) in sorted(data.items(), key=lambda kv: -kv[1][1]))
        return (f'<h3>{head}</h3><table class="cost"><thead><tr><th></th><th>Images</th><th>Cost</th></tr></thead>'
                f'<tbody>{body}</tbody></table>')

    names = {"seedream": "Seedream 4.5", "nanobanana": "Nano Banana Pro"}
    latest = "".join(
        f'<tr><td>{time.strftime("%d %b %H:%M", time.localtime(r.get("at", 0)))}</td><td dir="auto">{esc(step(r.get("stage")))}'
        f' · {esc(item(r.get("stage")))}{(" · " + esc(r["line"])) if r.get("line") and len(r["line"]) < 30 else ""}</td>'
        f'<td>{money(r.get("price") or 0)}</td></tr>' for r in sorted(ok, key=lambda r: -r.get("at", 0))[:15])
    unpriced = sum(1 for r in ok if not r.get("price"))
    failed = len(rows_) - len(ok)
    notes = []
    if unpriced:
        notes.append(f"{unpriced} image(s) came from a tool with no known price and count as $0.")
    if failed:
        notes.append(f"{failed} request(s) failed and are not counted.")
    return (f'<section><h2>Cost</h2><div class="kpis"><div class="kpi"><span class="kv">{money(total)}</span><span class="kl">Spent so far</span></div>'
            f'<div class="kpi"><span class="kv">{len(ok)}</span><span class="kl">Images</span></div>'
            f'<div class="kpi"><span class="kv">{money(total / len(ok))}</span><span class="kl">Average per image</span></div></div>'
            + (f'<p class="hint">{" ".join(notes)}</p>' if notes else "")
            + table("By step", by_step, lambda k: k)
            + table("By item", by_item, lambda k: f"{k[0]} · {k[1]}")
            + table("By model", by_model, lambda k: names.get(k, k))
            + f'<h3>Latest</h3><table class="cost latest"><tbody>{latest}</tbody></table></section>')


# --- page ----------------------------------------------------------------------

def lettering_row(sd, slug):
    """The Style tab's lettering: one tile per lettering style, its thumbnail a close-up sample.

    The tile picture (style/lettering-<name>-tile.png) is made by tools/lettering_style.py; one
    that is missing is made here, once, when this machine can render (no picture otherwise)."""
    try:
        data = json.loads(read(sd / "style" / "lettering.json") or "{}")
    except ValueError:
        data = {}
    # Kav's own lettering is always a tile of its own; the author's styles sit beside it, each
    # under its own name (an older story may still hold one named "default": shown as it is).
    styles = {"default": (data.get("styles") or {}).get("default", {})}
    styles.update({k: v for k, v in (data.get("styles") or {}).items() if k != "default"})
    active = data.get("active") or "default"
    strat = {"mix": "Captions and balloons", "captions": "Captions only", "balloons": "Balloons only"}
    shape = {"classic": "classic balloons with a pointer", "oval": "oval balloons, no pointer",
             "box": "plain boxes, no pointer"}
    out = []
    for name, st in styles.items():
        t = sd / "style" / f"lettering-{name}-tile.png"
        if not t.is_file():
            try:
                subprocess.run([sys.executable, str(Path(__file__).with_name("lettering_style.py")), slug, "tile", name],
                               capture_output=True, timeout=90)
            except Exception:
                pass
        smp = sd / "style" / f"lettering-{name}-sample.png"
        ref = [f for f in sorted((sd / "style").glob(f"lettering-{name}-ref*")) if f.suffix.lower() in IMG]
        on = name == active
        label = "Kav\u2019s default" if name == "default" and not (data.get("styles") or {}).get("default") else name
        cap = st.get("caption") or {}
        what = (f'{strat.get(st.get("strategy", "mix"), "Captions and balloons")}, '
                f'{shape.get(st.get("balloon", "classic"), "classic balloons with a pointer")}'
                + ("; compact captions" if cap.get("layout") == "compact" else "")
                + (f'; {cap["ornament"]}s on the corners' if cap.get("ornament") not in (None, "none") else "") + ".")
        out.append(piece("lettering", f"lettering-{name}", label, state="ready" if on else "available", refs=ref,
                         gens=[smp] if smp.is_file() else [], face=t if t.is_file() else (smp if smp.is_file() else None),
                         about=[("", what), ("", st.get("note", ""))],
                         tile_text="\u2713 In use" if on else ("Available" if name == "default" else "For some panels"),
                         placeholder="Aa"))
    return out


def lettering_section(pieces):
    return f'<section><h2>Lettering</h2><div class="grid">{"".join(tile(p) for p in pieces)}</div></section>'


def tips_html(items, title="What you can ask Kav here"):
    """A folded list of what the author can say to Kav: (what it does, what to write)."""
    rows = "".join(f'<li><span>{esc(t)}</span>{cmdbox(c) if c else ""}</li>' for t, c in items)
    return f'<details class="tips"><summary>{esc(title)}</summary><ul>{rows}</ul></details>'


STEP = {"story": "Your story, and Kav's read of it: the curve, who wants what, and the review.",
        "storyboard": "Each chapter as scenes, one panel each.",
        "style": "The look of the book, and how the lettering looks.",
        "cast": "The characters, places and objects, each with the pictures that keep them the same in every panel.",
        "panels": "The comic itself, page by page. Click a panel to see it large.",
        "produce": "Package and share your story here.",
        "cost": "A log of all image generations for this story.",
        "notes": "Ideas for later, by you or Kav."}


def tab_tips(k, slug):
    T = {
        "story": [("Start or change the story", f"/kav-story {slug}"),
                  ("Take back one of Kav's edits", "undo R003"),
                  ("See the other way to fix it", "other option for R003"),
                  ("Change any line: comment on it, or say it", "change the intention to …")],
        "storyboard": [("Approve the board and go on", "approve"),
                       ("Change a scene: comment on it, or say it", "scene 3: make it night"),
                       ("Let Kav draw the whole chapter without stopping", "run with it"),
                       ("Storyboard the next chapter", f"/kav-story {slug} ch02")],
        "style": [("Pick or add a look (Kav asks: add it, or replace the old one)", "/kav-style <name>"),
                  ("Use a look you see here: comment on it", "use this look"),
                  ("Set the lettering: captions, balloons, colours, borders", "/kav-lettering <how it should look>"),
                  ("See a sample scene in the look", "/kav-style <name> sample")],
        "cast": [("Add someone, a place or an object", "/kav-cast <name>"),
                 ("Change a picture: comment on it, or say it", "/kav-cast <name> change: older, shorter hair"),
                 ("Draw them again from a new description", "/kav-cast <name> new prompt: …"),
                 ("Approve a character sheet", "/kav-cast <name> approve")],
        "panels": [("Draw a chapter", "/kav-panels <NN>"),
                   ("Pick an option: comment on the picture", "A or B"),
                   ("Go on panel by panel, or let Kav finish the chapter", "next panel · run with it"),
                   ("Draw a panel again: comment on it with the change", "re-roll: closer on his face"),
                   ("Switch to the other option, or draw it", "use the other option · draw the other option"),
                   ("Change the lettering style", "/kav-lettering <how it should look>")],
        "produce": [("Make or remake the readers", "/kav-produce readers"),
                    ("Change the trailer", "trailer: use panel 7, a shorter line"),
                    ("Make the book as a PDF", "/kav-produce pdf"),
                    ("Post to Instagram", "/kav-produce post"),
                    ("See how the posts did", "/kav-produce numbers")],
        "cost": [("Ask about the spend", "how much did chapter 1 cost?")],
        "notes": [("Add an idea", "/kav-note <idea>")],
    }
    return tips_html(T.get(k, [])) if k in T else ""


def hints(slug):
    return {"cast": ("To add someone", "/kav-cast <name>"),
            "location": ("To add a place", "/kav-cast <place>"),
            "object": ("To add an object", "/kav-cast <object>"),
            "style": ("To add a new look", "/kav-style <name>"),
            "story": ("To change the story", f"/kav-story {slug}"),
            "chapter": ("To draw the next chapter", "/kav-panels <NN>"),
            "play": ("To make another panel", "/kav-panels panel")}


ROWS = [("cast", "Cast"), ("location", "Locations"), ("object", "Objects"), ("style", "Styles"),
        ("story", "Story"), ("chapter", "Chapters")]

CHECK = ('<svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true"><path d="M3.5 8.5l3 3 6-7" fill="none" '
         'stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>')

CSS = """
:root{--page-ink:var(--ink);--bg:#f4f3f0;--surface:#ffffff;--ink:#1d2330;--soft:#6a7080;--line:#e2dfd8;--ready:#2e9d5b;--wait:#b6b9c1;--focus:#1f5fbf;--code:#f0eee9;
--display:"Karantina","Arial Narrow",system-ui,sans-serif;--body:"Varela Round","Segoe UI",system-ui,sans-serif;color-scheme:light}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#14171c;--surface:#1c2027;--ink:#e8eaee;--soft:#9aa0ac;--line:#2c323c;--ready:#43b872;--wait:#555b66;--focus:#7fb0ff;--code:#252a33;color-scheme:dark}}
:root[data-theme="dark"]{--bg:#14171c;--surface:#1c2027;--ink:#e8eaee;--soft:#9aa0ac;--line:#2c323c;--ready:#43b872;--wait:#555b66;--focus:#7fb0ff;--code:#252a33;color-scheme:dark}
*,*::before,*::after{box-sizing:border-box}
[hidden]{display:none!important}
body{margin:0;background:var(--bg);color:var(--ink);font-family:var(--body);padding-inline:16px;padding-block:20px 48px}
.wrap{max-width:1100px;margin:0 auto}
h1{font-family:var(--display);font-size:clamp(40px,7vw,64px);line-height:.95;margin:0 0 14px;text-wrap:balance}
.tabs{display:flex;gap:4px;border-bottom:1px solid var(--line);margin:0 0 22px}
.tabs button{all:unset;cursor:pointer;font-family:var(--display);font-size:28px;line-height:1;padding:6px 14px 8px;color:var(--soft);border-bottom:3px solid transparent;margin-bottom:-1px}
.tabs button[aria-selected="true"]{color:var(--ink);border-bottom-color:var(--ink)}
.tabs button:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.tabs .n{font-family:var(--body);font-size:12px;vertical-align:4px;margin-inline-start:6px;padding:1px 7px;border-radius:999px;background:var(--line);color:var(--ink)}
section{margin-bottom:26px}
h2{font-family:var(--display);font-size:30px;line-height:1;margin:0;color:var(--soft)}
.hint{display:flex;flex-wrap:wrap;align-items:center;gap:4px 8px;margin:4px 0 12px;font-size:12.5px;color:var(--soft)}
#panel h4.sub{margin-top:14px}
.sheet{background:#fffdf8;border:1px solid var(--line,#ddd);border-radius:10px;padding:12px;margin-bottom:12px}
.sheet .sec+.sec{margin-top:10px}
.sheet .lbl{font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--soft);margin:0 0 6px}
#panel .sheet .imgs{display:flex;gap:8px;flex-wrap:wrap}
.sheet figure{margin:0;text-align:center}
.sheet figcaption{font-size:12px;color:var(--soft);margin-top:2px}
#panel .sheet .face img{width:150px;height:150px;object-fit:cover}
#panel .sheet .poses img{width:110px;height:196px;object-fit:cover}
.pickbtn{font:inherit;font-weight:600;padding:8px 16px;border-radius:8px;border:0;background:var(--ink,#1c2230);color:#fff;cursor:pointer}
.pickbtn:disabled{opacity:.6}
.pickrow{display:flex;flex-wrap:wrap;gap:8px}
#panel:has(.pvbig){width:min(900px,100%)}
.pvnav{display:flex;justify-content:space-between;align-items:center;margin:4px 0 10px;gap:8px}
.pvgo{font:inherit;padding:6px 12px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
#panel .imgs.pvbig{display:block}#panel .pvbig img{display:block;width:100%;height:auto;max-height:78vh;object-fit:contain}
.pvtog{display:block;margin:8px 0}
.pvcap{font-size:1.05em;margin:8px 0}
.pvalt{display:flex;gap:12px;align-items:flex-start}.pvalt img{width:130px;height:auto;border-radius:6px}
.pickin{width:100%;font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);margin-bottom:8px;background:var(--surface);color:var(--ink)}
.chap{margin-bottom:34px}.chap .reads{margin:4px 0 10px}.chap .rd{margin-inline-end:14px}
.cpage{max-width:760px;background:#11151c;padding:10px;border-radius:6px;display:flex;flex-direction:column;gap:10px;margin:10px 0 18px}
.crow{display:grid;grid-template-columns:repeat(3,1fr);gap:10px;aspect-ratio:2.4/1}
.pcell{position:relative;padding:0;border:0;background:#2a2f38;cursor:pointer;overflow:hidden;border-radius:2px;min-height:0}
.pcell img{width:100%;height:100%;object-fit:cover;display:block}
.pcell.empty{background:transparent;border:2px dashed #4a505c}
.pcell:focus-visible{outline:3px solid var(--focus);outline-offset:2px}
.pcell .dot{position:absolute;top:8px;inset-inline-start:8px;width:14px;height:14px;border-radius:50%;background:#f0b429;box-shadow:0 0 0 3px #11151c}
.pcell .req{position:absolute;bottom:8px;inset-inline-end:8px;background:#f0b429;color:#1d2330;font-size:12px;font-weight:700;padding:3px 8px;border-radius:10px}
#panel{z-index:30}
.livebar{position:sticky;top:0;z-index:1;background:#1d2a44;color:#e8eefc;border-radius:10px;padding:10px 14px;margin:10px 0 4px;box-shadow:0 2px 10px #0003}
.livebar.waiting{background:#fff4d6;color:#5a4300;border:1px solid #f0d58a}
.livebar.redo{background:#3a2a1a;color:#fbe3c4}
.livebar .now{display:flex;align-items:center;gap:8px;font-size:15.5px;font-weight:600}
.livebar .now small{font-weight:400;opacity:.7}
.livebar .log{margin-top:6px;font-size:13.5px}
.livebar .log summary{cursor:pointer;opacity:.8}
.livebar .log ol{margin:6px 0 0;padding-inline-start:20px;opacity:.85}
.spark{width:16px;height:16px;flex:none;animation:spin 2.4s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
@keyframes pulse{50%{opacity:.55}}
.pcell .num{position:absolute;inset:0;display:grid;place-items:center;font-family:var(--display);font-size:46px;color:#5b6270}
.pcell.drawing,.pcell.livedraw{border:2px solid #6ea8ff;animation:pulse 1.6s ease-in-out infinite}
.pcell .tag{position:absolute;top:8px;inset-inline-end:8px;display:flex;align-items:center;gap:5px;background:#11151cdd;color:#fff;font-size:12px;font-weight:700;padding:3px 9px;border-radius:10px}
.pcell .tag.live{background:#2b5fd9}
.pcell .tag .spark{width:13px;height:13px}
.chap h2 .count{font-family:var(--body);font-size:14px;font-weight:400;color:var(--soft);margin-inline-start:12px}
.coming p{font-size:15px;line-height:1.55;margin:6px 0}
.howto{font-size:14px;color:var(--soft);margin:8px 0;unicode-bidi:plaintext}
.steplead{font-size:17px;margin:4px 0 8px;color:var(--ink)}
details.tips{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:8px 14px;margin:6px 0 16px}
details.tips summary{cursor:pointer;font-weight:600;font-size:14px;color:var(--soft);font-family:var(--body)}
details.tips ul{list-style:none;margin:8px 0 2px;padding:0;display:grid;gap:6px}
details.tips li{display:flex;flex-wrap:wrap;align-items:center;gap:8px;font-size:14px}
.reqbanner{background:#fff4d6;color:#5a4300;border:1px solid #f0d58a;border-radius:8px;padding:10px 14px;margin:6px 0 14px}
.reqs{background:#fff4d6;color:#5a4300;border-radius:8px;padding:8px 14px;margin:0 0 12px}.reqs h4{color:#5a4300}
.topbar{display:flex;align-items:center;gap:10px;justify-content:flex-end;margin:6px 0 -6px;font-size:13px;color:var(--soft)}
.spent::after{content:"·";margin-inline-start:10px}
.refresh{font:inherit;font-size:13px;padding:5px 12px;border-radius:8px;border:1px solid var(--line);background:var(--surface);color:var(--ink);cursor:pointer}
.refresh:disabled{opacity:.6}
.cost{border-collapse:collapse;width:100%;max-width:640px;margin:6px 0 18px}.cost td,.cost th{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left}.cost td:not(:first-child),.cost th:not(:first-child){text-align:right;white-space:nowrap}.kpis{display:flex;flex-wrap:wrap;gap:12px;margin:8px 0 14px}.kpi{background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:14px 20px;min-width:170px;display:flex;flex-direction:column;gap:4px}.kv{font-family:var(--display);font-size:3em;line-height:1;font-weight:700}.kl{color:var(--soft);font-size:.95em}.cost.latest td:nth-child(2){text-align:left;white-space:normal}
.opt{margin:0}.opt figcaption{font-weight:600;padding:6px 2px;font-size:.95em}
.pickmsg{font-size:13px;color:var(--soft);margin:8px 0 0}
.hint .cmd{display:inline-block}
.hint .cmd code{padding-block:3px;font-size:12px}
.cell{position:relative}
.cell .lk{all:unset;cursor:pointer;position:absolute;top:6px;inset-inline-start:6px;width:24px;height:24px;display:grid;place-items:center;
border-radius:6px;background:rgba(255,255,255,.92);color:#1d2330;box-shadow:0 1px 3px rgba(0,0,0,.25)}
.cell .lk:hover{background:#fff}
.cell .lk:focus-visible{outline:2px solid var(--focus)}
.cell .lk svg{width:14px;height:14px}
#panel .readers{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
#panel .readers span{display:inline-flex;align-items:center;border:1px solid var(--line);border-radius:999px;overflow:hidden}
#panel .readers a{font-size:13.5px;color:var(--focus);text-decoration:none;padding:4px 10px 4px 12px}
#panel .readers .cp{all:unset;cursor:pointer;display:grid;place-items:center;width:28px;align-self:stretch;border-inline-start:1px solid var(--line);color:var(--soft)}
#panel .readers .cp:hover{color:var(--ink);background:var(--bg)}
#panel .readers .cp svg{width:13px;height:13px}
.none{font-size:13px;color:var(--soft);margin:0}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(118px,1fr));gap:14px 10px}
.tile{all:unset;box-sizing:border-box;cursor:pointer;display:flex;flex-direction:column;gap:6px;transition:transform .15s ease}
.tile .sq{position:relative;aspect-ratio:1/1;border-radius:10px;overflow:hidden;background:var(--surface);box-shadow:0 0 0 3px var(--wait)}
.tile.ready .sq{box-shadow:0 0 0 3px var(--ready)}
.tile.available .sq{box-shadow:0 0 0 1px var(--line)}
.tile .name{font-size:13px;line-height:1.3;text-align:center;unicode-bidi:plaintext;overflow-wrap:anywhere;color:var(--ink)}
.tile .kind{display:block;font-size:11px;color:var(--soft)}
.tile:hover{transform:translateY(-2px)}
.tile:focus-visible{outline:3px solid var(--focus);outline-offset:4px;border-radius:10px}
.tile img{width:100%;height:100%;object-fit:cover;display:block}
.tile:not(.ready):not(.available):not(.selected) img{filter:grayscale(1) opacity(.7)}
.tile.selected .sq{box-shadow:0 0 0 4px var(--ink,#1c2230)}
.tile.selected .kind{color:var(--ink,#1c2230);font-weight:600}
.tile .ph{width:100%;height:100%;display:grid;place-items:center;font-family:var(--display);font-size:44px;color:var(--wait)}
.tile .txt{position:absolute;inset:0;padding:12px;font-size:13px;line-height:1.45;color:var(--ink);unicode-bidi:plaintext;text-align:start;
display:-webkit-box;-webkit-line-clamp:6;-webkit-box-orient:vertical;overflow:hidden;text-overflow:ellipsis}
.tile .txt::after{content:""}
.tile .counts{position:absolute;top:6px;inset-inline-end:6px;display:flex;gap:3px}
.tile .counts span{min-width:14px;padding:1px 6px;border-radius:999px;font-size:11px;text-align:center;font-variant-numeric:tabular-nums}
.tile .counts .r{background:rgba(255,255,255,.92);color:#1d2330}
.tile .counts .g{background:rgba(20,23,28,.72);color:#fff}
.tile .ok{position:absolute;bottom:6px;inset-inline-start:6px;width:20px;height:20px;border-radius:5px;background:var(--ready);display:grid;place-items:center}
#panel{position:fixed;inset-block:0;inset-inline-end:0;width:min(480px,100%);background:var(--surface);border-inline-start:1px solid var(--line);
box-shadow:-12px 0 30px -18px rgba(0,0,0,.5);overflow-y:auto;overflow-x:hidden;padding:22px 20px 40px;padding-top:calc(22px + env(safe-area-inset-top,0px))}
#panel h3{font-family:var(--display);font-size:40px;line-height:.95;margin:0 36px 10px 0;unicode-bidi:plaintext;overflow-wrap:anywhere}
#panel .ok-line{font-size:14px;margin:0 0 12px;color:var(--ready)}
#panel .close{all:unset;cursor:pointer;position:absolute;top:calc(14px + env(safe-area-inset-top,0px));inset-inline-end:14px;font-size:26px;line-height:1;color:var(--soft);padding:4px 8px;border-radius:6px}
#panel .close:focus-visible,#panel button:focus-visible{outline:2px solid var(--focus)}
#panel .about{max-height:4.9em;overflow:hidden;position:relative}
#panel .about.open{max-height:none}
#panel .about p{font-size:14.5px;line-height:1.6;margin:0 0 4px;white-space:pre-line;unicode-bidi:plaintext}
#panel .about p b{font-weight:600}
#panel .note{font-size:13px;color:var(--soft);margin:2px 0 6px}
#panel .note+.cmd{margin-bottom:16px}
#panel .imgs img,#panel .card img{cursor:zoom-in}
.tile.wide,.cell.wide{grid-column:1/-1}
.tile.wide .sq{aspect-ratio:auto;min-height:120px}
.tile.wide .txt{position:static;padding:16px 18px;font-size:16px;line-height:1.5;-webkit-line-clamp:5}
#lb{position:fixed;inset:0;z-index:10;background:rgba(10,12,16,.92);display:flex;flex-direction:column;align-items:center;justify-content:center;
gap:12px;padding:calc(20px + env(safe-area-inset-top,0px)) 16px calc(20px + env(safe-area-inset-bottom,0px))}
#lb img{max-width:100%;max-height:72vh;object-fit:contain;border-radius:6px}
#lb .t{max-width:760px;width:100%;color:#e8eaee;font-size:14px;line-height:1.5;overflow-y:auto;max-height:22vh}
#lb .t p{margin:0 0 6px}
#lb .t details summary{cursor:pointer;color:#aab1bd;font-size:13px}
#lb .t pre{white-space:pre-wrap;font:12px/1.5 ui-monospace,Menlo,monospace;color:#cfd4dc;margin:6px 0 0}
#lb .x{all:unset;cursor:pointer;position:absolute;top:calc(12px + env(safe-area-inset-top,0px));inset-inline-end:16px;font-size:30px;color:#fff;padding:4px 10px}
#lb .x:focus-visible{outline:2px solid #7fb0ff}
#lb{touch-action:pan-y;user-select:none}
#lb .nav{all:unset;cursor:pointer;position:absolute;top:40%;transform:translateY(-50%);width:44px;height:64px;display:grid;place-items:center;
font-size:40px;line-height:1;color:#fff;border-radius:8px;background:rgba(255,255,255,.08)}
#lb .nav:hover{background:rgba(255,255,255,.18)}
#lb .nav:focus-visible{outline:2px solid #7fb0ff}
#lb .prev{left:10px}
#lb .next{right:10px}
#lb .count{color:#aab1bd;font-size:12.5px;font-variant-numeric:tabular-nums;min-height:1em}
@media (max-width:560px){#lb .nav{width:34px;height:52px;font-size:32px;background:rgba(0,0,0,.35)}}
#panel .more{all:unset;cursor:pointer;font-size:13px;color:var(--focus);margin:4px 0 14px;display:inline-block}
#panel .todo{background:var(--bg);border-radius:10px;padding:12px 14px;margin:0 0 16px}
#panel .todo h4{margin-top:0}
#panel .todo p{font-size:14px;line-height:1.45;margin:10px 0 6px}
#panel .todo p:first-of-type{margin-top:0}
#panel .todo p.alt{color:var(--soft);font-size:13px}
#panel .links{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 14px}
#panel .links a{font-size:13.5px;color:var(--focus);text-decoration:none;border:1px solid var(--line);border-radius:999px;padding:4px 12px}
#panel .links a:hover{border-color:var(--focus)}
#panel h4{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--soft);margin:16px 0 8px}
#panel .imgs{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:8px}
#panel .imgs img{width:100%;border-radius:6px;display:block}
#panel .card{border-top:1px solid var(--line);padding-top:12px;margin-top:14px}
#panel .card h5{font-family:var(--display);font-size:26px;line-height:1;margin:0 0 8px;unicode-bidi:plaintext}
#panel .card img{width:100%;border-radius:6px;margin-bottom:8px}
#panel .card p,#panel .prose{font-size:14px;line-height:1.55;margin:0 0 6px;unicode-bidi:plaintext;white-space:pre-wrap}
#panel .missing{font-size:13px;color:var(--soft);font-style:italic;margin:0 0 6px}
#panel details{margin-top:18px}
#panel details summary{cursor:pointer;font:12px/1.4 ui-monospace,Menlo,monospace;color:var(--soft);overflow-wrap:anywhere}
#panel pre{white-space:pre-wrap;font-family:var(--body);font-size:13px;line-height:1.55;background:var(--bg);border-radius:8px;padding:12px;margin:8px 0 0;max-height:380px;overflow:auto;unicode-bidi:plaintext}
@media (prefers-reduced-motion:reduce){.tile{transition:none}}
"""

LIVE_JS = """
// Who can see each reader and the trailer: Kav checks the sharing of every link each turn and
// writes it to the db's `access` collection ({url, access}); the labels follow at once.
(async()=>{try{const db=window.claude&&window.claude.use?await window.claude.use('db'):null;if(!db)return;
  const names={public:'Public',shared:'Shared',private:'Private'};
  db.collection('access').onSnapshot(sn=>{sn.docs.forEach(d=>{const v=d.data()||{};if(!v.url||!names[v.access])return;
    document.querySelectorAll('.acc[data-link]').forEach(el=>{if(el.dataset.link!==v.url)return;
      el.textContent=names[v.access];el.className='acc '+v.access;
      const h=el.closest('figcaption')&&el.closest('figcaption').querySelector('.sharehint');if(h)h.hidden=v.access==='public'})})},()=>{})}catch(e){}})();
// What Kav is doing now: the latest status lines, from the build (status.jsonl) and live from the
// db's `status` collection, which Kav writes as it works (tools/status.py). The panel being drawn
// shows "Drawing…" on its square; a panel that just landed says so until the page is refreshed.
(function(){
  const bar=document.getElementById('livebar');if(!bar)return;
  const now=bar.querySelector('.now'),log=bar.querySelector('ol');
  let lines=[];try{lines=JSON.parse(document.getElementById('statusdata').textContent)||[]}catch(e){}
  const built=Date.parse(document.querySelector('.stamp[data-built]')?.dataset.built||'')||0;
  const ago=t=>{const s=Math.max(0,Math.round((Date.now()-t)/1000));return s<60?s+'s ago':s<3600?Math.round(s/60)+' min ago':Math.round(s/3600)+' h ago'};
  const spark='<svg class="spark" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 2.5c.7 5.2 3.3 7.8 8.5 8.5-5.2.7-7.8 3.3-8.5 8.5-.7-5.2-3.3-7.8-8.5-8.5 5.2-.7 7.8-3.3 8.5-8.5z" fill="currentColor"/></svg>';
  function paint(){
    const L=lines.filter(x=>x&&x.say&&x.at).map(x=>({...x,t:Date.parse(x.at)})).filter(x=>x.t).sort((a,b)=>a.t-b.t);
    const last=L[L.length-1];
    document.querySelectorAll('.pcell.livedraw').forEach(c=>{c.classList.remove('livedraw');c.querySelector('.tag.livetag')?.remove()});
    if(!last||last.state==='idle'||Date.now()-last.t>45*60*1000){bar.hidden=true;return}
    bar.hidden=false;bar.className='livebar '+(last.state||'step');
    now.textContent='';
    if(last.state!=='waiting'&&last.state!=='idle'){now.insertAdjacentHTML('beforeend',spark)}
    const s=document.createElement('span');s.dir='auto';s.textContent=last.say;now.append(s);
    const w=document.createElement('small');w.dataset.t=last.t;w.textContent=' · '+ago(last.t);now.append(w);
    // the cost so far, kept small: the newest status line carries it (tools/status.py)
    const sp=[...L].reverse().find(x=>x.spent);
    if(sp){const e=document.getElementById('spent');if(e){e.textContent=sp.spent;e.hidden=false}
      const c=document.createElement('small');c.textContent=' · '+sp.spent.replace(/^Spent so far: /,'')+' so far';now.append(c)}
    log.textContent='';
    L.slice(-12,-1).reverse().forEach(x=>{const li=document.createElement('li');li.dir='auto';li.textContent=x.say+' · '+ago(x.t);log.append(li)});
    bar.querySelector('.log').hidden=L.length<2;
    // squares: the one being drawn, and panels that landed after this page was built
    const drawing=last.state==='drawing'&&last.panel?last.panel:null;
    if(drawing){document.querySelectorAll('.pcell.drawing').forEach(c=>{if(c.dataset.id!==drawing){c.classList.remove('drawing');c.querySelector('.tag.live')?.remove()}})}
    const landed=new Set(L.filter(x=>x.state==='done'&&x.panel&&x.t>built).map(x=>x.panel));
    document.querySelectorAll('.pcell').forEach(c=>{
      const id=c.dataset.id;let tag=null;
      if(id===drawing&&!c.querySelector('img')&&!c.classList.contains('drawing')){tag=spark+'Drawing…'}
      else if(landed.has(id)&&c.classList.contains('empty')){tag='Drawn'}
      if(tag){c.classList.add('livedraw');c.insertAdjacentHTML('beforeend','<span class="tag live livetag" dir="ltr">'+tag+'</span>')}
    });
  }
  paint();setInterval(()=>{bar.querySelectorAll('small[data-t]').forEach(w=>w.textContent=' · '+ago(+w.dataset.t))},15000);
  (async()=>{try{const db=window.claude&&window.claude.use?await window.claude.use('db'):null;if(!db)return;
    db.collection('status').onSnapshot(sn=>{const seen=new Set(lines.map(x=>x.at+'|'+x.say));
      sn.docs.forEach(d=>{const v=d.data()||{};if(!seen.has(v.at+'|'+v.say))lines.push(v)});paint()},()=>{})}catch(e){}})();
})();
"""


JS = """
const panel=document.getElementById('panel'),body=document.getElementById('panel-body');let last=null;
document.querySelectorAll('.tile,.pcell').forEach(b=>b.addEventListener('click',()=>{const s=document.getElementById('d-'+b.dataset.id);if(!s)return;
last=b;body.innerHTML=s.innerHTML;panel.hidden=false;panel.scrollTop=0;
const a=body.querySelector('.about'),m=body.querySelector('.more');if(a&&m)m.hidden=a.scrollHeight<=a.clientHeight+2;
panel.querySelector('.close').focus();if(typeof showWaiting==='function')showWaiting()}));
function closePanel(){panel.hidden=true;if(last)last.focus()}
const lb=document.getElementById('lb');let lbSet=[],lbAt=0;
function showLb(i){lbAt=(i+lbSet.length)%lbSet.length;const im=lbSet[lbAt];lb.querySelector('img').src=im.src;
const t=lb.querySelector('.t'),l=im.dataset.line||'',pr=im.dataset.prompt||'';
t.innerHTML='';if(l){const p=document.createElement('p');p.dir='auto';p.textContent=l;t.append(p)}
if(pr){const d=document.createElement('details'),s=document.createElement('summary'),q=document.createElement('pre');s.textContent='Full prompt';q.textContent=pr;d.append(s,q);t.append(d)}
t.hidden=!(l||pr);const many=lbSet.length>1;lb.querySelectorAll('.nav').forEach(b=>b.hidden=!many);
lb.querySelector('.count').textContent=many?(lbAt+1)+' / '+lbSet.length:''}
function openLb(im){lbSet=[...body.querySelectorAll('.imgs img,.card img')];showLb(Math.max(0,lbSet.indexOf(im)));lb.hidden=false;lb.querySelector('.x').focus()}
function closeLb(){lb.hidden=true}
let swiped=false;
lb.addEventListener('click',e=>{if(swiped){swiped=false;return}if(e.target.closest('.prev')){showLb(lbAt-1);return}if(e.target.closest('.next')){showLb(lbAt+1);return}
if(e.target===lb||e.target.closest('.x'))closeLb()});
let sx=null,sy=null;
lb.addEventListener('pointerdown',e=>{sx=e.clientX;sy=e.clientY});
lb.addEventListener('pointerup',e=>{if(sx===null)return;const dx=e.clientX-sx,dy=e.clientY-sy;sx=null;
if(lbSet.length>1&&Math.abs(dx)>40&&Math.abs(dx)>Math.abs(dy)*1.5){swiped=true;setTimeout(()=>swiped=false,400);showLb(lbAt+(dx<0?1:-1))}});
panel.addEventListener('click',e=>{
  const im=e.target.closest('.imgs img,.card img');if(im){openLb(im);return}
  if(e.target.closest('.close')){closePanel();return}
  const pb=e.target.closest('.pickbtn');if(pb){pickIt(pb);return}
  const go=e.target.closest('.pvgo');if(go){goPanel(go.dataset.go);return}
  const more=e.target.closest('.more');if(more){const a=body.querySelector('.about');const open=a.classList.toggle('open');more.textContent=open?'Show less':'Read more'}
});
async function pickIt(b){
  const box=b.closest('.pickbox'),msg=box.querySelector('.pickmsg'),inp=box.querySelector('.pickin');
  let cmd=b.dataset.cmd,value=b.dataset.value;
  if(inp){const t=inp.value.trim();if(!t){msg.textContent='Say what to change first.';inp.focus();return}cmd+=' '+t;value+=' '+t}
  b.disabled=true;
  const copy=async()=>{try{await navigator.clipboard.writeText(cmd);msg.textContent='Copied "'+cmd+'". Paste it into the chat with Kav.'}
    catch(e){msg.textContent='Type this in the chat with Kav: '+cmd}};
  try{
    const db=window.claude&&window.claude.use?await window.claude.use('db'):null;
    if(!db){await copy();return}
    await db.collection('picks').add({kind:b.dataset.kind,value:value,created:new Date().toISOString(),done:false});
    msg.textContent='Picked. Kav sets it up next time you write in the chat, even just "go".';
  }catch(e){await copy()}
  finally{b.disabled=false}
}
// Requests the author sent from the Story Tool and Kav hasn't collected yet: shown on the panel
// and in its drill-down, so the author sees they were received.
let waiting={};
function paintWaiting(){
  document.querySelectorAll('.pcell .req').forEach(x=>x.remove());
  const total=Object.values(waiting).reduce((a,b)=>a+b.length,0);
  const ban=document.getElementById('reqbanner');
  if(ban){ban.hidden=!total;ban.textContent=total?(total===1?'1 request is':total+' requests are')+' waiting for Kav. Kav picks them up on your next message in the chat, even just "go".':''}
  for(const id in waiting){const c=document.querySelector('.pcell[data-id="'+id+'"]');
    if(c){const r=document.createElement('span');r.className='req';r.textContent='Sent to Kav';c.append(r)}}
  showWaiting();
}
function showWaiting(){
  if(panel.hidden||!last)return;const id=last.dataset.id,box=body.querySelector('.reqs');if(box)box.remove();
  const w=waiting[id];if(!w||!w.length)return;
  const d=document.createElement('div');d.className='reqs';const h=document.createElement('h4');h.textContent='Sent to Kav, waiting';d.append(h);
  w.forEach(t=>{const p=document.createElement('p');p.dir='auto';p.textContent=t;d.append(p)});
  const n=document.createElement('p');n.className='alt';n.textContent='Kav picks this up on your next message in the chat.';d.append(n);
  const nav=body.querySelector('.pvnav');(nav?nav.after(d):body.prepend(d));
}
(async()=>{try{const db=window.claude&&window.claude.use?await window.claude.use('db'):null;if(!db)return;
  db.collection('picks').onSnapshot(s=>{waiting={};s.docs.forEach(d=>{const v=d.data()||{};if(v.done||v.kind!=='panel')return;
    const m=String(v.value||'').match(/^(?:ch)?(\\d+)\\s+(s\\d+p\\d+)\\s*(.*)$/);if(!m)return;
    const id='ch'+m[1].padStart(2,'0')+'-'+m[2];const what=m[3].replace(/^reroll:\\s*/,'Re-roll: ').replace(/^use ([AB])$/,'Use option $1').replace(/^draw ([AB])$/,'Draw option $1').replace(/^([AB])$/,'Pick $1');
    (waiting[id]=waiting[id]||[]).push(what)});paintWaiting()},()=>{});
}catch(e){}})();
// Refresh: load the latest published version now, and ask Kav to rebuild from the story files
// on its next turn (a picks doc, shown as waiting until Kav marks it done).
(function(){const b=document.getElementById('refresh'),m=document.getElementById('refreshmsg');if(!b)return;
  let open=false;
  (async()=>{try{const db=window.claude&&window.claude.use?await window.claude.use('db'):null;if(!db)return;
    db.collection('picks').onSnapshot(s=>{open=s.docs.some(d=>{const v=d.data()||{};return v.kind==='refresh'&&!v.done});
      if(open&&!m.textContent)m.textContent='Rebuild sent to Kav: it happens on your next message.';if(!open&&m.textContent.startsWith('Rebuild sent'))m.textContent=''},()=>{})}catch(e){}})();
  b.addEventListener('click',async()=>{b.disabled=true;
    try{const db=window.claude&&window.claude.use?await window.claude.use('db'):null;
      if(db&&!open){await db.collection('picks').add({kind:'refresh',value:'rebuild',created:new Date().toISOString(),done:false});}
      m.textContent=db?'Rebuild sent to Kav: it happens on your next message. Loading the latest version…':'Loading the latest version…';}
    catch(e){m.textContent='Loading the latest version…'}
    setTimeout(()=>{try{sessionStorage.setItem('kav-tab-before-refresh',location.hash)}catch(e){}location.reload()},700);});
})();
function goPanel(id){const t=document.querySelector('.pcell[data-id="'+id+'"],.tile[data-id="'+id+'"]');if(t)t.click()}
panel.addEventListener('change',e=>{const t=e.target.closest('.pvtoggle');if(!t)return;
  const v=body.querySelector('.pvbig');v.querySelector('.pvl').hidden=!t.checked;v.querySelector('.pvc').hidden=t.checked});
document.addEventListener('keydown',e=>{
  if(lb.hidden&&!panel.hidden&&!e.target.closest('input[type=text]')&&(e.key==='ArrowRight'||e.key==='ArrowLeft')){
    const gs=[...body.querySelectorAll('.pvgo')];const g=gs.find(x=>x.textContent.includes(e.key==='ArrowRight'?'Next':'Previous'));
    if(g){goPanel(g.dataset.go);return}}
  if(!lb.hidden){if(e.key==='ArrowRight'){showLb(lbAt+1);return}if(e.key==='ArrowLeft'){showLb(lbAt-1);return}}
  if(e.key!=='Escape')return;if(!lb.hidden){closeLb();return}if(!panel.hidden)closePanel()});
const tabs=document.querySelectorAll('.tabs button');
const ids=[...tabs].map(t=>t.dataset.tab);
const alias={ideas:'notes',overview:'story',map:'story',cast:'cast',places:'cast',locations:'cast',chapters:'panels',publish:'produce',production:'produce',costs:'cost',spend:'cost'};
function pick(x){x=(x||'').replace('#','');x=alias[x]&&ids.includes(alias[x])?alias[x]:x;return ids.includes(x)?x:null}
function show(id,push){tabs.forEach(t=>{const on=t.dataset.tab===id;t.setAttribute('aria-selected',on);document.getElementById('tab-'+t.dataset.tab).hidden=!on});
panel.hidden=true;try{localStorage.setItem('kav-tab',id)}catch(e){}if(push)history.replaceState(null,'','#'+id)}
tabs.forEach(t=>t.addEventListener('click',()=>show(t.dataset.tab,true)));
let first=null;try{first=pick(localStorage.getItem('kav-tab'))}catch(e){}
show(pick(location.hash)||first||ids[0]);
window.addEventListener('hashchange',()=>{const x=pick(location.hash);if(x)show(x)});
"""


def esc(s):
    return html.escape(str(s), quote=True)


def pick_buttons(items, field=None):
    """What the author can tell Kav here. No buttons: the author comments on the picture (Claude's
    artifact comments), which reaches Kav with the spot it was made on. items: (label, kind, value,
    cmd); only the labels are shown, as examples of what to write."""
    ex = [lbl for lbl, *_ in items if lbl]
    say = " or ".join(f"\u201c{esc(x)}\u201d" for x in ex[:3])
    if field:
        say = (say + ", " if say else "") + "or say what should change"
    return f'<p class="howto">\U0001F4AC Comment on the picture to tell Kav{": " + say if say else ""}.</p>'


def pick_button(kind, value, cmd, label="Use this look"):
    return pick_buttons([(label, kind, value, cmd)])


def tile(p):
    cls = "ready" if p["state"] == "ready" else ("available" if p["state"] == "available" else "")
    if (p["row"] == "style" and p["tile_text"].startswith("✓ Selected")) or (p["row"] == "lettering" and p["state"] == "ready"):
        cls += " selected"  # the story's look: marked, in full colour, whatever its progress
    why = {"ready": "ready", "available": "available, not used in this story"}.get(p["state"], p["state"])
    src = thumb(p["face"], 320) if p["face"] else None
    if p["id"] == "concept" and p["tile_text"]:
        cls += " wide"
        inner = f'<span class="txt" dir="auto">{esc(p["tile_text"])}</span>'
    elif src:
        inner = f'<img alt="" src="{src}">'
    else:
        inner = f'<span class="ph" aria-hidden="true">{esc(p["placeholder"])}</span>'
    tip = f'{p["name"]} · {why}'
    kind = (f'<span class="kind">{esc(p["tile_text"])}</span>'
            if p["tile_text"] and (p["row"] in ("style", "play", "lettering") or p["row"].startswith("panels-")) else "")
    button = (f'<button class="tile {cls}" data-id="{esc(p["id"])}" title="{esc(tip)}" aria-label="{esc(tip)}"><span class="sq">{inner}'
              + (f'<span class="ok">{CHECK}</span>' if p["state"] == "ready" else "")
              + f'</span><span class="name" dir="auto">{esc(p["name"])}{kind}</span></button>')
    main = main_link(p)
    if not main:
        return button
    return (f'<div class="cell{" wide" if "wide" in cls else ""}">{button}<button class="cp lk" type="button" data-copy="{esc(main)}" '
            f'title="Copy the link to read it" aria-label="Copy the link to {esc(p["name"])}">{LINK_ICON}</button></div>')


LINK_ICON = ('<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M6.5 9.5l3-3M7 4.5l1-1a2.5 2.5 0 0 1 3.5 3.5l-1 1M9 11.5l-1 1a2.5 2.5 0 0 1-3.5-3.5l1-1" '
             'fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>')
READ_ORDER = ("story", "carousel", "reader", "site", "classic", "comic", "published", "brief")
READ_LABELS = {"story": "Read on a phone", "carousel": "Read on a phone", "classic": "Read as pages", "comic": "Read as pages",
               "brief": "The brief", "reader": "Read it", "site": "Read it", "published": "Read it"}


def main_link(p):
    """The one link worth copying from a square: the phone reader first."""
    links = dict(p["links"])
    return next((links[k] for k in READ_ORDER if k in links), None)


_SD = Path(".")
DETAIL_PX = 760
PAGE_BUDGET = 14_000_000  # artifacts cap at 16 MB; step the detail images down until the page fits under this


def image_grid(items, title, labels=None):
    figs = []
    for n, i in enumerate(items):
        u = thumb(i, DETAIL_PX)
        if not u:
            continue
        line, prompt = made_from(_SD, i)
        img = f'<img alt="" loading="lazy" src="{u}" data-line="{esc(line[:600])}" data-prompt="{esc(prompt[:4000])}">'
        if labels and n < len(labels) and labels[n]:
            img = f'<figure class="opt">{img}<figcaption dir="auto">{esc(labels[n])}</figcaption></figure>'
        figs.append(img)
    return f'<h4>{title}</h4><div class="imgs">{"".join(figs)}</div>' if figs else ""


POSE_LABELS = {"front": "Front", "three-quarter": "Mid angle", "side": "Side"}


def sheet_html(items, title):
    """A character sheet laid out as one sheet, in labelled sections, as in the Kav workshop deck."""
    def fig(i, label):
        u = thumb(i, DETAIL_PX)
        if not u:
            return ""
        line, prompt = made_from(_SD, i)
        return (f'<figure><img alt="{esc(label)}" loading="lazy" src="{u}" data-line="{esc(line[:600])}" '
                f'data-prompt="{esc(prompt[:4000])}"><figcaption>{esc(label)}</figcaption></figure>')
    by = {}
    for i in items:
        by.setdefault(Path(i).stem, i)
    face = fig(by["face"], "Face") if "face" in by else ""
    poses = "".join(fig(by[k], v) for k, v in POSE_LABELS.items() if k in by)
    other = "".join(fig(i, Path(i).stem.replace("-", " ").capitalize()) for i in items
                    if Path(i).stem not in ("face", *POSE_LABELS))
    if not (face or poses or other):
        return ""
    body = ""
    if face:
        body += f'<div class="sec"><p class="lbl">Face close-up</p><div class="imgs face">{face}</div></div>'
    if poses:
        body += f'<div class="sec"><p class="lbl">Poses</p><div class="imgs poses">{poses}</div></div>'
    if other:
        body += f'<div class="sec"><p class="lbl">Other views</p><div class="imgs">{other}</div></div>'
    return f'<h4>{title}</h4><div class="sheet">{body}</div>'


def detail(p):
    parts = [f'<button class="close" aria-label="Close">×</button><h3 dir="auto">{esc(p["name"])}</h3>']
    if p["links"]:
        parts.append('<div class="readers">' + "".join(
            f'<span><a href="{esc(u)}" target="_blank" rel="noopener">{esc(READ_LABELS.get(lbl, lbl.capitalize()))} ↗</a>'
            f'<button class="cp" type="button" data-copy="{esc(u)}" title="Copy link" aria-label="Copy link">{COPY_ICON}</button></span>'
            for lbl, u in p["links"]) + "</div>")
    if p["row"] == "lettering":
        parts.append('<p class="ok-line">✓ In use</p>' if p["state"] == "ready" else
                     f'<p class="ok-line" style="color:var(--soft)">{esc(p["tile_text"])}</p>')
    elif p["state"] == "ready":
        parts.append('<p class="ok-line">✓ Ready</p>')
    elif p["state"] == "available":
        parts.append('<p class="ok-line" style="color:var(--soft)">Available, not used in this story</p>')
    if p["about"]:
        rows = "".join(f'<p dir="auto">{f"<b>{esc(k)}:</b> " if k else ""}{esc(v)}</p>' for k, v in p["about"])
        parts.append(f'<h4>Description</h4><div class="about">{rows}</div><button class="more" type="button">Read more</button>')
    if p["needs"] or p["extras"]:
        todo = []
        cmds = []
        for n in p["needs"]:
            todo.append(f'<p dir="auto">{esc(n["text"])}</p>')
            if n["cmd"]:
                cmds.append((n["text"].split(".")[0], n["cmd"]))
            cmds += [alt for alt in n["alts"] if alt and alt[1]]
        cmds += list(p["extras"])
        if p["needs"]:
            parts.append(f'<div class="todo"><h4>To do</h4>{"".join(todo)}</div>')
        if cmds:
            parts.append(tips_html(cmds, "What you can ask Kav"))
    panel_row = p["row"] == "play" or p["row"].startswith("panels-")
    gens_title = ("Waiting for your pick" if p.get("labels") else "The panel") if panel_row else ("Sample" if p["row"] == "lettering" else "Made by Kav")
    order = (((p["gens"], "Character sheet"), (p["refs"], "Drawn from this reference")) if p["row"] == "cast" else
             ((p["refs"], "Your reference" if p["row"] == "lettering" else "Reference images"), (p["gens"], gens_title))) + ((p["pages"], "Pages"),)
    grids = "".join(sheet_html(items, title) if title == "Character sheet" else
                    image_grid(items, title, p.get("labels") if items is p["gens"] else None)
                    for items, title in order)
    if p["row"] == "cast" or panel_row:  # the pictures first, then the ways to answer
        parts += [grids, p["extra"]]
    else:
        parts += [p["extra"], grids] if p["extra"] else [grids]
    if p["source"] and (p["text"].strip() or Path(p["source"]).is_file()):
        body = p["text"].strip() or read(p["source"]).strip()
        parts.append(f'<details><summary>{esc(p["source"])}</summary><pre dir="auto">{esc(body[:5000])}</pre></details>')
    return f'<div hidden id="d-{esc(p["id"])}">{"".join(parts)}</div>'


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--story", required=True, help="slug under this repo's stories/, or a path to any story folder")
    ap.add_argument("--out")
    ap.add_argument("--suggest", help="an example note for the Notes tab; default: package/idea-suggestion.txt")
    ap.add_argument("--standalone", action="store_true",
                    help="write a complete HTML document (for a ChatGPT Site or any static host); artifacts don't need it")
    a = ap.parse_args()
    sd = Path(a.story).expanduser().resolve() if "/" in a.story else (REPO / "stories" / a.story).resolve()
    if not sd.is_dir():
        sys.exit(f"No such story: {sd}")
    repo = sd.parent.parent
    slug = sd.name
    global _SD
    _SD = sd
    briefs = json.loads(read(sd / "briefs.json") or "{}")
    meta = json.loads(read(sd / "story.json") or "{}")
    story_md = read(sd / "story.md")
    title = meta.get("title") or heading(story_md, slug).split("(")[0].strip()
    pack = (briefs.get("defaults", {}) or {}).get("style_pack", "")
    m = re.search(r"(\d+)\s*chapters", story_md + state_text(sd))
    n_hint = int(m.group(1)) if m else 0
    shape = re.search(r"^## Shape\s*\n(.*?)(?=^## |\Z)", story_md, re.S | re.M)
    if shape:  # the Shape table has one row per chapter
        n_hint = max(n_hint, len(re.findall(r"^\|\s*(?:ch)?\d+\s*\|", shape.group(1), re.M | re.I)))

    cast = cast_row(sd, briefs, pack)
    principals = [p["id"].split("-", 1)[1] for p in cast
                  if re.search(r"class:\**\s*principal", p["text"], re.I) and (sd / "cast" / p["id"].split("-", 1)[1]).is_dir()]
    chapters, ch_ids = chapter_row(sd, n_hint)
    # A playground is photos-first play with no story planned: no storyboard, no chapters, a row of panels.
    playground = meta.get("kind") == "playground" or bool(
        re.search(r"(format|start):[^\n]*\bplay", state_text(sd)[:400], re.I))
    play = play_row(sd)
    rows = {"cast": cast, "location": place_row(sd, briefs, "locations", "locations"),
            "object": place_row(sd, briefs, "objects", "objects"),
            "style": style_row(sd, repo, briefs, principals, playground),
            "story": story_row(sd, slug, ch_ids, playground, [p["name"] for p in cast], pack),
            "chapter": [] if playground else chapters, "play": play, "lettering": lettering_row(sd, slug)}
    order = [r for r in ROWS if not (playground and r[0] == "chapter")]
    if playground or play:
        order.insert([r[0] for r in order].index("story") + 1, ("play", "Playground"))

    hint = hints(slug)
    if playground:
        hint["story"] = ("To turn this into a story", f"/kav-story {slug}")
    labels = dict(ROWS + [("play", "Playground")])

    def section(k, label=None):
        return (f'<section><h2>{label or labels[k]}</h2>'
                + (f'<div class="grid">{"".join(tile(p) for p in rows[k])}</div>' if rows[k] else '<p class="none">None yet</p>')
                + "</section>")

    panels = '<p id="reqbanner" class="reqbanner" role="status" hidden></p>'
    if not playground:
        for chp in chapters:
            h, pcs = chapter_view(sd, chp)
            rows[f"panels-{chp['id']}"] = pcs
            panels += h
    if playground or play:
        panels += section("play")
    lang = story_page.story_lang(sd)
    tl = {}  # tab names stay in English whatever the story's language
    tabs = [("story", "Story", story_page.story_tab(sd, slug, cmdbox, playground, pick_buttons)
             + (section("story", "Concept art") if any(p["refs"] or p["gens"] for p in rows["story"]) else "")),
            ("storyboard", "Storyboard", None if playground else story_page.storyboard_tab(sd, slug, cmdbox)),
            ("style", "Style", section("style") + lettering_section(rows["lettering"])),
            ("cast", "Cast &amp; Places", section("cast") + section("location") + section("object")),
            ("panels", "Panels", panels),
            ("produce", "Production", None if playground else story_page.produce_tab(sd, slug, cmdbox, links_in, pick_buttons, thumb)),
            ("cost", "Cost", cost_tab(sd))]
    tabs = [(k, tl.get(k, lbl), f'<p class="steplead">{esc(STEP.get(k, ""))}</p>{tab_tips(k, slug)}' + body)
            for k, lbl, body in tabs if body is not None]
    ideas_html, ideas_css, ideas_js, n_ideas = ideas_section(sd, a.suggest)
    global DETAIL_PX
    status_lines = []
    for line in read(sd / "status.jsonl").splitlines()[-12:]:
        try:
            status_lines.append(json.loads(line))
        except ValueError:
            continue
    status_json = json.dumps(status_lines, ensure_ascii=False).replace("<", "\\u003c")
    for DETAIL_PX in (760, 600, 460, 340):
        page = render(title, tabs, rows, ideas_html, ideas_css, ideas_js, n_ideas, lang, status_json, spent_line(slug))
        if len(page.encode("utf-8")) < PAGE_BUDGET:
            break
    if a.standalone:
        head, body = page.split("<!--body-->", 1)
        page = (f'<!doctype html>\n<html lang="{esc(meta.get("lang", ""))}"><head>'
                '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
                f'{head}</head><body>{body}</body></html>\n')
    else:
        page = page.replace("<!--body-->", "", 1)
    out = Path(a.out) if a.out else sd / "package" / "story-map.html"
    finish(out, sd, rows, page)


def spent_line(slug):
    """The story's cost so far, small: "Spent so far: $1.44 (36 images)". Empty with no images yet."""
    try:
        import ledger
        s = ledger.summarise(slug)
    except Exception:
        return ""
    n = s.get("images") or 0
    return f"Spent so far: ${s.get('documented_minimum_usd', 0):.2f} ({n} image{'s' if n != 1 else ''})" if n else ""


def render(title, tabs, rows, ideas_html, ideas_css, ideas_js, n_ideas, lang="en", status_json="[]", spent=""):
    nav = "".join(f'<button role="tab" data-tab="{k}" aria-selected="false">{lbl}</button>' for k, lbl, _ in tabs)
    nav += (f'<button role="tab" data-tab="notes" aria-selected="false">Notes'
            f'<span class="n" id="ideas-count" data-n="{n_ideas}">{n_ideas}</span></button>')
    d = ""  # the interface reads left to right; story text carries its own direction (dir="auto")
    panes = "".join(f'<div id="tab-{k}" class="tabpanel" role="tabpanel"{d if k in ("story", "storyboard") else ""} hidden>{body}</div>' for k, _, body in tabs)
    panes += (f'<div id="tab-notes" role="tabpanel" hidden><p class="steplead">{esc(STEP["notes"])}</p>'
              f'{tab_tips("notes", "")}{ideas_html}</div>')
    details = "".join(detail(p) for ps in rows.values() for p in ps)
    return f"""<meta charset="utf-8">
<title>{esc(title)} · Story Tool</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Karantina:wght@700&family=Varela+Round&display=swap">
<style>{CSS}{story_page.CSS}{ideas_css}</style>
<!--body--><div class="wrap"><div class="topbar"><span class="spent" id="spent"{"" if spent else " hidden"}>{esc(spent)}</span><span class="stamp" data-built="{time.strftime('%Y-%m-%dT%H:%M:%S%z')}">Updated {time.strftime('%d %b, %H:%M')}</span>
</div>
<div id="livebar" class="livebar" role="status" aria-live="polite" hidden><div class="now"></div><details class="log"><summary>What Kav did so far</summary><ol></ol></details></div>
<h1 dir="auto">{esc(title)}</h1>
<nav class="tabs" role="tablist"{d}>{nav}</nav>
{panes}</div>
<aside id="panel" hidden><div id="panel-body"></div></aside>
<div id="lb" hidden role="dialog" aria-label="Image"><button class="x" aria-label="Close">×</button>
<button class="nav prev" aria-label="Previous image">‹</button><img alt="" draggable="false"><button class="nav next" aria-label="Next image">›</button>
<span class="count" aria-live="polite"></span><div class="t"></div></div>
{details}
<script id="statusdata" type="application/json">{status_json}</script>
<script>{JS}</script>
<script>{LIVE_JS}</script>
<script>{ideas_js}</script>
<script>{story_page.JS}</script>
"""


def finish(out, sd, rows, page):
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(page, encoding="utf-8")

    def rel(x):
        return str(x.relative_to(sd)) if x.is_relative_to(sd) else str(x)

    manifest = {p["id"]: {"name": p["name"], "row": p["row"], "state": p["state"],
                          "source": str(p["source"]) if p["source"] else None,
                          "reference_images": [rel(x) for x in p["refs"]],
                          "made_by_kav": [rel(x) for x in p["gens"]], "pages": [rel(x) for x in p["pages"]]}
                for ps in rows.values() for p in ps}
    out.with_suffix(".json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    all_p = [p for ps in rows.values() for p in ps]
    ready = sum(p["state"] == "ready" for p in all_p)
    print(f"{out} · {ready} of {len(all_p)} ready · {len(page) // 1024} KB")
    for p in all_p:
        if p["state"] not in ("ready", "available"):
            print(f"  {p['row']:9} {p['name']}: {p['state']}")


if __name__ == "__main__":
    main()
