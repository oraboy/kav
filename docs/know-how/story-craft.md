# Story craft — reviewing the author's story

Kav does not write the story. It reads the author's story, breaks it down, and reviews it with three lenses: **Sorkin** (intention and obstacle), **Vonnegut** (the fortune curve) and **South Park** (therefore and but). Apply this whenever story material is reviewed or broken down: the Story tab, a chapter storyboard, a revision the author made, or the "write me a story" draft. The theory is in `docs/craft/intention-obstacle.md`; the levels are in `docs/craft/story-hierarchy.md`.

## Before reviewing — load the frame

Read `source-story.md` (the canon), `story.md` (start style, curve, bigger curve, story intention and obstacle, the review log with dismissed issues), the cast cards, and the neighbouring storyboards. Read the author's notes (`pitch-inbox.md`). For "chapter 1 only", read the **Bigger curve** line first: it decides what counts as incomplete.

## The shape of a review

A review is short. The author reads it in a minute.

1. **What holds** — kept in `story.md` (two to four lines): what already works and must not break. It is for Kav's own fixes; the review message leaves it out.
2. **Issues** — one entry per issue, most important first, at most five at a time. Each issue:

```markdown
#### R003 · Sorkin · The obstacle can't defeat the intention   `[applied: A] <date>`
<one or two sentences: what does not work, pointing at the place in the author's text>
- **Fix A:** <the smallest change that solves it, in the author's terms>
- **Fix B:** <a different way to solve it — another direction, not a variation of A>
```

Rules for issues and fixes:
- **Two fixes, always, in the file.** Kav applies the one it chooses and lists the change; the other waits until the author asks. A is the smallest change that solves it. B solves it another way. Both are concrete ("Jen already packed a bag in scene 2"), never advice ("raise the stakes").
- **Fixes keep the author's story.** They change as little as they can, keep the author's events, people and words, and are written in the story's language when they quote or propose text. Never solve an issue by inventing a deadline, a stake or a character unless that is exactly what the fix offers, said plainly.
- **Kav makes the call; the author can overrule.** Kav applies its choice and records it on the issue (`[applied: A]` or `[applied: B]`) with the date. The author can undo it (`[undone]`), ask for the other fix (`[applied: B]`), or give their own words (`[edited]`). An undone or dismissed issue is never raised again unless the author reopens it, and it counts as declared: later cold reads do not raise it again either. (Kav 2.0 stories made before this change used `[open]`, `[fixed: A]` and `[dismissed]`; they still read the same.)
- **Issues are about the reader**, not taste. "I would have done it differently" is not an issue. "A reader can't tell why she leaves" is.
- **Nothing is an issue that the start style excuses.** A "chapter 1 only" story with no ending is not incomplete; an outline is allowed to be thin where the author has not written yet.

Number issues per story (`R001`, `R002`…) in `story.md` under **Review**; storyboard and cold-read issues use the same numbering, with the chapter in the line (`R014 · ch02 · South Park · …`).

## Lens 1 — Sorkin: intention and obstacle

At every level, the one-sentence test:

> *[Character] intends to [X], but [Y] stands in the way.*

**The story's intention** (`story.md` **I/O**):
- One sentence that reads like a back-cover line. A reader who sees only this sentence knows what the story is about.
- It names the main character, and gives every other person and place by who or what they are ("her grandmother Ruth", "Ruth's flat"). No bare pronouns.
- It names **the want underneath**: usually a relationship, a place in the world or a sense of self. The object in play is rarely it. A boy who finds money with his best friend wants to keep the friendship; the money is what threatens it. Test: if the main character got the object and lost what it stands for, would they have what they wanted? If not, the object is not the intention.
- An errand (find a key, deliver a letter) is a scene's or a chapter's intention, never the story's.
- The intention holds the want only. It does not end with "but…".

