"""Reference assembly: from a scene brief to an ordered list of reference images plus one prompt.

Each brief becomes an ordered list of reference images (characters first, then the
location photo, then objects, then style-pack images) plus one prompt that binds names
to image indices, so the same brief runs identically on every image backend.

Story layout this module reads (all under <repo>/stories/<slug>/):
  briefs.json                      characters, locations, objects, word maps, defaults
  cast/<name>/front.png ...        mug shots (optionally cast/<name>/<pack>/front.png ...)
  cast/<name>/source*.jpg          seed photos a mug-shot set is built from
  locations/<loc>/...              location photos, listed in briefs.json
  objects/<obj>.png                object photos
  scenes.md                        optional extra briefs
Style packs are shared across stories: <repo>/styles/<pack>/*.png + medium.txt.
"""
import json
import os
import re

from kav_env import REPO, data_uri, load_env_key  # noqa: F401  (re-exported)

# --- story scope -------------------------------------------------------------
# A story owns its cast, locations, objects and spec. Resolving through root() means
# a story can never silently bind another story's character — the failure mode that
# looks correct and therefore never gets caught by eye.
_STORY = os.environ.get("KAV_STORY", "").strip()


def set_story(slug):
    """Scope every asset lookup to stories/<slug>/. Empty/None = repo root."""
    global _STORY
    _STORY = (slug or "").strip()
    if _STORY and not (REPO / "stories" / _STORY).is_dir():
        raise SystemExit(f"No such story: stories/{_STORY}")
    styles_dir()  # puts back any built-in look missing from styles/, so a story's link to it resolves
    return root()


def current_story():
    return _STORY or None


def root():
    """Where cast/, locations/, objects/ and briefs.json resolve from."""
    return REPO / "stories" / _STORY if _STORY else REPO


def spec_path():
    return root() / "briefs.json"


def cast_dir():
    return root() / "cast"


def scenes_path():
    return root() / "scenes.md"


def styles_dir():
    """Style packs are the one shared thing: a look is reusable across stories.
    Everything else (cast, locations, spec, generated output) is story-local.
    Built-in looks are copied in from looks/ when missing, never over an existing pack."""
    global _looks_done
    if not _looks_done:
        _looks_done = True
        try:
            import looks
            looks.install(REPO, quiet=True)
        except Exception as e:  # a missing built-in look must never stop a run
            print(f"  (built-in looks not copied: {e})")
    return REPO / "styles"


_looks_done = False


def _spec_json():
    p = spec_path()
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def registered_packs():
    """Style packs on disk, usable by name in a quick scene line."""
    d = styles_dir()
    return sorted(p.name for p in d.iterdir() if p.is_dir()) if d.exists() else []


def location_words():
    """Keywords that map a plain-English scene line to a location.

    A story's spec may carry `location_words`; otherwise every location matches on
    its own name. There is no shared fallback set: a story that fell back to one
    would match another story's places.
    """
    spec = _spec_json()
    if not spec:
        return {}
    if spec.get("location_words"):
        return spec["location_words"]
    return {loc: [loc] for loc in spec.get("locations", {})}


def object_words():
    """Keywords that map a scene line to a registered object.

    Objects are the third reference layer beside cast and locations: a thing that must
    look exactly the same every time it appears (a chocolate bar, a sword, a dress).
    """
    spec = _spec_json()
    if not spec:
        return {}
    if spec.get("object_words"):
        return spec["object_words"]
    return {o: [o] for o in spec.get("objects", {})}


