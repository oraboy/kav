---
name: kav-style
description: The Style tab — pick or register a visual style (a pack of reference images plus a medium.txt line); the look is then judged on the first character's sheet in /kav-cast, with a lettered sample scene on request (/kav-style <pack> sample) and the full test on request (lock). Use when the author types /kav-style [pack], drops style reference images, asks to add, define, test or lock a look ("add these as a style called noir", "lock the style", "styled mug shots"), or before the first panels of a story with no locked style.
argument-hint: "[pack] [sample | lock | approved | propose] [--story <slug>]"
---

# /kav-style [pack] — the Style tab

A **style pack** is a folder of reference images that define a visual language, plus one line of prose (`medium.txt`). Passed to the image model beside the cast and location references, it steers the rendering by example — no adjective guessing. On a story the Style tab is **register or pick a pack**; the look is judged on the first character's sheet in `/kav-cast`, and a sample scene is there on request (`/kav-style <pack> sample`). With no pack named, show the packs that exist (the story's own, the author's, and the looks that ship with Kav) as pictures on the author's review surface, plus **"Use my own style"** (register a pack from the author's images, below), and ask.

**Kav's built-in looks come from Pocket Kav's gallery** and ship with Kav in `looks/` (each with its two pictures, its medium line and a README naming who made it); `tools/looks.py` copies one into `styles/` only when the author has no pack of that name, and never writes into an existing pack. Never put a look into `styles/` in the repository: everything there is the author's. Pocket Kav is no longer running: never contact it for looks. Show the gallery with each look's name and who made it, then **"Use my own style"**. On the Story Tool, the author comments on a look ("use this look", "add this look"); act on the comment, and on any `picks` left by older pages. A picked look is a pack like any other: link it, test it and lock it as below.

**Story scope:** packs are the one thing that may be shared across stories — they live in `styles/<pack>/` at the repo root — but a story uses only the pack its `style/style.md` names, linked at `stories/<slug>/styles/<pack>` (a symlink to the shared pack, or a real folder if the pack is the story's own). A pack existing in `styles/` is not permission to use it for a new story; ask. **A missing look:** any Kav run puts a built-in look back into `styles/` by itself, so a story's link to it works again. A look that is not built in and is gone (an update or a move removed it) stops every drawing with a plain message, and its tile on the Story Tool says it is missing: tell the author in one line, offer to restore it from this story's own copy in `style/moodboard/` if one is there (with their yes), or to pick another look. Never draw without the story's look.

## A new look when the story has one: add, or replace

When the story already has a look and the author picks another, **ask once: "Add it as a second look, or replace the current one?"** (unless they already said: "add this look" is an addition, "use this look" or "switch to" is a replacement).

- **Replace:** the new pack becomes `defaults.style_pack`, and every character drawn by Kav is drawn again in it (`/kav-cast`, "A style switch"). Panels already drawn stay as they are until the author asks to redraw them; say so in one line, with the cost of redrawing.
- **Add:** the main look stays. Add the pack to `defaults.extra_style_packs` in `briefs.json` and to `style/style.md` under **Looks** (name, and what it is for in the author's words, e.g. "flashbacks"). Draw every main character's sheet in the added look too (`build_mugshots.py <name> --story <slug> --style-pack <added>`, the same method; it lands in `cast/<name>/<added>/` beside the main one, and the Cast tab shows it as another segment of their sheet), stating the cost first. Then **decide per panel which look it uses**: from the storyboard (flashback, dream, another world, whatever the author said the look is for), write `"style": "<added>"` on those panels in the batch (`panel_batch.py` draws them in that look with that look's sheets; every other panel keeps the main look), and say in one line which panels use it. The author can change any panel's look with a comment on it ("this one in the sepia look"). Lettering styles work the same way (`/kav-lettering`).

## Registering a pack

1. **Find the images.** Ask the author where they are (a folder, their Downloads). If it isn't obvious which files are meant, list recent images and confirm — don't guess.
2. **Pick the name** — short, lowercase, no spaces (`noir`, `watercolor-kids`).
3. **Copy (don't move) into `styles/<pack>/`.** `.jpg`/`.png`/`.webp`; sent in sorted filename order. Three images is the working default (2–5 is fine).
4. **Look at every image.** Note in one line what the pack actually carries — line quality, palette, shading, abstraction. If the images don't share one coherent language, say so: mixed looks average into mush.
   - **Keep cast look-alikes out of the pack, but include one unrelated face** — a look-alike competes with the character's own references for identity, while a pack of only rooms and objects teaches the model nothing about how this style renders a face. A faceless pack is a common cause of a whole session of face drift. 
   - **Prefer plates with little furniture.** A plate carries content, not only rendering: an interior with a counter and stools will donate counters and stools to scenes that already have their own, and a shopfront will push a shopfront into a scene set indoors.
   - **Watch for text** — titles and logos in a reference bleed into output as lettering.
5. **Write `styles/<pack>/medium.txt` — style as code.** This one line is injected into every prompt ("Render the entire final image as …"). Its wording has outsized impact; an ambiguity becomes per-seed randomness.
   - **A look made from words** (no pictures from the author): its two pictures are a place with nobody in it, and a group of three or four small figures of different ages at mid distance, so the look shows how people are drawn without offering one prominent person the model can copy into a panel (a single woman in a mustard cardigan became a cast member, Dec 2026). Never a close portrait of one person.
   - **Rendering only, never content.** Any noun that could be an object in the world gets painted into every frame — including frames where it can't exist (a line mentioning "clouds and foliage" puts sky into an underground room). Name light, colour relationships, line quality, shading, texture. Never sky, weather, landscape, foliage, time of day or props. Close with: *"render only what the scene describes — this style governs how the image is drawn, never what is in it."*
   - **Describe, don't label.** Replace words with two readings ("monochromatic", "painterly", "vintage") with what you mean ("one bold colour cast over the whole frame").
   - **Name palette poles as relationships**, not as coloured things: "a warm-to-cool contrast between lit and shadowed areas", not "orange sky and teal trees".
   - **Close the wrong readings** ("always richly coloured, never grayscale").
   - **Test on a portrait too** — a portrait has no location reference, so the medium line is the only background instruction; content smuggled into the line shows up there first.
6. **Write a short `styles/<pack>/README.md`**, inside the pack: what it looks like, what each image is, and what it lacks. **Never edit `styles/README.md`.** That file belongs to Kav. The author's packs are ignored by git and stay on the author's machine; a change to Kav's own file would show up as an edit to Kav on every update.
7. **Link it into the story** (when a story is active): `stories/<slug>/styles/<pack>` → symlink to `../../../styles/<pack>` (or copy if the author wants the story self-contained); copy the references into `stories/<slug>/style/moodboard/`; write or update `style/style.md` from `docs/templates.md`, including the **lettering theme** (caption and balloon colours and fonts that suit the look).
8. **Bind it for generation:** set `defaults.style_pack: "<pack>"` in `stories/<slug>/briefs.json` as soon as the story adopts the pack. The symlink and `style.md` are documentation; this field is what puts the pack into a prompt when a scene line doesn't name it. Check with a `--dry-run` line that omits the pack name and confirm the style resolves.

## Testing it

Quick look: a few cheap generations on the explore lane, e.g.

```
python3 tools/generate.py --story <slug> "<a character from the story> in <a location of the story>, <pack>" --lane seedream --ar 4:5
```

**Put a cast face in at least one test.** A pack that looks right on rooms can still render people badly, and that is what the book is made of. Conversely, keep faces that resemble the cast *out of the pack itself* — the pack teaches rendering, and a look-alike in it competes with the character's own references. A pack with no close-up face at all teaches nothing about faces; one with unrelated faces is what you want.

Vary the scene: one interior, one bright daylight exterior, one portrait. **Styles drift toward ordinary colour illustration on bright outdoor scenes** — the location photo's own light fights the pack — so test a daylight exterior before adopting. The gated lock is below (*Locking the look*).

A registered pack shows on the Story Tool's Styles row alongside every other available pack; the one in use is the one with a status. Rebuild the Story Tool after registering or choosing (`docs/know-how/story-tool.md`).

## Proposing a pack for every Kav user (only when the author asks)

A pack an author registers is theirs and stays on their machine. If the author asks to share one with all Kav users ("add my style to Kav", `/kav-style <pack> propose`), it goes to Kav's maintainer as a pull request. The maintainer decides, and a no is a normal answer.

1. **Ask about the images.** A pack that ships with Kav is public. Its images must be the author's own work, or work the author has the right to share. Images saved from another artist's feed do not qualify. If the author is not sure, stop here.
2. **Get a clear yes** to opening a public pull request in the author's name (hard rule 6).
3. **Make the pull request with only the pack in it:** a new branch from Kav's `main`; `git add -f styles/<pack>/` (the images, `medium.txt` and the pack's `README.md`; `-f` because packs are ignored by default); nothing from `stories/`, and no other file. Push, and open the pull request against `main` of the Kav repository, with one paragraph on what the look is and one sample image made with it if the author has one.
4. **Give the author the link**, and return the folder to the branch it was on. The pack keeps working locally whatever the answer is.

If the author has no GitHub account, or the push is refused, say so in one line and offer to zip the pack for them to send.

## Locking the look

**A playground** locks on the author's clear approval of the look ("yes", "keep this one", or `/kav-style <pack> approved`): write `**Locked:** <date> · approved by the author` as the second line of `style/style.md`, set Style to `locked` in `story-state.md`, rebuild the Story Tool. That is the whole lock.

**A story: pick the look here, judge it on the first character.** At this step the author only picks. Picking means: link the pack into the story and write `style/style.md` (*Registering a pack*, step 7), bind it (`defaults.style_pack` in `briefs.json`, as in *Close the lock*), rebuild the Story Tool, and go on to the cast (`/kav-cast`) in the same message: "Psychedelic retro anime it is. Next, the cast: <first character>." No samples, no test, no approval asked here.

The look is judged on the **first character's sheet**, in `/kav-cast` (*The first round*): the author sees that character drawn in this look and says change the character, change the style, or go on. The look locks when they go on: `/kav-cast` writes `**Locked:** <date> · approved on <name>'s sheet` with the lane into `style/style.md`. **A sample scene is on request** at any point ("show me a sample in this style"): one scene from the story in this look, lettered, made as in Stage 1, step 2. The two stages below are the recipes those steps use; an author who asks for the full test (`/kav-style <pack> lock`) gets them as written. If samples keep failing in a way you can't place, `python3 tools/calibrate.py --story <slug>` can stress-test nine varied scenes; offer it once, as an option.

**Explore cheaply; production uses the author-approved lane.** Price, model name and nominal quality tier never promote a lane automatically. The author may iterate the style at any gate (swap reference images, reword `medium.txt`, retune the lettering). Iterating restarts from the samples, which is the point of doing them cheaply.

### Lane preflight — before any generation

Read `style/style.md`, `story-state.md`, `briefs.json`, and the latest approved image metadata before choosing a lane.

- If the author has named or approved a production lane, inherit it for mugs, scenes, rerolls and replacements.
- Existing approved work on one lane is evidence of a lane decision even if a state field is missing. Reconcile the files; do not silently switch models.
- **“Production” is a lifecycle stage, not a model tier.** It does not mean Nano Banana, a more expensive model, or a model that is generally stronger at some task. Different models redraw identity and style.
- A different lane may be generated only in an explicit, labelled comparison before lock, or after the author explicitly agrees to reopen the lane decision.

### Inputs (all story-local)

Before the samples, `stories/<slug>/` must hold:
- `briefs.json` with `characters` (one description line each), `locations` (photos + description), `location_words`
- `cast/<name>/source*` per character
- `locations/<name>/` photos
- `styles/<pack>/` (linked) with `medium.txt`

The roster is `stories/<slug>/cast/*.md` — use that explicit list for every step. Background characters get mug sets only if the author wants them drawn consistently; ask. If something is missing, that's a Cast & Places block to finish, not a lookup elsewhere.

**Worksheets are the paper trail.** Every board or contact sheet you show is also saved as `stories/<slug>/style/worksheets/step<N>-<name>_iter<M>.png` the moment it's shown. Every board carries a **`Visual Style: <pack>`** marker in its header. Boards are self-contained: images embedded (or rendered to a PNG), never `file://` links that break when the file moves.

**How boards reach the author:** their `KAV_REVIEW` surface (`docs/know-how/review-surfaces.md`) — inline in the conversation, a published page, or the local server. A localhost page is never the only route to a gate.

**Three rules for every gate here:**
- **Show it, don't describe it.** A lettering theme, a palette, a border treatment, a page device, a style: render a sample and put it in front of the author. Anything described in prose and not shown is provisional, never approved.
- **Label every option inside the image** — a large `A` / `B` / `C` burned onto each candidate, repeated in the text. The author answers "B" from a phone. In elimination rounds the survivors keep their letters; never renumber.
- **Comparisons carry cast faces.** A board of locations proves nothing about a book with people in it. Early rounds show the protagonist plus one contrasting cast member; finalist rounds show every principal you can fit. (The pack's own images may show faces — a pack with no close-up face never teaches the model how to render one — but they must not resemble the cast, or they compete with identity.)

### Stage 1 — Samples with text (GATE · iterate here)

On Seedream (~$0.04/image):
1. **One styled front portrait per character** — draft into `cast/<name>/<pack>/draft/`:
   `python3 tools/build_mugshots.py --story <slug> --char <name> --style-pack <pack> --draft --shots face` *(flags per `--help`)*
2. **Three simple scenes** — one character in one of the story's locations each:
   `python3 tools/generate.py --story <slug> "<character> in <location words>, <pack>" --lane seedream --ar 4:5`
   Letter each with `python3 tools/letter.py <spec.json> <out.png>` using the story's lettering theme: a caption naming the lane (`sample · Seedream`), and a speech balloon **in the story language**: *"Hi, I'm <NAME>. Nice to meet you"* (no final period).
3. Show portraits **and** lettered scenes together, on the author's review surface, every option labelled `A` / `B` / `C` inside the image. Save each board to `style/worksheets/` and each approved sample to `style/samples/` with its lettering spec beside it. The author judges drawing style and lettering style as one unit. Iterate until it's a yes. **Inconsistency across samples almost always means `medium.txt` is ambiguous** — fix the language (*Registering a pack*, step 5), not the seeds.

Choose the **lettering look** on these same samples: caption and balloon colours and fonts, shown as the story's own sentence in each option. Record it in `style/style.md`.

### Stage 2 — Production reference shots (GATE)

Full character sheets (face close-up; front, mid angle and side, full body) on Seedream (or Nano Banana Pro if the author chose it) with `--draft` into `cast/<name>/<pack>/draft/` for each character in the roster. Contact sheet → show it **together with the latest lettered sample scenes** (a mug set is judged against how the character reads in a scene) → approve. (~$0.16 per character, ~$0.60 on Nano Banana Pro.)

**Promote the approved set.** Once the author approves a complete mug set, promote it into `cast/<name>/<pack>/` without changing lanes. A full-body with a cropped head is a broken reference; rebuild it on the same lane. Fix a single detail with `python3 tools/touch_up.py --story <slug> --char <name> --shot <shot> --instruction "<one detail>"` while preserving the locked lane.

For the Seedream flow above, copy `cast/<name>/<pack>/draft/*.png` → `cast/<name>/<pack>/`. Record the lane and promotion in `style/style.md`. Generation must never bind a `draft/` folder directly.

### Close the lock

Verify every roster character has four production shots in `cast/<name>/<pack>/`.

**Bind the pack for real.** Write `defaults.style_pack: "<pack>"` into `stories/<slug>/briefs.json`. Without it, every later scene line that doesn't happen to name the pack generates unstyled — a locked `style.md` and a linked `styles/<pack>/` bind nothing on their own. Confirm with `python3 tools/generate.py --story <slug> "<a line that does not name the pack>" --dry-run`: the output must name the pack and list style references.

**Say how many faces a panel can now hold, and write the number into `style/style.md`.** The lane's image cap fixes it for the whole book — *faces ≤ cap − location slots − style slots − object slots* — so an uncapped lane gives about four (quality-limited, and needing 3–4 takes at that end), an 8-cap gives three, a 5-cap gives two. Say it as a constraint on the **story**, not on the drawing: scenes with more people than that must be staged across panels, and the storyboard has to know before it writes them. Working through it, and what a cap does to the style pack: `docs/know-how/image-prompting.md`.

**Lock the lane as a production decision.** Record in `style/style.md`: the lane and provider, **the faces-per-panel number it implies**, the evidence (which samples, which comparison board), and the date. **Switching lanes later re-renders the whole book** — two models never agree on a face — so this is a book-level decision, never a per-panel one. A model that wins on one image can still lose a book — identity drift across scenes is what matters, and that only shows in a multi-scene comparison. Once locked, the lane is not switched panel by panel; reopening it is a gate of this command, not a passing choice. Keep the bake-off boards in `style/worksheets/`, and keep the losing model's images out of the story brief: the brief carries the chosen look as concept art, not an argument about models.

Append to `style/style.md`'s lock log: date, lanes tested, samples path. Update `story-state.md` (Style: locked).

Rebuild the Story Tool after each stage (`docs/know-how/story-tool.md`): the style's square turns green when the look is locked and every main character has portraits in it.

**If you do not have a clear approval, do not assume one.** Before panels, say in one line if the look is not locked yet (no character sheet approved in it). Never record "not locked" silently and carry on.

## Cautions worth raising once

- A pack lifted from a recognisable property (a film, a show, a living illustrator's body of work) produces work that reads as that property. Style steering is normal practice, but a book that reads as someone else's show is a weaker signature. Say it plainly once, then respect the decision.
- Inconsistency across samples almost always means `medium.txt` is ambiguous. Fix the language before blaming the model or the seed.

## Hard rules

- Production is a lifecycle stage, not a synonym for Nano Banana or any other model.
- An established or author-approved lane overrides generic model recommendations and is inherited by every reroll.
- A lane switch requires an explicit author gate and a labelled comparison; cost or nominal model strength is not authorization.
- **When scene samples exist, show them beside the mug shots.**
- Sample text goes through the lettering tool, never generation-time text.
- Story-local in and out.
- The author picks the look here and approves it on the first character's sheet; changing the style redraws that sheet.
- A 403 from fal usually means the balance is locked — the author tops up; re-run to fill gaps, never skip.
