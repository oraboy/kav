# Kav tools

Python scripts that do the image, lettering and page work. Run them from the repo root with Python 3.10+ after `pip install -r requirements.txt`. Every tool prints full usage with `--help`.

Paths used below:

- `<repo>`: the repo root (or `$KAV_HOME`)
- `S` = `<repo>/stories/<slug>/`
- `CH` = `S/chapters/<chNN>/`

API keys come from the environment or `<repo>/.env` (see `.env.example`). Every tool that makes an image goes through `tools/lanes/`, which keeps two choices apart: the **lane** (the model) and the **provider** (who runs it, `--provider`, or `KAV_PROVIDER` in `.env`).

**`tools/lanes/models.json` is the registry** — every provider and model with its endpoints, key names, reference cap, how it takes an aspect ratio, rough price, how far it has been tested (`recommended` · `tested` · `untested` · `not-recommended`) and the date that was last checked. The clients read it, so adding or refreshing a model is an edit there plus a bake-off run, not a code change. `python3 tools/check_setup.py` prints the table and flags entries older than 120 days.

Today: `fal` (`seedream` recommended, `nanobanana` tested) · `magnific` (`seedream` tested, 5 refs max, no 4:5) · `higgsfield` (`popcorn`, `soul` — wired up but untested) · `gemini` (`nanobanana` tested).

**The reference budget is the quality limit.** Characters, then the location photo, then objects, then the style pack. On a capped provider, a panel with four subjects leaves the style pack nothing and the look drifts — keep panels to three named subjects (see `/kav-panels panel`). `generate.py` and `panel_batch.py` report this as a `warning` in their output.

Browser renders use Chrome, Chromium or Edge, found automatically or set with `KAV_CHROME`. No tool calls an image API unless it says so below.

## draw_place.py — a place or object from its prompt

`python3 tools/draw_place.py --story <slug> --place <name>` (or `--object <name>`) draws it from the card's **Prompt (from the read)** in the story's look, with no people, saves it as `locations/<name>/<name>-NN.png` (objects: `objects/<name>/…`, alone on a plain ground) and registers it in `briefs.json`. `--prompt` draws from a new description; `--dry-run` shows the prompt.

## pocket_cast.py — a Pocket Kav project's cast and places

`python3 tools/pocket_cast.py --story <slug> --project <id> [--list]` brings a Pocket Kav project's characters (photos as `source-NN.jpg`, look line as the prompt) and places (look line as the prompt; pictures only with `--plates <look>`) into a story. Keeps existing cards unless `--overwrite`. Free; needs internet.

## Story layout the tools read

```
stories/<slug>/
  story.json                 optional: {"title", "lang", "dir"}
  briefs.json                characters, locations, objects, word maps, defaults.style_pack (the
                             story's locked style; without it a line that doesn't name a pack
                             generates unstyled) — tools/examples/briefs.example.json
  scenes.md                  optional extra briefs
  cast/<name>/source*.jpg    seed photos
  cast/<name>/front.png ...  mug shots: front, three-quarter, smile, full-body
  cast/<name>/<pack>/...     mug shots rendered in a style pack
  locations/<loc>/*.jpg      paths listed in briefs.json
  objects/<obj>.png
  playground/                generate.py output
  ledger.jsonl               one row per image request (tools/ledger.py)
  chapters/chNN/panels/      batch-*.json, candidates/, reviews/, lettering specs, lettered pNN-panelK.png
  chapters/chNN/pages/       layout.json, pNN.png, carousel/
  storyboard/chNN.md         first "# heading" = chapter title
  package/                   trailer.json, trailer.html, slides/, cover.png, readers
styles/<pack>/*.png + medium.txt   shared style packs
```

## check_setup.py

One-command health check: Python, Pillow, Chrome, `.env`, each API key (set or not, and whether it came from the shell or `.env`; values are never printed) and the cheapest configured image lane with its rough cost.

```
python3 tools/check_setup.py [--json]
python3 tools/check_setup.py --import <other/.env> [--overwrite]
```

