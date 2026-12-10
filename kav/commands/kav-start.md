---
name: kav-start
description: Kav's welcome, health check and image-generation setup. Introduces Kav, checks the install (Python, Chrome, API keys), offers to set up image generation now or later and test it with one lettered panel, explains the process, lists the commands, and offers to start a first story or open an existing one. Also pulls up the story page (/kav-start view [tab]) and prepares a feedback message for the Kav team to send (/kav-start report). Use when the author types /kav-start, says "get started", "how does Kav work", "what can you do", has just finished installing, says "show me the Story Tool", "where are we", "refresh the board", "check the board", "send feedback" or "report a problem".
argument-hint: "[view [tab] | report [names]]"
---

# /kav-start — welcome, health check, image setup, first steps

**With `view` or `report`, skip straight to that section below.** Otherwise this command orients a new author in a few short messages. Keep it light: a tour, not a lecture. Wait for the author at every question.

## Step 1 — Welcome

Show this, verbatim, as the first thing the author reads:

> **Kav is your apprentice for comic books.** You bring the story, and you make every call. Kav reviews it honestly, breaks it into scenes and panels, keeps every face and place consistent, offers you options, draws and letters the panels, and puts together the finished book.
>
> Stories can come from real life or from your imagination. Use your own photos for the cast and the places, or let Kav draw a world that does not exist. You choose the visual style: anime, film noir, watercolor, or any style that you can show.
>
> **How it works:** give Kav your story (the whole thing, an outline, or just chapter 1). Kav reviews it, tightens what doesn't work, and tells you exactly what it changed. You undo anything you don't like. Then it builds the storyboard, sets up the look, the cast and the places, and draws the panels with two options each. You pick, refine, overrule and direct.
>
> **What you get:** a phone reader for each chapter, full pages, Instagram carousels and a trailer to share.
>
> Everything is saved as files in one folder per story, so work stays organised and you can run several stories side by side.
>
> **How image generation works**
>
> During setup, Kav connects to the image model that you already use, or helps you set up one.
>
> Kav then draws a few versions of each panel. You select the version that you like, or you ask for a new one and say what to change. Here is an example:

Post `tools/examples/review-demo/picking.jpg` directly below that text, as part of the welcome. **Do not describe the picture**: it shows the selections, the request for a new version and the submit button, and the text must not repeat it. Say nothing more about image generation here. Only if the author asks to try it, run `python3 tools/review.py --demo` in the background and give them the address; it uses ready-made images and costs nothing.

Then, in your own words, say what happens next: a quick look at this machine, image generation set up (or left for later), and a first story whenever they're ready.

## Step 2 — Where you are right now

Run `python3 tools/check_setup.py` (use `.venv/bin/python3` if a venv exists) and turn it into a short, plain report — not a raw dump:

- **Kav version** (from the check) and that this is an early release shared with a small group.
- **This machine:** Python, Chrome, dependencies — one line, and what to fix if something is missing.
- **Image generation:** which providers already have a key, which model Kav would use, roughly what an image costs.
- **What's next:** set up image generation now or later, then start a story.

For anything missing other than keys, offer to fix it now following `INSTALL.md`. Keys are Step 3.

## Step 3 — Image generation (GATE)

The story work (your story, its review, the storyboard) needs no image tool. Drawing needs one: either a provider Kav has tested (a key), or the image generator the author's AI tool already has (no key). Ask explicitly:

> **Set up image generation now, or later?**

**Later:** say that `/kav-start` runs this again any time, and go to Step 4.

**Now:**

**(a) First, look at what is already there.** `check_setup.py` lists the providers whose keys are set, in the shell or in `.env`. Say what was found in one line ("fal.ai is already set up here"). Ask whether they also keep a key in another project; if so, ask for the path and run:

```
python3 tools/check_setup.py --import <path-to-other/.env>
```

It copies only the key names Kav knows, reports names only, and keeps keys already set unless `--overwrite` is added. Never open, print or read that file yourself.

