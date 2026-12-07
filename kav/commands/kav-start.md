---
name: kav-start
description: Kav's welcome, health check and image-generation setup. Introduces Kav, checks the install (Python, Chrome, API keys), offers to set up image generation now or later and test it with one lettered panel, explains the process, lists the commands, and offers to start a first story or open an existing one. Use when the author types /kav-start, says "get started", "how does Kav work", "what can you do", or has just finished installing.
argument-hint: ""
---

# /kav-start — welcome, health check, image setup, first steps

This command orients a new author in a few short messages. Keep it light: a tour, not a lecture. Wait for the author at every question.

## Step 1 — Welcome

Show this, verbatim, as the first thing the author reads:

> **Kav is your apprentice for comic books.** You bring the story, and you make every call. Kav reviews it honestly, breaks it into scenes and panels, keeps every face and place consistent, offers you options, draws and letters the panels, and puts together the finished book.
>
> Stories can come from real life or from your imagination. Use your own photos for the cast and the places, or let Kav draw a world that does not exist. You choose the visual style: anime, film noir, watercolor, or any style that you can show.
>
> **How it works:** give Kav your story (the whole thing, an outline, or just chapter 1). Kav reviews it and suggests fixes, two for each issue. Then it builds the storyboard, sets up the look, the cast and the places, and draws the panels with two options each. You pick, refine, overrule and direct.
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

Writing (concept, cast, pitch, storyboard) needs no image tool. Drawing needs one: either a provider Kav has tested (a key), or the image generator the author's AI tool already has (no key). Ask explicitly:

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

**Warn once, then respect the choice.** If they pick a model with a known cost (price, a reference cap, a style that resists style packs), say it in one line and move on. The author decides. The choice is not permanent: during `/kav-visual-style-lock` they can compare models on their own look and lock a different one for that story.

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

1. **Kickoff** — a slug and a one-line pitch. `/kav-kickoff <slug>`
2. **Collect** — characters (a 1–2 line summary and a look), locations and the key events. Ideas that come up any time get jotted down with `/kav-note`, or pinned on the Story Tool's Ideas tab.
3. **Visual style** — pick or build a style pack, then lock the look on cheap samples before spending on production references. `/kav-style`, `/kav-visual-style-lock`
4. **Storyboard & brief** — the story's shape, what each character wants and what stands in the way, then a card per chapter and a one-page brief.
5. **Chapter by chapter** — outline, scene list, a cold read before any image money is spent, panel images reviewed on a local page, lettering, a second cold read, assembled pages. `/kav-chapter <NN>`
6. **Publish** — readers per chapter, Instagram-ready carousel images, a trailer deck. `/kav-publish`, `/kav-trailer`

Then, in two lines, the thing they'll use every day: **the Story Tool opens beside the chat as soon as the first piece of a story is in** — every character, place, object, style and chapter as a square, green when ready, grey with the next step when not. Its **Ideas** tab takes any thought at any time — a scene, a visual, an object — and so does `/kav-note` in the chat. `/kav-view` brings the Story Tool back up whenever they want it.

The order above is a suggestion, not a track. Someone with a finished story starts at kickoff; someone with only a character can start by drawing that character in one place (`/kav-character`, `/kav-location`, `/kav-panel`) and find the story later.

## Step 5 — The commands

| Command | What it does |
|---|---|
| `/kav-start` | this welcome, health check and image setup |
| `/kav-kickoff <slug>` | scaffold a story: concept, cast, locations, style, pitch, storyboard, brief |
| `/kav-character <name>` | build a character's reference mug shots |
| `/kav-style <pack>` | register reference images as a named visual style |
| `/kav-visual-style-lock <pack>` | test the style cheaply, then bake production references |
| `/kav-note <note>` | jot down any idea — a scene, a visual, an object — for Kav to pick up when it fits |
| `/kav-view [ideas]` | pull up the Story Tool, fresh |
| `/kav-chapter <NN>` | write and draw one chapter |
| `/kav-location <name>` | bring a place into the story from its photos |
| `/kav-object <name>` | bring a thing that must always look the same (a can, a car, a dress) into the story |
| `/kav-coldread [NN]` | read it back the way a first-time reader does, and say what isn't landing |
| `/kav-panel` | one scene plus its text into one lettered panel |
| `/kav-review <batch.json>` | open the local image review page and apply the author's picks |
| `/kav-trailer` | build the story's swipeable trailer deck |
| `/kav-publish` | build readers for every drawn chapter and explain where to post them |
| `/kav-post` | post a panel or a carousel to the author's Instagram, on their yes |
| `/kav-readers` | likes, comments and views for what was posted, chapter by chapter |
| `/kav-update` | get the latest version of Kav, stories untouched |
| `/kav-report` | a short report of how it's going, for the author to send |