def parse_quick_line(text, n, characters):
    """A plain-English one-liner into a brief: cast, location, objects and style
    detected, the rest kept as the scene."""
    low = text.lower()

    chars = [name for name in characters if re.search(rf"\b{re.escape(name.lower())}\b", low)]
    if not chars:
        return None

    # word lists are checked in spec order: put the more specific location first
    location = next((loc for loc, words in location_words().items()
                     if any(w.lower() in low for w in words)), None)
    objects = [o for o, words in object_words().items() if any(w.lower() in low for w in words)]
    # An object may belong to particular places: `"at": ["artzieli"]` on the object lets its
    # triggers be the ordinary words people use for it — "tray", "slice", "display case" —
    # without those words dragging it into every other pizzeria in the book. Scoping is what
    # makes a specific trigger safe; a global "slice" once bound Roman al taglio, and its
    # shouted "never round" rule, into a Neapolitan place that serves round pizza.
    spec_objects = (_spec_json() or {}).get("objects", {})
    for obj, cfg in spec_objects.items():
        at = cfg.get("at")
        if not at:
            continue
        if obj in objects and location not in at:
            objects.remove(obj)
        elif obj not in objects and location in at and any(
                w.lower() in low for w in cfg.get("here_words", [])):
            objects.append(obj)
    # word-boundary match, longest name first: "sc2" must never match the "sc" pack
    pack = next((p for p in sorted(registered_packs(), key=len, reverse=True)
                 if re.search(rf"\b{re.escape(p.lower())}\b", low)), None)
    if pack:
        scene = re.sub(rf",?\s*(?:using|in|with)?\s*(?:the\s+)?{re.escape(pack)}[\w-]*(?:\s+style)?",
                       "", text, flags=re.I)
        scene = re.sub(r",?\s*style\b", "", scene, flags=re.I)
    else:
        scene = text
    for name in chars:
        scene = re.sub(rf"\b{re.escape(name)}\b", "{" + name + "}", scene, flags=re.I)
    scene = " ".join(scene.split()).strip(" ,.") + "."

    brief = {"id": f"q{n}-" + "-".join(chars[:2] + ([location] if location else [])),
             "test": "Q", "characters": chars, "scene": scene}
    if location:
        brief["location"] = location
    if objects:
        brief["objects"] = objects
    if pack:
        brief["style"] = pack
        brief["style_pack"] = pack
    return brief


def parse_scenes(path=None):
    """Briefs authored as markdown in scenes.md.

    Either `- one quick line` bullets (parsed like a generate.py line), or blocks:
    `### <id>`, then `key: value` lines (chars, objects, location, style), then scene text.
    """
    path = path or scenes_path()
    if not path.exists():
        return []
    briefs, cur, body, in_fence, quick_n = [], None, [], False, 0
    known_chars = list((_spec_json() or {}).get("characters", {}))

    def flush():
        if cur and body:
            cur["scene"] = " ".join(" ".join(body).split())
            briefs.append(cur)

    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        quick = re.match(r"^\s*(?:-|\d+\.)\s+(.*\S)", line)
        if quick and cur is None:
            quick_n += 1
            b = parse_quick_line(quick.group(1), quick_n, known_chars)
            if b:
                briefs.append(b)
            continue
        if line.startswith("### "):
            flush()
            cur, body = {"id": line[4:].strip(), "test": "S", "characters": []}, []
            continue
        if cur is None:
            continue
        stripped = line.strip()
        if not stripped:
            continue
        key, sep, val = stripped.partition(":")
        key, val = key.strip().lower(), val.strip()
        if sep and not body and key in {"chars", "characters", "objects", "location", "style", "test"}:
            if key in ("chars", "characters"):
                cur["characters"] = [c.strip() for c in val.split(",") if c.strip()]
            elif key == "objects":
                cur["objects"] = [o.strip() for o in val.split(",") if o.strip()]
            else:
                cur[key] = val
            continue
        body.append(stripped)
    flush()
    return briefs


def load_spec():
    p = spec_path()
    if not p.exists():
        where = p.relative_to(REPO) if p.is_relative_to(REPO) else p
        raise SystemExit(f"No spec at {where}.\n"
                         f"A story owns its own cast and locations: create stories/<slug>/briefs.json "
                         f"(see tools/examples/briefs.example.json).")
    spec = json.loads(p.read_text(encoding="utf-8"))
    spec.setdefault("briefs", [])
    spec.setdefault("locations", {})
    spec.setdefault("defaults", {})
    known = {b["id"] for b in spec["briefs"]}
    spec["briefs"].extend(b for b in parse_scenes() if b["id"] not in known)
    return spec


