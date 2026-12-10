"""The Story, Storyboard and Production tabs of the story page (Kav 2.0).

Read from the story's files: story.md (summary, shape and curve, intention and obstacle,
the review), storyboard/chNN.md (scenes, links, panel splits, issues), story-state.md
(links) and the chapters' readers. build_map.py puts them beside the tile rows it already
draws (Style, Cast & Places, Panels) and the Notes tab.
"""
import html
import re
from pathlib import Path


def esc(s):
    return html.escape(str(s), quote=True)


def read(p):
    try:
        return Path(p).read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        return ""


def inline(s):
    """Escape, then keep **bold** and `code` from the markdown."""
    s = esc(s.strip())
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    return s


def sections(text):
    """{'Summary': body, ...} for every '## ' heading."""
    out, name, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^##\s+(.+?)\s*$", line)
        if m and not line.startswith("###"):
            if name:
                out[name] = "\n".join(buf).strip()
            name, buf = m.group(1).strip(), []
        elif name:
            buf.append(line)
    if name:
        out[name] = "\n".join(buf).strip()
    return out


def field(text, label):
    m = re.search(r"\*\*" + re.escape(label) + r":\*\*\s*(.+?)(?=\s*·\s*\*\*|\n|$)", text)
    return m.group(1).strip() if m else ""


def table(text):
    rows = []
    for line in text.splitlines():
        if not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if all(re.fullmatch(r":?-+:?", c) or not c for c in cells):
            continue
        rows.append(cells)
    return rows[1:] if rows else []


# --- language -------------------------------------------------------------------

LABELS = {
    "en": {"protagonist": "Protagonist", "intention": "Intention", "obstacle": "Obstacle", "curve": "Fortune curve",
           "tap": "Higher is better for the protagonist. Tap a point to see what moves the curve there.",
           "chapters": "Chapters", "review": "Kav review", "edits": "Edits I made", "notes": "Notes",
           "other": "Other option", "chapter": "Chapter", "seen": "What we see", "panels": "panels",
           "added": "Added by Kav", "therefore": "Therefore", "but": "But", "then": "And then", "cut": "Cut to",
           "approved": "approved", "draft": "waiting for your approval", "noboard": "No storyboard yet.",
           "nostory": "No story yet. Give Kav your story (the whole thing, an outline, or chapter 1) and it reads it here.",
           "undo": "To undo an edit or see its other option, tell Kav in the chat:", "undone": "undone",
           "playground": "A playground has no review and no storyboard: make panels freely.",
           "watch": "Watch the idea behind this check", "original": "The original story"},
    "he": {"protagonist": "גיבור/ה", "intention": "כוונה", "obstacle": "מכשול", "curve": "עקומת המזל",
           "tap": "גבוה יותר זה טוב יותר לגיבור/ה. הקישו על נקודה כדי לראות מה מזיז את העקומה שם.",
           "chapters": "פרקים", "review": "הסקירה של Kav", "edits": "שינויים שעשיתי", "notes": "הערות",
           "other": "אפשרות אחרת", "chapter": "פרק", "seen": "מה רואים", "panels": "פאנלים",
           "added": "נוסף על ידי Kav", "therefore": "לכן", "but": "אבל", "then": "ואז", "cut": "קאט",
           "approved": "מאושר", "draft": "ממתין לאישור שלך", "noboard": "עוד אין סטוריבורד.",
           "nostory": "עוד אין סיפור. תנו ל-Kav את הסיפור (כולו, תקציר, או פרק 1) והוא יקרא אותו כאן.",
           "undo": "כדי לבטל שינוי או לראות אפשרות אחרת, כתבו ל-Kav בצ'אט:", "undone": "בוטל",
           "playground": "למגרש משחקים אין סקירה ואין סטוריבורד: יוצרים פאנלים בחופשיות.",
           "watch": "לצפייה ברעיון שמאחורי הבדיקה", "original": "הסיפור המקורי"},
}
# Where each check comes from: a short video (the same ones Pocket Kav links).
WATCH = {"io": "https://www.youtube.com/watch?v=hBaKMedzaXc",      # Aaron Sorkin on intention and obstacle
         "flow": "https://www.youtube.com/watch?v=vGUNqq3jVLg",    # Trey Parker and Matt Stone: therefore and but
         "curve": "https://www.youtube.com/watch?v=oP3c1h8v2ZQ"}   # Kurt Vonnegut on the shapes of stories
SHAPES = {"he": {"Man in a Hole": "אדם בבור", "Boy Meets Girl": "נער פוגש נערה", "Cinderella": "סינדרלה",
               "From Bad to Worse": "מרע לגרוע"}}
