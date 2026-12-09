
# Picking — showing the options and applying the picks

The author chooses every image that lands in a page. This is how `/kav-panels` shows a batch's options and applies the author's picks. A two-option panel shows **A** and **B** with their one-line ideas above the pictures (`tools/review.py` does it from `idea_a` / `idea_b`); the author picks one, asks for another try with a note, or edits the text. On a "Run with it" chapter each panel has one take: the author marks the ones they want alternatives for, and those get option B drawn.

## 1 · Show the takes, on the author's surface

Read `KAV_REVIEW` (`docs/know-how/review-surfaces.md`): `inline` posts boards into the conversation, `artifact` publishes a page, `local` serves the click-to-pick page. When it is unset, use `artifact` where Artifacts exist, else `inline`, and confirm once.

**`artifact`.** Publish the click-to-pick page. The author chose a page, so a board posted in the chat is not it:

```
python3 tools/review.py <batch.json> --artifact stories/<slug>/chapters/<ch>/panels/reviews/<batch-stem>-review.html
```

It writes one self-contained page with the takes embedded. Publish that file as an artifact, declare `db` on it once right after the first publish (`docs/know-how/story-tool.md`, *Saved data, declared once*), and give the author the link; republish the same file after a reroll to keep the link. The author picks, marks rerolls, edits text and presses Submit, which saves to the artifact's store as the document `reviews/<batch-stem>`. When they say "picks in", read that document (ArtifactData `get`, collection `reviews`) and write it to `reviews/<batch-stem>.json` in the shape the local page saves, then carry on at step 2. If the document isn't there, the save didn't happen: say so and wait. An author who answers in the chat instead ("s1p1 B") is answered the same way as `inline`.

**`inline`.** Post the batch's contact sheet, `.../candidates/<batch-stem>_sheet.png` (rebuild it any time with `python3 tools/panel_batch.py <batch.json> --sheet-only`). Every take is burned in as `<panel-id> A/B/C`, so the author replies "s2p1 B, s2p2 A, reroll s2p3 — too dark". Write their answer into `reviews/<batch-stem>.json` yourself, in the shape the page saves, then carry on at step 2. Split a long chapter into a few sheets rather than posting a stack of separate images. **Never post takes as loose images:** without the labels burned in, the author has no way to say which one they mean. The first time you show takes inline in a session, add one line: you can make a click-to-pick page if they prefer it. Do not repeat the offer.

**`local`.**

```
python3 tools/review.py <batch.json> [--port 8765]
```

Run it in the background (it serves until stopped) and give the author the local URL it prints. If the port is busy, pick another with `--port`. **Post the contact sheet as well** — `127.0.0.1` cannot be reached from a phone or from a hosted session, and a gate must never depend on a surface the author can't open.

What the author sees: **the whole chapter in reading order** — every scene's panels; already-picked panels shown locked as their chosen image; open panels showing every take, **full image and phone crop side by side**. Per panel: pick a take, mark reroll (with a note on why), edit the caption/balloon text. Plus a notes box. One save writes:

```
stories/<slug>/chapters/<ch>/panels/reviews/<batch-stem>.json
```

Say, briefly, what is waiting and how to answer — pick / reroll / edit text (on the page: press save, then "picks in"). **Then wait.** Don't poll the author, don't pre-pick.

## 2 · Picks in

When the author says so (or asks you to check), read `reviews/<batch-stem>.json`. If it doesn't exist yet, say so — the save didn't happen — and wait again. If it exists, apply it:

- **Picks** — for each picked panel: record in `panels/manifest.md` (panel id → scene → line → chosen candidate file); mark it `"picked": "<take>"` in the batch so the next review renders it locked.
- **Rerolls** — rewrite the panel's `line` **for the reason the author gave**, then regenerate just those panels (a new batch `batch-<stem>-reroll.json` with only the reroll panels plus the locked ones for context, or `tools/generate.py` per panel). Never resend an unchanged line. Common fixes: move the camera for a wrong direction; "in the foreground centre, face clear" plus repeated identity words for a lost character; bind an approved earlier panel as a location reference when a room drifted (see `/kav-panels`, continuity).
- **Text** — the author's text replaces the proposal **verbatim**; fix only obvious typos and flag them. Update `plan.md` and the lettering specs.
- **Notes** — act on each, or ask one question if unclear.

Report back in a few lines: N picked, N rerolling (with the changed reason per panel), text changes applied. Then either run the reroll batch and reopen the review page, or, when every panel is picked, move on to lettering.

## Hard rules

- Never pick for the author unless they explicitly say "you pick" — then say which and why.
- Never letter a panel that isn't picked in a saved review.
- The review JSON is the record of the author's decisions; don't edit it by hand.
