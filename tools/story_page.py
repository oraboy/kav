"""The Story, Storyboard and Produce tabs of the story page (Kav 2.0).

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


# --- review issues -----------------------------------------------------------------

def issues(text):
    """Every '#### R001 · lens · title `[status] date`' block with its body and two fixes."""
    out = []
    blocks = re.split(r"^####\s+", text, flags=re.M)[1:]
    for b in blocks:
        head, _, body = b.partition("\n")
        status = ""
        m = re.search(r"`\[([^\]]+)\]([^`]*)`", head)
        if m:
            status = (m.group(1) + m.group(2)).strip()
            head = head[:m.start()].strip()
        parts = [p.strip() for p in head.split("·")]
        fixes = dict(re.findall(r"^-\s*\*\*Fix ([AB]):\*\*\s*(.+)$", body, re.M))
        prose = "\n".join(l for l in body.splitlines() if l.strip() and not re.match(r"^-\s*\*\*Fix [AB]", l)).strip()
        out.append({"id": parts[0] if parts else "", "lens": " · ".join(parts[1:-1]) if len(parts) > 2 else "",
                     "title": parts[-1] if len(parts) > 1 else "", "status": status or "open",
                     "body": prose, "a": fixes.get("A", ""), "b": fixes.get("B", "")})
    return out


def issues_html(items):
    if not items:
        return '<p class="none">No issues.</p>'
    out = []
    for i in items:
        st = i["status"].lower()
        open_ = st.split()[0] == "open"
        state = "open" if open_ else ("dismissed" if ("dismiss" in st or "undone" in st) else "fixed")
        used = "B" if re.search(r"(applied|fixed):\s*b\b", st) else ("A" if re.search(r"(applied|fixed):\s*a\b", st) else "")
        fixes = "".join(
            f'<li class="{"used" if k == used else ("other" if used else "")}"><b>{k}</b> <span dir="auto">{inline(v)}</span>'
            + ('<span class="tag">applied</span>' if k == used else ('<span class="tag">other option</span>' if used else ""))
            + "</li>" for k, v in (("A", i["a"]), ("B", i["b"])) if v)
        out.append(f'<li class="issue {state}"><div class="ih"><span class="iid">{esc(i["id"])}</span>'
                   f'<span class="lens">{esc(i["lens"])}</span><span class="st">{esc(i["status"])}</span></div>'
                   f'<p class="it" dir="auto">{inline(i["title"])}</p>'
                   + (f'<p class="ib" dir="auto">{inline(i["body"])}</p>' if i["body"] else "")
                   + (f'<ul class="fixes">{fixes}</ul>' if fixes else "") + "</li>")
    return f'<ul class="issues">{"".join(out)}</ul>'


# --- the fortune curve ---------------------------------------------------------------

def curve_svg(points):
    """points: [(label, score 0-100, turn)]. One line, one dot per chapter."""
    pts = []
    for label, score, turn in points:
        try:
            pts.append((label, max(0.0, min(100.0, float(re.findall(r"-?\d+(?:\.\d+)?", score)[0]))), turn))
        except (IndexError, ValueError):
            continue
    if not pts:
        return ""
    w, h, pad = 640, 220, 34
    n = len(pts)
    xs = [64 + (w - 64 - pad) * (i / (n - 1) if n > 1 else 0.5) for i in range(n)]
    ys = [pad + (h - 2 * pad) * (1 - s / 100) for _, s, _ in pts]
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y in zip(xs, ys))
    dots = "".join(f'<g><circle cx="{x:.1f}" cy="{y:.1f}" r="7"><title>{esc(lbl)} · {s:.0f} · {esc(t)}</title></circle>'
                   f'<text x="{x:.1f}" y="{h - 8}" text-anchor="middle">{esc(lbl)}</text></g>'
                   for x, y, (lbl, s, t) in zip(xs, ys, pts))
    return (f'<svg class="curve" viewBox="0 0 {w} {h}" role="img" aria-label="Fortune curve, one point per chapter">'
            f'<line x1="64" x2="{w - pad}" y1="{h / 2}" y2="{h / 2}" class="mid"/>'
            f'<text x="6" y="{pad}" class="ax">best</text><text x="6" y="{h - pad}" class="ax">worst</text>'
            f'<polyline points="{line}"/>{dots}</svg>')


# --- tabs ------------------------------------------------------------------------------

def story_tab(sd, slug, cmdbox, playground=False):
    story = read(sd / "story.md")
    if not story.strip():
        return ('<p class="lead">No story yet. Give Kav your story (the whole thing, an outline, or chapter 1) '
                'and it reads it back and reviews it here.</p>' + cmdbox(f"/kav-story {slug}"))
    s = sections(story)
    head = story.split("\n## ", 1)[0]
    meta = " · ".join(v for v in (field(head, "Start"), field(head, "Status")) if v)
    summary = s.get("Summary", "")
    out = [f'<p class="meta">{inline(meta)}</p>' if meta else ""]
    pitch = field(summary, "Pitch line")
    if pitch:
        out.append(f'<p class="lead" dir="auto">{inline(pitch)}</p>')
    for lbl in ("Synopsis", "Main character", "Format", "World & era", "Declared unknowns"):
        v = field(summary, lbl)
        if v:
            out.append(f'<p dir="auto"><b>{esc(lbl)}:</b> {inline(v)}</p>')
    if playground:
        if not pitch and summary:
            out.append(f'<p class="lead" dir="auto">{inline(summary)}</p>')
        out.append('<p class="none">A playground has no review and no storyboard: make panels freely.</p>')
        return "".join(out)
    shape = s.get("Shape", "")
    if shape:
        sentence = next((l for l in shape.splitlines() if l.strip() and not l.startswith(("|", "**"))), "")
        pts = [(f"ch{r[0]}" if r[0].isdigit() else r[0], r[1], r[2] if len(r) > 2 else "") for r in table(shape) if len(r) >= 2]
        out.append('<h3>Shape</h3>' + (f'<p dir="auto">{inline(sentence)}</p>' if sentence else "") + curve_svg(pts))
        big = field(shape, "Bigger curve")
        if big:
            out.append(f'<p class="meta" dir="auto"><b>Bigger curve:</b> {inline(big)}</p>')
    io = s.get("I/O", "")
    if io:
        out.append("<h3>Intention and obstacle</h3>" + "".join(
            f'<p dir="auto"><b>{lbl}:</b> {inline(field(io, lbl))}</p>' for lbl in ("Intention", "Obstacle", "Strands")
            if field(io, lbl)))
    review = s.get("Review", "")
    if review:
        holds = re.search(r"###\s*What holds\s*\n(.*?)(?=\n###|\Z)", review, re.S)
        items = issues(review)
        n_open = sum(i["status"].lower().startswith("open") for i in items)
        n_applied = sum(bool(re.match(r"(applied|fixed|edited)", i["status"].lower())) for i in items)
        out.append("<h3>Kav's review " + (f'<span class="pill">{n_applied} change{"s" if n_applied != 1 else ""} made</span>' if n_applied else "")
                   + (f'<span class="pill">{n_open} open</span>' if n_open else "") + "</h3>")
        if holds:
            out.append('<ul class="holds">' + "".join(f'<li dir="auto">{inline(l.lstrip("-* "))}</li>'
                                                     for l in holds.group(1).splitlines() if l.strip()) + "</ul>")
        out.append(issues_html(items))
        if n_open:
            out.append('<p class="alt">Tell Kav what to do with the open issues, in the chat:</p>'
                       + cmdbox(f"/kav-story {slug}"))
    return "".join(out)


def storyboard_tab(sd, slug, cmdbox):
    cards = sorted((sd / "storyboard").glob("ch[0-9]*.md")) if (sd / "storyboard").is_dir() else []
    if not cards:
        return ('<p class="lead">No storyboard yet. Once the story review is done, Kav breaks each chapter into scenes '
                'and panels here.</p>' + cmdbox(f"/kav-story {slug} ch01"))
    out = []
    for c in cards:
        t = read(c)
        ch = c.stem
        m = re.search(r"^#\s*Ch\s*\d+\s*[—–-]\s*(.+)$", t, re.M)
        title = m.group(1).strip() if m else ""
        status = field(t, "Status")
        run = field(t, "Run with it")
        bits = [("Point on the curve", field(t, "Point on the curve")), ("Intention and obstacle", field(t, "Chapter I/O")),
                ("Synopsis", field(t, "Synopsis"))]
        scenes = re.split(r"^###\s+", sections(t).get("Scenes", ""), flags=re.M)[1:]
        if not scenes:  # a 1.x chapter card: no scene list yet
            rows = '<p class="none">A chapter card from Kav 1.x, with no scenes yet.</p>' + cmdbox(f"/kav-story {slug} {ch}")
        else:
            li = []
            for sc in scenes:
                name, _, body = sc.partition("\n")
                link = field(body, "Link")
                hinge = field(body, "Hinge")
                panels = field(body, "Panels")
                added = field(body, "Added")
                split = ""
                pm = re.match(r"(\d+)\s*[—–-]?\s*(.*)", panels)
                n = int(pm.group(1)) if pm else 1
                if n > 1:
                    split = f'<p class="split" dir="auto"><b>{n} panels:</b> {inline(pm.group(2))}</p>'
                li.append(
                    '<li class="scene">' + (f'<span class="link {esc(link.split()[0].lower())}">{esc(link)}</span>' if link else "")
                    + f'<b dir="auto">{inline(name)}</b>'
                    + (f'<span class="hinge" dir="auto">{inline(hinge)}</span>' if hinge else "")
                    + (f'<p dir="auto">{inline(field(body, "What happens"))}</p>' if field(body, "What happens") else "")
                    + (f'<p class="txt" dir="auto">{inline(field(body, "Text"))}</p>' if field(body, "Text") else "")
                    + split + (f'<p class="added" dir="auto">Added scene: {inline(added)}</p>' if added else "") + "</li>")
            rows = f'<ol class="scenes">{"".join(li)}</ol>'
        review = issues(sections(t).get("Review", ""))
        out.append(
            f'<article class="board"><header><h3 dir="auto">{esc(ch[2:])}{" · " + esc(title) if title else ""}</h3>'
            + (f'<span class="pill">{esc(status)}</span>' if status else "")
            + (f'<span class="pill run">Run with it · {esc(run)}</span>' if run and not run.lower().startswith("no") else "")
            + "</header>" + "".join(f'<p dir="auto"><b>{k}:</b> {inline(v)}</p>' for k, v in bits if v)
            + rows + (f'<h4>Review</h4>{issues_html(review)}' if review else "") + "</article>")
    return "".join(out)


def produce_tab(sd, slug, cmdbox, links_in):
    state = read(sd / "story-state.md") or read(sd / "kickoff-state.md")
    out = []
    brief = sd / "package" / "brief.md"
    brief_url = [u for _, u in links_in(state, r"brief")][-1:]
    out.append("<h3>The brief</h3>" + (
        f'<p><a href="{esc(brief_url[0])}" target="_blank" rel="noopener">Read the brief ↗</a></p>' if brief_url else
        ('<p class="none">Written, not published yet.</p>' if brief.is_file() else '<p class="none">Not written yet.</p>')))
    chapters = sorted(d for d in (sd / "chapters").glob("ch[0-9]*") if d.is_dir()) if (sd / "chapters").is_dir() else []
    rows = []
    for d in chapters:
        ch = d.name
        urls = links_in(state, rf"\b{ch}\b") + links_in(read(d / "chapter-state.md"))
        local = (d / "pages" / "reader-story.html").is_file()
        cells = "".join(f'<a href="{esc(u)}" target="_blank" rel="noopener">{esc(lbl)} ↗</a>' for lbl, u in urls
                        if lbl in ("classic", "carousel", "story", "comic", "reader", "site", "published", "instagram"))
        rows.append(f'<li><b>{esc(ch[2:])}</b> ' + (cells or ('<span class="none">readers built, not published</span>'
                                                         if local else '<span class="none">not drawn yet</span>')) + "</li>")
    out.append("<h3>Readers</h3>" + (f'<ul class="readers-list">{"".join(rows)}</ul>' if rows else
                                     '<p class="none">No chapters drawn yet.</p>'))
    trailer = sd / "package" / "trailer.html"
    out.append("<h3>Trailer</h3>" + ('<p>Built.</p>' if trailer.is_file() else '<p class="none">Not built yet.</p>'))
    posts = sd / "instagram" / "posts.jsonl"
    n = len([l for l in read(posts).splitlines() if l.strip()])
    out.append("<h3>Instagram</h3>" + (f'<p>{n} post{"s" if n != 1 else ""}.</p>' if n else '<p class="none">Nothing posted yet.</p>'))
    out.append(cmdbox(f"/kav-produce --story {slug}"))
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
svg.curve{width:100%;max-width:640px;height:auto;display:block;margin:6px 0 10px}
svg.curve polyline{fill:none;stroke:var(--ink);stroke-width:2.5}
svg.curve circle{fill:var(--ready);stroke:var(--surface);stroke-width:2}
svg.curve text{font:12px var(--body);fill:var(--soft)}
svg.curve .mid{stroke:var(--line);stroke-dasharray:4 4}
ul.holds{margin:0 0 10px;padding-inline-start:20px}
ul.holds li{font-size:14.5px;line-height:1.5;margin-bottom:4px}
ul.issues{list-style:none;margin:0;padding:0;display:grid;gap:10px}
ul.fixes li.other{opacity:.62}ul.fixes .tag{margin-inline-start:8px;font-size:11px;padding:1px 7px;border-radius:999px;background:var(--line);color:var(--soft)}ul.fixes li.used .tag{background:var(--ready);color:#fff}
li.issue{background:var(--surface);border-radius:10px;padding:12px 14px;border-inline-start:4px solid var(--wait)}
li.issue.open{border-inline-start-color:#d98a1f}
li.issue.fixed{border-inline-start-color:var(--ready)}
li.issue.dismissed{opacity:.6}
li.issue .ih{display:flex;gap:8px;align-items:baseline;font-size:12px;color:var(--soft)}
li.issue .iid{font-weight:600;color:var(--ink)}
li.issue .st{margin-inline-start:auto}
li.issue .it{font-weight:600;margin:4px 0}
li.issue .ib{font-size:14px;color:var(--soft)}
ul.fixes{list-style:none;margin:6px 0 0;padding:0}
ul.fixes li{font-size:14px;line-height:1.5;margin:3px 0}
ul.fixes b{display:inline-grid;place-items:center;width:20px;height:20px;border-radius:5px;background:var(--line);margin-inline-end:6px;font-size:12px}
article.board{background:var(--surface);border-radius:12px;padding:14px 16px;margin:0 0 16px}
article.board header{display:flex;align-items:baseline;flex-wrap:wrap;gap:4px}
article.board header h3{margin:0 8px 6px 0}
ol.scenes{margin:10px 0 0;padding-inline-start:22px}
li.scene{margin:0 0 12px;font-size:15px}
li.scene p{margin:2px 0}
li.scene .txt{font-style:italic}
li.scene .link{display:inline-block;font-size:11px;letter-spacing:.06em;text-transform:uppercase;padding:1px 7px;border-radius:999px;background:var(--line);margin-inline-end:6px}
li.scene .link.but{background:#f3d9b5;color:#5b3a07}
li.scene .link.therefore{background:#cfe9d8;color:#16502e}
li.scene .link.cut{background:#d9dff3;color:#1d2f6b}
li.scene .hinge{display:block;font-size:12.5px;color:var(--soft)}
li.scene .split{font-size:14px;color:var(--ink);background:var(--bg);border-radius:6px;padding:4px 8px;margin-top:4px}
li.scene .added{font-size:13px;color:#a0620f}
ul.readers-list{list-style:none;padding:0;margin:0}
ul.readers-list li{display:flex;gap:10px;align-items:baseline;padding:4px 0}
ul.readers-list a,.tabpanel a{color:var(--focus);text-decoration:none}
"""
