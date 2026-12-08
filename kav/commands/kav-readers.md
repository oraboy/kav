---
name: kav-readers
description: Read how a story's Instagram posts did (likes, comments, views, reach, saves, shares), per post and per chapter, and talk it through with the author. Use when the author types /kav-readers, asks "how did chapter 2 do", "summarize the likes and comments", "which post did best", "what are readers saying", or wants the Instagram numbers for a story.
argument-hint: "[--story <slug>] [question]"
---

# /kav-readers — what the readers did

The posts are the story's first real readers. This command reads their numbers and answers the author's question about them. Reading is safe: nothing is posted, sent or changed on Instagram.

## 1 · Get the numbers

```
python3 tools/instagram.py stats --story <slug> --comments
```

It reads every post recorded in `stories/<slug>/instagram/posts.jsonl`, prints one row per chapter (or per post, for a story made of single posts), and writes the per-post detail and the comment text to `stories/<slug>/instagram/stats.json`. Read that file before you answer.

- **No posts recorded.** The author may have posted by hand. Ask for the links and register each one: `python3 tools/instagram.py link --story <slug> --unit chNN --permalink <url>`. Then run `stats` again.
- **The token is missing or refused.** `docs/know-how/instagram.md` section 2 or 3.
- **Comment text is refused** but the counts work: the token lacks the comments permission. Give the counts and say what is missing.

## 2 · Answer the question

Answer what the author asked first, in a line or two, then the table.

- **Per chapter by default**: posts, likes, comments, views, reach, saves, shares. Per post when they ask about one chapter or about "which panel".
- **Compare like with like.** A post from yesterday and a post from last month are not on the same clock. Say how old each one is when you compare them, and use the earlier snapshots in `stats-history.jsonl` to show growth when there are any.
- **Rates say more than totals** when reach differs: likes, saves and shares per hundred accounts reached. Saves and shares are the stronger signals. A like costs the reader nothing.
- **Small numbers are small numbers.** With a few dozen views, a difference between two chapters is noise. Say so instead of building a theory on it.
- **Quote the readers.** For comments, give the ones that say something about the story, in their own words and their own language, with the handle. Do not sum them up into a mood.
- **What the numbers leave out.** They are organic only: a boosted post shows more in the app. An empty metric is one Instagram did not give, not a zero.

## 3 · What it means for the story

Only when the author asks, or when something is plain: connect a result to the page. Which chapter held readers, which opening panel was swiped past, which question the commenters are carrying. Offer it as a reading, with the number behind it. A note worth keeping goes into the notes inbox with `/kav-note`, on the author's yes.

Readers on Instagram are not a cold read. They chose to look, they saw other posts, and most say nothing. `/kav-panels coldread` stays the check on whether a chapter is clear.

## Hard rules

- Read only. Never reply to, like, hide or delete a comment, and never post from this command.
- Never print or repeat the token.
- Report the numbers as they are. No rounding up, no filling an empty metric, no trend from two data points.
- Commenters are real people. Quote what they wrote in public on the post, and nothing else about them.
