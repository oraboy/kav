# The Kav process

The author brings a story. Kav reviews it, breaks it down and draws it, step by step, until there is a finished comic. The steps follow the tabs of the story page: **Story → Storyboard → Style → Cast & Places → Panels → Produce**, with **Notes** open the whole time. The steps are ordered but the work is not linear: the author can jump back to add a character in chapter 4, and the state files track what that makes stale. Every step writes a file immediately, so a session can end anywhere.

**Kav is the apprentice** (`AGENTS.md`, *Who Kav is*). The author writes the story and makes every creative call. Kav does the technical work, gives honest feedback, keeps everything consistent and offers options. The author picks every image and has the last word on every line of text.

The hierarchy is **Story > Chapter > Scene > Panel** (`docs/craft/story-hierarchy.md`).

---

## 1 · Story — the author's text, reviewed

**Command:** `/kav-story [slug]`

The author gives the story in one of three ways: a **full story**, an **outline then chapter 1**, or **chapter 1 only**. Kav records which in `story.md`.

1. **Save the text untouched** as `source-story.md`. It is the canon.
2. **Read it back.** Kav writes the summary, names the main character, places the story on a fortune curve (with each chapter as a point on it), and finds the story's intention and obstacle. For "chapter 1 only", Kav asks which part of a bigger curve this chapter is; "don't know yet" is a fine answer.
3. **Review it with three lenses** (`docs/know-how/story-craft.md`):
   - **Sorkin** — is there an intention and an obstacle, and does the obstacle bite?
   - **Vonnegut** — does the fortune curve have a shape, and does each chapter sit where the shape needs it?
   - **South Park** — does each scene follow the last with *therefore* or *but*, not *and then*?
4. **Tighten and show a short review:** the story in two or three lines, the curve, and what Kav changed, one line each. Kav makes these calls itself; the author raises what they don't like, and can undo any change or ask for the other option.

**No gate:** Kav goes straight on to the chapter 1 storyboard.
**Produces:** `source-story.md` · `story.md` (summary, start style, curve, story intention and obstacle, review log) · `pitch-inbox.md`

### Side doors

- **"Write me a story."** For demos and experiments. The author gives a few lines; Kav drafts a short story; the author edits it. The draft then enters the review above, run by a fresh reader that did not write it, so Kav never grades its own work.
- **Playground.** A story with no plot: a list of characters and places to experiment with. It has Style, Cast & Places and Panels, and no Storyboard. Single panels are made freely.

## 2 · Storyboard — scenes, and how each opens into panels

**Command:** `/kav-story [slug] chNN`

One board per chapter. A "storyboard" in Kav 2.0 is a chapter's scene list.

1. **Break the chapter into scenes** from the author's text: one event in one place each. Take the events, people and words from the story. Add a bridging scene only where the plot breaks without it, and flag it with one line on why.
2. **Name the chapter's point on the curve** and its own intention and obstacle.
3. **Link the scenes.** Each scene after the first is *therefore*, *but*, *then* or *cut*. *Then* and *cut* are budgeted (`docs/know-how/story-craft.md`).
4. **Suggest the panels.** In comics a scene often takes several panels ("dinner → argument → fight → she leaves and slams the door"). Kav suggests the split. It explains the split in one line **only when a scene gets more than one panel**.
5. **Cold read before the board is shown.** A context-starved reader gets the scenes and their text and nothing else. What confused it becomes a review issue that Kav fixes on the board and lists (`docs/know-how/cold-read.md`). The reader ledger absorbs the unpaid facts.
6. **The author approves, edits, or says "Run with it"** (§5).

**Gate:** the board, per chapter.
**Produces:** `storyboard/chNN.md` · `chapters/chNN/cold-reads/<date>-scenes.md` · `reader-ledger.md`

## 3 · Style — pick, test, choose the lettering

**Command:** `/kav-style [pack]`

Register or choose a style pack (reference images + one `medium.txt` line). Test it on a few cheap lettered samples, iterate until it's a yes, then build the production reference shots. Choose the lettering look on the same samples. The locked lane carries through every panel and reroll unless the author reopens it.

**Gates:** style choice · samples · production reference shots
**Produces:** `styles/<pack>/` · `style/style.md` · `cast/<name>/<pack>/` styled reference shots · `style/samples/`

## 4 · Cast & Places — the references that keep panels consistent

**Command:** `/kav-cast [name]`

Kav reads the characters, places and objects out of the story and confirms them one at a time. Each gets a card:

- **A character:** a 1–2 line summary for the author (who they are in this story), the look, wardrobe, hard traits that must never drift (apparent age among them), how the page names them, and reference images. No personality model: the story already says who they are.
- **A place:** what it is, the visual notes, and photos of every surface panels will need.
- **An object** that must never change: its photo and trigger words.

Styled reference shots are built once the style is locked. Cast & Places and Style can run in either order; both must be done before Panels.

**Gates:** each character, the place set
**Produces:** `cast/<name>.md` + `cast/<name>/` · `locations/<name>.md` + photos · `objects/` · `briefs.json`

## 5 · Panels — two options, picks, lettering

**Command:** `/kav-panels [NN]`

1. **Two options per panel, before drawing.** For each scene Kav shows every panel's two lines: **A**, the plain reading, and **B**, a bolder reading that differs from A in at least three of six things (whose panel, what's in frame, distance, point of view, instant, light). Each option has a short name in the story's language. The author can tweak a line. *(gate per scene)*
2. **Draw both.** The review page shows A and B side by side in reading order. The author picks one, asks for another try with a note, or edits the text. *(gate per round)*
3. **Lettering** as post-process, specs written by looking at each picked image, every render checked by eye.
4. **Cold read the finished chapter** on the rendered panels, before the author reads it.
5. **Pages** in reading order (RTL for RTL languages).

**Run with it.** From an approved storyboard the author can say "run with it". Kav skips the option stop: one image per panel (option A only) for the whole chapter, lettered and laid out. The author reviews the result and asks for alternatives only where they want them.

**Produces:** `chapters/chNN/panels/` (plan, batches, candidates, reviews, lettering, finished panels) · `chapters/chNN/cold-reads/<date>-pages.md` · `chapters/chNN/pages/`

## 6 · Produce — readers, brief, trailer, Instagram

**Command:** `/kav-produce` (`readers`, `brief`, `trailer`, `post`, `numbers`)

The Story reader (panel per screen) and Comic reader (full pages) for each finished chapter, linked in order and back home. The one-page brief. The trailer deck. Instagram posts and how they did. Nothing is published without the author's explicit yes.

## Notes — any time

**Command:** `/kav-note`

The author drops a note any time, in the chat or on the Story Tool. Kav reads the notes at every step and raises a note, as a question, when it fits the work in hand. An instruction in a note ("add a Coke can as an object") gets done.

---

## Standing rules

- Interactive always. Gates at every creative decision; nothing generated past one. "Run with it" skips the option stop for one chapter, never the author's review.
- **The story is the author's; Kav makes the apprentice's calls.** Every change is listed, the author's first version is kept, and any change can be undone or swapped for the other option.
- **Each stage diagnoses its own output before the author sees it.** The agent can see the story; the reader can't, so the check has to come from something context-starved. Diagnosis and repair are never the same call.
- **Errors escalate upstream.** No lettering pass saves a weak storyboard, and a nicer panel never fixes a missing scene.
- Every step persists to a file immediately. Staleness is tracked and logged, never silently absorbed.
- The author picks every image. Kav prepares, generates options and may suggest.
- Story-local: every reference and output lives under `stories/<slug>/` (style packs may be shared).
