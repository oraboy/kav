# Kav — artifact templates

One template per story artifact. Kav's commands instantiate these under `stories/<slug>/`. Placeholders are in `<angle brackets>`; cut any section that is genuinely not applicable rather than leaving it empty.

---

## story-state.md

One state file per story: where every tab stands, every chapter's progress, and the bookkeeping a new session needs. Read first, written last. (Kav 1.x stories had `kickoff-state.md` and `chapters/chNN/chapter-state.md`; tools still read those, but new stories write this file only.)

```markdown
# <Story name> — Story State
slug: <slug> · start: <full story | outline then chapter 1 | chapter 1 only | playground> · story language: <he/en/...> · panel format: <instagram-master | ...> · updated: <date>

## Progress
*(docs/know-how/progress.md — read first, written last)*
Tab: <Story | Storyboard | Style | Cast & Places | Panels | Production | Cost> · <where inside it, e.g. "Panels · ch02 · picks">
Chapters: <ch01 published · ch02 picks · ch03 storyboard approved · ch04–06 not written yet>
Next gate: <the decision the author owes>

## Tabs
| Tab | Status | Notes / open questions |
|---|---|---|
| Story | empty · reading · reviewed <date> · stale | <n> changes made, <n> undone |
| Storyboard | see Chapters | |
| Style | empty · samples · locked <date> · stale | |
| Cast & Places | <n> of <m> characters ready · <n> places | |
| Panels | see Chapters | |
| Production | <brief published · trailer · readers ch01–02> | |

## Chapters
| Ch | Storyboard | Cold read · scenes | Panels | Lettering | Cold read · pages | Pages + readers | Run with it | Stale — why |
|---|---|---|---|---|---|---|---|---|
| 01 | draft · approved <date> · stale | not run · <n> issues · clean | <n>/<m> picked | | | | no · yes <date> | |

### ch01 · batches
| Batch | Scenes | Review status |
|---|---|---|

### ch01 · approvals
*A silent yes is still a yes. This is only so a later cold read knows where to look first.*
| Gate | Approved | How | Defaults that rode along |
|---|---|---|---|
| <storyboard / options / picks> | <date> | considered · **on inertia** (no comment) | <what was chosen because it was the obvious option> |

## Publishing
- WIP surface: <ChatGPT Sites | Claude artifact | static host | none yet>
- URL: <...> · Access: <owner-only | shared | public> · Deployed: <version/date>
- Included chapters: <ch01–chNN> · Package: `stories/<slug>/site/dist/`
- Stale when a reader, the brief, a chapter title, chapter art or a nav link changes

## Links
- Story Tool: <URL — opened at the first piece, same link for the life of the story>
- Book brief: <URL>
- Trailer deck: <path or URL>
- Readers: <per chapter: `ch01 classic <url>` / `ch01 carousel <url>`>

## Consent
- <date> · personal photos supplied for <characters>, for this story, generated through <provider>. Re-ask only on a scope change: publishing outside the story, a new provider, reuse in another story.

## Open questions
- <question — who owes the answer>

## Change log
- <date> · <what changed> · <what it made stale, if anything>

## Process learnings
*What this story taught us about working in Kav — not story canon. Candidates for the repo's commands and docs.*
- <date> · <what went wrong or worked> · <the rule it suggests>
```

---

## source-story.md