TABS = {"en": {}, "he": {"story": "סיפור", "storyboard": "סטוריבורד", "style": "סגנון", "cast": "דמויות ומקומות",
                         "panels": "פאנלים", "produce": "הפקה", "notes": "הערות"}}


def story_lang(sd):
    """'he', 'en', …: story.md's Language field, story.json's lang, or the script of the story itself."""
    m = re.search(r"\*\*Language:\*\*\s*([A-Za-z-]+)", read(Path(sd) / "story.md"))
    if m:
        return m.group(1).lower()[:2]
    meta = read(Path(sd) / "story.json")
    m = re.search(r'"lang"\s*:\s*"([a-z]{2})', meta)
    if m:
        return m.group(1)
    text = read(Path(sd) / "source-story.md")[:4000]
    return "he" if len(re.findall(r"[\u0590-\u05FF]", text)) > len(text) / 10 else "en"


def is_rtl(lang):
    return lang in ("he", "ar", "fa", "ur", "yi")


def L(lang):
    """The Story Tool's own words. Always English (Oren, Dec 2026): only the story's own text
    (captions, intention, beats, review lines, names) follows the book's language, each piece
    with dir="auto". The Hebrew labels are kept for a future language setting."""
    return LABELS["en"]


# --- review issues -----------------------------------------------------------------

def issues(text):
    """Every '#### R001 · where · title `[status] date`' block with its body and two fixes."""
    out = []
    for block in re.split(r"^####\s+", text, flags=re.M)[1:]:
        head, _, body = block.partition("\n")
        status = ""
        m = re.search(r"`\[([^\]]+)\]`?\s*(.*)$", head)
        if m:
            status = (m.group(1) + " " + m.group(2)).strip()
            head = head[:m.start()].strip()
        parts = [p.strip() for p in head.split("·")]
        a = re.search(r"\*\*Fix A:\*\*\s*(.+)", body)
        b = re.search(r"\*\*Fix B:\*\*\s*(.+)", body)
        rest = "\n".join(l for l in body.splitlines() if l.strip() and not re.match(r"\s*-\s*\*\*Fix [AB]:", l)).strip()
        out.append({"id": parts[0], "where": " · ".join(parts[1:-1]), "title": parts[-1] if len(parts) > 1 else "",
                    "status": status or "open", "body": rest, "a": a.group(1).strip() if a else "",
                    "b": b.group(1).strip() if b else ""})
    return out


def edit_html(i, lb):
    st = i["status"].lower()
    undone = "undone" in st or "dismiss" in st
    used = "B" if re.search(r"(applied|fixed):\s*b\b", st) else "A"
    other = i["a"] if used == "B" else i["b"]
    more = (f'<p class="why" dir="auto">{inline(i["body"])}</p>' if i["body"] else "") + \
        (f'<p class="other" dir="auto"><b>{lb["other"]}:</b> {inline(other)}</p>' if other else "")
    tag = f'<span class="tag">{lb["undone"]}</span>' if undone else ""
    head = (f'<span class="iid">{esc(i["id"])}</span>' + (f'<span class="where">{esc(i["where"])}</span>' if i["where"] else "")
            + f'<span dir="auto">{inline(i["title"])}</span>{tag}')
    if more:
        return f'<li class="{"undone" if undone else ""}"><details><summary>{head}</summary>{more}</details></li>'
    return f'<li class="{"undone" if undone else ""}">{head}</li>'


def review_html(story, lb, slug, cmdbox, cdir=""):
    """cdir: the story's direction for its own text ("rtl" for Hebrew), the interface staying LTR."""
    d = f' dir="{cdir}"' if cdir else ' dir="auto"'
    """One "Kav review" block: checks, the edits Kav made, notes. Reads the 2.0 layout, and the older '## Review'."""
    s = sections(story)
    body = s.get("Kav review") or s.get("Review") or ""
    if not body.strip():
        return ""
    sub = {}
    for part in re.split(r"^###\s+", body, flags=re.M)[1:]:
        name, _, rest = part.partition("\n")
        sub[name.strip().lower()] = rest
    checks = [l.strip().lstrip("-*").strip().lstrip("✓").strip() for l in sub.get("checks", sub.get("what holds", "")).splitlines()
              if l.strip().startswith(("-", "*"))]
    edits = issues(sub.get("edits i made", "") or sub.get("issues", "") or body)
    notes = [l.strip().lstrip("-*").strip() for l in sub.get("notes", "").splitlines() if l.strip().startswith(("-", "*"))]
    out = [f'<section class="kavreview"><h3>{lb["review"]}</h3>']
    if checks:
        lis = []
        for c in checks:  # "io: …", "flow: …", "curve: …" get the video behind the check
            m = re.match(r"(io|flow|moment|captions|curve)\s*:\s*(.*)", c, flags=re.S)
            key, text = (m.group(1), m.group(2)) if m else ("", c)
            watch = (f' <a class="watch" href="{WATCH[key]}" target="_blank" rel="noopener">{esc(lb["watch"])}</a>'
                     if key in WATCH else "")
            lis.append(f'<li{d}><span class="mk">✓</span>{inline(text)}{watch}</li>')
        out.append('<ul class="checks">' + "".join(lis) + "</ul>")
    if edits:
        out.append(f'<p class="lbl">{lb["edits"]}</p><ul class="edits">' + "".join(edit_html(i, lb) for i in edits) + "</ul>")
    if notes:
        out.append(f'<p class="lbl">{lb["notes"]}</p><ul class="notes">' + "".join(f'<li{d}>{inline(n)}</li>' for n in notes) + "</ul>")
    if edits:
        out.append(f'<p class="alt">{lb["undo"]}</p>' + cmdbox(f"/kav-story {slug}"))
    return "".join(out) + "</section>"


