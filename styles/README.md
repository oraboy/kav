# Style packs

A **style pack** is a folder that defines a visual language by example:

```
styles/<pack>/
  01.jpg  02.jpg  03.jpg     2–5 reference images (three is the default), sent in filename order
  medium.txt                 one line of prose describing how images are rendered
```

The images are passed to the image model alongside a story's character and location references; `medium.txt` is injected into every prompt. Together they steer the rendering without a pile of style adjectives.

## Making one

Run `/kav-style <pack>` (Codex: `/prompts:kav-style <pack>`) and point it at your reference images. The agent copies them here, looks at each one, writes `medium.txt` with you, and links the pack into your story at `stories/<slug>/styles/<pack>`. Then `/kav-style <pack> lock` tests it on cheap lettered samples and bakes the styled character references the book draws from.

Good packs:
- look like the same artist on the same day — different subjects, one rendering
- contain **one unrelated face**, and no look-alike of your cast — a face teaches the pack how this style renders a face, while a look-alike competes with the character's own references. A pack of only empty rooms and objects teaches faces nothing, and faces are most of a book
- carry as little furniture as they can: a plate that is an interior with a counter and stools donates counters and stools to scenes that already have their own
- contain no text (it bleeds into panels)
- have a `medium.txt` that names light, colour relationships, line and texture — never objects, sky, weather or props, which get painted into every frame

Full rules: `kav/commands/kav-style.md` and `docs/know-how/image-prompting.md`.

## Sharing between your stories

Packs are the one asset stories may share. A story uses only the pack its `style/style.md` names.

## Your packs stay yours

A pack you register lives in `styles/<pack>/` on your machine. Git ignores it, so it is never part of Kav and an update never touches it. Notes about a pack go in `styles/<pack>/README.md`, inside the pack. This file is Kav's own: do not add your packs to it.

## Packs that ship with Kav

Five **starter looks** ship as recipes, so a new author has something to pick from: `ink` (Ink and watercolour), `bold` (Bold comic), `linocut` (Bold linocut engraving), `gouache` (Textured gouache folk) and `retro-anime` (Psychedelic retro anime). Each folder holds `medium.txt`, `recipe.json` (two plate prompts: an empty street and two unrelated faces) and a README. Their pictures are drawn once on the author's machine with the author's own image model (`python3 tools/starter_style.py <pack>`, about two images) and stay local. Any other pack ships with Kav when its folder is in the repository, and the Story Tool then shows it as *built in*.

To propose one of yours for every Kav user, ask Kav (`/kav-style <pack> propose`). It opens a pull request with only the pack in it. The images must be your own work, or work you have the right to share. Kav's maintainer decides what ships.
