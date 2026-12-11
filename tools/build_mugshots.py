#!/usr/bin/env python3
"""Build a character's mug shots: the reference sheet every later generation draws on.

A cast member starts as one or two loose images (a portrait, an inspiration photo) or
only a description. That is not enough to render them from any angle: a three-quarter
portrait carries no frontal information, so a selfie invents the face. This turns what
exists into a character sheet (a face close-up, then front, three-quarter and side, full body) written
to stories/<slug>/cast/<name>/<shot>.png, or cast/<name>/<pack>/<shot>.png with
--style-pack. Seed images are cast/<name>/source*.{png,jpg,jpeg,webp} plus --from.
Pass --draft to save an exploratory set under .../draft/, which the pipeline never
binds. The lane and the lifecycle stage are independent. Needs FAL_KEY.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kav_env import REPO  # noqa: E402
from kav_refs import (cast_dir, current_story, load_spec, root, set_story,  # noqa: E402
                      style_medium, style_pack_images)
import lanes  # noqa: E402
import ledger  # noqa: E402

# Seedream 4.5 needs at least 2560x1440 pixels in total. 1152x2048 was below it, and the 9:16
# views came back with a thin strip along the top (Dec 2026).
SEEDREAM_SIZES = {"1:1": (2048, 2048), "9:16": (1440, 2560), "4:3": (2304, 1728)}

# Frontal comes first: it is the view most often missing and the one selfies and close
# two-shots depend on.
SHOTS = {
    # A character sheet, as in the Kav workshop deck: a face close-up, then three poses, all
    # full body (front, mid angle, side). More expressions, poses and outfits come later as
    # sections of their own.
    "face": ("a close-up of the face and neck only, facing the camera straight on, eyes on the "
             "lens, neutral relaxed expression, mouth closed", "1:1"),
    "front": ("full body, head to feet, standing facing the camera straight on, arms relaxed at "
              "the sides, both feet visible on the ground, clear empty space above the head and "
              "below the feet, nothing cropped; an animal stands naturally, whole body visible", "9:16"),
    "three-quarter": ("full body, head to feet, standing turned about 45 degrees from the camera, "
                      "arms relaxed, both feet visible, nothing cropped; an animal stands at the same "
                      "angle, whole body visible", "9:16"),
    "side": ("full body, head to feet, seen exactly from the side in profile, standing, arms "
             "relaxed, both feet visible, nothing cropped; an animal in full side view", "9:16"),
}

# An animal's sheet: the face, then the whole animal standing on four legs at three angles.
ANIMAL = {
    "face": "a close-up of the animal's head, facing the camera, calm, mouth closed",
    "front": "the whole animal standing on all four legs, facing the camera, head to tail visible",
    "three-quarter": "the whole animal standing on all four legs, turned about 45 degrees, head to tail visible",
    "side": "the whole animal standing on all four legs in full side view, head to tail visible",
}

FRAME = ("A plain reference photograph of this exact character for a character sheet — the very "
         "same subject as in the reference image{plural}, whether a person or an animal: {spec}. "
         "Even soft studio lighting with no coloured cast, plain light-grey seamless background, "
         "sharp focus, no props, no motion, nothing stylised. "
         "Keep the subject's exact identity — face or muzzle structure, eye shape and spacing, "
         "nose, mouth, jawline or head shape, hair or fur colour, markings and texture, skin or "
         "coat tone, and apparent age. Never substitute a different species or individual. "
         "Only the camera angle and expression change.")

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def seed_images(name, extra=None):
    folder = cast_dir() / name
    out = []
    if folder.is_dir():
        out += sorted(p for p in folder.glob("source*") if p.suffix.lower() in IMG_EXT)
    legacy = cast_dir() / f"{name}.png"
    if legacy.exists():
        out.append(legacy)
    if extra:
        out.append(Path(extra).expanduser())
    return out


# ---------------------------------------------------------------------------------------
# A sheet in the story's look, the Pocket Kav way (kav-workshop/src/draw.ts, Dec 2026).
# Pocket's sheets were clearly better than 2.0's first ones, and the differences were all
# strategy, not wording patches:
#   * model: Pocket used Nano Banana Pro; on real side-by-side tests (Dec 2026) Seedream with
#     this method came out about as well at a quarter of the cost, so Seedream is the default
#     and Nano Banana Pro is the author's choice (--lane nanobanana);
#   * order: the two style images first, the photos last;
#   * pose: the close-up is NOT the photo's pose (turned ~30 degrees), or the model copies
#     the photo, angle and all;
#   * the full-body poses see ONE image, the finished close-up, never the photos: the photo's
#     camera angle then has nothing to leak into. A tight face close-up as the only seed pulled
#     the camera down (seen Dec 2026), so the close-up is chest up and the poses say eye level;
#   * with the author's photo, the photo says who this is; the story's description is left
#     out (it can disagree with the person in the photo), only the author's notes are kept;
#   * no photo: first a plain studio photo from the description, then the same path.
# ---------------------------------------------------------------------------------------
SHEET_LANE = "seedream"  # the author can choose nanobanana (--lane); ~4x the cost, little gain on real tests
POCKET_POSE = {
    "person": {
        "face": "New pose: the character is turned about thirty degrees to one side, seen from the chest up, camera exactly at eye level (never from above or below), eyes on the viewer, with a calm closed-mouth expression.",
        "front": "Full body, the entire figure inside the frame from the top of the head to the feet, standing squarely facing the camera, camera at eye level, arms relaxed at the sides, fully dressed from top to toe, footwear included, the same plain light-grey background continuing above the head (about a tenth of the frame) and below the feet, nothing cropped.",
        "three-quarter": "Full body, the entire figure inside the frame from the top of the head to the feet, standing turned about forty-five degrees to one side, camera at eye level, arms relaxed at the sides, fully dressed from top to toe, footwear included, the same plain light-grey background continuing above the head (about a tenth of the frame) and below the feet, nothing cropped.",
        "side": "Full body, the entire figure inside the frame from the top of the head to the feet, standing in full profile, seen exactly from the side, camera at eye level, arms relaxed at the sides, fully dressed from top to toe, footwear included, the same plain light-grey background continuing above the head (about a tenth of the frame) and below the feet, nothing cropped.",
    },
    "animal": {
        "face": "New pose: the animal's head and chest, turned slightly to one side, camera at the animal's eye level (never from above), calm, mouth closed.",
        "front": "The whole animal standing naturally on all four legs, facing the camera, the entire body, head and tail inside the frame with empty space around it.",
        "three-quarter": "The whole animal standing naturally on all four legs, seen slightly from the side, the entire body, head and tail inside the frame with empty space around it.",
        "side": "The whole animal standing naturally on all four legs, seen exactly from the side, the entire body, head and tail inside the frame with empty space around it.",
    },
}
ANIMAL_RE = r"\b(cat|kitten|dog|puppy|horse|bird|fox|rabbit|mouse|animal|parrot|goat|cow|donkey)\b"


def _bg_colour(im, y):
    """The background colour at row y: the median of the pixels at both edges of the frame."""
    w, h = im.size
    edge = max(2, w // 20)
    px = sorted(im.getpixel((x, y)) for x in list(range(0, edge)) + list(range(w - edge, w)))
    return px[len(px) // 2]


def _clean_top(out):
    """Paint a blank band or stray line along the top edge in the background colour.

    Seedream leaves a thin line, and sometimes a blank white band, across the top of some tall
    views (Dec 2026), even at full size. A band is a run of flat rows from the top edge whose
    colour differs from the background beside the head below it; up to a fifth of the frame
    is checked. The band is painted in the background colour of the first row below it.
    """
    try:
        from PIL import Image
        im = Image.open(out).convert("RGB")
        w, h = im.size
        step = max(1, w // 128)

        def flat(y):
            row = [im.getpixel((x, y)) for x in range(0, w, step)]
            mid = sorted(row)[len(row) // 2]
            return mid, all(sum(abs(a - b) for a, b in zip(p, mid)) <= 24 for p in row)

        def near(a, b, tol=18):
            return sum(abs(x - y) for x, y in zip(a, b)) <= tol

        limit = int(h * 0.2)
        band = 0
        top, ok = flat(0)
        while band < limit:
            c, ok = flat(band)
            if not ok or not near(c, top):
                break
            band += 1
        if band == 0 or band >= limit:
            return  # no flat top run, or a flat picture: leave it alone
        below = min(h - 1, band + max(2, h // 100))
        bg = _bg_colour(im, below)
        if near(top, bg, 40):
            return  # the top run is the background itself, give or take a soft vignette: leave it
        # Fill each column from the background just below the band, so a soft gradient carries on;
        # where the head is right below, use the background colour at the edges.
        px = im.load()
        for x in range(w):
            c = px[x, below]
            c = c if near(c, bg, 40) else bg
            for y in range(band + 1):
                px[x, y] = c
        im.save(out)
        print(f"  painted out a {band}px band along the top")
    except Exception as e:  # never lose a generated picture over a cosmetic fix
        print(f"  (top-edge clean skipped: {e})")


def _subject_rows(im):
    """Per row, the leftmost and rightmost pixel that is not background (None for a blank row)."""
    w, h = im.size
    px = im.load()
    # the background: the frame's side edges over the top 60%, which a sheet view leaves empty
    # (one row alone misled when a stray band ran along the top)
    edge = sorted(px[x, y] for y in range(0, max(1, int(h * 0.6)), max(1, h // 64)) for x in (0, 1, w - 2, w - 1))
    bg = edge[len(edge) // 2]
    step = max(1, w // 256)
    rows = []
    for y in range(h):
        xs = [x for x in range(0, w, step) if sum(abs(a - b) for a, b in zip(px[x, y], bg)) > 40]
        rows.append((xs[0], xs[-1]) if xs else None)
    return rows


def _not_closeup(out):
    """None when the face view is a real close-up; else a crop box (head and chest) to redraw from.

    A close-up's head is big (more than a fifth of the frame wide just below the top of the hair)
    and its chest fills the bottom edge. A whole figure, or one cut at the knees, fails one: seen
    level its head is small; seen from above its head looks big but only legs or feet reach the
    bottom (Dec 2026, from high-angle photos).
    Works on the plain background a sheet asks for; on anything else it stays quiet.
    """
    try:
        from PIL import Image
        im = Image.open(out).convert("RGB")
        w, h = im.size
        small = im.resize((256, max(1, round(256 * h / w)))) if w > 256 else im
        sw, sh = small.size
        rows = _subject_rows(small)
        spx = small.load()

        def flat(y):  # a stray band along the top is one flat colour edge to edge; a head is not
            row = [spx[x, y] for x in range(0, sw, 2)]
            mid = sorted(row)[len(row) // 2]
            return all(sum(abs(a - b) for a, b in zip(p, mid)) <= 24 for p in row)

        top = next((y for y, r in enumerate(rows) if r and r[1] - r[0] > sw * 0.03 and not flat(y)), None)
        if top is None or top > sh * 0.5:
            return None
        probe = rows[min(sh - 1, top + int(sh * 0.06))]
        if not probe:
            return None
        head_w = probe[1] - probe[0]
        # A close-up's chest fills the bottom edge (0.69 of the width or more on every real sheet);
        # a figure seen whole or to the knees leaves only legs or feet there (0.26 or less), even
        # from a high angle, where the head itself looks big (Tenzin and the student, Dec 2026).
        bottom = max(((r[1] - r[0]) if r else 0) for r in rows[int(sh * 0.92):]) / sw
        if head_w > sw * 0.22 and bottom >= 0.45:
            return None
        cx = (probe[0] + probe[1]) / 2
        side = min(sw, sh, max(head_w * (3.2 if head_w <= sw * 0.22 else 2.2), sw * 0.3), sw * 0.62 if head_w > sw * 0.22 else sw)
        x0 = max(0, min(sw - side, cx - side / 2))
        y0 = max(0, min(sh - side, top - side * 0.12))
        k = w / sw
        return tuple(round(v * k) for v in (x0, y0, x0 + side, y0 + side))
    except Exception:
        return None


def _gen(name, stage, prompt, images, lane, ratio, seed, provider, out, shot):
    size = SEEDREAM_SIZES[ratio] if lane == "seedream" else None
    try:
        img, via = lanes.generate(prompt, images, lane=lane, ar=ratio, size=size, seed=seed, provider=provider)
        out.write_bytes(img)
        if shot in ("front", "three-quarter", "side"):
            _clean_top(out)
        ledger.record(current_story(), stage=stage, tool="build_mugshots.py", provider=via,
                      lane=lane, ar=ratio, seed=seed, file=out, line=shot)
        print(f"  {shot} -> {out}  ({lane} via {via})")
        return 0
    except Exception as e:
        ledger.record(current_story(), stage=stage, tool="build_mugshots.py", provider=provider,
                      lane=lane, ar=ratio, seed=seed, outcome="error", error=e, line=shot)
        print(f"  {shot} FAILED: {str(e)[:300]}")
        return 1


def build_styled(name, style_pack, provider=None, describe=None, extra=None, force=False,
                 lane=None, shots=None, seed=7, draft=False, turn_lane=None):
    lane = lane or SHEET_LANE
    turn_lane = turn_lane or lane
    provider = provider or lanes.resolve(lane)
    spec = load_spec()
    who = (describe or spec["characters"].get(name, "")).strip()
    note = spec.get("mugshot_direction", {}).get(name, "").strip()
    animal = bool(re.search(ANIMAL_RE, f"{name} {who}", re.I))
    kind = "animal" if animal else "person"
    stage = f"mugshots:{name}:{style_pack}"
    seeds = seed_images(name, extra)
    # A starting photo an earlier version made from the description is not the author's photo:
    # leave it out. With no photo, the close-up is drawn straight from the description in the look.
    # A text-to-image "reference photo" first (Pocket's sourceJob) came back on Seedream as a
    # full body seen from above twice in a row (Dec 2026), whatever the framing words said, and
    # every view copied that camera; drawn in the look with the style images, the close-up came
    # out right.
    # The marker may name the Kav-drawn files ("file: source-01.png" lines); an older marker names
    # none, and then it means this character has no photo of the author's at all. A Kav-drawn seed
    # is already in some look: seeded from it, a sheet in another look copied the old rendering
    # (Nero stayed anime in a linocut story, Dec 2026). Leave them out; the description and the
    # new look draw the close-up.
    marker = cast_dir() / name / "source.made"
    if marker.exists():
        named = set(re.findall(r"(?m)^file:\s*(\S+)", marker.read_text(encoding="utf-8", errors="ignore")))
        seeds = [p for p in seeds if p.name not in named] if named else []
        if not seeds:
            print(f"  {name}: no photo of yours, so the sheet is drawn from the description in this look")
    if not seeds and not who:
        sys.exit(f"{name}: nothing to work from. Put a photo at cast/{name}/source.jpg, "
                 f"or pass --from <image> or --describe '<text>'")
    desc = (who + (" " + note if note else "")).strip()
    desc = desc + ("" if not desc or desc[-1] in ".!?" else ".")
    # With a photo, the photo wins on the face. The author's photos are often head and shoulders,
    # so dropping the description (as Pocket did) lost Maya's jeans, Guy's beard and the cat's eyes
    # (Dec 2026): it still settles clothes, shoes and every feature it names.
    settles = "markings and any feature" if animal else "clothes, footwear and any feature"
    look = (f"the face as in the photograph; for the {settles} named here, this description: {desc}"
            if desc else "exactly as in the photograph.") if seeds else desc
    # the poses see only the close-up, never the photograph
    pose_look = (f"the face as in image 1; for the {settles} named here, this description: {desc}"
                 if desc else "exactly as in image 1.") if seeds else desc
    rules = ""
    eyes = re.search(r"\b([a-z]+(?:[- ][a-z]+)?)\s+eyes\b", who, re.I)
    if eyes and eyes.group(1).lower() not in ("his", "her", "their", "the", "its"):
        # the style's figures have their own eye colour, and it won over "green eyes" (Dec 2026)
        rules += f" The eyes are {eyes.group(1).lower()}, whatever colour the style's figures have."
    if not animal:
        rules += (" Dressed exactly as the description says, the same outfit in every view; where it "
                  "names no sleeves, long sleeves.")
        # Unnamed clothes defaulted to modern ones: an old flute master in a mountain parable got
        # brown leather shoes under his robe (Dec 2026). The story's world settles them.
        world = str((spec.get("defaults", {}) or {}).get("world", "")).strip().rstrip(".")
        rules += (f" The story's world: {world}. Whatever the description does not name, clothes and footwear "
                  f"included, is plain and everyday for that world and period, never modern by default."
                  if world else
                  " Whatever the description does not name, clothes and footwear included, is plain and everyday "
                  "for the character's own world and period, never modern by default.")
    if re.search(r"\b(scar|mark|birthmark|tattoo|nick|notch)", who, re.I):
        rules += (" Any scar, nick or mark is old and fully healed, pale and flat, part of the skin exactly where "
                  "the description puts it; never a fresh cut, a wound, blood, a plaster or a bandage.")
    folder = cast_dir() / name / style_pack
    if draft:
        folder = folder / "draft"
    folder.mkdir(parents=True, exist_ok=True)
    medium = (style_medium(style_pack) or "illustration in the style of the style images").rstrip(".")
    medium = medium[:1].lower() + medium[1:]
    alone = ("Exactly one animal in the image: no person, no second animal, no object." if animal else
             "Exactly one person in the image: no second person, no animal, no object.")
    wanted = {s.strip() for s in shots.split(",")} if shots else set(SHOTS)
    failed = 0
    print(f"[{name}] {len(seeds)} reference photo(s) · sheet on {lane}")
    for shot in SHOTS:
        if shot not in wanted:
            continue
        out = folder / f"{shot}.png"
        if out.exists() and not force:
            print(f"  {shot} exists, skipping (--force to rebuild)")
            continue
        pose = POCKET_POSE[kind][shot]
        face = folder / "face.png"
        front = folder / "front.png"
        if shot in ("three-quarter", "side") and front.is_file() and face.is_file():
            # Chained, as Pocket's single full-body view was: the outfit is copied from the finished
            # full-body front, not re-invented per view from a chest-up close-up. Drawn separately,
            # Maya's three views wore three outfits (Dec 2026).
            wear = "fur, markings and colours" if animal else "clothes, footwear, colours and accessories"
            # Degrees alone gave a quarter turn for a "side" view on Seedream (Dec 2026); say what the
            # finished picture looks like instead.
            if animal:
                turn = ("Turn the animal so its body runs diagonally across the frame, head nearer the camera "
                        "on the left, the far legs partly hidden behind the near ones"
                        if shot == "three-quarter" else
                        "Turn the animal into a full side view: its body runs horizontally across the frame, head "
                        "at the left edge and tail at the right, all four legs in a row, one eye visible")
            else:
                turn = ("Turn the whole body about forty-five degrees from image 1's pose: one side of the face "
                        "and body more visible, the far shoulder and far arm partly hidden, the feet pointing "
                        "diagonally" if shot == "three-quarter" else
                        "Turn the whole body ninety degrees from image 1's pose, into full profile: the face seen "
                        "from the side, fully lit and never in shadow, with only one eye visible and the nose pointing at the left edge of the "
                        "frame, one shoulder toward the camera, the body narrow, the feet pointing left")
            if turn_lane == "nanobanana":
                # Option A: Nano Banana turns a reference; Seedream tends to hand image 1 back unchanged.
                images = [front, face]
                prompt = (f"Image 1 is this character's full-body reference, already drawn in the target style; image 2 is "
                          f"a close-up of the same character's face. {turn}: a new pose, not a copy of image 1. Draw "
                          f"the very same character in exactly the same drawing style as image 1, with exactly the "
                          f"same {wear} as in image 1, item for item; the face, hair and markings as in image 2. "
                          f"{pose} Plain flat empty light-grey background. {alone} The character: {pose_look}{rules} "
                          f"No border or frame line; the image runs edge to edge. No text, letters or labels anywhere.")
            else:
                # Option B: on Seedream, a full-body first reference comes back almost unchanged (Dec 2026),
                # so the close-up leads and the front comes second, for the clothes only.
                images = [face] if animal else [face, front]
                if animal:
                    # Animals have no outfit to copy, and Seedream handed the front back unchanged.
                    prompt = (f"Image 1 is this animal already drawn in the target style. {turn}: "
                              f"a brand-new pose. Draw the very same animal in exactly the same drawing style as image 1, "
                              f"with exactly the same {wear}. {pose} Plain flat empty light-grey background. {alone} The "
                              f"character: {pose_look}{rules} No border or frame line; the image runs edge to edge. No "
                              f"text, letters or labels anywhere.")
                else:
                    prompt = (f"Image 1 is this character already drawn in the target style. Image 2 shows the same character's "
                          f"full outfit, for the clothes only: do not copy its pose or angle. {turn.replace('image 1', 'image 2')}: "
                          f"a brand-new pose. Draw the very same character in exactly the same drawing style as image 1, "
                          f"wearing exactly the same {wear} as in image 2. {pose} Plain flat empty light-grey "
                          f"background. {alone} The character: {pose_look}{rules} No border or frame line; the image "
                          f"runs edge to edge. No text, letters or labels anywhere.")
            # A tall frame suits a standing person; a four-legged animal turned sideways is long, and in
            # a 9:16 frame the model kept it facing the camera.
            ratio = "4:3" if animal else "9:16"
            gen_lane = turn_lane
            failed += _gen(name, stage, prompt, images, gen_lane, ratio, seed,
                           provider if gen_lane == lane else lanes.resolve(gen_lane), out, shot)
            continue
        elif shot != "face" and face.is_file():
            images, ratio = [face], "9:16"
            same = ("" if animal else " The outfit is exactly the one in image 1 and the description, down to "
                    "the footwear.")
            prompt = (f"Image 1 is this character already drawn in the target style. Draw the very same character "
                      f"again, in exactly the same drawing style as image 1: the same line weight, the same way of "
                      f"drawing the eyes, nose and mouth, the same colours and shading, the same level of "
                      f"simplification. Keep the face, hair{', fur' if animal else ', clothes'} and markings exactly "
                      f"as in image 1. The whole figure is drawn in the same technique as image 1, the face and skin "
                      f"included: no photographic skin, no realistic shading anywhere. {pose} Plain flat empty "
                      f"light-grey background. {alone} The character: {pose_look}{rules}{same} No border or frame line; the image runs edge to edge. No text, letters or labels anywhere.")
        else:
            if shot != "face":
                print(f"  {shot}: no face close-up yet, drawing it from the photos")
            style = style_pack_images(style_pack, limit=2)
            # Another character's approved close-up in this look is the surest guide to how a face is
            # rendered in it: a photo-based sheet in a text-made look came out flatter and cleaner than
            # the cast already drawn (Dec 2026). Used as a style reference, never for who they are.
            others = spec.get("characters", {}) or {}
            peer = None if animal else next(
                (f for f in sorted(cast_dir().glob(f"*/{style_pack}/face.png"))
                 if f.parent.parent.name != name and not re.search(
                     ANIMAL_RE, f"{f.parent.parent.name} {others.get(f.parent.parent.name, '')}", re.I)), None)
            if peer:
                style = style + [peer]
            cap = lanes.max_refs(provider, lane)
            photos = list(seeds)[: max(1, cap - len(style))] if cap else list(seeds)
            images = style + photos
            ratio = "1:1" if shot == "face" else "9:16"
            s, n = len(style), len(images)
            base = s - (1 if peer else 0)
            style_span = ("" if not base else "Image 1 is an illustration that defines the art style. " if base == 1
                          else f"Images 1 to {base} are illustrations that define the art style. ")
            if peer:
                style_span += (f"Image {s} is another character of this story, a different person, already drawn in this "
                               f"style: draw this character with exactly the same rendering of face, skin, hair and "
                               f"clothes (line, texture, shading, level of detail), but none of that person's features. ")
            plural = len(photos) > 1
            close = ("" if shot != "face" else " Only the head and chest are in the frame: no legs or paws." if animal
                     else " Only the head and upper chest are in the frame: no legs, feet or shoes, nothing below the chest.")
            # The style images' figures lent their freckles to a character drawn from a description
            # (Dec 2026). Positive framing: every feature is assigned, the style gives technique only.
            own = ("" if animal else f" The face has exactly the features {'the photograph shows and ' if photos else ''}the description names and plain, clear "
                   "skin everywhere else; the style images give the technique only (line, shading, palette), "
                   "never their figures' freckles, moles, marks, make-up, glasses or hair.")
            tail = (f" Plain flat empty light-grey background. {alone} The people, animals and places in the style "
                    f"images do not appear. The character: {look}{rules}{own}{close} No border or frame line; the image "
                    f"runs edge to edge. No text, letters or labels anywhere.")
            drawing = (f"It is a drawing: the face, skin and hair are drawn in the style's own technique like everything "
                       f"else, with no photographic skin and no realistic shading anywhere. The character's head and face "
                       f"are simplified and stylised like the figures in the style images, with the same way of drawing the "
                       f"eyes, nose and mouth; the clothes and hair are drawn the same way. Height, build and body "
                       f"proportions are the character's own, as the description says, never borrowed from the style's figures.")
            if photos:
                photo_span = (f"Image {s + 1} is a photograph" if not plural else f"Images {s + 1} to {n} are photographs")
                prompt = (f"{style_span}{photo_span} of {'an animal' if animal else 'a person'}. Create a brand-new "
                          f"hand-drawn illustration in exactly that art style, showing the {kind} from the "
                          f"photograph{'s' if plural else ''} as a character in that illustrated world, as if the same "
                          f"artist had drawn them from life: a {medium}. {drawing} Never a photograph with a filter. "
                          f"{pose} Keep the {kind} recognisable: the same "
                          f"{'muzzle, eye shape, fur colour and markings' if animal else 'hair shape and colour, face shape, facial hair and apparent age'} "
                          f"as in the photograph. The photograph says only who this is: its camera angle, framing, "
                          f"pose, lighting, background and photographic finish are not used; the rendering is entirely "
                          f"the style's.{tail}")
            else:
                prompt = (f"{style_span}Create a brand-new hand-drawn illustration in exactly that art style of one "
                          f"{kind}, a character in that illustrated world: a {medium}. {drawing} {pose}{tail}")
            if shot == "face":
                # Framing first: at the end of a long prompt, "head and chest only" lost to the style
                # images' whole figures and the close-up came back full length (Dec 2026).
                frame = ("A close-up portrait of an animal's head and chest, filling the frame. " if animal else
                         "A close-up portrait from the upper chest up: the head fills the upper half of the "
                         "square frame and the bottom edge of the picture cuts across the chest. ")
                prompt = frame + prompt
        failed += _gen(name, stage, prompt, images, lane, ratio, seed, provider, out, shot)
        if shot == "face" and out.is_file():
            box = _not_closeup(out)
            if box:
                # Not a close-up (a whole figure, or cut at the knees). The figure is already in the
                # look, so crop its head and chest and have it redrawn as a clean close-up from that
                # crop: one more image, about $0.04. Retrying the same prompt kept the photo's framing.
                from PIL import Image
                crop = folder / "face-crop.png"
                Image.open(out).convert("RGB").crop(box).save(crop)
                print("  face: not a close-up (the head is small in the frame); redrawing it from a crop of its own head")
                style = style_pack_images(style_pack, limit=2)
                n = len(style) + 1
                redo = (f"A close-up portrait from the upper chest up. "
                        + ("Image 1 defines the art style. " if len(style) == 1 else
                           f"Images 1 to {len(style)} define the art style. " if style else "")
                        + f"Image {n} is this character, already drawn in that style, cropped from a larger "
                        f"picture. Redraw image {n} as a clean, full-detail close-up: the very same character, "
                        f"face, hair, skin, clothes and drawing style as image {n}; the head fills the upper half "
                        f"of the square frame and the bottom edge cuts across the chest; camera exactly at eye "
                        f"level, never from above; eyes on the viewer, calm, mouth closed. Plain flat empty "
                        f"light-grey background. {alone} No border or frame line. No text, letters or labels anywhere.")
                failed += _gen(name, stage, redo, style + [crop], lane, ratio, seed, provider, out, shot)
                crop.unlink(missing_ok=True)
                if _not_closeup(out):
                    print("  face: still not a close-up. Tell the author, and offer another try or a "
                          "head-and-shoulders photo.")
    return failed


def build(name, provider=None, describe=None, extra=None, force=False, style_pack=None, lane="seedream",
          shots=None, seed=7, draft=False, turn_lane=None):
    seeds = seed_images(name, extra)
    if style_pack:
        return build_styled(name, style_pack, provider, describe, extra, force,
                            lane, shots, seed, draft, turn_lane)
    describe = describe or load_spec()["characters"].get(name, "")  # the card's prompt, via briefs.json
    if not seeds and not describe:
        sys.exit(f"{name}: nothing to work from. Put a photo at cast/{name}/source.jpg, "
                 f"or pass --from <image> or --describe '<text>'")

    folder = cast_dir() / name / style_pack if style_pack else cast_dir() / name
    if draft:
        folder = folder / "draft"        # drafts only: the pipeline never binds draft/
    folder.mkdir(parents=True, exist_ok=True)
    legacy = cast_dir() / f"{name}.png"
    if not style_pack and legacy.exists() and not (folder / "source.png").exists():
        legacy.replace(folder / "source.png")      # keep the original as the source
        seeds = seed_images(name, extra)

    spec = load_spec()
    who = describe or spec["characters"].get(name, "")
    print(f"[{name}] {len(seeds)} seed image(s) · {who}")

    wanted = {s.strip() for s in shots.split(",")} if shots else set(SHOTS)
    failed = 0
    animal = bool(re.search(r"\b(cat|kitten|dog|puppy|horse|bird|fox|rabbit|mouse|animal|parrot|goat|cow|donkey)\b",
                            f"{name} {who}", re.I))
    for shot, (posture, ratio) in SHOTS.items():
        if shot not in wanted:
            continue
        if animal and shot in ANIMAL:
            posture = ANIMAL[shot]
        out = folder / f"{shot}.png"
        if shot != "face" and (folder / "face.png").is_file() and folder / "face.png" not in seeds:
            # Once the sheet's face exists (already in the story's look), the three poses are
            # drawn from it, so the four views are one person. From a description alone, the
            # poses would otherwise be four strangers.
            seeds = [folder / "face.png"] + list(seeds)
            print(f"  {shot}: drawn from this sheet's face close-up")
        if out.exists() and not force:
            print(f"  {shot} exists, skipping (--force to rebuild)")
            continue
        prompt = FRAME.format(spec=posture, plural="s" if len(seeds) > 1 else "")
        if who:
            prompt += f" For reference, {name.capitalize()} is {who}."
        direction = spec.get("mugshot_direction", {}).get(name, "")
        if direction and shot == "face":
            prompt += " " + direction
        images = list(seeds)
        # A provider's reference cap is a silent one: fal keeps the LAST 10 images and says
        # nothing, so a character with a dozen source photos would lose the seeds we chose
        # first and keep whatever sorted last. Trim here instead, keeping the earliest seeds
        # (the ones the author put first) and leaving room for the style references.
        cap = lanes.max_refs(provider or lanes.resolve(lane), lane)
        n_style = 0 if not style_pack else (2 if shot == "face" else 0)
        if cap and len(images) + n_style > cap:
            keep = max(1, cap - n_style)
            print(f"  {shot}: {len(images)} seed images, {cap}-image cap on this lane — "
                  f"using the first {keep}")
            images = images[:keep]
        if who:
            # The pack's medium line can name default features ("large glossy brown eyes"); it
            # turned Nero's green eyes brown (Dec 2026). The character's own description wins.
            prompt += (" Where the character description and the style description disagree about "
                       "the character's own features (eye colour, hair, skin, age, build), the "
                       "character description wins.")
        # A sheet is a neutral reference: the character alone on an empty, plain ground. A style
        # line that mentions backgrounds ("gradient-washed backgrounds") put a psychedelic
        # rainbow behind Nero (Dec 2026), so the style is said to apply to the character only.
        prompt += (" Background: plain, empty, a flat very light neutral grey, with no colour "
                   "gradient, pattern, scenery, light effects or shadow shapes. The art style applies "
                   "to how the character is drawn only, never to the background, whatever the style "
                   "description says about backgrounds.")
        if shot in ("front", "three-quarter", "side") and animal:
            prompt += (" Camera at eye level. A real animal's anatomy and pose: standing on all four "
                       "legs, never upright on its hind legs, never posed like a person.")
        elif shot in ("front", "three-quarter", "side"):
            # Seen on Seedream (Dec 2026): barefoot and trouserless when the description named only
            # a shirt, a chibi side view, a mid-angle shot from above. Say the obvious.
            prompt += (" Camera at eye level. Body proportions true to their age, the head in "
                       "proportion to the body, never chibi or big-headed. Fully dressed from top to "
                       "toe: the clothes the description names, and where it doesn't say, plain everyday clothes "
                       "and footwear of the character's own world and period. Never barefoot unless the description says so.")
        if re.search(r"\b(scar|mark|birthmark|tattoo)", who, re.I):
            # "an old scar above the ear" came back as a plaster on the forehead: say what a mark is
            prompt += (" Any scar or mark in the description is part of the skin, healed and old, "
                       "exactly where the description puts it; never a bandage, plaster or fresh wound.")
        size = SEEDREAM_SIZES[ratio] if lane == "seedream" else None
        stage = f"mugshots:{name}" + (f":{style_pack}" if style_pack else "")
        try:
            img, via = lanes.generate(prompt, images, lane=lane, ar=ratio, size=size, seed=seed,
                                      provider=provider)
            out.write_bytes(img)
            ledger.record(current_story(), stage=stage, tool="build_mugshots.py", provider=via,
                          lane=lane, ar=ratio, seed=seed, file=out, line=shot)
            print(f"  {shot} -> {out}  ({lane} via {via})")
        except Exception as e:
            failed += 1
            ledger.record(current_story(), stage=stage, tool="build_mugshots.py",
                          provider=provider, lane=lane, ar=ratio, seed=seed,
                          outcome="error", error=e, line=shot)
            print(f"  {shot} FAILED: {str(e)[:300]}")
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("names", nargs="*", metavar="name", help="cast member(s), same as --char")
    ap.add_argument("--story", required=True, help="story slug (stories/<slug>/)")
    ap.add_argument("--char", action="append", default=[], help="cast member to build (repeatable)")
    ap.add_argument("--from", dest="extra", help="an extra seed image (a photo, an inspiration)")
    ap.add_argument("--describe", help="who they are, if briefs.json does not say")
    ap.add_argument("--force", action="store_true", help="rebuild shots that already exist")
    ap.add_argument("--style-pack", help="render the set in a style pack, into cast/<name>/<pack>/")
    ap.add_argument("--lane", default="seedream", choices=["nanobanana", "seedream"],
                    help="image model (default: seedream; nanobanana, as Pocket Kav used, costs ~4x)")
    ap.add_argument("--turn-lane", choices=["nanobanana", "seedream"],
                    help="model for the mid angle and side, which turn the full-body front (default: --lane). "
                         "Seedream tends to return the front unchanged; nanobanana turns it, ~$0.15 a view")
    ap.add_argument("--draft", action="store_true",
                    help="save under .../draft/ instead of the bindable production-reference folder")
    ap.add_argument("--provider", choices=list(lanes.PROVIDERS),
                    help="who runs the lane (default: $KAV_PROVIDER, else the first configured)")
    ap.add_argument("--shots", help="comma list of shots (face,front,three-quarter,side); default all")
    ap.add_argument("--seed", type=int, default=7,
                    help="generation seed (default 7). Change it to reroll a shot that drifted")
    ap.add_argument("--check-face", action="store_true",
                    help="free, no drawing: say whether the face view already drawn counts as a close-up")
    ap.add_argument("--clean-top", action="store_true",
                    help="free, no drawing: paint out a blank band or line along the top of the full-body "
                         "views already drawn (with --style-pack, and --draft for a sheet waiting for approval)")
    a = ap.parse_args()
    set_story(a.story)
    names = a.char + a.names
    if not names:
        sys.exit("Name a character: --char <name>")
    print(f"[root] {root().relative_to(REPO)}")
    if a.check_face:
        for n in names:
            folder = cast_dir() / n / (a.style_pack or "")
            f = (folder / "draft" if a.draft else folder) / "face.png"
            if not f.is_file():
                print(f"  {n}: no face view at {f}")
                continue
            box = _not_closeup(f)
            print(f"  {n}: {'NOT a close-up, Kav would redraw it from a crop ' + str(box) if box else 'counts as a close-up (or the background is not plain enough to tell)'}")
        return
    if a.clean_top:
        for n in names:
            folder = cast_dir() / n / (a.style_pack or "")
            folder = folder / "draft" if a.draft else folder
            for shot in ("front", "three-quarter", "side"):
                f = folder / f"{shot}.png"
                if f.is_file():
                    print(f"  {n} {shot}:")
                    _clean_top(f)
        return
    lane = a.lane
    provider = lanes.resolve(lane, a.provider)
    failed = sum(build(n, provider, a.describe, a.extra, a.force, a.style_pack, lane, a.shots, a.seed,
                       a.draft, a.turn_lane)
                 for n in names)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