# --- the fortune curve ---------------------------------------------------------------

def curve_svg(points, lb, rtl=False):
    """points: [(label, score 0-100, beat)]. A smooth line, numbered dots; tap a dot for its beat. No numbers on show."""
    pts = []
    for label, score, beat in points:
        try:
            pts.append((label, max(0.0, min(100.0, float(re.findall(r"-?\d+(?:\.\d+)?", score)[0]))), beat))
        except (IndexError, ValueError):
            continue
    if not pts:
        return ""
    w, h, pad = 600, 200, 26
    n = len(pts)
    xy = [(pad + (w - 2 * pad) * (i / (n - 1) if n > 1 else 0.5), pad + 10 + (h - 2 * pad - 10) * (1 - sc / 100))
          for i, (_, sc, _) in enumerate(pts)]
    if rtl:  # read right to left, like the page: the first scene sits on the right
        xy = [(w - x, y) for x, y in xy]
    d = f"M{xy[0][0]:.1f} {xy[0][1]:.1f}"
    for i in range(n - 1):  # Catmull-Rom to Bezier, so the shape reads as a shape
        p0, p1, p2 = xy[i - 1] if i else xy[i], xy[i], xy[i + 1]
        p3 = xy[i + 2] if i + 2 < n else p2
        d += (f" C{p1[0] + (p2[0] - p0[0]) / 6:.1f} {p1[1] + (p2[1] - p0[1]) / 6:.1f}"
              f" {p2[0] - (p3[0] - p1[0]) / 6:.1f} {p2[1] - (p3[1] - p1[1]) / 6:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    dots = "".join(
        f'<g class="pt" data-beat="{esc(lbl)} · {esc(beat)}" tabindex="0" role="button" aria-label="{esc(lbl)}">'
        f'<title>{esc(lbl)} · {esc(beat)}</title><circle cx="{x:.1f}" cy="{y:.1f}" r="14" class="hit"/>'
        f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" class="dot"/>'
        f'<text x="{x:.1f}" y="{y - 11:.1f}" text-anchor="middle">{esc(re.sub(r"^(S|ch)0?", "", lbl, flags=re.I))}</text></g>'
        for (x, y), (lbl, _, beat) in zip(xy, pts))
    return (f'<div class="curvebox" dir="ltr"><svg class="curve" viewBox="0 0 {w} {h}" role="img" aria-label="{esc(lb["curve"])}">'
            f'<path d="{d}"/>{dots}</svg><p class="beat" dir="auto">{esc(lb["tap"])}</p></div>')


# --- tabs ------------------------------------------------------------------------------

def kv(rows):
    return '<dl class="kv">' + "".join(f'<dt>{esc(k)}</dt><dd dir="auto">{inline(v)}</dd>' for k, v in rows if v) + "</dl>"


def chapter_plan(sd):
    """single (the story is one chapter) or series (chapter 1 of more), or "" when only the author
    can say. An explicit **Chapters:** line wins (story-state.md or story.md); otherwise the start
    style answers it: a full story in one chapter is single, in several chapters a series; an
    outline then chapter 1 is a series; chapter 1 only stays open (Kav asks at the read-out)."""
    state, story = read(Path(sd) / "story-state.md"), read(Path(sd) / "story.md")
    m = re.search(r"(?im)^\**\s*-?\s*\**Chapters:\**\s*(single|series)", state + "\n" + story)
    if m:
        return m.group(1).lower()
    start = (re.search(r"(?im)\*\*Start:\*\*\s*([^·\n*]+)", story) or [None, ""])[1].strip().lower()
    chap = story.split("\n## Chapters", 1)[1].split("\n## ", 1)[0] if "\n## Chapters" in story else ""
    rows = [l for l in chap.splitlines() if re.match(r"\s*\|\s*\d+", l)]
    if start.startswith("outline"):
        return "series"
    if start.startswith("full"):
        return "series" if len(rows) > 1 else "single"
    return ""