- **`--import`** copies only Kav's key names (and their aliases) from another env file into `<repo>/.env`, reporting names only. Keys already set are kept unless `--overwrite`.

## welcome_panel.py (calls the API)

The setup test image. Generates one cartoon panel (an author and a robot over a notepad in a workshop, no text in the image) on the cheapest configured lane, then letters the robot's welcome balloon through `letter.py`. No story, no references.

```
python3 tools/welcome_panel.py [--lane seedream|nanobanana] [--dry-run]
python3 tools/welcome_panel.py --letter-only
```

- **Output:** `<repo>/setup/` (gitignored): `welcome-panel.png` (raw), `welcome.lettering.json` (balloon spec), `welcome.png` (lettered). Edit the spec and run `--letter-only` to move the balloon without a new generation.

## ledger.py

What a story cost. Every tool that calls an image API appends a row to `S/ledger.jsonl` at request time — model, stage, price, outcome, output path — so rerolls, rejected takes and charged failures are counted, which a file count never does.

```
python3 tools/ledger.py --story <slug> [--detail] [--json]
```

- **Output:** totals by model and by stage, failed requests, rows with no price. The total is a **documented minimum**: what Kav generated for this story through its own tools. A provider dashboard covers the whole account and is not this book's cost.

## generate.py (calls the API)

Makes one image from a plain-English scene line. The tool finds the cast, location, objects and style pack named in the line, using briefs.json, the pack folder names and the word maps.

```
python3 tools/generate.py --story <slug> "<scene line>" [--lane seedream|nanobanana] [--ar 4:5|8:5|12:5|9:16] [--seed N] [--style <pack>|none] [--dry-run]
```

- **Rules:** the line must name at least one character. `--ar` also accepts 16:9, 1:1, 3:4, 4:3, 2:3 and 3:2, and defaults to 9:16. `--dry-run` prints the brief, the reference list and the prompt without calling the API.
- **Output:** `S/playground/<ts>-<lane>-<slug>.png` plus a `.png.json` sidecar with the prompt, seed, refs, cast and location. The result JSON goes to stdout and includes `ok` and `path`. The exit code is 1 on failure.

## build_mugshots.py (calls the API)

Builds a character's reference set.

```
python3 tools/build_mugshots.py --story <slug> --char <name> [--char <name2>] [--seed N] [--shots face,front,three-quarter,side] [--style-pack <pack>] [--lane seedream|nanobanana] [--draft] [--from <image>] [--describe "<text>"] [--force]
```

- **Inputs:** `S/cast/<name>/source*` plus `--from`, and the character's description from briefs.json (or `--describe`).
- **Output:** `S/cast/<name>/<shot>.png`, or `S/cast/<name>/<pack>/<shot>.png` with `--style-pack`.
- **Lane and lifecycle are separate:** the lane defaults to Seedream, but neither model means “draft” or “production.” Pass `--draft` to write an exploratory set to `.../draft/`, which the pipeline never uses. Without it, the approved set is written to the bindable reference folder. The default seed is 7. Existing shots are skipped unless you pass `--force`. Needs FAL_KEY.

## calibrate.py (calls the API)

The Visual Calibration Lock: nine stress-test images, rated on consistency, style, adherence and quality, with the author's ratings on top of Kav's.

```
python3 tools/calibrate.py --story <slug> --generate [--only c4,c7] [--seed N]
python3 tools/calibrate.py --story <slug> --static <out.html>
```

- **Inputs:** `S/style/calibration.json` — a list of `{id, what, line, ar}` chosen to stress the book: one to four characters, every location, day and night, the moods and poses the story actually uses.
- **Output:** `S/style/calibration-state.json` (images, ratings, feedback, superseded takes) plus a self-contained page, published as an Artifact. Ratings save into the artifact's own store, so read them back from there rather than asking the author to copy anything.
- Generates three at a time, drawing any missing location plates serially first so two scenes at one place cannot race. Retries upload failures. `--only` re-runs named scenes and moves what they replace into Previous generations.

