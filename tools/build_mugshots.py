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

SEEDREAM_SIZES = {"1:1": (2048, 2048), "9:16": (1152, 2048)}

# Frontal comes first: it is the view most often missing and the one selfies and close
# two-shots depend on.
SHOTS = {
    # A character sheet, as in the Kav workshop deck: a face close-up, then three poses, all
    # full body (front, mid angle, side). More expressions, poses and outfits come later as
    # sections of their own.
    "face": ("a close-up of the face and neck only, facing the camera straight on, eyes on the "
             "lens, neutral relaxed expression, mouth closed", "1:1"),
    "front": ("full body, head to shoes, standing facing the camera straight on, arms relaxed at "
              "the sides, both feet visible on the ground, clear empty space above the head and "
              "below the feet, nothing cropped; an animal stands naturally, whole body visible", "9:16"),
    "three-quarter": ("full body, head to shoes, standing turned about 45 degrees from the camera, "
                      "arms relaxed, both feet visible, nothing cropped; an animal stands at the same "
                      "angle, whole body visible", "9:16"),
    "side": ("full body, head to shoes, seen exactly from the side in profile, standing, arms "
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


def build(name, provider=None, describe=None, extra=None, force=False, style_pack=None, lane="seedream",
          shots=None, seed=7, draft=False):
    seeds = seed_images(name, extra)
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
        if style_pack:
            # A full-body frame ("entire figure, empty space above and below") is a wide
            # composition, the same shape as the style stills, which invites the model to
            # pull in their whole scene. Headshots keep 2 style refs; full-body goes
            # text-only, the medium line alone carrying the look.
            images += style_pack_images(style_pack, limit=2 if shot == "face" else 0)
            medium = style_medium(style_pack) or "illustration in the style of the style images"
            if not seeds:  # drawn from the description alone: there is no photo to keep
                desc = who.strip().rstrip(".")
                desc = desc[:1].lower() + desc[1:] if desc[:2] in ("A ", "An") else desc
                prompt = (f"Draw {name.capitalize()}, {desc}, as a {medium.rstrip('.')}. {posture}. Natural, "
                          f"everyday body proportions unless the description says otherwise. Plain flat "
                          f"background, nothing else in frame — exactly one subject, no other people or animals. The style "
                          f"images are references for rendering technique only (line, shading, "
                          f"palette): ignore any people, animals, props or settings they show.")
            else:
                prompt = (f"Redraw this exact character — the very same subject as in the reference "
                      f"images, whether a person or an animal — as a {medium}. Keep the face "
                      f"or muzzle structure, eye shape and spacing, nose, mouth, jawline or head "
                      f"shape, hair or fur colour, markings and apparent age exactly; never "
                      f"substitute a different species or individual — only the rendering changes. "
                      f"{posture}. Plain flat background, nothing else in frame — exactly one "
                      f"subject, {name.capitalize()} alone, no other people or animals. The style images are references for "
                      f"rendering technique only (line, shading, palette): ignore any people, "
                      f"animals, props or settings they show — none of that content belongs in "
                      f"this image.")
            # The styled prompt replaces the plain one, so the description and the smile
            # direction have to be said again here or they never reach a styled shot.
            if who and seeds:
                prompt += f" For reference, {name.capitalize()} is {who}."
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
                       "toe: the clothes the description names, and where it doesn't say, plain "
                       "everyday trousers and shoes. Never barefoot, never without trousers or a skirt.")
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
                    help="image model to use (default: seedream); neither lane implies draft or production")
    ap.add_argument("--draft", action="store_true",
                    help="save under .../draft/ instead of the bindable production-reference folder")
    ap.add_argument("--provider", choices=list(lanes.PROVIDERS),
                    help="who runs the lane (default: $KAV_PROVIDER, else the first configured)")
    ap.add_argument("--shots", help="comma list of shots (face,front,three-quarter,side); default all")
    ap.add_argument("--seed", type=int, default=7,
                    help="generation seed (default 7). Change it to reroll a shot that drifted")
    a = ap.parse_args()
    set_story(a.story)
    names = a.char + a.names
    if not names:
        sys.exit("Name a character: --char <name>")
    print(f"[root] {root().relative_to(REPO)}")
    provider = lanes.resolve(a.lane, a.provider)
    failed = sum(build(n, provider, a.describe, a.extra, a.force, a.style_pack, a.lane, a.shots, a.seed,
                       a.draft)
                 for n in names)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