def story_tab(sd, slug, cmdbox, playground=False, buttons=None):
    lang = story_lang(sd)
    lb = L(lang)
    story = read(sd / "story.md")
    if not story.strip():
        return f'<p class="lead">{esc(lb["nostory"])}</p>' + cmdbox(f"/kav-story {slug}")
    s = sections(story)
    head = story.split("\n## ", 1)[0]
    who = s.get("Story", "") or s.get("I/O", "") + "\n" + s.get("Summary", "")
    out = []
    interim = field(head, "Interim")
    if interim and not interim.startswith("<"):
        out.append(f'<p class="interim" dir="auto">{inline(interim)}</p>')
    prot = field(who, "Protagonist") or field(who, "Main character")
    if playground:
        summary = s.get("Summary", "")
        if summary:
            out.append(f'<p class="lead" dir="auto">{inline(summary)}</p>')
        out.append(f'<p class="none">{esc(lb["playground"])}</p>')
        return "".join(out)
    io = s.get("Story", "") or s.get("I/O", "")
    out.append(kv([(lb["protagonist"], prot), (lb["intention"], field(io, "Intention")), (lb["obstacle"], field(io, "Obstacle"))]))
    plan = chapter_plan(sd)
    if plan:
        out.append(f'<p class="meta">{"The whole story is one chapter." if plan == "single" else "Chapter 1 of a story with more chapters to come."}</p>')
    else:
        out.append('<p class="interim">Is chapter 1 the whole story, or will more chapters come? Kav needs this for '
                   'the readers: one chapter shows no chapter number, more chapters end on \u201cstay tuned\u201d.</p>')
        if buttons:
            out.append(buttons([("It's the whole story", "produce", "plan single", "/kav-produce plan single"),
                                ("More chapters will come", "produce", "plan series", "/kav-produce plan series")]))
    curve = s.get("Curve", "") or s.get("Shape", "")
    if curve:
        shape = field(curve, "Shape")
        if not shape:  # the older layout: a sentence above the table
            shape = next((l for l in curve.splitlines() if l.strip() and not l.startswith(("|", "**", "("))), "")
        pts = [(r[0] if not r[0].isdigit() else f"ch{r[0]}", r[1], r[2] if len(r) > 2 else "") for r in table(curve) if len(r) >= 2]
        for en, loc in {}.items():  # shape names stay in English with the rest of the interface
            shape = shape.replace(en, loc)
        out.append(f'<h3>{lb["curve"]}</h3>' + (f'<p class="shape" dir="auto">{inline(shape)}</p>' if shape else "") + curve_svg(pts, lb, False))
    chs = table(s.get("Chapters", ""))
    if len(chs) > 1:
        out.append(f'<h3>{lb["chapters"]}</h3><ol class="chlist">' + "".join(
            f'<li dir="auto"><b>{inline(r[1]) if len(r) > 1 else ""}</b> {inline(r[2]) if len(r) > 2 else ""}</li>' for r in chs) + "</ol>")
    out.append(review_html(story, lb, slug, cmdbox, "rtl" if is_rtl(lang) else ""))
    return "".join(out)


def scene_parts(sc):
    name, _, body = sc.partition("\n")
    caption = field(body, "Caption") or field(body, "Text") or field(body, "What happens")
    thought = field(body, "Thought")
    if thought:  # the protagonist's thought, on its own line under the event (Pocket Kav)
        caption = caption + "\n" + thought
    seen = field(body, "What we see") or (field(body, "What happens") if field(body, "Text") else "")
    return name.strip(), body, caption, seen