## kav_plates.py (library, calls the API)

Location plates: a place drawn once in the book's style, then bound like a mug shot. Per shot, built on demand by the first panel that needs that view and cached at `S/locations/<loc>/plates/<shot>.png`. Shots are declared under the location in briefs.json — `photo`, `words`, `description`, and an optional `camera` for a view the model will not copy. `default_shot` catches a line that names none; `KAV_NO_PLATES` falls back to the raw photographs.

## touch_up.py (calls the API)

Makes a single-detail edit pass on a finished mug shot.

```
python3 tools/touch_up.py --story <slug> --char <name> --shot front --instruction "<one detail to change>" [--pack <pack>] [--seed N]
```

- **Arguments:** `--shot` takes a comma list and defaults to front.
- **Input:** `S/cast/<name>/[<pack>/]<shot>.png`.
- **Output:** `.../touch/<shot>.png`. It is never used automatically: copy it over the original once approved. Needs FAL_KEY.

## panel_batch.py (calls the API)

Generates candidates for a batch of panels in parallel.

```
python3 tools/panel_batch.py <batch.json> [--sheet-only]
```

- **Batch format:** `{story, chapter, lane, n, workers?, only?: [ids], panels: [{id, ar, line, text?, n?, seed?, style?, picked?}]}`. See `examples/batch.example.json`.
- **Output:** `CH/panels/candidates/<id>-<k>.png` and `<id>-<k>.json`, plus the contact sheet `CH/panels/candidates/<batch-stem>_sheet.png`.
- **Selection:** panels with `picked` are skipped. `only` reruns just those ids. Each candidate gets its own seed. `--sheet-only` rebuilds the contact sheet without generating.

## review.py

Opens a local review page where the author picks candidates.

```
python3 tools/review.py <batch.json> [--port 8765] [--host 127.0.0.1] [--no-open] [--title "..."] [--static out.html] [--artifact out.html]
```

- **Page:** shows panels in batch order. Each panel has its candidates, a pick or reroll toggle, an editable text box (pre-filled from the batch `text`) and a notes box. A panel with `picked` shows only that image, marked locked. A wide panel (`ar` wider than 4:5) shows the full image and its centre 4:5 phone crop side by side.
- **Server:** serves images from `CH/panels/candidates/` as 1000px JPEGs. Submit POSTs to `/submit`, which writes `CH/panels/reviews/<batch-stem>.json`:
  `{"batch", "story", "chapter", "submittedAt", "panels": {"<id>": {"pick": "2"|null, "reroll": bool, "comment": str, "text": str}}}`
  The page then shows "Saved — tell your AI 'picks in'". If a review file already exists, it pre-fills the page. Stop the server with Ctrl+C.
- **`--static out.html`:** writes a standalone page instead, with images linked by relative path. Its Submit button shows the JSON to copy.
- **`--artifact out.html`:** writes one self-contained page, images embedded as 1000px JPEGs, for an author whose review surface is `artifact`. Publish it as a Claude artifact, then declare `db` on it once. Submit saves the same JSON to the artifact's store as the document `reviews/<batch-stem>`, and an earlier save pre-fills the page. The agent reads that document back and writes `CH/panels/reviews/<batch-stem>.json`. If the store can't be reached, Submit shows the JSON to copy.

## cell_crop.py

Crops an image to a page-cell shape: 4:5, 8:5 or 12:5.

```
python3 tools/cell_crop.py <image> --cells 1|2|3 [<out.png>] [--dx N] [--dy N] [--in-place]
```

- **Output:** `<out.png>`. Without it, the tool writes `<image-stem>.cells<N>.png` next to the input, or overwrites the input with `--in-place`.
- **Crop:** centred, and `--dx`/`--dy` shift the window. The tool prints the phone safe zone (the x range of the centre 4:5).

## letter.py

Letters a panel: speech, thought and shout balloons, captions and free text. The page is rendered as HTML and screenshotted in headless Chrome.

```
python3 tools/letter.py <spec.json> <out.png> [--phone]
```