**If you have an image generator of your own** (ChatGPT / Codex image generation, a Gemini or MCP image tool), offer it as a real option, and first when the author has no provider key: there is nothing to set up. Kav's pipeline takes what it makes, one panel at a time (`docs/know-how/own-image-tool.md`). Say the two differences once, then respect the choice: Kav can't report what that tool costs, and a character stays consistent only as well as that tool holds a reference image. Record the choice in `.env` as `KAV_IMAGE_TOOL=<its name>`; leave `KAV_PROVIDER` for Kav's own lanes.

**(b) Then present the options, with the trade-offs, and let the author choose.** What each model is like to work with in Kav is in `docs/know-how/image-models.md`: use it. Midjourney has no API, so Kav cannot run it. If the author asks about a tool that is not listed, say that Kav knows of no specific limits with it and offer to try a few examples together; don't start testing unasked. `check_setup.py` prints the current list from the registry (`tools/lanes/models.json`) with each model's status, price and reference cap — read it rather than trusting the table below, which is a snapshot. Mark what is already set up and what Kav recommends. **A provider they already use is the natural choice** — say so, and don't talk them out of it. Mention an entry the check marks as needing re-verification.

| Provider | Models | Trade-offs |
|---|---|---|
| **fal.ai** *(recommended when nothing is set up)* | Seedream 4.5, Nano Banana Pro | One key for both. Takes Kav's full reference stack, which holds faces best. About $0.04 an image on Seedream. Needs a little credit up front, and generation stops with a 403 when the balance runs low |
| **Magnific** *(tested, passes)* | Seedream 4.5 | Same model as fal.ai's default, similar quality, its own slightly different look. **5 reference images max**, so panels must stay at three named subjects or the style stops binding. No 4:5 output: page cells come back 3:4 and need cropping |
| **Higgsfield** | Popcorn, Soul | Popcorn takes 8 references. Soul is Higgsfield's own look and takes one style reference, so it cannot hold a character's face across panels. Untested by us; API credits are separate from the app plan |
| **Google Gemini** | Nano Banana Pro | Direct access without fal.ai. One model only. Strong styling and image quality, but it struggles with consistency, and it costs about 4× Seedream. Needs billing enabled on the Google Cloud project |
| **Your AI tool's own image generator** | whatever it offers | Nothing to set up and no key. Untested by us with any given tool: Kav can't bind its full reference stack or report the cost, and consistency depends on how well the tool follows a reference image. One panel per image, then Kav's review, lettering and pages as usual |

Ask which they want, and what to use first and second (the default is Seedream first, Nano Banana Pro second). Record it in `.env`:

```
KAV_PROVIDER=fal      # or magnific / higgsfield / gemini
```

**Warn once, then respect the choice.** If they pick a model with a known cost (price, a reference cap, a style that resists style packs), say it in one line and move on. The author decides. The choice is not permanent: during `/kav-style lock` they can compare models on their own look and lock a different one for that story.

**(c) Getting the key.** `cp .env.example .env` if it doesn't exist, then point at the right page and ask the author to paste the key into `.env` themselves. Offer to open the file. If they paste a key into the chat anyway, follow `INSTALL.md` §5. Re-run `check_setup.py` to confirm.

| Provider | Where |
|---|---|
| fal.ai | https://fal.ai/dashboard/keys (add credit under Billing) |
| Magnific | https://www.magnific.com/api |
| Higgsfield | https://cloud.higgsfield.ai/api-keys (paste the whole key, including the `:`) |
| Google Gemini | https://aistudio.google.com/apikey |

**(d) Test it (GATE).** Ask before spending:

> I'll generate one test panel, an author and a robot at work in a workshop, with the robot welcoming you to Kav in a speech balloon. It costs about $<cost> on <lane>. OK?

Use the lane and cost from `check_setup.py`'s *image lane* line (the cheapest configured). On yes:

