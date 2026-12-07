# Story hierarchy — Story > Chapter > Scene > Panel

Every Kav story has four levels. Each level holds different things and is reviewed with different lenses. Commands, templates and the story page all use these four words in this sense.

| Level | What it holds | Kav reviews it with |
|---|---|---|
| **Story** | The author's text (the canon), a short summary, the fortune curve, the story's intention and obstacle | Vonnegut (shape), Sorkin (story intention and obstacle) |
| **Chapter** | Its point on the curve, the chapter's intention and obstacle, its scenes | Sorkin (chapter intention and obstacle), South Park (scene links), cold read |
| **Scene** | One event in one place: who is there, what happens, the text | South Park (therefore / but / then / cut) |
| **Panel** | One frozen instant, one image, its lettering | A/B options, consistency check |

A **storyboard** is a chapter's scene list, with the panels each scene opens into.

## The fortune curve lives at the story level

The curve is the main character's fortune across the whole story (`intention-obstacle.md` §5). **Each chapter is a point on it**, not a curve of its own. A chapter has a *turn* (where the fortune moves inside it), and that turn has to agree with where the chapter sits on the story's curve. Three chapters that all dip leave the story flat; a Cinderella with no crash is not a Cinderella.

## Intention and obstacle at two levels

- **Story intention and obstacle.** One pair for the whole story: what the main character wants underneath (usually a relationship, a place in the world or a sense of self), and what is able to defeat it.
- **Chapter intention and obstacle.** One pair per chapter: what the main character is trying to do *in this chapter*, and what is in the way. A chapter intention is often an errand; the story intention never is.

Each chapter's pair has to serve the story's pair. A chapter whose intention has nothing to do with the story's intention is a detour; say so in the review.

## Three ways to start a story

The author picks the way in. Kav records it as **Start** in `story.md`, and a story can move up a level when the author adds more (3 → 2, 2 → 1).

1. **Full story.** The author gives the whole story. Kav splits it into chapters, places every chapter on the curve, reviews the story and builds each chapter's storyboard.
2. **Outline, then chapter 1.** The author gives an outline of the full story and the full text of chapter 1. Kav reviews the curve and the story's intention and obstacle on the outline, then works on chapter 1 in detail. Later chapters are filled in as the author writes them.
3. **Chapter 1 only.** Kav asks which part of a bigger curve this chapter is, for example "the fall in a Man in a Hole". The author may answer "don't know yet". Kav then reviews the chapter's own turn and **does not flag an incomplete arc as a problem.** The story's curve stays open, and is filled in when the author knows more.

A story told across several books or seasons works the same way: the curve of this story may be only part of a larger one. Record that in `story.md` (**Bigger curve**), so no review asks the story to finish what it is not meant to finish.

## Two side doors

- **"Write me a story."** For demos and experiments. The author gives a few lines. Kav drafts a short story and the author edits it. The draft then enters the same review as any story, **run by a fresh reader** that did not write it (a separate call or agent with only the draft), so Kav never grades its own work. `story.md` records that Kav drafted it.
- **Playground.** A story with no plot: a list of characters and places to try things with (`"kind": "playground"` in `story.json`). It has Style, Cast & Places and Panels, and no Story review or Storyboard. Single panels are made freely into `chapters/play/panels/`.

## A scene opens into panels

A film storyboard follows the camera through a scene. A comic chooses the few instants that tell it. One scene may be one panel, or several:

> Scene: *Nero has dinner with Jen; they fight, and Jen leaves, slamming the door.*
> Panels: dinner → the argument → the big fight → Jen leaves and slams the door.

For each scene Kav suggests how many panels it needs and which instants they are.

- **One panel** is the default for a scene that is one moment. Say nothing about it.
- **More than one panel**: show the split as a chain of instants with one line on why ("the slam is the point; the dinner sets up what she walks out on"). The author approves, merges or splits further.

Every panel is still one frozen instant, one image (`AGENTS.md` hard rule 12). Each panel then gets two options, A and B, at the Panels step (`docs/process.md` §5).

## Terms that are gone

- **Character DNA.** Kav 2.0 keeps a 1–2 line summary per character, for the author. It does not model a personality to drive the plot. Old DNA sections in existing stories are ignored.
- **"Arc plus chapter cards" as the storyboard.** The story-level work lives on the Story tab (`story.md`); the Storyboard tab is the chapter scene lists.