The author's text, exactly as given: pasted, uploaded or typed. **Kav never changes it.** Kav's edits go into its own read-out (the intention and obstacle, the curve, the storyboard's captions, links and scenes), never into this file; the Storyboard tab shows it folded at the bottom as "The original story". Only the author changes it, by writing a new version. A story pasted whole is saved as given. An outline and chapters that arrive later are appended as the author gives them, each under a heading (`## Outline`, `## Chapter 1`, …). A "write me a story" draft is saved here too, marked `*Drafted by Kav from the author's lines on <date>; edited by the author.*`

---

## cast/<name>.md — a character

One template for every character, main or background. The summary is for the author: who this person is in the story, in a line or two. Kav does not model a personality to drive the plot; the story already says who they are. Old files with DNA sections (Desires, Shadows and so on) are ignored, not migrated.

```markdown
# <NAME>
*Status: <draft | locked> <date>.*

**Who they are:** <1–2 lines, in the story's language: who this person is in the story. The author's own words where they gave them, verbatim>
**Role:** <main | recurring | background>
**Prompt (from the read):** <English, 1–2 sentences on what the eye sees, written by Kav from the story; used for the first round when there is no photo>
**Look (ref canon):** <1–2 sentences on what the images show> · reference set: `cast/<name>/` <or: images still to come — needed before Panels>
**Hard traits:** <the few things that carry identity and must never drift — eye colour, a scar, an ear shape, **apparent age in years**. Mirrored in briefs.json, and fixed across the whole approved set when one changes. At least one must survive a costume change: a signature garment is not an identity>
**Named on the page as:** <what the reader will call them — a name, or a role like "Mom" — and the scene that first says it>
**Wardrobe:** <what they wear by default, in the words a panel line will use> · per-chapter overrides: `| ch | what changed | why |`
**References:** active `cast/<name>/source*` · excluded `cast/<name>/_excluded/<file>` — <why it was parked> · <target age when a reference is from another age>
**Where they appear:** <background characters only: a standing instruction for panels — where they turn up and how often>
```

---

## locations/<name>.md

Same `<name>` as the photo folder `locations/<name>/` and the `briefs.json` entry — one place, one name.

```markdown
# <Location name>
**Prompt (from the read):** <English; what the place looks like, no people in it>
**What it is:** · **Whose turf:** <every location has an owner; power tilts toward them there>
**Dramatic affordances:** <what scenes it stages well — chance encounter / private confession / public collision / the defining event>
**Visual notes:** <light, texture, best time of day; generation guidance>
**Reference images:** `locations/<name>/...` <must include every surface panels will need — ceiling, floor, door>
**History:** <what has happened here in the story; append as chapters are written>
```

---

## objects/<name>.md

```markdown
# <Object name>
**What it is:** <one line>
**Why it's an object, not scenery:** <must stay identical / carries lettering or design>
**Binds on:** <object_words triggers>
**Used in:** <panels>
```

---

## story.md (the Story tab)

Everything Kav writes here is in the **story's language** (a Hebrew story gets Hebrew intention, obstacle, beats, review lines), except the field labels.

```markdown
# <Story name> (<slug>)
**Start:** <full story | outline then chapter 1 | chapter 1 only> · **Language:** <he | en | …> · **Drafted by:** <the author | Kav, from the author's lines (side door)>
**Status:** <reading | reviewed <date>>
**Interim:** <only when the story is not all written yet (chapter 1 only, or an outline): one line in the story's language, e.g. "So far we only have chapter 1, so the full scope of the story isn't known. Take this as an interim read.">

## Story
**Protagonist:** <the name, as the story spells it>
**Intention:** <one back-cover sentence: the protagonist, the want underneath, why it matters to them and what is lost if they fail, taken from the author's text>
**Obstacle:** <"The obstacle is: …" (Hebrew: "המכשול הוא: …"), what blocks it and how as the story opens, ≤20 words; never the ending's lesson>
**Declared unknowns:** <optional: what the reader is deliberately never told>

## Curve
**Shape:** <Man in a Hole | Boy Meets Girl | Cinderella | From Bad to Worse | none> — <one sentence: "Down: …. Up: …." or what is missing>
**Bigger curve:** <optional: none · this story is the fall of a larger Man in a Hole · don't know yet>

| Point | Fortune | Beat |
|---|---|---|
| S1 | <0–100> | <≤8 words: what happens to the protagonist's fortune here> |

(A story with one chapter, or only chapter 1 so far, plots its **scenes** (S1, S2, …). A story with several chapters plots one point per **chapter** (ch01, ch02, …).)

## Chapters
| Ch | Title | In a line | Written by the author? |
|---|---|---|---|
| 01 | <title> | <one line> | yes · outline only · not yet |

## Kav review
### Checks
- ✓ io: <a check that passes, in one line: "The protagonist's intention and obstacle are clear and dramatic">
- ✓ flow: <"Good scene flow: scenes follow with therefore or but">
- ✓ moment: <"Each scene is one moment one picture can show">
- ✓ captions: <"The captions alone tell the story">
- ✓ curve: <"The curve follows Man in a Hole">
(The key before the colon stays in English; the page drops it and adds the video behind io, flow and curve. Leave out a check that fails: it goes under Notes.)

### Edits I made
#### R001 · <ch01 · S3 | story> · <what I changed, in one line>   `[applied: A | applied: B | edited | undone] <date>`
<why, one sentence>
- **Fix A:** <the change that was made>
- **Fix B:** <the other way, shown only on request>

### Notes
- <a warning Kav did not fix, one line, with where it is>
```

Every finding lives here, the story's and every chapter's (the storyboard's own cold read included), so the author reads one review in one place.

---

## storyboard/chNN.md (the chapter's storyboard)

In the story's language, except the field labels.

```markdown
# Ch <NN> — <title>
**Status:** <draft | approved <date> | stale> · **Run with it:** <no | yes <date>>
**Intention:** <the protagonist's want in this chapter; for a one-chapter story, the story's own>
**Obstacle:** <"The obstacle is: …", what blocks it in this chapter>

## Scenes

### S1 · <short title>
**Caption:** <the narrator line lettered on the scene, 1–2 short sentences; read in order, the captions alone tell the story. Quote a character's key line word for word from the author's text>
**Thought:** <optional: the protagonist's thought or realisation, a full sentence on its own line ("והוא חושב ש…")>
**What we see:** <the instant one picture shows: place, who is there, what each does, expression>
**Panels:** 1

### S2 · <short title>
**Link:** <therefore | but | then | cut>
**Hinge:** <therefore/but only: the exact words of S1's caption this follows from or goes against>
**Caption:** …
**What we see:** <the instant>
**Panels:** 1
**Added:** <only for a scene not in the author's text: the gap it closes>

## Guns
| Planted here | Pays off (ch) | · | Paid off here | Planted (ch) |
|---|---|---|---|---|
```

---

## reader-ledger.md

What the reader has actually been told, and where. Seeded right after the story review (every name and pre-story fact the story leans on, all rows OPEN), filled chapter by chapter, checked by every cold read. Rules: `docs/know-how/cold-read.md`.

**OPEN is a neutral state, not a defect.** The ledger is a composition tool: one table showing what the reader is carrying unresolved. A book with no OPEN rows has no questions in it. Only a cold read can say whether a given gap is pulling the reader forward or pushing them out.

```markdown
# <Story name> — Reader Ledger
*What a reader knows from the panels alone. The brief is not payment; the blurb is not payment.*
*OPEN means the reader is carrying this unresolved. That is often the point.*
updated: <date>

| Fact | Teased | Paid | Gap | How it's paid |
|---|---|---|---|---|
| <who a named character is> | <chNN sKpN> | <chNN sKpN> | same scene / same chapter / <N> chapters / **OPEN** | <the panel that does it> |
| <a pre-story event the plot needs> | | | **OPEN** | |
| <a rule of the world> | | | | |
| <a relationship a beat leans on> | | | | |

## Open questions register
*What the reader is ASKING, as opposed to what they have been told. Carried chapter to chapter — the age of a question is half of what it means. Rungs and the duration rule: `docs/know-how/cold-read.md` §3.*

| The question, in a reader's words | Opened | Rung | Readers | Thought back? | Age | Status |
|---|---|---|---|---|---|---|
| <"why did he say that?"> | chNN pNN | 1 with protagonist · 2 world · 3 protagonist · 4 page | both / one | no · looking for · recognising | <n> ch | open · closed chNN · declared |

- **Rung 4** — fix, no discussion.
- **Rung 3** — raise every time it is still open, and every chapter it stays open.
- **Rungs 1–2** — leave alone. Raise once at three chapters open, as a composition question, not a bug.
- **Looking for** in *Thought back?* promotes the question to rung 4 behaviour whatever it is about. **Recognising** is a payoff landing — leave it.
- Only **both**-reader rows are bugs. One-reader rows are for the author to weigh.

## Deliberate withholds
*Gaps the author has decided to keep, plus gaps a cold reader carried forward without turning back. Not bugs; cold reads stop reporting them. A rung-3 withhold must also be in `story.md` **Declared unknowns** — otherwise it gets raised every read, however obviously intentional it seems.*
- <fact> — withheld until <chNN | Part 2 | never>, decided <date>
```

---

## style/style.md

```markdown
# <Story name> — Visual Style
**The look:** <one line>
**Register decision:** <photo-real | painted | ink noir | ...>
**Pack:** `styles/<pack>/` · **medium.txt:** "<the line>"
**References / moodboard:** `style/moodboard/` <one line each on what to take from it>
**Palette & composition rules:** <tool-agnostic>
**Backend block:** <explore lane, publish lane, aspect ratios per panel shape>
**Lettering theme:** <caption fill/colour/font · balloon fill/colour/font · shout burst>

## Per-chapter impositions
| Ch | Imposition | Why |
|---|---|---|

## Lock log
- <date> · pack baked · lanes tested · samples in `style/samples/`
```

---

## package/brief.md

Human-readable, written for readers; the author is the author. The story in a page: theme, feel line, the cast and what each wants, the key events (gestured at, not spoiled), the look. Assembled last, from locked artifacts only. `package/` also holds the concept visuals, a storyboard index and `trailer.json`.

---

## pitch-inbox.md

```markdown
# <Story name> — Pitch Inbox
Notes on anything — scenes, visuals, objects, what-ifs — not yet agreed. Shown on the Story Tool's Notes tab, read at every step, raised when they fit. Remove one with `/kav-note remove N00N`.

- **<id> · <type>** (<date>): <note> `[not-yet-agreed]`
```