def default_style_pack(spec=None):
    """The story's locked style pack (`defaults.style_pack` in briefs.json), or None.

    Written when the style locks. Without it a scene line that doesn't happen to name the
    pack generates unstyled — a locked style/style.md and a linked styles/<pack>/ are not
    enough on their own, and a whole chapter can come back in the model's own look.
    """
    spec = spec if spec is not None else load_spec()
    pack = (spec.get("defaults") or {}).get("style_pack")
    return pack or None


def title(name):
    return name[0].upper() + name[1:]


IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}


def out_dir(*parts):
    """Every generated file lands under the story, never in a shared scratch folder,
    so two stories can generate at the same time without their output mixing."""
    d = root().joinpath(*parts)
    d.mkdir(parents=True, exist_ok=True)
    return d


def style_pack_images(name, limit=None):
    """Images in styles/<name>/ that define a look by example.

    Narrative-still packs (real film/comic frames) often show other people or a whole
    scene, not just a rendering technique; sending all of them into a single-character
    mug shot invites the model to copy that content wholesale. `limit` caps how many are
    sent: mug-shot generation passes a small number, scene generation passes none (all).
    """
    d = styles_dir() / name
    images = sorted(p for p in d.iterdir() if p.suffix.lower() in IMG_EXT) if d.is_dir() else []
    if not images:
        # Never draw without the story's look: a run that silently dropped it came out in the
        # model's default style. Say so plainly and stop.
        raise SystemExit(
            f"The look \"{name}\" is missing: styles/{name}/ has no pictures (an update or a move may have "
            f"removed it). Nothing was drawn. Put the look's pictures and medium.txt back in styles/{name}/, "
            f"or pick another look with /kav-style.")
    return images[:limit] if limit is not None else images


def style_medium(name):
    """One line naming the medium, from styles/<name>/medium.txt.

    Naming the medium in prose measurably strengthens style transfer; it is the closest
    thing these endpoints have to a style-weight knob.
    """
    f = styles_dir() / name / "medium.txt"
    return f.read_text(encoding="utf-8").strip() if f.exists() else ""


# the character sheet (face close-up, then three full-body poses); 2.0 sets before Dec 2026 used smile and full-body
MUGSHOT_ORDER = ["face", "front", "three-quarter", "side", "smile", "full-body"]

REF_BUDGET = None          # a runner may override how many views per character


def char_budget(n_chars):
    """How many mug shots each character gets in a scene.

    Three when alone, two otherwise. Dropping to one for a four-character scene broke
    identity: a single frontal against eight style stills loses the face and hair. The
    style pack is trimmed instead (see style_budget).
    """
    return REF_BUDGET or (3 if n_chars == 1 else 2)


def style_budget(n_chars, has_location=False):
    """How many style-pack images a scene gets: all of them for one or two characters in
    no particular place; four once the cast reaches three, or whenever a real location
    photo is bound (a single photo against eight stills loses the place)."""
    return 4 if n_chars >= 3 or has_location else None


def mugshots(name, n_chars=1, style_pack=None):
    """A character's mug shots, best-first.

    Frontal comes first: it is what a selfie or a close two-shot needs, and a
    three-quarter portrait alone leaves the model to invent the face. How many are sent
    scales down with cast size, since references compete for influence.

    If a set exists for the style being rendered, it wins: identity and rendering arrive
    already reconciled instead of being negotiated in every scene.
    """
    if style_pack:
        styled = cast_dir() / name / style_pack
        if styled.is_dir():
            found = [styled / f"{s}.png" for s in MUGSHOT_ORDER if (styled / f"{s}.png").exists()]
            if found:
                return found[:char_budget(n_chars)]
    folder = cast_dir() / name
    if folder.is_dir():
        found = [folder / f"{s}.png" for s in MUGSHOT_ORDER if (folder / f"{s}.png").exists()]
        if found:
            return found[:char_budget(n_chars)]
        src = sorted(p for p in folder.glob("source*") if p.suffix.lower() in IMG_EXT)
        if src:
            # A background character can be more than one individual (two cats under one
            # name): truncating to the first source photo would drop the second entirely.
            return src[:char_budget(n_chars)]
    legacy = cast_dir() / f"{name}.png"
    return [legacy] if legacy.exists() else []


