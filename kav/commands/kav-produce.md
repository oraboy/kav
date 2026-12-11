---
name: kav-produce
description: The Production tab — everything that takes a drawn story to readers. Build the readers for every drawn chapter (made as soon as the author says the panels are good, shown on the Production tab with thumbnails, links and who can see them), close the book, make the trailer (one social-size image), make the book as one PDF, post to the author's Instagram, and read how the posts did. Use when the author types /kav-produce [readers|trailer|pdf|post|numbers], says "publish the story", "put it online", "build the readers", "share it", "the trailer", "a PDF", "print it", "post this to Instagram", "how did chapter 2 do", "what are readers saying", or the book is finished.
argument-hint: "[readers | trailer | pdf | post <chNN [panels]> | numbers [question]] [--story <slug>]"
---

# /kav-produce — the Production tab: readers, trailer, Instagram

Production is the story page's tab for readers of the story page. It takes what is drawn to the people who will read it. Five jobs live here, and the author can ask for any of them at any time:

| Ask | Part |
|---|---|
| `/kav-produce readers`, "publish", "put it online", "share it", the author says a chapter's panels are good, the book is finished | 1 · Readers and closing the book |
| `/kav-produce trailer`, "the trailer", "a poster", "something to post" | 2 · Trailer |
| `/kav-produce pdf`, "a PDF", "print it", "one file of the whole book" | 2b · PDF |
| `/kav-produce post <chNN [panels]>`, "post this to Instagram" | 3 · Post to Instagram |
| `/kav-produce numbers [question]`, "how did chapter 2 do" | 4 · What the readers did |

**A comment on the Production tab** ("rebuild the readers", "trailer: use panel 7") is that part, run on the spot; reply in its thread. Older pages saved taps to `picks` as `kind: produce` with the part (`readers`, `readers here`, `readers rebuild`, `trailer`, `trailer rebuild` or `trailer <what to change>`, `post`, `numbers`, `plan single`, `plan series`): run that part as if the author typed it, and mark the pick `done`. `plan single` / `plan series` set the story's chapter plan (below) and rebuild the readers if they exist. Narrate long parts step by step, in the chat and as status lines (`AGENTS.md`, "While Kav works").

**`/kav-produce` alone:** rebuild the story page, open it on the Production tab (`#produce`), say in one line what is done (readers per chapter, trailer, posts) and offer the next move as up to three choices. Wait for the author.

After any part, rebuild the story page and open it on `#produce`.

**The Production tab shows everything Production made**, as soon as it exists: each reader and the trailer as a thumbnail that opens it, its link, and who can see it (Private, Shared or Public). Kav never leaves a made thing only as a file on the author's computer.

**One chapter, or the first of more?** `/kav-story` settles this at the read-out, from how the story started (full story in one chapter = `single`; several chapters, or an outline then chapter 1 = `series`; only "chapter 1 only" is asked), and writes `**Chapters:** single | series` in `story-state.md`. Production never asks it again. Only if the line is missing and the start style cannot answer it, ask once, before the first readers. It changes the readers: **single** shows no chapter number anywhere (no "ch01", no "Chapter 1"); **series** labels the chapter in the book's language ("פרק 1", "Chapter 1") and ends on a final page, "Stay tuned for chapter 2" in the book's language. `build_readers.py` reads the line itself (`--plan` overrides).

The rest of this file was four commands in Kav 1.x: `/kav-produce readers`, `/kav-produce trailer`, `/kav-produce post` and `/kav-produce numbers`. Where a part below names one of those, it means that part of `/kav-produce`.

## Part 1 · Readers and closing the book

### 1 · Inventory