def storyboard_tab(sd, slug, cmdbox):
    lang = story_lang(sd)
    lb = L(lang)
    cards = sorted((sd / "storyboard").glob("ch[0-9]*.md")) if (sd / "storyboard").is_dir() else []
    if not cards:
        return f'<p class="lead">{esc(lb["noboard"])}</p>' + cmdbox(f"/kav-story {slug}")
    out = []
    for c in cards:
        t = read(c)
        ch = c.stem
        m = re.search(r"^#\s*Ch\s*\d+\s*[—–-]\s*(.+)$", t, re.M)
        title = m.group(1).strip() if m else ""
        status = field(t, "Status")
        ok = status.lower().startswith("approved")
        intent = field(t, "Intention") or field(t, "Chapter I/O")
        scenes = re.split(r"^###\s+", sections(t).get("Scenes", ""), flags=re.M)[1:]
        body = [f'<header><h3 dir="auto">{lb["chapter"]} {int(ch[2:])}{" · " + inline(title) if title else ""}</h3>'
                f'<span class="pill {"ok" if ok else ""}">{esc(lb["approved"] if ok else lb["draft"])}</span></header>',
                kv([(lb["intention"], intent), (lb["obstacle"], field(t, "Obstacle"))])]
        if not scenes:
            body.append('<p class="none">' + esc(lb["noboard"]) + "</p>" + cmdbox(f"/kav-story {slug} {ch}"))
        else:
            html_ = '<ol class="scenes">'
            for k, sc in enumerate(scenes):
                name, sb, caption, seen = scene_parts(sc)
                link = (field(sb, "Link") or "").split()[0].lower() if field(sb, "Link") else ""
                if k and link == "cut":
                    html_ += f'</ol><p class="cutbar">{esc(lb["cut"])}</p><ol class="scenes" start="{k + 1}">'
                pill = f'<span class="link {link}">{esc(lb[link])}</span>' if k and link in ("therefore", "but", "then") else ""
                panels = field(sb, "Panels")
                pm = re.match(r"(\d+)\s*[—–-]?\s*(.*)", panels)
                n = int(pm.group(1)) if pm else 1
                why = pm.group(2).strip() if pm and n > 1 else ""
                seen_html = (f'<p dir="auto">{inline(seen)}</p>' if seen else "") + (
                    f'<p class="split" dir="auto"><b>{n} {lb["panels"]}</b>{" · " + inline(why) if why else ""}</p>' if n > 1 else "")
                added = field(sb, "Added")
                count = f" · {n} {lb['panels']}" if n > 1 else ""
                html_ += ('<li class="scene">' + pill
                          + f'<p class="cap" dir="auto">{"<br>".join(inline(x) for x in caption.splitlines() if x.strip()) or inline(name)}</p>'
                          + (f'<details class="seen"><summary>{lb["seen"]}{count}</summary>{seen_html}</details>' if seen_html else "")
                          + (f'<p class="added" dir="auto"><span class="tag">{lb["added"]}</span> {inline(added)}</p>' if added else "")
                          + "</li>")
            body.append(html_ + "</ol>")
        out.append(f'<section class="chapter">{"".join(body)}</section>')
    src = read(sd / "source-story.md").strip()
    if src:  # the author's text, untouched, folded at the bottom
        src = re.sub(r"^\*Drafted by Kav.*$", "", src, flags=re.M).strip()
        out.append(f'<details class="original"><summary>{esc(lb["original"])}</summary>'
                   + "".join('<p dir="auto">' + "<br>".join(inline(x) for x in par.splitlines()) + "</p>" for par in re.split(r"\n\s*\n", src) if par.strip())
                   + "</details>")
    return "".join(out)


def _published(state, want):
    """[(label, url, access)] for Links lines matching `want`: `- ch01 story (public): https://…`.
    Access is public, shared or private (the default: a new artifact is private to its owner)."""
    out = []
    for line in state.splitlines():
        if not re.search(want, line, re.I):
            continue
        m = re.search(r"([A-Za-z][\w-]*)\s*(?:\(([^)]*)\))?\s*:?\s*(https://[^\s)>`\"'·]+)", line)
        if m:
            acc = (m.group(2) or "") + " " + line[m.end():]
            access = "public" if re.search(r"public", acc, re.I) else "shared" if re.search(r"shared", acc, re.I) else "private"
            out.append((m.group(1).lower(), m.group(3).rstrip(".,"), access))
    return out


ACCESS = {"public": ("Public", "Anyone with the link can read it."),
          "shared": ("Shared", "The people you shared it with can read it."),
          "private": ("Private", "Only you can open it.")}
HOW_TO_PUBLISH = ("To publish: open it, tap Share at the top, and choose who can see it. Kav shows the new status "
                  "here on its next rebuild (or tap Refresh after your next message).")


def _card(label, img, url, access, note="", none="Not on the Story Tool yet"):
    """One produced thing: a thumbnail you click to open, its link and who can see it."""
    pic = f'<img alt="" src="{img}">' if img else '<span class="noimg"></span>'
    if url:
        name, why = ACCESS[access]
        return (f'<figure class="prod"><a href="{esc(url)}" target="_blank" rel="noopener">{pic}</a><figcaption>'
                f'<b>{esc(label)}</b> <span class="acc {access}">{name}</span>'
                f'<a class="url" href="{esc(url)}" target="_blank" rel="noopener">{esc(url)}</a>'
                f'<span class="meta">{why}{"" if access == "public" else " " + HOW_TO_PUBLISH}</span></figcaption></figure>')
    return (f'<figure class="prod">{pic}<figcaption><b>{esc(label)}</b> <span class="acc none">{esc(none)}</span>'
            f'{f"<span class=meta>{note}</span>" if note else ""}</figcaption></figure>')