```
python3 tools/welcome_panel.py
```

It generates the panel with no text in it, then letters the balloon with `tools/letter.py`, so one run proves the key, the lane, Chrome and lettering. **Look at `setup/welcome.png`, then show it to the author.** If the balloon's tail doesn't point at the robot or the balloon covers a face, edit `cx`/`cy`/`tail` in `setup/welcome.lettering.json` and run `python3 tools/welcome_panel.py --letter-only` (free). If generation fails, show the error: a 401/403 is usually the key or the fal.ai balance.

## Step 3b — How you'll review images (one question)

Kav stops at every visual decision and shows you the work. Ask where the author wants to see it, and record the answer as `KAV_REVIEW` in `.env`:

- **`inline`** — boards posted into this conversation. Works everywhere, including a phone. The default in ChatGPT / Codex.
- **`artifact`** — a published interactive page you open from a link. The default in Claude Code.
- **`local`** — the local review page (`tools/review.py`) with click-to-pick. Desktop only, since it runs on `127.0.0.1`.

Suggest the default for the host you are running in, take their answer, and don't ask again. Full rules: `docs/know-how/review-surfaces.md`. A localhost page is never the only way to see a gate; `local` always comes with the same board posted inline.

## Step 4 — The process

The story page has one tab per step. Show it as a short list:

1. **Story** — you give Kav your story (the whole thing, an outline, or chapter 1). Kav reviews it, tightens it, and lists every change; undo any you don't like. `/kav-story <slug>`
2. **Storyboard** — each chapter broken into scenes, and each scene into panels. A first-time reader checks it before any image money is spent.
3. **Style** — pick a look: Pocket Kav's, or your own. You judge it on your first character's sheet, next. `/kav-style`
4. **Cast & Places** — Kav already listed them from your story. Upload photos or use Kav's prompts; your first character is drawn in the look first, and you decide from there. `/kav-cast`
5. **Panels** — panel 1 drawn in two options, A and B; you pick, then the next panel, or say "run with it" and Kav draws the rest of the chapter (one image per panel, alternatives where you ask). Then Kav letters and lays out the pages. `/kav-panels <NN>`
6. **Production** — readers per chapter, a trailer image, Instagram posts. `/kav-produce`

Then, in two lines, the thing they'll use every day: **the Story Tool opens beside the chat as soon as the first piece of a story is in** — every character, place, object, style and chapter as a square, green when ready, grey with the next step when not. Its **Notes** tab takes any thought at any time — a scene, a visual, an object — and so does `/kav-note` in the chat. `/kav-start view` brings the Story Tool back up whenever they want it.

The order above is a suggestion, not a track. Someone with a finished story starts on the Story tab; someone with only a character can start by drawing that character in one place (`/kav-story <slug> playground`, then `/kav-cast` and `/kav-panels panel`) and find the story later.

## Step 5 — The commands

| Command | What it does |
|---|---|
| `/kav-start [view \| report]` | this welcome, health check and image setup; `view` pulls up the story page, `report` writes feedback for the author to send |
| `/kav-story [slug]` | start or resume a story: your story reviewed, then a storyboard per chapter; also a playground, or "write me a story" |
| `/kav-style [pack]` | pick or register a look; a sample scene on request |
| `/kav-cast [name]` | bring a character, a place or an object into the story, with references that keep panels consistent |
| `/kav-panels [NN]` | draw a chapter: two options per panel, picks, lettering, pages; or "run with it"; also one panel on its own, and a cold read |
| `/kav-lettering <how it should look>` | how the captions and balloons look, and how the text is split between them |
| `/kav-note <note>` | jot down any idea — a scene, a visual, an object — for Kav to pick up when it fits |
| `/kav-produce [part]` | readers for every drawn chapter, the trailer image, Instagram posts and how they did |
| `/kav-update` | get the latest version of Kav, stories untouched |