List `stories/<slug>/chapters/ch*/`. A chapter is **publishable** when `pages/layout.json` exists and every panel in it has a lettered `panels/pNN-panelK.png` (the chapter's Panels and Lettering done in `story-state.md`). Show the author the list: publishable, in progress, not started. Only publishable chapters get readers.

### When the panels are good, the readers are made

When the author approves a chapter's panels ("the panels are good", "approve", "lock" on `/kav-panels`), make that chapter's readers right away, without asking: assemble the pages if needed, build both readers, and in Claude publish each as a private artifact (only the author can open it) and record the links. Then rebuild the Story Tool and say in one line that the readers open from the Production tab. Making a private link is not sharing; making them public stays the author's own step.

**Readers are live pages, always, and kept fresh.** A reader that exists only as a file on the author's computer is a failure, not a state: the author cannot open it from the Story Tool or a phone. In Claude:
- **Live:** every reader Kav builds is published (private) in the same turn. If the publish fails, say so in the chat in one plain line, with the reason, and retry; never report a reader as done while it is not live.
- **Fresh:** whenever a chapter that has readers changes (lettering, a re-roll or a switched option that was applied, a page re-laid out, a caption edited), rebuild that chapter's readers and republish them **to the same artifacts** (same slug, `base_version` from `get_artifact`, `deadline: "now"`), so the link never changes and an open reader updates. The same goes for the trailer: when its hero panel or the title changes, rebuild `trailer.png` and republish it to its link. Each rebuild also rebuilds and republishes the Story Tool in the same turn, so the Production tab's thumbnails always show the current version. **Rebuild the readers** (`readers rebuild`) and **Rebuild the trailer** (`trailer rebuild`) taps on the tab force it. The Production tab marks a reader or trailer older than what it is made from as **Updating**; at the start of every turn, refresh any reader it would mark that way (`AGENTS.md` hard rule 2b covers the check).

### 2 · Build and link

Decide the output folder with the author. Default: in place, `stories/<slug>/chapters/chNN/pages/`. For a site, a single folder is easier to host: `stories/<slug>/site/` with `chNN/` subfolders, the trailer at the root as `index.html`.

For each publishable chapter in order (make sure `pages/` and `carousel/` are current — `python3 tools/assemble.py chapters/chNN/pages/layout.json` if the lettering changed):

```
python3 tools/build_readers.py --story <slug> --chapters chNN --title "<story title>" --out <dir>/chNN \
  --next "<next chapter title>" \
  --next-story-url ../chMM/reader-story.html \
  --next-pages-url ../chMM/reader-comic.html \
  --home-url ../index.html
```

- Links are **relative** so the folder works on any host and from disk.
- Each mode links to the **same mode** of the next chapter. The last chapter omits the `--next*` flags and closes on its last line.
- Every reader links home — the trailer deck (rebuild it with `/kav-produce trailer` so each chapter slide's Story/Comic pills point at the readers) or a simple index.
- Open the first chapter's story reader and click through to the last to check every link.

### 3 · Hand the work over where it can actually be read

A local reader is a production tool. It cannot be opened on a phone, and it cannot be sent to anyone. Finishing a publish means handing the author something they can read in bed and show to a friend — don't wait for them to discover that `127.0.0.1` doesn't travel.

**In ChatGPT / Codex — ChatGPT Sites.** Once at least one reader is built, offer it:

> Your readers are ready. I can package them into a mobile-friendly ChatGPT Site for private review.

**Deploy only on an explicit yes.** Then:

1. **Package** into a story-local checkout, kept out of the Kav repo's git history:

```
stories/<slug>/site/
  .openai/hosting.json        {"project_id": "<id>", "static": {"directory": "dist"}}
  dist/
    index.html                contents page
    chapter-art/chNN.jpg      one representative panel per chapter
    chNN/reader-story.html    swipe reader
    chNN/reader-comic.html    page reader
```

The Story Tool is not part of this Site: it's a working tool, not the book, and it has its own (`/kav-start view`).

Every path relative, every font, image, stylesheet and script inside the package. Nothing may point at a source tree or a localhost port.

2. **The contents page** carries: the title, a one-sentence premise, the trailer image, and per chapter a representative panel, the number and title, and **both** links — swipe reader and comic reader. Say plainly that it is a work in progress.
3. **Readers:** build every publishable chapter, keep next/previous working in the same mode, link each reader home. Give the author the comic-reader link as well as the story one without being asked.
4. **Mobile is the point:** single column, no horizontal overflow, tappable controls, type that doesn't clip, lazy-loaded art after the first chapter, alt text on every image. **Check at phone width and click through**: home → swipe, home → comic, reader → next and previous chapter, reader → home. A build that only works on a desktop is not done.
5. **Deploy** with the `sites-building` and `sites-hosting` skills: register the Site once, keep the `project_id`, deploy **owner-only**, wait for success, and give back the URL as the deliverable. Later updates deploy a new version of the same Site — never a new Site per chapter.
6. **Access is a separate decision, every time.** Deploying privately is not sharing. Sharing with named people, and making it public, are each their own explicit yes. Say so rather than assuming an owner-only deployment is visible to a friend.
7. **Record it** in `story-state.md`:

```
### Publishing
- WIP surface: ChatGPT Sites
- Site URL: https://...
- Site project: registered
- Access: owner-only | shared | public
- Deployed version: <version/date>
- Included chapters: ch01–chNN
- Package path: stories/<slug>/site/dist/
```

Mark the site **stale** whenever a deployed reader, the trailer, a chapter title, chapter art or a navigation link changes.

**In Claude** — a reader that is built is published at once, as a private artifact (only the author can open it, so this needs no question), and shows on the Production tab straight away. Never leave a built reader only as a file on disk: the author cannot find it. Record each link in `story-state.md` → Links as `- chNN story: <url>` and `- chNN comic: <url>` (the Production tab reads those lines), rebuild and republish the Story Tool, and say in one line that the chapter's readers open from the Production tab, private to them. A `readers here` pick (older pages) means readers are built but not published yet: publish them privately the same way. Sharing them with anyone, or making them public, is still the author's separate yes (step 6 above applies), recorded as `- Access: shared | public` under Publishing. Then publish the readers as artifacts and share the links when asked; the interactive review tools stay the better surface for picking. Readers embed their images, and `build_readers.py` prints each file's size: **one artifact holds about 16 MB**, so publish **one artifact per chapter** rather than the whole book in one page, and dial the art back with `--page-px` / `--slide-px` / `--slide-q` if a chapter comes out over. Publish the contents page as its own artifact and link the chapters from it. **Elsewhere** — any static host (below).

The story files are the source of truth on every host. A Site or an artifact is the review handoff, not the book's permanent home.

### 4 · Surfaces — explain, then ask

Every surface is fed by what chapters already produce; none needs new art.

| Surface | What goes | How |
|---|---|---|
| **Any static host** | the readers + trailer folder | it's plain HTML and images — upload the folder anywhere |
| **Netlify** | same folder | drag the folder onto app.netlify.com/drop, or connect a repo |
| **GitHub Pages** | same folder in a repo | push it, enable Pages on the branch/folder |
| **Instagram** | `pages/carousel/NN-*.jpg` per chapter (1080×1350, reading order) and `package/slides/*.png` for the trailer (1080×1920) | `/kav-produce post` posts a panel or a carousel to the author's account on their yes (10 images per carousel through the API), and `/kav-produce numbers` reads the numbers back. Posting by hand works too (20 per carousel in the app) |
| **PDF / print** | `package/<slug>.pdf` | `/kav-produce pdf` (Part 2b): the trailer as cover, then every page, downloaded from the trailer page |

Ask the author, once per story: which surfaces; for a site, where it's hosted and whether it should be a separate repo. Record the answers under Links in `story-state.md`.

### 5 · Closing the book

When the last chapter is published, say so plainly — the book is finished, here is the whole thing in one link — and update `story-state.md`'s Progress to **Done**.

**Offer the whole-book cold read** (`/kav-panels coldread book`): two fresh readers, every chapter in one pass, nothing but the title, chapter titles and pages. It is the only read that sees the arc — whether the curve's turns reached the page, which questions the reader carried for five chapters, what the ending pays. It costs a few minutes and no images, and it tells the author how the finished book actually reads to someone who never saw the storyboard. Offer it once; it's theirs to take.

**Report what it cost**, from the story's own ledger:

```
python3 tools/ledger.py --story <slug>
```

Give the figure as what it is: a **documented minimum** — every image Kav generated for this story, rerolls and rejects included. Name what it leaves out (anything made before the ledger existed, failures a provider may still have charged for, rows with no price on record) and say plainly that a provider dashboard covers the whole account and is **not** this book's cost. Keep model spend separate from subscriptions, hosting and time. Then, once and only once per book, offer the feedback pass:

> Kav is new, and we read everything. Five minutes of what worked and what didn't shapes what gets built next. Want to do it now?

On a yes, **interview them** — one or two questions at a time, in the room's language, following up on anything interesting. Don't paste a form:

1. Did you finish the book?
2. Do you like it?
3. How was the process — where did it flow, where did it drag?
4. How happy are you with the result: the story? the visuals?
5. What didn't work?
6. What's your next project?

Write their answers to `stories/<slug>/feedback/<slug>-<date>.md`: Kav version (from `tools/check_setup.py`), provider and models used, chapter and panel counts, the link to the published book, then the questions with their answers **verbatim**. If a whole-book cold read was run, link it — the author's view of their book beside two strangers' views is the most useful thing in the file. Your own commentary goes in a clearly marked section at the end, or nowhere.

Then offer every delivery route and let them choose:

- **Paste it here** — print the whole file in the chat as one block they can copy and send wherever they like. Always offer this; it works on every host and every device.
- **GitHub** — open an issue at https://github.com/oraboy/kav/issues, or send a pull request if they want to fix something themselves.
- **Email or WhatsApp** — Kav's author reads both; the beta invitation carries the details. Never invent an address or number.

Nothing is sent anywhere by Kav. The file is theirs; they send it.

Record every link in `story-state.md` (Links), one per line, with who can see it: `- chNN story (private): <url>`, `- chNN comic (public): <url>`, `- trailer (private): <url>`. The Production tab shows the thumbnail, the link and the status from these lines. **Keep the status true, every turn**: check each reader's and the trailer's sharing with `get_artifact` (`read` is owner, users, org or public; owner → private, users/org → shared, public → public). When one changed, update the word in brackets in `story-state.md` and write `{url, access}` to the Story Tool's `access` collection with `db_write` (one document per link, e.g. `access/<artifact slug>`; read it first for its version): the label on the open page changes at once, with no republish. The page cannot see another page's sharing by itself, so the label follows the author's change on Kav's next turn. Kav cannot change who can see an artifact; the author does it from the reader's Share menu.

### Hard rules

- **Never publish, upload, push or post without the author's explicit yes** for that specific action.
- **Deploying privately is not sharing.** Access changes — named people, or public — are each a separate explicit decision.
- Feedback is offered once per book, written down verbatim, and never sent on the author's behalf.
- Never commit `.env` or keys along with a site folder.
- Readers are rebuilt from lettered panels — never hand-edit the generated HTML.

## Part 2 · Trailer

**The trailer is one image**, sized for posting (Instagram feed 1080×1350 by default; `--size story` for 1080×1920, `--size square`): a hero image, the story's title, a one-liner, and a small "Made with Kav" footer. Everything in the story's language except that footer.

1. **Pick the hero image**: the panel that sells the story best without giving the ending away, usually a striking early or middle panel with the protagonist's face. Use the picked take without lettering (`chapters/chNN/panels/candidates/<id>-<k>.png`). Say which panel and why in one line.
2. **Write the one-liner**: one sentence that hooks and withholds, in the story's language, from `story.md` (the intention and the obstacle, never the ending). The author's own words win where they wrote a logline.
3. **Build it:** `python3 tools/trailer_card.py --story <slug> --hero <image> --line "<one-liner>"` → `package/trailer.png`. Look at it: the title and line are readable, no text over a face, nothing clipped.
4. **Show it** on the Production tab and in the chat. In Claude, publish `package/download/` as the trailer's private artifact: `trailer_card.py` writes that page and ends with a `publish:` line naming its files. Pass those to `publish_files` (same slug on a rebuild) and declare `{"downloads": true}` on it (new page: publish, then declare), because a plain link to a file does nothing inside an artifact. Record `- trailer (private): <url>`. A change the author asks for ("use panel 7", "shorter line") is a rebuild, free.

Posting it to Instagram is Part 3, on the author's yes. The old swipeable trailer deck (`tools/build_trailer.py`) still works when the author asks for one by name.

## Part 2b · PDF

The whole book as one file, for print or to send: the trailer as the cover (if there is one), then every assembled page of every chapter, in reading order, each at its own shape.

1. Pages must be assembled (`pages/pNN.png`). Narrate it as one status line.
2. `python3 tools/make_pdf.py --story <slug>` (`--chapters ch01` for part of the book, `--no-cover` without the trailer). Chrome does the work, not Pillow, so it runs wherever lettering runs. Pages are re-encoded as JPEG and the file is redone smaller until it is under 19 MB, so it fits as an attachment.
3. Right-to-left books keep page 1 first; the file is marked right-to-left, so a viewer showing two pages side by side puts them in the book's order. Never reverse the pages.
4. In Claude, republish the trailer artifact from the `publish:` line (it now carries the PDF too, with a "Download the PDF" button) and keep `{"downloads": true}` declared. No trailer yet: publish the same page on its own artifact and record it as `- trailer (private): <url>`. Never hand the author a file path, and never attach a PDF over 20 MB to the chat.
5. Say in one line: pages, size, and that it downloads from the trailer page on the Production tab. The PDF goes stale (the tab says *Updating*) when a page or the trailer changes: rebuild it then without asking, and republish.

## Part 3 · Post to Instagram

Posting is public and cannot be taken back cleanly. Every post goes: draft → the author sees exactly what will go out → their yes for that post → publish. Limits, hosting, refusals and the one-time setup are in `docs/know-how/instagram.md`. Read it before the first post of a session.

### 0 · Is Instagram connected?

```
python3 tools/instagram.py auth
```

- **It prints the account.** Say which account, in one line, and go on.
- **The token is missing or refused.** Run the setup in `docs/know-how/instagram.md` section 2 with the author, one step at a time. They do every login and they put the token in `.env` themselves. Never ask for it in the chat.
- **It names a different account** than the one the author means. Stop and say so.

### 1 · What goes in the post

Work out the unit from what the author asked for:

| The author wants | Draft it with |
|---|---|
| a whole chapter | `python3 tools/instagram.py draft --story <slug> --chapter chNN` |
| some panels of a chapter, in an order | `… --chapter chNN --panels p01-panel1,p01-panel3` |
| one approved single-image post | `… --post <folder under posts/>` |
| loose images (a trailer slide, a cover) | `… --images <paths> --unit <name>` |

One image is a single post. Two to ten are a carousel. A chapter with more than ten panels is drafted as several plans, in reading order: say so and post them as part 1, part 2, with the author's yes for each.

Only finished work goes out: lettered panels the author picked, from `pages/carousel/` (run `tools/assemble.py` first if the lettering changed since). Never post a candidate, an unlettered image or anything from another story.

The draft sends nothing. It writes `stories/<slug>/instagram/drafts/<name>.json` and the Instagram-ready JPEGs beside it.

### 2 · The caption

The draft fills `caption` from what is already on the panels: every balloon and caption in the lettering specs, in reading order, and a post's "Post copy" when its brief has one. That is raw material. Shape it into a caption with the author:

- **Their words stay their words.** Fix line breaks and order. Do not rephrase story text, and do not add a line the story does not have without offering it first.
- **The story's language**, with the direction it reads in. A carousel caption does not repeat every balloon: the panels say those. One or two lines that make a stranger swipe is enough. A single-panel post can carry its text in full.
- **Mentions.** An `@handle` in the caption is a mention and the account is notified. Keep every handle the story's own copy already has. Check a handle you add: a wrong one notifies a stranger.
- **Photo tags** are separate from mentions and are opt-in. Ask once per story whether the people and places in a post should be tagged on the image. On a yes, add to that image in the plan `"user_tags": [{"username": "<handle>", "x": 0.5, "y": 0.8}]`, where x and y are 0 to 1 from the top-left corner. Put the tag on the thing it names, not over a face or a balloon.
- **Hashtags** only if the author uses them. Do not invent a set.
- **The credit.** `credit` closes the caption: `Built with Kav · github.com/oraboy/kav`. Links in a caption are not clickable, so it is written to be read. The author can change it for one post (`--credit "..."`), for a story (`story.json`: `"instagram": {"credit": "..."}`), or drop it (`--no-credit`). Do not drop it unasked.

Edit `caption` in the plan file. The limits (2,200 characters, 20 mentions, 30 hashtags) are checked by the tool.

### 3 · Show it, then ask

```
python3 tools/instagram.py post stories/<slug>/instagram/drafts/<name>.json
```

Without `--yes` this is a dry run. Show the author, in the chat:

1. the images, in posting order (on their review surface: `docs/know-how/review-surfaces.md`)
2. the full caption exactly as it will appear, credit included
3. the account, the photo tags, and where the images will be hosted for Instagram to fetch

Then ask, in plain words, whether to post it. **One yes covers one post.** A yes to chapter 1 is not a yes to chapter 2, and "post them all" is a list to confirm one at a time, not a loop to run.

### 4 · Publish

Only after that yes:

```
python3 tools/instagram.py post stories/<slug>/instagram/drafts/<name>.json --yes
```

Give the author the link it prints. The post is recorded in `stories/<slug>/instagram/posts.jsonl`, which is what `/kav-produce numbers` reads. Add the link to `story-state.md` (Links, the chapter's line) as `instagram <url>` and rebuild the story board.

If it fails, read the message to the author as it is. **Do not retry a refusal that has no reason**: see `docs/know-how/instagram.md` section 6. Offer the manual route instead: the JPEGs are in `stories/<slug>/instagram/media/` and the caption is in the plan.

A post the author made by hand joins the record with:

```
python3 tools/instagram.py link --story <slug> --unit chNN --permalink <url>
```

### Hard rules

- **Never post without the author's explicit yes for that post**, given after they saw the images and the caption. `--yes` is typed only then.
- Never ask for, print or repeat the token. It lives in `.env`.
- Post only to the account named in `INSTAGRAM_USERNAME` or the story's `story.json`. A mismatch stops the post.
- One post at a time. No loops over a backlog, and no retry after a silent refusal.
- Only the author's finished, picked, lettered images. Nothing from another story.
- Kav does not delete or edit a post on Instagram. That is done in the app.

## Part 4 · What the readers did

The posts are the story's first real readers. This command reads their numbers and answers the author's question about them. Reading is safe: nothing is posted, sent or changed on Instagram.

### 1 · Get the numbers

```
python3 tools/instagram.py stats --story <slug> --comments
```

It reads every post recorded in `stories/<slug>/instagram/posts.jsonl`, prints one row per chapter (or per post, for a story made of single posts), and writes the per-post detail and the comment text to `stories/<slug>/instagram/stats.json`. Read that file before you answer.

- **No posts recorded.** The author may have posted by hand. Ask for the links and register each one: `python3 tools/instagram.py link --story <slug> --unit chNN --permalink <url>`. Then run `stats` again.
- **The token is missing or refused.** `docs/know-how/instagram.md` section 2 or 3.
- **Comment text is refused** but the counts work: the token lacks the comments permission. Give the counts and say what is missing.

### 2 · Answer the question

Answer what the author asked first, in a line or two, then the table.

- **Per chapter by default**: posts, likes, comments, views, reach, saves, shares. Per post when they ask about one chapter or about "which panel".
- **Compare like with like.** A post from yesterday and a post from last month are not on the same clock. Say how old each one is when you compare them, and use the earlier snapshots in `stats-history.jsonl` to show growth when there are any.
- **Rates say more than totals** when reach differs: likes, saves and shares per hundred accounts reached. Saves and shares are the stronger signals. A like costs the reader nothing.
- **Small numbers are small numbers.** With a few dozen views, a difference between two chapters is noise. Say so instead of building a theory on it.
- **Quote the readers.** For comments, give the ones that say something about the story, in their own words and their own language, with the handle. Do not sum them up into a mood.
- **What the numbers leave out.** They are organic only: a boosted post shows more in the app. An empty metric is one Instagram did not give, not a zero.

### 3 · What it means for the story

Only when the author asks, or when something is plain: connect a result to the page. Which chapter held readers, which opening panel was swiped past, which question the commenters are carrying. Offer it as a reading, with the number behind it. A note worth keeping goes into the notes inbox with `/kav-note`, on the author's yes.

Readers on Instagram are not a cold read. They chose to look, they saw other posts, and most say nothing. `/kav-panels coldread` stays the check on whether a chapter is clear.

### Hard rules

- Read only. Never reply to, like, hide or delete a comment, and never post from this command.
- Never print or repeat the token.
- Report the numbers as they are. No rounding up, no filling an empty metric, no trend from two data points.
- Commenters are real people. Quote what they wrote in public on the post, and nothing else about them.