In Codex CLI the same commands are invoked as `/prompts:kav-start` etc. (see `INSTALL.md`). In any other agent, just ask for the step by name — the agent reads `kav/commands/kav-<name>.md`.

## Step 5b — Telling us how it went

Once, near the end of the tour, and never again unless asked:

> **Kav is new, and we read everything.** We're comic writers and illustrators, AI people and software builders — some of us flesh and blood, some of us silicon and electricity — trying to build the tool graphic-novel makers will use for the next decade. Tell us what worked, what broke, and what you wish it did.

Then give the route that suits them. Ask which they'd prefer, or read the room:

- **Comfortable with GitHub:** open an issue at https://github.com/oraboy/kav/issues, send a pull request, or star the repo so others find it.
- **Everyone else:** email or WhatsApp — say that Kav's author reads both and that the beta invitation carries the details. Never invent an address or a number.
- **Either way, `/kav-report` does the writing-up:** it gathers the version, the setup and how far the story has got, asks for one comment, and hands back one message to send. It sends nothing itself and includes nothing from the story.

When the author finishes a book, `/kav-publish` offers a proper feedback pass — a few questions, written to a file they can send. Don't pre-empt it here.

## Step 6 — Offer the next move

- If `stories/` holds a story folder (anything besides `.gitkeep`): list them with their `kickoff-state.md` status line and offer to resume one — `/kav-kickoff <slug>` resumes kickoff, `/kav-chapter <NN>` resumes a chapter. If a finished chapter has `pages/reader-story.html`, offer to open it so the author sees what the end product looks like.
- Otherwise, **ask where they are starting from.** Don't open with a pitch question: many authors arrive with the story already written. Show the choices as a short numbered list (use the host's own choice control if it has one):

  > **Where would you like to start?**
  > 1. **I have a story already written**, and I want to turn it into a comic.
  > 2. **I have some photos** (people, pets, places) and want to play: one panel or a short strip.
  > 3. **I have an idea** and want to develop it into a graphic novel.
  > 4. **Show me what Kav makes first.**

  Then take the matching way in:

  | They chose | What happens |
  |---|---|
  | 1 · a finished story | Ask them to paste or attach it. Then `/kav-kickoff <slug>`, *adapting a finished story*: the text is saved untouched, and Kav asks how to adapt it, not what it is about |
  | 2 · photos | Collect first, draw after: a character's photos and one line (`/kav-character`), a place from photos or a description if they want one (`/kav-location`, optional), then the look (`/kav-style`: reference images or a description). Only then are the character's reference shots drawn, in that look, and after them a single panel (`/kav-panel`). This is a **playground**: scaffold `stories/<slug>/` with `"kind": "playground"` in `story.json`, and a `kickoff-state.md` from the template. A playground has no pitch, storyboard or chapters, and the Story Tool shows a Playground row with every panel made. A story can grow from it later (`/kav-kickoff <slug>`, which removes the `kind`) |
  | 3 · an idea | `/kav-kickoff <slug>` from a one-line pitch. No idea yet? Offer three one-liners, then stop and let them pick |
  | 4 · a look around | First post **one** picture, `docs/media/tour/sample-outputs.jpg`: four finished stories, each marked as a sample output image. Do not post the stories' images one by one, and do not describe the picture. Then give the tour (`docs/tour.md`): the Story Tool and how the work is organised. Links to read the sample stories are in the README. Then ask again |

  An author who wants something else entirely is followed, inside the frame in `AGENTS.md` ("However the author works, these hold").

Wait for the author. Do not start a kickoff unasked.

## Hard rules

- Never print, echo or read back a key, `.env`, or another project's env file.
- Ask the review-surface question once; record it and move on.
- Nothing is generated without the author's yes to the cost.
- Text on the test panel goes through the lettering tool, never into the generation prompt.