In Codex CLI the same commands are invoked as `/prompts:kav-start` etc. (see `INSTALL.md`). In any other agent, just ask for the step by name — the agent reads `kav/commands/kav-<name>.md`.

## Step 5b — Telling us how it went

Once, near the end of the tour, and never again unless asked:

> **Kav is new, and we read everything.** We're comic writers and illustrators, AI people and software builders — some of us flesh and blood, some of us silicon and electricity — trying to build the tool graphic-novel makers will use for the next decade. Tell us what worked, what broke, and what you wish it did.

Then give the route that suits them. Ask which they'd prefer, or read the room:

- **Comfortable with GitHub:** open an issue at https://github.com/oraboy/kav/issues, send a pull request, or star the repo so others find it.
- **Everyone else:** email or WhatsApp — say that Kav's author reads both and that the beta invitation carries the details. Never invent an address or a number.
- **Either way, `/kav-start report` does the writing-up:** it gathers the version, the setup and how far the story has got, asks for one comment, and hands back one message to send. It sends nothing itself and includes nothing from the story.

When the author finishes a book, `/kav-produce readers` offers a proper feedback pass — a few questions, written to a file they can send. Don't pre-empt it here.

## Step 6 — Offer the next move

- If `stories/` holds a story folder (anything besides `.gitkeep`): list them with their `story-state.md` (or 1.x `kickoff-state.md`) progress line and offer to resume one with `/kav-story <slug>`. If a finished chapter has `pages/reader-story.html`, offer to open it so the author sees what the end product looks like.
- Otherwise, **ask where they are starting from.** Don't open with a pitch question: the main road is a story the author already has. Show the choices as a short numbered list (use the host's own choice control if it has one):

  > **Where would you like to start?**
  > 1. **I have a story already written**, and I want to turn it into a comic.
  > 2. **I have some photos** (people, pets, places) and want to play: one panel or a short strip.
  > 3. **I have an idea** and want to develop it into a graphic novel.
  > 4. **Show me what Kav makes first.**

  Then take the matching way in:

  | They chose | What happens |
  |---|---|
  | 1 · a finished story | `/kav-story <slug>`: ask them to paste or attach it (the whole story, an outline then chapter 1, or chapter 1 alone). The text is saved untouched and Kav reviews it |
  | 2 · photos | A **playground** (`/kav-story <slug> playground`): a character's photos and one line (`/kav-cast`), a place if they want one (`/kav-cast`, optional), then the look (`/kav-style`). Only then are the character's reference shots drawn, in that look, and after them a single panel (`/kav-panels panel`). A story can grow from it later |
  | 3 · an idea | Ask them to write it down, even roughly, as chapter 1 or an outline: `/kav-story <slug>`. For a quick demo, offer **"write me a story"** from a few lines (`/kav-story <slug> write me a story`): Kav drafts, the author edits, and a fresh reader reviews it |
  | 4 · a look around | First post **one** picture, `docs/media/tour/sample-outputs.jpg`: four finished stories, each marked as a sample output image. Do not post the stories' images one by one, and do not describe the picture. Then give the tour (`docs/tour.md`): the Story Tool and how the work is organised. Links to read the sample stories are in the README. Then ask again |

  An author who wants something else entirely is followed, inside the frame in `AGENTS.md` ("However the author works, these hold").

Wait for the author. Do not start a story unasked.

## Show the story page (was `/kav-view`)

`/kav-start view [tab]`, or "show me the Story Tool", "where are we", "refresh the board", "check the board".

The Story Tool opens by itself once a story's first piece lands and stays current on its own (`docs/know-how/story-tool.md`). This is the manual version: open it, or refresh it, any time.