def produce_tab(sd, slug, cmdbox, links_in, buttons=None, thumb=None):
    """The Production tab: the readers and the trailer, each as a thumbnail that opens it, with its
    link and who can see it; what is ready to make; and one button (or a command) for each job."""
    state = read(sd / "story-state.md") or read(sd / "kickoff-state.md")
    ask = (lambda label, part, field=None: buttons([(label, "produce", part, f"/kav-produce {part}")], field=field)) \
        if buttons else (lambda label, part, field=None: cmdbox(f"/kav-produce {part}"))
    th = (lambda f: thumb(f, 520) if f and Path(f).is_file() else None) if thumb else (lambda f: None)
    chapters = sorted(d for d in (sd / "chapters").glob("ch[0-9]*") if d.is_dir()) if (sd / "chapters").is_dir() else []

    def lettered(d):
        return any((d / "pages").glob("p[0-9]*.png")) or any((d / "panels").glob("p[0-9]*-panel[0-9]*.png"))
    ready = [d for d in chapters if lettered(d)]
    plan = chapter_plan(sd)
    out = ['<p class="lead">Production turns the drawn story into things people read and share: a phone reader '
           'for each chapter, a trailer image, and Instagram posts.</p>']
    banner_at = len(out)
    out.append("")
    # one chapter, or the first of more
    plan_txt = {"single": "This story is one chapter. The readers show no chapter number.",
                "series": "This story is chapter 1 of more. The readers end with \u201cstay tuned for the next chapter\u201d.",
                "": "Is this story one chapter, or the first chapter of more? Tap one."}[plan]
    out.append(f'<p class="meta">{plan_txt}</p>')
    if buttons:
        alt = [("It's one chapter", "plan single")] if plan != "single" else []
        alt += [("More chapters will come", "plan series")] if plan != "series" else []
        out.append(buttons([(lbl, "produce", v, f"/kav-produce {v}") for lbl, v in alt]))
    # readers
    rows, unpublished, published, todo = [], [], [], []
    for d in chapters:
        ch = d.name
        links = {lbl: (u, acc) for lbl, u, acc in _published(state + "\n" + read(d / "chapter-state.md"), rf"\b{ch}\b")}
        built = {k: (d / "pages" / f"reader-{k}.html").is_file() for k in ("story", "comic")}
        car = sorted((d / "pages" / "carousel").glob("*.jpg")) if (d / "pages" / "carousel").is_dir() else []
        pages = sorted((d / "pages").glob("p[0-9]*.png"))
        cover = {"story": car[0] if car else (pages[0] if pages else None), "comic": pages[0] if pages else None}
        if not (built["story"] or built["comic"] or links):
            if d in ready:
                todo.append(d)
                rows.append(f'<h4>Chapter {int(ch[2:4])}</h4><p class="none">Drawn and lettered. The readers are '
                            'made when you say the panels are good.</p>')
            else:
                rows.append(f'<h4>Chapter {int(ch[2:4])}</h4><p class="none">Not drawn yet.</p>')
            continue
        (published if any(k in links for k in ("story", "comic")) else unpublished).append(d)
        cards = "".join(_card(name, th(cover[k]), *(links.get(k, (None, "private"))),
                              note=f"Built on your computer. Open it there: <code>open stories/{esc(slug)}/chapters/{ch}/pages/reader-{k}.html</code>")
                        for k, name in (("story", "Swipe reader"), ("comic", "Comic reader")) if built[k] or k in links)
        head = f"<h4>Chapter {int(ch[2:4])}</h4>" if plan != "single" else ""
        rows.append(f'{head}<div class="prods">{cards}</div>')
    out.append('<h3>Readers</h3><p class="meta">A swipe reader and a comic reader, for the phone. Click a picture to '
               'open it.</p>' + "".join(rows))
    if unpublished:
        out.append(ask("Show the readers here", "readers here"))
    elif todo:
        out.append(ask("Make the readers", "readers"))
    elif published:
        out.append(ask("Make the readers again", "readers"))
    # trailer: one image
    tr = sd / "package" / "trailer.png"
    tl = _published(state, r"trailer")
    out.append('<h3>Trailer</h3><p class="meta">One image to post on Instagram and elsewhere: a hero panel, the '
               'title, a one-liner, and "Made with Kav" at the bottom.</p>')
    if tr.is_file() or tl:
        u, acc = (tl[-1][1], tl[-1][2]) if tl else (None, "private")
        out.append(f'<div class="prods">{_card("Trailer", th(tr), u, acc, none="No link yet", note="Kav gives it a link of its own (private to you) on its next turn, so you can download it or share it.")}</div>')
        if ready:
            out.append(ask("Change the trailer", "trailer", field="What should change? e.g. use panel 7, a shorter line"))
    elif ready:
        out.append('<p class="none">Not made yet.</p>' + ask("Make the trailer", "trailer"))
    else:
        out.append('<p class="none">Made once a chapter is drawn.</p>')
    # instagram
    posts = sd / "instagram" / "posts.jsonl"
    n = len([l for l in read(posts).splitlines() if l.strip()])
    out.append('<h3>Instagram</h3><p class="meta">Post the trailer or panels to your Instagram, then see how the '
               'posts did.</p>'
               + (f'<p>{n} post{"s" if n != 1 else ""}.</p>' if n else '<p class="none">Nothing posted yet.</p>'))
    if ready:
        out.append(ask("Post to Instagram", "post"))
    if n:
        out.append(ask("How did the posts do?", "numbers"))
    # the banner: what is ready, and what to do
    chn = lambda ds: ", ".join(f"chapter {int(d.name[2:4])}" for d in ds)  # noqa: E731
    msg = []
    if published:
        msg.append(f"The readers for {chn(published)} are on the Story Tool: click a picture to open one.")
    if unpublished:
        msg.append(f'The readers for {chn(unpublished)} are built but not on the Story Tool yet. Tap "Show the readers here".')
    if todo:
        msg.append(f"{chn(todo).capitalize()} {'is' if len(todo) == 1 else 'are'} drawn. Tell Kav the panels are good, "
                   "and it makes the readers.")
    if not ready:
        msg.append("Nothing to produce yet. Production opens up once a chapter is drawn and lettered on the Panels tab.")
    elif not plan:
        msg.append("Also tell Kav: is this story one chapter, or the first chapter of more? (buttons below)")
    if ready:
        msg.append('After a tap, write anything in the chat with Kav (even just "go").')
    out[banner_at] = f'<p class="interim">{" ".join(msg)}</p>'
    out.append('<p class="alt">You can also type <code>/kav-produce</code> in the chat, and Kav says what is '
               'ready and asks what to make.</p>')
    return "".join(out)


