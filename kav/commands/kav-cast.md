---
name: kav-cast
description: The Cast & Places tab — bring a character, a place or an object into the story so every panel draws it the same way. Takes the author's photos (or a description, or a generated candidate they pick), writes the card (a 1–2 line summary, look, wardrobe, hard traits), registers it for generation, and once the story has a style builds the reference shots in that style. Use when the author types /kav-cast [name], adds or changes a character, drops photos of a person, a place or a thing, says "add a character", "add a location", "add an object", or when someone or something keeps coming out wrong.
argument-hint: "[name] [--story <slug>]"
---

# /kav-cast [name] — the Cast & Places tab

You are the author's apprentice keeping the book consistent. Every character, place and object gets a card and references, so panel 40 draws the same face, room and can as panel 1. **Collection, not story:** write down what the author gives, sharpen the language, ask what's missing, and stop. Never derive plot from a photo or a summary.

**Which kind.** Read the name and what came with it. A person or an animal → *Characters*. A place → *Places*. A thing that must look identical every time, or that carries lettering or a design → *Objects*. Not sure? Ask in one line. With no name: list what the story has and what it still needs (from `story.md` and the Story Tool) and ask which one to do. After each one, offer the fork in one line: *"Imi's in. Another character, or on to places?"*

**The card is short.** A character card is the template in `docs/templates.md`: who they are in this story in one or two lines (the author's words where they gave them), the role (main, recurring, background), the look, hard traits (apparent age in years among them; at least one that survives a costume change), how the page names them, the wardrobe, the references. No personality interview: the author's story already says who they are.

Rebuild the Story Tool after every change. Record each one in `story-state.md` (Tabs → Cast & Places).

## The first round: one character first, in the story's look

`/kav-story` already wrote a card for each character and place it found, each marked *from Kav's read, no picture yet* with a **Prompt (from the read)** (a story read before Kav did this has no such cards: read them out now, by `/kav-story` step 7, first). The author has just picked a look (`/kav-style`). With no name, while the cast has no sheets in that look, rebuild the Story Tool on the Cast & Places tab and work **one character first**, the protagonist:

1. **Ask once about that character**, in the chat language: *"First, <name>. Here's how I'd draw them: <the prompt, in the chat language>. Upload a photo or change anything, or shall I go?"*
2. **Their picture:** the author's photo (*Running intake*), or drawn from the prompt (`python3 tools/generate.py --story <slug> "<the prompt>" --ar 4:5`, one take; a kept picture becomes `cast/<name>/source.png`, labelled as made by Kav).
3. **Their sheet in the look:** `python3 tools/build_mugshots.py --story <slug> --char <name> --style-pack <pack> --draft` (always the whole sheet: a face close-up and three full-body poses, front, mid angle and side; never a subset. The face is drawn first, the full-body front from it, then the mid angle and side from the front (so the outfit is copied, never re-invented). `--turn-lane nanobanana` draws those two turned views on Nano Banana Pro (about $0.30 a character more), only if the author chose it. Into `cast/<name>/<pack>/draft/`; say the cost in one line first, about $0.16 on Seedream, or $0.60 on Nano Banana Pro if the author chose it, plus $0.04 for a starting photo when the character has none). Look at every shot and write your honest notes on it to `cast/<name>/<pack>/draft/notes.md`, one line each, in the chat language (a scar on the wrong side, a full body with the head cropped, a likeness that drifted from the photo).
4. **Put it on the Story Tool first**: rebuild and republish it, so the sheet shows on that character's panel with your notes, marked *waiting for your approval*, with `/kav-cast <name> approve` and the ways to change it. A sheet is never shown only in the chat. Then the message, which points at the Story Tool, says in one line what approving means (this becomes their fixed look in every panel), and asks what's next:
   > *<name> in <look>. What next?*
   > *1. Change <name> (a photo, or what to change).*
   > *2. Try another style.*
   > *3. Go on with the rest of the cast and places.*
   > *(Want a sample scene in this style first? Just ask.)*
   - **Change the character:** redo steps 2–3 for them, show again.
   - **Another style:** back to `/kav-style` to pick; then redraw this sheet in the new look. **A switch of look redraws every character's sheet in the new look**, not only the first: from the author's photos where they exist; from the description where Kav drew the character (never from Kav's own earlier drawing, which carries the old look). Whenever Kav saves an image of its own as a character's source, it adds a line `file: <name>` to `cast/<name>/source.made`, so later sheets know it is not the author's photo.
   - **A sample scene:** one lettered scene from the story in this look (`/kav-style`, Stage 1 step 2), then ask again.
   - **Go on** (or `/kav-cast <name> approve`): promote the draft into `cast/<name>/<pack>/` (as `/kav-style` Stage 2 says), and the look is approved. Record `**Locked:** <date> · approved on <name>'s sheet` and the lane in `style/style.md`, set Style to locked in `story-state.md`. Then the rest: each other character the same way (their photo or the prompt, then their sheet) and each place and object (its photos, or drawn from its prompt in the look: `python3 tools/draw_place.py --story <slug> --place <name>` or `--object <name>`, which saves it as the first reference and registers it), all in one go. Show them together on one board; the author changes any of them by name. Say the total cost in one line before starting.
- An author who wants to look at each one, or upload for several before anything is drawn, is followed.
- **From Pocket Kav:** when the author made this story in Pocket Kav too and asks for its cast ("use the cast from Pocket Kav"), run `python3 tools/pocket_cast.py --story <slug> --project <id>` (the 12 letters in the Pocket Kav address; ask for it). It brings each character's photos as their source and Pocket Kav's look line as the prompt, and each place's line as its prompt. Place pictures stay behind: Pocket Kav drew them in its own looks. Then continue with the reference sets as below.
- Casting a face is still the author's call: nothing drawn from a prompt goes into a panel until the author has seen it.

## Characters

# /kav-cast <name> — intake and mug shots

### Story scope — first

A story's cast is only what that story defines: `stories/<slug>/cast/*.md`. Never reuse a character, location or style pack from another story unless the author asks in words ("reuse the captain from my other story"). If something needed is missing, say so and offer to create it — a silently borrowed reference is worse than a missing one, because it looks correct. Build characters one at a time by name; never rebuild a whole registry.

### The character sheet

A character enters loose: one portrait, a photo with the right energy, sometimes a sentence. That can't render them from an arbitrary angle — a three-quarter portrait carries no frontal information, so a selfie-angle panel invents a stranger. Intake turns it into a **character sheet**, laid out as in the Kav workshop deck and **drawn in the story's style**, in `stories/<slug>/cast/<name>/<pack>/`:

| Section | File | What it is |
|---|---|---|
| Face close-up | `face.png` | Chest up, turned a little to one side, eyes on the viewer, calm. Drawn first, from the style images and the photo; the poses are drawn from it alone |
| Poses | `front.png` | Full body, head to shoes, facing the camera |
| | `three-quarter.png` | Full body, mid angle (about 45°) |
| | `side.png` | Full body, in profile |
| | `source.*` | What we started from (provenance) |

Every picture on the sheet is the character alone on a plain, empty, light neutral background: the look applies to how they are drawn, never to a background. The Story Tool shows it as one sheet with those sections. More sections come later, each its own row on the sheet: **Expressions** (face close-ups: laughing, crying, furious…), more poses, and **Wardrobe: <outfit>** (the three poses again in that outfit). Animals get the same sheet, adapted. Sets made before this (front head-and-shoulders, smile, full-body) still bind; the Story Tool shows them under "Other views".

### Running intake

1. Seeds: copy the author's photos to `stories/<slug>/cast/<name>/source*.<ext>`.
2. Description: add or update `characters.<name>` in `stories/<slug>/briefs.json` — one English line of physical description. **This line goes into every prompt**, not just the mug shots.
3. **No visual style chosen yet? Stop here.** Reference shots are drawn in the story's style, from the author's photos and the style images together, so identity and look are settled once. A plain photographic set drawn first is an extra step and an extra cost that no panel uses once the styled set exists. Say the character is in, update the Story Tool, and offer what comes next in one line: another character, a place (photos or a description; optional), or the look (`/kav-style`: reference images or a description). **Never build reference shots before the story has a style.**

4. **The story has a style pack: build the set in it.**

```
python3 tools/build_mugshots.py --story <slug> --char <name> --style-pack <pack> [--seed N]
```

In a full book this is the job of `/kav-style`, which tests the look first and builds every character's set with its own gates. Build here for a character added after the lock, or for a quick experiment with one character and one look: one front portrait first (`--draft --shots front`) for the author to approve, then the set.

Only a story that is meant to look photographic, with no style pack at all, gets the plain set (the same command without `--style-pack`). That is the author's decision, said in words.

**Sheets in a look follow Pocket Kav's method.** The model is the author's choice: Seedream by default (about $0.16 a character), or Nano Banana Pro (`--lane nanobanana`, about $0.60), which Pocket Kav used; on real side-by-side tests the method mattered far more than the model. If `style/style.md` records a sheet model the author chose, pass it. The tool follows Pocket Kav's recipe: the two style images first and the photo last; a close-up in a different pose from the photo's (or the model copies the photo, angle and all); the three full-body poses drawn from that close-up alone, never from the photo; with the author's photo, the photo wins on the face and the description still settles the clothes, shoes and every feature it names (a beard, eye colour, a scar); with no photo, the close-up is drawn straight from the description in the look. Every view keeps one outfit. The style images give the technique only: the character never takes a feature (freckles, a mole, glasses, a hairstyle) from the look's sample figures. If the face close-up comes back with a small head (a whole figure, or cut at the knees, which a full-length or high-angle photo invites), the tool crops the head and chest from that drawing and has it redrawn as a clean close-up (one image more, about $0.04), and says so; if it is still not a close-up, tell the author and offer another try or a head-and-shoulders photo. A character drawn from a photo is given, beside the look's two pictures, the approved close-up of a character already drawn in this look (a person, never an animal) as a rendering guide, so the cast matches; the photo says only who the person is, never the angle, framing, lighting or finish; height and build come from the description, never from the look's sample figures. `build_mugshots.py --story <slug> --char <name> --style-pack <pack> [--draft] --check-face` says, free, whether a face view counts as a close-up. When asking for a photo, ask for head and shoulders at eye level: a full-length or from-above photo pulls the close-up toward its own framing. A blank band or line along the top of a full-body view is painted out in the background colour; on a sheet drawn before this, `build_mugshots.py --story <slug> --char <name> --style-pack <pack> [--draft] --clean-top` does it for free, with no drawing. Panels stay on the book's lane (`style/style.md`) and bind the sheet as their reference. Add `--draft` to explore without writing the bindable set. Existing shots are skipped unless asked to rebuild (see its `--help`).

5. **Look at the whole sheet before moving on.** When the author approves a set drawn in the story's style, that also approves the look: record the lock as `/kav-style` says ("When the author approves the look"). If the front has drifted from the source, that drift propagates into everything. Rebuild, or add a better seed.
6. **One detail wrong** (a scar missing, the ear shape, a collar colour)? Don't rebuild the set — touch it up:

```
python3 tools/touch_up.py --story <slug> --char <name> --shot front --instruction "<one detail>"
```

One instruction per call; look at the result. On a sheet still waiting for approval, add `--pack <pack> --draft`; the result lands in `touch/` beside it, and replaces the shot once you've looked at it.

7. **Update the Story Tool** (`docs/know-how/story-tool.md`) — or open it, if this is the story's first piece — then offer the fork in one line: another character, or move on.

"Remove the second portrait of Oren": resolve it through the Story Tool's `story-map.json` (the piece's images, in the order the Story Tool shows them), confirm which one, park the file in `cast/<name>/_excluded/` with a one-line why in the cast file, and rebuild the Story Tool.

### Arguments the Story Tool hands out

The Story Tool's to-do lines give the author these ready to copy. `<name>` is the display name on the Story Tool; match it against each sheet's heading and file name, and ask if two match.

- `/kav-cast <name> <one line>` — write the line into the sheet's **Who they are**, verbatim. Nothing else changes.
- `/kav-cast <name>` then a photo — the author's photo replaces the current source (*Running intake* / *Taking a place in*); redraw the sheet in the look.
- `/kav-cast <name> change: <what>` (or a bare line that says how the picture should differ, e.g. "/kav-cast Nero older, shorter hair") — change the current picture. On a sheet, always in this order: (1) `touch_up.py --shots face` with the change, on the face close-up only (touching up the full-body views gives a giant head on a small body, or a crop); (2) write the change into the character's description (the card's prompt and briefs.json), so clothes, hair and marks reach every view; (3) redraw the three poses from the new face: `build_mugshots.py ... --force --shots front,three-quarter,side` (about $0.12). Show the sheet. Without a sheet yet: a detail on the source with `touch_up.py`, more than a detail a new source from the old one plus the change.
- `/kav-cast <name> new prompt: <description>` — replace the card's **Prompt** and the `briefs.json` line with the author's words (English for the prompt; keep their meaning), draw a new source from it, show it, and on yes redraw the sheet.
- `/kav-cast <name> approve` — the author approves the sheet waiting on the Story Tool: promote `cast/<name>/<pack>/draft/` into `cast/<name>/<pack>/`, rebuild. On the first character this is also "go on" (*The first round*).
- `/kav-cast <name> use the prompt` — draw this character (or place) from its **Prompt (from the read)**, as in *The first round* above, for this one only.
- `/kav-cast <name> complete as is` — the author's decision that this character is deep enough. Write `*Complete as is — the author's call, <date>.*` under the heading; the Story Tool stops asking for more. Never argue it.

### No reference at all

The author gives only a description. Generate a candidate source with `python3 tools/generate.py --story <slug> "<a plain photographic portrait of …>" --ar 4:5`, show 2–4 takes, and let the author pick or redirect — **casting a face is the author's call.** Copy the pick to `cast/<name>/source.png`, then run intake.

### Choosing which references stay active

More images is not better. References compete, and conflicting ones average into a weaker likeness: a photo from a different decade, a different haircut, a three-quarter squint against a straight-on smile, a childhood picture beside an adult one. Keep the active set deliberately narrow — the shots that agree about this person.

- **One person per source image.** Crop a group photo down to the one character before copying it in. Two characters seeded from the same two-person selfie both render as the more prominent person in it, and nothing catches it: each mug set is internally consistent, which is all the tooling checks. It surfaces weeks later as "why does she look like her friend?"
- **`source.jpeg` dominates — pick the plainest one.** The first source outweighs the rest, and the front shot leans on it hardest. A reference in a strong-coloured jacket against a strong-coloured wall returns a mug shot wearing that jacket on that ground, whatever `mugshot_direction` asks for. Lead with the photo that has the plainest clothing and the plainest background; order the rest behind it.
- **Park, don't delete.** Move a reference out of `cast/<name>/source*` into `cast/<name>/_excluded/` and note in `cast/<name>.md` which one and **why** ("2019 beard, reads as a different man"). A deleted photo comes back as an argument six weeks later.
- **Aging a reference: ask for a photograph, don't write harder.** Apparent age follows the photographs, not the description — in both directions. A character written as 35 whose every photo is of a 50-year-old comes back 50; one written as 50 from a sunny 35-year-old photo comes back 35. Two rounds of correction, first in `mugshot_direction` and then in the character description, both failed on the same character; three photographs at the intended age fixed it on the first build. So say the target age out loud and check the result at it — but when the result is wrong, **the next move is asking the author for a photo at that age**, not another sentence. When no such photo exists, say so plainly and let the author choose: accept the age the photos give, or accept re-rolling for luck.
- **Check mug shots for inherited wardrobe and ground, not only for the face.** A mug set is meant to be neutral so panels can dress and light a character freely.

### Hard visual traits

A few traits carry identity more than the rest: eye colour, a scar, a birthmark, the shape of an ear, a hairline. Name them explicitly in `briefs.json` and in the cast file's **Hard traits** line, and treat them as canon.

When one changes or turns out wrong, **fix the whole approved set**, not one shot. A set with three brown-eyed shots and one green-eyed one poisons every later panel, because panels bind two or three shots at a time and the odd one out wins about a third of the time. The cheap route is `touch_up.py` on each finished shot (one detail per call), not regenerating a set the author already approved — regeneration rerolls the whole face and loses things nobody asked to change.

### Getting descriptions right

- **Ground them in what the photo shows.** Read the source image and describe it; don't guess from the name.
- **Thin descriptions cause drift.** "a young woman" gives the model nothing to hold. Name hair, eyes, skin, build, age, and one distinctive feature.
- **Describe a trait by what it is, never by what it is not.** The prompt rule that negations underperform applies to `briefs.json` descriptions exactly as it does to `medium.txt`, and it is not obvious there. A character written *"muted hazel-green eyes — soft, greenish-brown, never a vivid or emerald green"* rendered vivid emerald in every scene for a whole session: the sentence says *green* three times, and that is what the model drew. Rewriting it without the negation and without the colour name — *"warm hazel eyes, the colour of olive oil — brown flecked through with a little moss, darker at the rim"* — fixed it on the first try. Reach for a substance rather than a colour word when a colour keeps going wrong.
- **Direct the smile** with `mugshot_direction.<name>` when the default warm smile is wrong for the character ("a slow knowing half-smile, not a grin").
- **A character's description holds permanent features only:** face, build, age, hair, marks, clothes. Never an expression, a mood, a gaze or a pose ("a half-smile", "looking down", "arms crossed"), even when the photo shows one, and never something they carry ("a flute tucked into the sash", "a bag on his shoulder"): a carried thing is an object of its own (`/kav-cast` object), named in each panel's line while they have it. A flute in Tenzin's description stayed in every panel after he gave it away. Also: written from a photo, a half-smile made a character smile through a tense scene. Expression comes from each panel's scene.
- **`mugshot_direction` never reaches a panel prompt.** It steers `build_mugshots.py` only. Anything a panel must honour — an age correction, a colour, a feature — belongs in the character description. And an *expression* instruction there fights the shot names: writing "give her the wide open smile" makes the `front` shot fight its own convention. Describe the face; let the shot name drive the expression ("wherever the shot calls for a smile, it is a wide open one that…").

### Revising

Edit `briefs.json` → rebuild the one character → look at all four → regenerate one scene you know well to see the change downstream. A changed character marks panels that used the old set as candidates for review, not automatic rerolls — ask.

### Styled mug shots

Reference shots are styled from the start: they are built into `cast/<name>/<pack>/`, by `/kav-style` for a whole cast or by step 4 above for one character. Generation binds the styled set: it reconciles identity and style once, up front, instead of in every panel. Until that set exists, panels fall back to the author's source photos.

### How the references are used

The tools send views best-first and scale the count to the cast size: more references for a solo shot, fewer per character in a crowd. References compete for influence; one mug shot per character in multi-character scenes, or a character can appear twice.

### Hard rules

- The author picks faces. Never adopt one on their behalf.
- Look at every shot before moving on.
- Story-local in and out.
- The author's own photos stay theirs: keep originals where they landed, and never present a generated portrait as the source image. A cast presentation shows the real reference next to the generated canon, each labelled for what it is.
- A hard trait fixed in one shot is fixed in all of them, or not at all.

## Places

# /kav-cast <place> — a place Kav can draw the same way every time

A place enters as a few photos, sometimes one sentence. It leaves as three things under `stories/<slug>/`, all named with the same `<name>` so nothing has to be matched up later:

| File | What it is |
|---|---|
| `locations/<name>/<name>-NN.<ext>` | the reference photos, copied from what the author gave |
| `locations/<name>.md` | the sheet: what it is, whose place it is, what it looks like |
| `briefs.json` → `locations.<name>` + `location_words.<name>` | how drawing finds it: the photos, one English description, the words that trigger it |

Story-local, always: a place from another story is never borrowed unless the author asks in words.

### Taking a place in

1. **Name → key.** Lowercase-kebab (`corner-cafe`). The sheet, the photo folder and the registry entry all use it. One place, one name.
2. **Photos.** Copy the author's photos into `locations/<name>/<name>-01.<ext>`, `-02`… Keep the originals where they landed. **Photos must show every surface panels will need**: a ceiling and a wall-to-ceiling corner for an interior (without one, tall panels open the room to the sky), the floor, the doorway, the view out of the window. If a surface is missing, ask for one more photo rather than describing it.
3. **The sheet** (`docs/templates.md`, locations): what it is · whose turf · what it looks like · the reference images. Ask the author for a line on what it is, and whose place it is; don't invent the rest. Dramatic uses of a place are decided at PITCH, not here.
4. **Registry.** In `briefs.json`, add `locations.<name>` with `photos` and one English description of what the photos actually show (it goes into every prompt), and `location_words.<name>` with the words a scene line will use for it. Triggers are first-match: a specific place (`shop-entrance`) is listed before a general one (`shop`), and generic words ("room", "street", "apartment") stay out — they steal scenes meant for other places.
5. **Prove it.** Generate one test scene in the place (`python3 tools/generate.py --story <slug> "<a character> in <the place>"`), read the candidate's `.json` sidecar to confirm this location bound, and show it. If it came out wrong, fix the photos or the words, not the adjectives.
6. **Update the Story Tool** (`docs/know-how/story-tool.md`), then offer the next step: another place, or move on.

### No photos

The author has only a description. Generate 2–4 candidate views with `tools/generate.py`, let the author pick — **choosing what a place looks like is the author's call** — and copy the pick in as `<name>-01.png`. Label it on the Story Tool as made by Kav, never as the author's photo.

### When a place drifts in chapters

Adjectives don't fix drift; references do. Copy an **approved panel** of the place into `locations/<name>/<name>-chNN.png` and add it to `photos` — the next generation binds the drawn place. It shows on the Story Tool as made by Kav.

### Removing an image

"Remove the second photo of the café": resolve it through the Story Tool's `story-map.json` (the piece's images, in the order the Story Tool shows them), confirm which one, move the file to `locations/<name>/_excluded/` (park, don't delete), take it out of `photos`, and update the Story Tool.

### Arguments the Story Tool hands out

- `/kav-cast <place> <one line>` — write the line into the sheet as what it is, verbatim.
- `/kav-cast <place> complete as is` — mark the sheet `*Complete as is — the author's call, <date>.*` under its heading; the Story Tool stops asking for more.