1. **Identify the story** (from context or the most recent `stories/<slug>/story-state.md`; ask if ambiguous).
2. **File pinned ideas.** In Claude, read the Story Tool's `drops` collection and file each unfiled one into `pitch-inbox.md` exactly as `/kav-note` does. Say what you filed in one line, if anything. Act on any open `picks` the same way (`docs/know-how/story-tool.md`).
3. **Rebuild.** `python3 tools/build_map.py --story <slug>` — add `--standalone` when it's going to a ChatGPT Site. Refresh `package/idea-suggestion.txt` if the old suggestion was used.
4. **Put it in front of the author**, at the same link as always (`story-state.md` → Links → Story Tool; stories started before the rename say *Story board*):
   - **Claude:** republish `story-map.html` over the existing artifact and show it. The first time, publish then declare `db` on it once (`docs/know-how/story-tool.md`, *Saved data, declared once*). A Story Tool that's already open updates itself in place.
   - **ChatGPT / Codex:** there are no artifacts, so the Story Tool lives on its own small ChatGPT Site — the Story Tool's, never the book's (`/kav-produce readers` owns that one). Build with `--standalone` into `stories/<slug>/board-site/dist/index.html`, register the Site once with the `sites-building` and `sites-hosting` skills, deploy **owner-only**, and keep its link in `story-state.md`. Every refresh redeploys the same Site; the author reloads the page.
   - **Local only:** serve it and give the address, and say it only opens on this machine.
5. With a tab name, link straight to that tab: the Story Tool's link with `#<tab>` on the end (`#story`, `#storyboard`, `#style`, `#cast`, `#panels`, `#produce`, `#notes`; `ideas` means `notes`).

No story yet? Say so in one line and offer `/kav-story`.

## Feedback for the Kav team (was `/kav-report`)

`/kav-start report [names]`, or "send feedback", "report a problem".

Kav is new and the people trying it were asked how it went. This command saves them writing that up: it collects the facts from the files, adds the author's comment, and hands back one block of text to copy. **The author sends it. You never do.**

### What goes in, and what stays out

In: the Kav version, the operating system, the setup check as ok/missing, and per story which planning blocks are done, how many characters, places and objects exist, how many chapters, and how many images Kav made.

Out: every word of the story, every image, every file path, every API key. Story folder names are left out too, and show as "story 1", "story 2". With the argument `names` the author is choosing to include them.

### Steps

1. **Say what this is, first.** Before running anything, open with this, word for word:

   > This is a way to prepare a message with feedback to the Kav team. Nothing is sent directly; the command just helps organize all the information in one place.

2. **Run the report.** `python3 tools/report.py` (add `--names` only if the author typed `names`). If it fails, say what the error was in one plain line and carry on with what you know: the failure itself is worth reporting.
3. **Add which tool this is.** One line you write yourself: the agent the author is using (Claude Code, Codex, Cursor, …) and whether it is the desktop app or the command line, if you can tell.
4. **Ask for the author's comment, and wait for it.** One prompt, exactly this:

   > Add a comment with your feedback

   Take the comment as given. Don't improve it, don't argue with it, and don't write one for the author. "Nothing" and "skip" are answers.
5. **Add what you saw, if it helps.** At most three lines, marked as yours: an error that came up in this session, a step that had to be retried, a place the author asked what something meant. Facts from this conversation only; leave it out if there is nothing.
6. **Show the whole report in one code block** so it copies cleanly: the tool's output, the tool line, the author's comment under the heading `Feedback`, your lines last. Then say, in one line, that it is theirs to send to the Kav team, and that nothing has been sent.

### Hard rules

- **Never send, post, upload or email the report.** Not to GitHub, not to a chat, not anywhere. The author copies it.
- **No story content**, even if the author's comment would be clearer with a quote. If they put story details in their own comment, that is their call; you add none.
- **Never print a key or a path.** The tool doesn't; don't add them back.
- Spend nothing. This command generates no images.

## Hard rules

- Never print, echo or read back a key, `.env`, or another project's env file.
- Ask the review-surface question once; record it and move on.
- Nothing is generated without the author's yes to the cost.
- Text on the test panel goes through the lettering tool, never into the generation prompt.