- **Spec:** `{story?, panel, size: [w, h], style?: {speech|thought|shout|caption: {fill, stroke, stroke_w, font, color, size, weight, slant}}, fonts?: [css urls], overlays: [...]}`. See `examples/lettering.example.json`. `panel` is relative to `S` when `story` is set, otherwise to the repo; it can also be absolute.
- **Balloon:** `{type:"balloon", kind:"speech"|"thought"|"shout", cx, cy, rx, ry, tail?: [x, y], lang, lines, size?}`. Leave out `tail` for a continuation balloon. The tail stops 12% short of the point it aims at.
- **Caption:** `{type:"caption", y, lang, lines}`. The band spans the full panel width with a 40px margin, the text is 1.5x the theme size, and Hebrew is right-aligned.
- **Text:** `{type:"text", x, y, w, h, lang, lines, color?, weight?, font?:"balloon"}` places free text with no box, for title cards.
- **`--phone`:** on a wide panel, captions fit the centre 4:5 crop. Save that render as `pNN-panelK.phone.png`.
- **Output:** `<out.png>` plus `<out>.html` next to it. Default fonts are Varela Round for balloons and Karantina for captions, loaded from Google Fonts, so the render needs network access.

## assemble.py

Builds classic pages and a phone carousel from lettered panels.

```
python3 tools/assemble.py <layout.json>
```

- **Layout:** `{story, chapter, dir?: "rtl"|"ltr" (default rtl), page_width?: 2400, gutter?: 36, background?: [r,g,b], pages: [{id, rows: [[[panel-id, cells], ...], ...]}]}`. See `examples/layout.example.json`.
- **Input:** `CH/panels/<panel-id>.png`. For the carousel, `<panel-id>.phone.png` is used instead when it exists.
- **Output:** `CH/pages/<page-id>.png` and `CH/pages/carousel/<seq>-<panel-id>.jpg` at 1080x1350. Old carousel JPEGs are deleted first.

## build_readers.py

Builds two self-contained reader pages with images embedded.

```
python3 tools/build_readers.py --story <slug> --chapters chNN [chNN ...] --title "..." --out <dir> [--next "..."] [--next-story-url U] [--next-pages-url U] [--home-url U] [--next-label "Next chapter →"] [--home-label "Home"] [--brand "..."] [--chapter-label "..."] [--end-mark "..."] [--dir rtl|ltr] [--footer "..."] [--page-px 1500] [--slide-px 1080] [--slide-q 82]
```

- **Input:** `CH/pages/pNN.png` and `CH/pages/carousel/*.jpg` for each chapter. Chapter titles come from `S/storyboard/chNN.md`.
- **Output:** `<out>/reader-comic.html` (pages stacked) and `<out>/reader-story.html` (one panel per slide, a divider before each chapter, and an end slide when `--next` or `--next-story-url` is given). `--out` is relative to the repo or absolute.
- **Links:** every link uses `target="_top"`. The home link has a house icon and appears only when `--home-url` is set.
- **Defaults:** `--brand` comes from `story.json` `title`. `--dir` comes from `story.json` `dir`, or from `lang`, falling back to ltr.

## make_pdf.py

The whole book as one PDF, under 19 MB, plus the trailer page with download buttons.

```
python3 tools/make_pdf.py --story <slug> [--chapters ch01 ...] [--max-mb 19] [--no-cover] [--out <pdf>]
```

- **Input:** `CH/pages/pNN.png` for each chapter, and `S/package/trailer.png` as the cover when it exists.
- **Output:** `S/package/<slug>.pdf` and `S/package/download/index.html`; the last line (`publish:`) lists the files to publish with that page and the `downloads` capability it needs. `trailer_card.py` writes the same page.
- **How:** headless Chrome re-encodes each page as JPEG and prints one page per picture; the file is redone smaller up to five times until it fits. Right-to-left books are marked R2L (with pypdf, when installed), never reversed.

## build_trailer.py

Builds the story's trailer deck.

