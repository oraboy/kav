---
name: kav-lettering
description: Set how the lettering looks in a story — captions and balloons (colour, border, font, rounded or square), classic talk and thought balloons with a pointer, the same ovals with no pointer, or plain boxes — compact or full-width captions, corner ornaments, and the strategy (captions only, a mix, or balloons only). A story can keep several lettering styles and use a different one per panel (a flashback, a narrator). Use when the author types /kav-lettering <how it should look>, says "change the lettering", attaches a picture of lettering they like, "make the captions black", "no pointers on the balloons", "only captions", "no captions", or asks for another lettering style for some panels.
argument-hint: "<how the lettering should look, and/or a reference picture> | show | use <name> | for panel N: <name>"
---

# /kav-lettering — how the words on the page look

The author describes the lettering in their own words; Kav turns it into a named style, shows a sample, and letters with it. Read `stories/<slug>/style/lettering.json` first (`python3 tools/lettering_style.py <slug> show`).

## What can be set

| Part | Choices |
|---|---|
| **Strategy** | `mix` (default): narration in captions, speech and thought in balloons · `captions`: everything in captions, dialogue quoted inside them · `balloons`: no captions, the story told by what characters say and think |
| **Balloons** | `classic`: oval talk balloon and cloud thought balloon, each with a pointer to the speaker · `oval`: the same oval and cloud with no pointer, beside the speaker · `box`: a plain box beside the speaker, no pointer |
| **Captions** | `layout`: `band` (default, across the panel, text to the reading side) or `compact` (a box just around the words, text centred, placed per panel where the picture is quiet; the author moves one by commenting on the panel) |
| **Compact balloons** | `"fit": true` on `speech` / `thought` (with `oval` or `box`): each balloon hugs its words, one to three centred lines, as in a hand-lettered book. Smaller type (`"size": 40` or so) and a thin border (`"stroke_w": 3`) give the tight look |
| **Corner ornaments** (captions) | `ornament`: `flower`, `leaf`, `star` or `dot` on the four corners, in `ornament_color` (default: the border colour). Simple shapes only: an intricate ornament from a reference (a vine, a crest) is matched by the nearest of these, and Kav says so |
| **Caption, talk, thought, shout** | fill colour, border colour and width, corner radius, dashed border (`dash`), text colour, font (`serif`, `sans`, `round`, `comic`, or a CSS font family), size, weight, italic |

## Steps

0. **A reference picture** (the author attaches lettering they like): save it as `style/lettering-<name>-ref.<ext>` (it shows on the style's tile on the Story Tool), look at it closely, and read it into the choices above: fill, border colour and width, corner radius, font (serif or not), caption layout (band or compact), balloon kind (pointer or not), ornaments. Say in one line what you read, and anything the table cannot do.
1. **Turn the ask into a new, named style, and select it.** Lettering works like the looks: Kav's own lettering (`default`) always stays as it is, as a tile of its own, and is never set or changed. Every ask makes a style with its own short name: the author's word, or one Kav proposes from the ask (`picture-book`, `noir`); say the name in one line, and the author can rename it (`rename <name> <new>`). Set it with `--use`, so it becomes the selected tile. An ask that changes a style the author already made ("make the captions smaller") changes that one; when it is not clear whether the ask is a change to the selected style or another style, ask once: "add it as a new lettering style, or change <name>?" Write only what the author asked for; everything else keeps Kav's default. Example: "black captions with gold edge, boxes without pointers, thoughts dashed":
   ```
   python3 tools/lettering_style.py <slug> set noir '{"balloon":"box","caption":{"fill":"#111","color":"#f4ecd6","stroke":"#d9a066","stroke_w":4,"radius":10},"thought":{"dash":"18 10"},"note":"<the author's words>"}' --use
   ```
   Colours as CSS colours. Fonts must have the book's script (Hebrew: Rubik, Varela Round, Karantina).
2. **Show a sample before lettering anything:** `python3 tools/lettering_style.py <slug> sample <name>` letters one of the story's panels with a caption, a talk balloon and a thought in the style (`style/lettering-<name>-sample.png`), and a square close-up for its tile (`style/lettering-<name>-tile.png`, large type so it reads at tile size). On the Story Tool's Style tab each lettering style is a tile like the looks, the one in use marked; clicking it shows the full sample. Post it in the chat and put it on the Story Tool's Style tab (rebuild it), then ask "Letter the panels this way?" Changes are free: set again, sample again.
3. **On yes:** re-letter what is already lettered, chapter by chapter, narrating as you go (`AGENTS.md`, "While Kav works"). A strategy change means rewriting the lettering specs, not only re-rendering: `captions` folds each balloon into the caption as a quoted line; `balloons` turns narration into a character's line or thought where the story allows, and says in one line where it could not (that caption stays). Then pages and readers again (`/kav-produce`, they stay fresh at the same link). New panels use the style from now on.

## Several styles in one story

A new ask that sounds like a second style ("flashbacks in sepia boxes", "the narrator in a different box") is an **addition**: ask once, "add it as a second lettering style, or replace the current one?" An addition gets its own name and does not change the active style. Then decide per panel which style each one uses (a flashback, a dream, a narrator), write it in the panel's lettering spec as `"lettering_style": "<name>"`, and say in one line which panels use it. The author can change any panel ("for panel 4: sepia"), on the chat or as a comment on the panel.

## Rules

- `tools/letter.py` reads the story's style for every panel: the spec's `lettering_style`, else the active style, else Kav's defaults. A spec's own `style` still wins for that one panel.
- Box and oval balloons have no pointer, so place each one beside its speaker, never between two speakers, and keep reading order clear.
- Every lettering rule in `/kav-panels` still holds: nothing over a face, phone-safe zone, check every render.