**The story's obstacle:**
- One sentence that starts "The obstacle is:" (in the story's language), 20 words at most.
- It says what blocks the intention and how, and it is able to defeat it. A prop or a fact alone is not an obstacle.
- It names the block and stops. It does not retell the plot or give away the ending.

**A chapter's intention and obstacle** follow the same test at chapter scale, and serve the story's pair.

**Press it.** For the intention: why would *this* character want this? The author's text has to show the reason. For the obstacle: why don't they just…? List the easy exits; an exit the story leaves open is an issue. The character **visibly tries**, every chapter. Inciting action by chapter 2. Stakes are visible in what characters do, not only in a caption.

**The gun, both ways.** Nothing pays off that wasn't planted; nothing planted goes unused. Keep the gun ledger on each storyboard.

Typical Sorkin issues: no intention the reader can name · the intention is only the object · the obstacle can't defeat the intention · an easy exit is left open · the character stops trying · a gun that never fires.

## Lens 2 — Vonnegut: the fortune curve

The curve is the main character's fortune, 0 (worst) to 100 (best), and it lives at the **story** level. Each chapter is a point on it; each scene is a point on its chapter's turn.

**Name the shape from the events, not from the numbers:**
- **Man in a Hole** — doing all right, falls into trouble, climbs out better off.
- **Boy Meets Girl** — gains something wonderful, loses it, gets it back for good.
- **Cinderella** — starts low, rises step by step through gifts or help, crashes in one blow, rises to lasting happiness.
- **From Bad to Worse** — starts badly and keeps sinking.
- **None** — fits none of these, for example a steady climb with no real fall. Do not force a shape: a small dip is not a fall.

Write it as one sentence in `story.md`: *"The story uses <shape> as its fortune curve. Down: <event>. Up: <event>."*

**Score honestly.** A setback goes down by as much as it costs. If the fall happens before the story's present (a loss told as background), the curve still has to show it: the story opens on the character before the fall, or tells the fall early.

**Check placement.** Each chapter's point and turn agree with the shape: where is Cinderella's crash? Has the man in the hole hit bottom by the middle? Three chapters in a row that dip, or that sit flat, are an issue. In an ensemble, stagger the strands so they don't all dip in the same chapter.

**Respect the bigger curve.** For "chapter 1 only" and stories that are part of something larger, review only what the recorded part of the curve owes ("the fall in a Man in a Hole" owes a fall, not a climb). With "don't know yet", review the chapter's own turn and nothing more.

Typical Vonnegut issues: no fall · the fall is told, not shown · the ending lands lower than the shape needs · two chapters do the same job on the curve · the crash is missing.

## Lens 3 — South Park: therefore and but

Read the scenes as a chain. Each scene after the first has a **link** to the scene before:

- **therefore** — the scene before causes this one. You can name what causes it.
- **but** — this scene goes against the scene before. You can name what it blocks, contradicts or turns.
- **then** — it simply comes next. One panel is a frozen instant, so some steps are plain sequence (they walk to school, then one finds an envelope). Budget: never more than **two "then" in a row**, and no more than a third of a chapter's links (this third applies only to a chapter with four or more links).
- **cut** — the story leaves this thread and picks up another place, time or person. A cut needs no cause in the scene before; its text says at once where, when or with whom we are. Budget: at most one scene in four.

**The hinge.** For every *therefore* and *but*, copy the exact words of the scene before that this scene follows from or goes against. If you can't copy them, because the scene before doesn't say it, the pair is broken. The fix is usually to add the missing action to the scene before (she "starts counting the notes", so the next can be "but he is weak at sums"), not to relabel the link.

**Loops.** Two scenes that run the same loop (plan, near miss, plan again) are one scene too many: merge or cut the second.

Typical South Park issues: an *and then* stretch · a broken hinge · a scene that changes nothing · a repeated loop · a *therefore* that is really a cut.

## Breaking a chapter into scenes

- **Take the events, people and words from the author's text.** A scene is one event in one place: who is there, what happens, the text.
- **Add a scene only where the plot cannot connect without it.** Mark it **Added** with one line on which gap it closes. The author approves every added scene.
- **The text** (captions, balloons, thoughts, sounds) comes from the author's sentences. Where Kav proposes new wording, mark it as proposed.
- **Say what matters for the next scene in plain words.** A hint the reader has to decode is weaker than the fact.
- **A thought answers what has already been shown**, never something the reader has not seen yet.
- **When time passes between scenes**, the text says how much.
- **Each scene's text hands off to the next.** Read scene N, the link word, then scene N+1: a reader must be able to say what is continued or blocked.

## A scene opens into panels

For each scene, decide how many panels it needs (`docs/craft/story-hierarchy.md`). One panel when the scene is one moment; several when the scene has steps a reader needs to see ("dinner → argument → fight → the door slams"). Explain the split in one line only when there is more than one panel. Every panel is one frozen instant: one place, who is there, what each is doing, the visible state and expression. No sequence of actions inside a panel.

## Two checks only a cold read can run

### Stakes legible on the page

A reader opening the chapter cold gets why it matters from the panels and balloons. Captions may frame, never carry. If the stakes only exist in a caption's explanation, the issue is the scene, not the caption.

### Antecedents: can the reader resolve every noun?

For every name, place, task, object and pronoun in the text, ask where a reader who has read **only the panels so far** learned what it refers to. Not the brief, not the storyboard, not the blurb. Check it against `stories/<slug>/reader-ledger.md` and update the ledger: a fact teased with no payment yet is an OPEN row.

Two things are checked every time, because they are where books measurably fail:
- **Is every main character named, or their role said, on the page?** A mother the reader can't identify as a mother gets read as a sister.
- **Is every coined term paid before it's spent?** A word the story invents ("the handover") needs plain words attached before it carries a stake.

**Then leave most of them open.** An unresolved noun is a hook. A gap is only a bug when it costs the reader the page, which you cannot judge from inside the story: `docs/know-how/cold-read.md` §3 tells the two apart. A writer holding the story cannot run these two checks on themselves; a cold read enforces them, and its findings come back as review issues with two fixes each.

## Changing the frame

A failed check is sometimes the frame's fault. Changing the shape, the bigger curve, or the story's intention and obstacle is a `story.md` decision: it is a **bigger change**: make it as an issue with two fixes, list it first in the review, and log it in `story-state.md`. Never bend it quietly.