def portrait_path(name, pack=None):
    """The best single front-facing image of a character, for covers and cast slides."""
    base = cast_dir() / name
    candidates = []
    for shot in ("face", "front"):  # the sheet's close-up first; older sets only have front
        if pack:
            candidates.append(base / pack / f"{shot}.png")
        candidates.append(base / f"{shot}.png")
    if base.is_dir():
        candidates += sorted(base.glob("*/face.png")) + sorted(base.glob("*/front.png"))
        candidates += sorted(p for p in base.glob("source*") if p.suffix.lower() in IMG_EXT)
    for c in candidates:
        if c.exists():
            return c
    raise SystemExit(f"No portrait for '{name}': expected {base}/[<pack>/]front.png")


def plan_refs(brief, spec, style_pack=None, max_refs=None):
    """What each reference slot holds: {characters: {name: [paths]}, location: [paths],
    objects: [(name, path)], style: [paths]}. `max_refs` is a provider's image cap: past it,
    each character keeps its best shot, the location its first photo, objects stay, and the
    style pack gets what is left."""
    chars = brief["characters"]
    shots = {n: mugshots(n, len(chars), style_pack) for n in chars}
    loc = brief.get("location")
    loc_photos = [root() / p for p in spec["locations"][loc].get("photos", [])] if loc else []
    # A plate is the place already drawn in the book's style (see kav_plates). When one
    # exists for the shot this scene wants, it is the whole location reference: the panel
    # is never asked to reconcile a photograph with stylised faces.
    if loc and style_pack:
        import kav_plates
        shot, _ = kav_plates.pick_shot(brief, spec)
        if shot and kav_plates.plate_path(loc, shot).exists():
            loc_photos = [kav_plates.plate_path(loc, shot)]
    objects = []
    for obj in brief.get("objects", []):
        p = next((root() / "objects" / f"{obj}{e}" for e in (".png", ".jpg", ".jpeg", ".webp")
                  if (root() / "objects" / f"{obj}{e}").exists()), None)
        folder = root() / "objects" / obj
        if not p and folder.is_dir():
            # draw_place.py and photo intake keep an object in its own folder:
            # objects/<obj>/<obj>-NN.png. Missing this left the statuette unbound (Dec 2026).
            found = sorted(x for x in folder.iterdir() if x.suffix.lower() in IMG_EXT)
            p = found[0] if found else None
        if p:
            objects.append((obj, p))
    style = style_pack_images(style_pack, limit=style_budget(len(chars), bool(loc))) if style_pack else []
    total = sum(len(v) for v in shots.values()) + len(loc_photos) + len(objects) + len(style)
    if max_refs and total > max_refs:
        shots = {n: v[:1] for n, v in shots.items()}
        loc_photos = loc_photos[:1]
        used = sum(len(v) for v in shots.values()) + len(loc_photos) + len(objects)
        style = style[:max(0, max_refs - used)]
    return {"characters": shots, "location": loc_photos, "objects": objects, "style": style}


def ref_warning(plan, style_pack, max_refs=None):
    """The style cliff on a capped provider, in one line, or None.

    With a cap (Magnific: 5 images), every character, the location photo and each object
    take a slot before the style pack does. Past three characters — or three counting a
    bound object — the pack is left one image or none, and the panel comes back in the
    model's own house style instead of the story's. Proven on berko-and-olive's ch01 s7p1
    and ch03 s6p3 (2026-09-17). The fix is the panel, not the provider: split the cast.
    """
    if not style_pack or not max_refs:
        return None
    if len(plan["style"]) >= 2:
        return None
    n = len(plan["characters"]) + len(plan["objects"])
    return (f"style pack got {len(plan['style'])} reference(s): {n} characters/objects plus the "
            f"location fill the {max_refs}-image budget. Expect the look to drift. Split the panel "
            f"or drop a character.")