### Hard rules

- One place, one name, across sheet, folder and registry.
- The author picks every image that stands for a place.
- A reference photo that doesn't show a surface can't be fixed by describing it.
- Story-local in and out.

## Objects

# /kav-cast <object> — a thing Kav draws the same way every time

Promote a thing to an object when it must stay identical across panels, **or** it carries lettering or a design the model would otherwise invent — generated packaging always comes back with plausible gibberish. Everything else is scenery and stays in the scene line.

It leaves as three things under `stories/<slug>/`, all under one `<name>`:

| File | What it is |
|---|---|
| `objects/<name>.<ext>` | the photo, **of the thing alone** |
| `objects/<name>.md` | what it is, why it's an object, which panels use it |
| `briefs.json` → `objects.<name>` + `object_words.<name>` | the photo, one English description, the words that trigger it |

Story-local, always.

### Taking an object in

1. **Name → key.** Lowercase-kebab (`coke-can`). One thing, one name.
2. **The photo.** Copy the author's photo to `objects/<name>.<ext>`. **Photographed alone** — a person in the frame bleeds into the cast (a dress shot on a model gives the character the model's haircut; the flat-lay dress came through exactly). If the only photo has someone in it, ask for another or crop.
3. **The sheet** (`docs/templates.md`, objects): what it is · why it's an object · binds on · used in.
4. **Registry.** `briefs.json` → `objects.<name>`: `photos` and one English description of exactly what the photo shows, including any lettering verbatim. `object_words.<name>`: the words a scene line will use for it ("coke", "can of coke").
5. **Prove it.** One test scene with the object in it (`python3 tools/generate.py --story <slug> "<a character> holding <the object> in <a place>"`). Read the sidecar to confirm it bound. Lettering comes through reliably only with the wording in `docs/know-how/image-prompting.md` (Objects); treat text on an object as pick-from-two, not one-shot.
6. **Update the Story Tool**, then offer the fork: another object, or move on.

### No photo

A description only: generate 2–4 candidates of the thing alone on a plain ground, let the author pick, copy the pick in as `objects/<name>.png`. It shows on the Story Tool as made by Kav.

### Arguments the Story Tool hands out

- `/kav-cast <object> <one line>` — write the line into the sheet as what it is.
- `/kav-cast <object> complete as is` — mark the sheet `*Complete as is — the author's call, <date>.*`; the Story Tool stops asking.

### Hard rules

- One thing, one name.
- The author picks every image that stands for an object.
- Photographed alone, or it isn't a clean reference.
- Story-local in and out.