CSS = """
.tabpanel h3{font-family:var(--display);font-size:30px;line-height:1;margin:22px 0 8px}
.tabpanel h3 .pill{font-family:var(--body);font-size:12px;vertical-align:6px}
.tabpanel p{font-size:15px;line-height:1.6;margin:0 0 8px;unicode-bidi:plaintext}
.tabpanel .lead{font-size:19px;line-height:1.5;margin:0 0 12px}
.tabpanel .meta{color:var(--soft);font-size:13.5px}
.tabpanel .none{color:var(--soft);font-size:14px}
.tabpanel .alt{color:var(--soft);font-size:13.5px;margin-top:10px}
.tabpanel code{background:var(--code);border-radius:4px;padding:0 4px;font-size:.92em}
.pill{display:inline-block;font-size:12px;padding:2px 9px;border-radius:999px;background:var(--line);color:var(--ink);margin-inline-start:8px}
.pill.run{background:var(--ready);color:#fff}
.interim{background:#fff4d6;color:#5b4200;border-radius:10px;padding:10px 14px;font-size:14.5px}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]) .interim{background:#3a3020;color:#f1dfae}}
dl.kv{display:grid;grid-template-columns:max-content 1fr;gap:6px 14px;margin:6px 0 16px;background:var(--surface);border-radius:12px;padding:14px 16px}
dl.kv dt{font-weight:600;color:var(--soft);font-size:14px}
dl.kv dd{margin:0;font-size:15.5px;line-height:1.55}
@media (max-width:520px){dl.kv{grid-template-columns:1fr}dl.kv dd{margin-bottom:6px}}
.shape{color:var(--soft);font-size:14px}
.curvebox{background:var(--surface);border-radius:12px;padding:10px 12px 6px;margin:0 0 16px}
svg.curve{width:100%;height:auto;display:block}
svg.curve path{fill:none;stroke:var(--focus);stroke-width:2.5}
svg.curve .hit{fill:transparent;cursor:pointer}
svg.curve .dot{fill:var(--surface);stroke:var(--focus);stroke-width:2.5}
svg.curve g.on .dot{fill:var(--focus)}
svg.curve text{font:11px var(--body);fill:var(--soft)}
.curvebox .beat{font-size:14px;color:var(--soft);margin:4px 2px 4px;min-height:1.4em}
.curvebox .beat.on{color:var(--ink)}
ol.chlist{margin:0 0 16px;padding-inline-start:22px}
ol.chlist li{margin:3px 0}
section.kavreview{background:var(--surface);border-radius:12px;padding:14px 16px;margin:18px 0 8px}
section.kavreview h3{margin:0 0 8px}
section.kavreview .lbl{font-weight:600;font-size:13.5px;color:var(--soft);margin:12px 0 4px}
ul.checks,ul.edits,ul.notes{list-style:none;margin:0;padding:0}
ul.checks li,ul.edits li,ul.notes li{font-size:14.5px;line-height:1.5;padding:3px 0}
ul.checks .mk{color:var(--ready);font-weight:700;margin-inline-end:8px}
ul.notes li::before{content:"•";margin-inline-end:8px;color:#d98a1f}
.prods{display:flex;flex-wrap:wrap;gap:16px;margin:8px 0 12px}
figure.prod{margin:0;width:260px;background:var(--surface);border-radius:12px;overflow:hidden}
figure.prod img,figure.prod .noimg{display:block;width:100%;aspect-ratio:4/5;object-fit:cover;background:#2a2f38}
figure.prod figcaption{padding:10px 12px;display:flex;flex-direction:column;gap:5px;font-size:14px}
figure.prod .url,figure.prod code{font-size:12px;word-break:break-all}
.acc{display:inline-block;width:max-content;font-size:12px;font-weight:700;padding:1px 9px;border-radius:999px;background:var(--line);color:var(--soft)}
.acc.public{background:var(--ready);color:#fff}.acc.private{background:#dfe6f5;color:#2b4a8a}.acc.shared{background:#f3e2c2;color:#6a4a10}
.tabpanel h4{margin:14px 0 4px;font-size:16px}
.readers-list{list-style:none;padding:0;margin:6px 0 10px}
.readers-list li{margin:6px 0;display:flex;flex-wrap:wrap;align-items:center;gap:8px}
.readers-list a.rd{font-weight:600}
ul.edits li::before{content:"•";margin-inline-end:8px;color:var(--focus)}
ul.edits li.undone{opacity:.55}
ul.edits details{display:inline}
ul.edits summary{cursor:pointer;display:inline;list-style:none}
ul.edits summary::-webkit-details-marker{display:none}
ul.edits .iid{font-weight:600;margin-inline-end:6px;font-size:12px;color:var(--soft)}
ul.edits .where{font-size:12px;color:var(--soft);margin-inline-end:6px}
ul.edits .why,ul.edits .other{font-size:13.5px;color:var(--soft);margin:4px 0 2px 18px}
.tag{display:inline-block;margin-inline-start:8px;font-size:11px;padding:1px 7px;border-radius:999px;background:var(--line);color:var(--soft)}
section.chapter{background:var(--surface);border-radius:14px;padding:16px 18px;margin:0 0 18px}
section.chapter header{display:flex;align-items:baseline;flex-wrap:wrap;gap:6px;margin-bottom:4px}
section.chapter header h3{margin:0}
section.chapter dl.kv{background:var(--bg);margin:6px 0 12px}
.pill.ok{background:var(--ready);color:#fff}
ol.scenes{margin:0;padding-inline-start:26px}
li.scene{margin:0;padding:6px 0}
li.scene::marker{color:var(--soft);font-weight:600}
li.scene .cap{font-size:16px;line-height:1.55;margin:0;white-space:pre-line}
.link{display:table;margin:0 0 4px;font-size:12px;font-weight:600;padding:1px 10px;border-radius:999px;background:var(--line);color:var(--soft)}
.link.therefore{background:#cfe9d8;color:#16502e}
.link.but{background:#f6d2c8;color:#7a2512}
.cutbar{margin:10px 0;padding:4px 0;border-top:3px solid var(--ink);font-size:12px;font-weight:700;letter-spacing:.06em;color:var(--soft)}
details.seen{margin:4px 0 2px}
details.seen summary{cursor:pointer;font-size:13px;color:var(--soft)}
details.seen p{font-size:14px;color:var(--ink);margin:4px 0}
details.original{margin:22px 0 8px;border-top:1px solid var(--line,#ddd);padding-top:10px}
details.original summary{cursor:pointer;font-weight:600}
details.original p{font-size:14px;line-height:1.6;margin:8px 0}
a.watch{font-size:12px;margin-inline-start:8px;color:var(--soft);white-space:nowrap}
li.scene .split{font-size:13.5px;color:var(--soft)}
li.scene .added{font-size:13px;color:#a0620f;margin:2px 0 0}
ul.readers-list{list-style:none;padding:0;margin:0}
ul.readers-list li{display:flex;gap:10px;align-items:baseline;padding:4px 0}
ul.readers-list a,.tabpanel a{color:var(--focus);text-decoration:none}
"""


JS = """
document.querySelectorAll('svg.curve').forEach(svg=>{const box=svg.closest('.curvebox');const out=box&&box.querySelector('.beat');
const pick=g=>{svg.querySelectorAll('g.pt').forEach(x=>x.classList.toggle('on',x===g));if(out){out.textContent=g.dataset.beat;out.classList.add('on')}};
svg.querySelectorAll('g.pt').forEach(g=>{g.addEventListener('click',()=>pick(g));g.addEventListener('keydown',e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();pick(g)}})})});
"""