def build_refs(brief, spec, style_pack=None, max_refs=None):
    """Ordered reference images: characters, then location photos, then objects, then
    style-pack images. Returns a list of {kind, name, local}."""
    plan = plan_refs(brief, spec, style_pack, max_refs)
    refs = []
    for name, paths in plan["characters"].items():
        refs += [{"kind": "character", "name": name, "local": p} for p in paths]
    refs += [{"kind": "location", "name": brief.get("location"), "local": p} for p in plan["location"]]
    refs += [{"kind": "object", "name": n, "local": p} for n, p in plan["objects"]]
    refs += [{"kind": "style", "name": style_pack, "local": p} for p in plan["style"]]
    return refs


def build_prompt(brief, spec, style_pack=None, max_refs=None):
    """One prompt string: image-index preamble, scene with bound names, location/style blocks.

    A style pack (images) replaces the spec's written register: defining the look by
    example is the point of the pack. The image numbers follow plan_refs, the same plan
    build_refs sends, so the preamble always points at the right picture.
    """
    plan = plan_refs(brief, spec, style_pack, max_refs)
    chars = brief["characters"]
    lines, n = [], 0
    at = {}                    # where each character's images actually start
    for name in chars:
        shots = plan["characters"][name]
        desc = spec["characters"].get(name, "")
        if not shots:
            # no picture of them yet: describe them, and never point at an image index
            # that belongs to something else (the style plate would become "the character")
            lines.append(f"{title(name)} has no reference image; draw them from this description: {desc.strip().rstrip('.')}.")
            continue
        first = n + 1
        at[name] = first
        n += len(shots)
        if n == first:
            lines.append(f"Image {first} shows {title(name)}: {desc}.")
        else:
            lines.append(f"Images {first} to {n} show {title(name)} — one character, "
                         f"photographed from several angles: {desc}.")
    loc = brief.get("location")
    loc_is_plate = False
    if loc and plan["location"]:
        first, n = n + 1, n + len(plan["location"])
        loc_is_plate = len(plan["location"]) == 1 and plan["location"][0].parent.name == "plates"
        if loc_is_plate:
            # A plate is already a drawing of the place in this book's style, so it is not
            # "a photograph to work from" — it is the place itself, and saying so is what
            # stops the panel quietly inventing a generic version of it.
            lines.append(f"Image {n} is this exact real place, already drawn in the target style.")
        elif n == first:
            lines.append(f"Image {n} shows the real location the scene takes place in.")
        else:
            lines.append(f"Images {first} to {n} show the real location the scene takes place in.")
    for obj, _ in plan["objects"]:
        n += 1
        desc = spec.get("objects", {}).get(obj, {}).get("description", "")
        lines.append(f"Image {n} is a photograph of a real physical object — the "
                     f"{obj.replace('-', ' ')}: this exact object, its shape, parts and "
                     f"colours unchanged, never a generic one like it." + (f" {desc.rstrip('.')}." if desc else ""))
    if plan["objects"]:
        # framing these as photographs of real things, rather than objects to draw,
        # is what makes lettering on them carry across verbatim
        lines.append("Place those objects into the scene exactly as they appear, unchanged, as "
                     "though they had been photographed there. Any lettering on them is copied "
                     "verbatim, glyph for glyph, in the same script and spelling — never "
                     "re-typeset, translated, or replaced with different words.")
    pack = plan["style"]
    if pack:
        first, last = n + 1, n + len(pack)
        span = f"Image {first}" if len(pack) == 1 else f"Images {first} to {last}"
        lines.append(f"{span} (style pack: {style_pack}) are the rendering target.")
    preamble = " ".join(lines)

    scene = brief["scene"]
    for name in chars:
        # point at where this character's images really start: with more than one mug
        # shot each, a positional guess sends the model to the wrong face
        scene = scene.replace("{" + name + "}", f"{title(name)} (the character in image {at[name]})" if name in at
                              else title(name))

    parts = [preamble, scene] if lines else [scene]

    # identity is the first thing a style pack erodes: anchor it explicitly
    pictured = [c for c in chars if c in at]
    if pictured:
        who = " and ".join(title(c) for c in pictured)
        parts.append(
            f"{who} must remain recognisably the same {'characters' if len(pictured) > 1 else 'character'} "
            f"as in their reference images: keep each face's structure, eye shape and spacing, nose, "
            f"mouth, jawline, hairline, hair colour and hair texture, and their apparent age; and "
            f"their clothes and shoes as in their references unless the scene says otherwise; anything they "
            f"hold or carry (a bag, a flute, a weapon) only as this scene says, never because a reference "
            f"shows it or their description mentions it; where the scene says they no longer have "
            f"something, it is gone. Each "
            f"appears exactly once. The "
            f"rendering changes how they are drawn; it never changes who they are, and where the style "
            f"description names a feature (an eye or hair colour) that differs from a character's own, "
            f"the character's own wins. Their expression, gaze and pose come from this scene, never from "
            f"their reference images or description."
        )

    # A place erodes the same way a face does, and for the same reason: nothing in the
    # prompt ever told the model to keep it. Measured on nero-pizza (2026-09-27): with a
    # correct plate bound and no such clause, Zota came back as a generic late-night kiosk
    # and Artzieli's al taglio counter as an American slice joint. The characters held,
    # because they have this sentence and the location did not.
    if loc_is_plate:
        place = spec.get("locations", {}).get(loc, {}).get("name") or loc.replace("-", " ")
        parts.append(
            f"The setting is that same place and no other: keep its architecture, its frontage "
            f"and counters, its signage and the exact wording on it, its fittings, furniture, "
            f"colours and light as they are in that image. The camera may move within the place "
            f"and the people are new, but nothing about {place} itself is redesigned, "
            f"generalised, or replaced with a similar-looking venue."
        )

    # "a selfie" means the phone IS the camera, not a subject in someone else's photo
    if "selfie" in scene.lower():
        parts.append(
            "This image is the photograph that phone took. The camera is the phone's own front lens "
            "held at arm's length, so the frame is what the lens sees: faces close to camera, slight "
            "wide-angle distortion at the edges, subjects looking into the lens. There is no second "
            "camera and no outside observer — the phone being held is not visible in the picture, "
            "though the near arm reaching toward the lens may be."
        )
    if pack:
        # Positive framing throughout: negative commands ("take nothing of their subject")
        # underperform. Every slot is assigned instead, so there is nothing left for the
        # style refs to fill. The named medium is the verbal reinforcement.
        medium = style_medium(style_pack)
        as_medium = f"as a {medium.strip().rstrip('.')}" if medium else "in the style of the style-reference images"
        n_content = n          # n counts content images only; style images come after
        span = "image 1" if n_content == 1 else f"images 1 to {n_content}"
        parts.append(
            f"Render the entire final image {as_medium}, matching the style pack's line quality, "
            f"colour palette, shading, texture and level of abstraction throughout, including the "
            f"background. The final image shows only the scene described above; its subject, "
            + (f"composition and setting come entirely from {span}." if n_content else
               "composition and setting come entirely from the scene described, not from the style images.")
            # A look's sample person turned up as a cast member (the student came out as the
            # red-haired woman of the look's character plate, Dec 2026): name who the people are.
            + " The people in the style-reference images are not in this story and never appear: every "
              "person in the final image is a character named in the scene, drawn from their own "
              "reference images, or an unnamed passer-by the scene asks for."
        )
    elif spec.get("defaults", {}).get("register"):
        parts.append(spec["defaults"]["register"])
    return " ".join(parts)