```
python3 tools/build_trailer.py --story <slug> [--statics] [--config <trailer.json>] [--out <html>]
```

- **Config:** `S/package/trailer.json`, `{title, lang?, dir?, portrait_pack?, opener: {image, sub}, sections: [...], labels?, fonts?: {urls, heading, body}}`. See `examples/trailer.example.json`. A newline in `title` becomes a line break. Image paths are relative to `S`.
- **Sections:**
  - `{type:"divider", title, sub?}`
  - `{type:"cast", items: [{char, name, line, image?, pack?}]}`
  - `{type:"also", image, title, sub}`
  - `{type:"chapters", items: [{num, title, image, synopsis, readers?: {story, comic}}]}`
  - `{type:"closer", chapter:"01", title?}`
- **Labels:** defaults are `{story:"Story", comic:"Comic", wip:"In progress", chapter:"Chapter", prev:"Previous", next:"Next"}`.
- **Navigation:** tap zones (right two-thirds forward, left third back), swipe, arrow keys and dots. A chapter slide with no reader links shows the `wip` label.
- **Output:** `S/package/trailer.html`. `--statics` also writes `S/package/slides/slide-NN.png` at 1080x1920, which needs Chrome.

## build_cover.py

Builds the link-preview cover: a round portrait on one half, a scene image on the other.

```
python3 tools/build_cover.py --story <slug> --portrait-char <name> --scene-image <path> [--pack <pack>] [--portrait-side left|right] [--scene-focus 0.42] [--out <png>]
```

- **Portrait:** `S/cast/<name>/[<pack>/]front.png`. Without a pack, the tool takes the first `*/front.png` it finds, then `source*`.
- **Scene image:** a path relative to the cwd, the repo or `S`.
- **Output:** `S/package/cover.png` at 1200x630.

## new_story.py

Sets up a new story's folder in one step: `cast/`, `locations/`, `objects/`, `storyboard/`, `style/moodboard/`, `chapters/`, `package/`, `story.json`, an empty `briefs.json`, and `story-state.md` and `pitch-inbox.md` from `docs/templates.md`. Refuses an existing story; warns when a similar slug exists.

```
python3 tools/new_story.py the-last-bus --title "The Last Bus" --lang en --start "full story"
python3 tools/new_story.py my-dog --playground
```

## build_map.py

Builds the Story Tool: one page with a tab per part of the work: **Story** (summary, fortune curve, I/O, Kav's review: the changes it made, each with its other option) and **Storyboard** (scenes, links, panel splits), both drawn by `story_page.py`; **Style**, **Cast & Places** and **Panels** (a named square per piece; green check when ready, grey with the reason when not; details carry copyable next-step commands); **Production** (readers and the trailer as thumbnails with their links and who can see them, Instagram); and **Notes** (the notes in `pitch-inbox.md`, plus a drop box). Open a tab with `#story`, `#storyboard`, `#style`, `#cast`, `#panels`, `#produce` or `#notes`.

`trailer_card.py --story <slug> --hero <image> --line "<one-liner>" [--size post|story|square]` makes the trailer: one image for posting (1080×1350 by default) with the hero image, the title, the one-liner and a "Made with Kav" footer, rendered by Chrome so right-to-left text is right. Writes `package/trailer.png`.

`status.py <slug> "<line>" --state drawing|done|redo|step|waiting|idle [--panel chNN-sNpM]` says what Kav is doing on the Story Tool's live bar: it appends to `stories/<slug>/status.jsonl` and prints the `db_write` call that shows the line on the open page at once.

```
python3 tools/build_map.py --story <slug | path/to/stories/slug> [--out <html>]
```

- **Output:** `S/package/story-map.html` and `story-map.json`, which lists each piece's reference images, images made by Kav and pages in the order the detail shows them, plus its source file.
- **Styles:** a pack tracked in the Kav repo is marked *built in*; anything else is *custom*.
- `--standalone` writes a complete HTML document, for the Story Tool's own ChatGPT Site or any static host. Artifacts don't need it.
- `--suggest "<text>"` sets the example note on the Notes tab; by default it's read from `S/package/idea-suggestion.txt`.
- Detail images step down in size until the page fits under 14 MB (artifacts cap at 16 MB).
- **Publishing:** as a Claude artifact, with `db` declared once right after the first publish, so the author can pin ideas; pinned ideas sit in the artifact's `drops` collection until filed. Elsewhere the Notes tab is read-only. See `docs/know-how/story-tool.md`.
- **Any story folder:** `--story` also takes a path, so a story in another clone can be mapped without touching it (pair it with `--out`).
- `build_ideas.py` renders the Notes tab on its own, for a standalone Story Tool.

## instagram.py

Posts finished panels to the author's professional Instagram account and reads the results back. Setup, limits and failure modes: `docs/know-how/instagram.md`.

```
python3 tools/instagram.py auth [--refresh]
python3 tools/instagram.py draft --story <slug> (--chapter chNN [--panels id,id] | --post <folder> | --images <paths> --unit <name>)
python3 tools/instagram.py post <plan.json> [--yes] [--host fal]
python3 tools/instagram.py link --story <slug> --unit <name> (--permalink URL | --media-id ID)
python3 tools/instagram.py stats --story <slug> [--comments] [--json]
```

- `draft` only writes prepared JPEGs and a plan. `post` without `--yes` is a dry run; with it, Kav posts one image or a 2–10 image carousel.
- Captions retain story mentions. Per-image `user_tags` tag the relevant account on the image.
- Instagram fetches from a public URL. Kav uses an existing URL or uploads to fal.ai storage when `FAL_KEY` is available.
- Every successful post is recorded at `stories/<slug>/instagram/posts.jsonl`; `stats` reads insights from those records.

## report.py

```
python3 tools/report.py [--names] [--json]
```

How far this install has got, as text the author can send: Kav version, OS and Python, the setup check as ok/missing, and per story which planning blocks are done, piece counts, chapters and images made (from the ledger). No story content, no paths, no keys; story names only with `--names`. Sends nothing. `/kav-start report` wraps it.

## add_candidate.py

```
python3 tools/add_candidate.py <batch.json> <panel-id> <image> [<image> ...] [--source "codex image generation"] [--fit]
```

Brings images made outside Kav's own lanes (the agent's built-in image generator, any other tool) into a batch as takes. Each image becomes the panel's next `candidates/<id>-<k>.png` with a sidecar naming where it came from, a ledger row with provider `agent` and no price, and a rebuilt contact sheet. An image of the wrong shape is added with a warning; `--fit` centre-crops it to the panel's `ar`. One panel per image: it cannot tell a whole page from a panel, so never feed it one. See `docs/know-how/own-image-tool.md`.

## review.py --demo

```
python3 tools/review.py --demo [--static out.html]
```

Opens the review page on `tools/examples/review-demo/`: three panels from the sample story *Last Light*, three ready-made takes each. No story, no keys, no cost; picks are saved to `setup/` and change nothing. `picking.jpg` in the same folder is that page mid-use (two picks, one re-roll with a note, the submit button), for showing in a chat. The page labels takes A, B, C, the same letters the contact sheet burns in, and counts picks and re-rolls beside the submit button. `/kav-start` uses it to show an author how picking works before their first story.

## Support modules (not run directly)

- `kav_env.py`: repo root, story paths, `.env` key loading with friendly missing-key messages, Pillow JPEG helpers.
- `kav_refs.py`: reference assembly (`set_story`, `parse_quick_line`, `build_refs`, `build_prompt`, `char_budget`, `style_budget`, `mugshots`, `portrait_path`).
- `chrome.py`: `find_chrome()` and `screenshot()`. `python3 tools/chrome.py` prints the browser it found.
- `lanes/fal.py`: fal.ai queue client (`run(endpoint, payload, key)`).
- `lanes/gemini.py`: direct Gemini image client (`run(prompt, refs, key, ar)`). Its model comes from `KAV_GEMINI_MODEL`.
