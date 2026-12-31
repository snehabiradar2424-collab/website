#!/usr/bin/env python3
"""Rebuild the website from the text files.

    python3 sync.py

Reads content/*.txt and events/events.txt, and writes index.html plus one
index.html for each page folder. Needs nothing except Python 3.
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAGES = [("home", "Home"), ("work", "Work"), ("experience", "Experience"), ("events", "Events")]
ICONS = {  # Font Awesome Free brand icons, CC BY 4.0
    "linkedin": ("0 0 448 512", "M416 32L31.9 32C14.3 32 0 46.5 0 64.3L0 447.7C0 465.5 14.3 480 31.9 480L416 480c17.6 0 32-14.5 32-32.3l0-383.4C448 46.5 433.6 32 416 32zM135.4 416l-66.4 0 0-213.8 66.5 0 0 213.8-.1 0zM102.2 96a38.5 38.5 0 1 1 0 77 38.5 38.5 0 1 1 0-77zM384.3 416l-66.4 0 0-104c0-24.8-.5-56.7-34.5-56.7-34.6 0-39.9 27-39.9 54.9l0 105.8-66.4 0 0-213.8 63.7 0 0 29.2 .9 0c8.9-16.8 30.6-34.5 62.9-34.5 67.2 0 79.7 44.3 79.7 101.9l0 117.2z"),
    "x": ("0 0 448 512", "M64 32C28.7 32 0 60.7 0 96L0 416c0 35.3 28.7 64 64 64l320 0c35.3 0 64-28.7 64-64l0-320c0-35.3-28.7-64-64-64L64 32zm297.1 84l-103.8 118.6 122.1 161.4-95.6 0-74.8-97.9-85.7 97.9-47.5 0 111-126.9-117.1-153.1 98 0 67.7 89.5 78.2-89.5 47.5 0zM323.3 367.6l-169.9-224.7-28.3 0 171.8 224.7 26.4 0z"),
}


# ---------- reading the text files ----------

def read_blocks(name):
    """Return one dictionary per block. Lists become Python lists."""
    blocks, block, key = [], {}, None
    for raw in (ROOT / name).read_text(encoding="utf-8").splitlines():
        line = raw.rstrip()
        if line == "---":
            if block:
                blocks.append(block)
            block, key = {}, None
        elif not line.strip() or line.startswith("#"):
            continue
        elif line.lstrip().startswith("- ") and key:
            if not isinstance(block[key], list):
                block[key] = []
            block[key].append(line.lstrip()[2:].strip())
        elif re.match(r"\w+:", line):
            key, value = line.split(":", 1)
            block[key] = value.strip()
        else:
            raise SystemExit(f"{name}: I can't read this line:\n  {line}")
    if block:
        blocks.append(block)
    return blocks


# ---------- turning text into HTML ----------

def page_file(page):
    return "index.html" if page == "home" else f"{page}/index.html"


def rich(text, up):
    """Escape the text, then apply **bold**, _italic_, ==highlight== and links."""
    def link(match):
        label, target = match.groups()
        if target.startswith("page:"):
            target = up + page_file(target[5:])
        elif not re.match(r"(https?://|mailto:)", target):
            return match.group(0)
        return f'<a href="{target}">{label}</a>'
    text = html.escape(text, quote=True)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", link, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"==(.+?)==", r"<mark>\1</mark>", text)
    return re.sub(r"(?<!\w)_([^_<>]+)_(?!\w)", r"<em>\1</em>", text)


def as_list(value):
    return value if isinstance(value, list) else [value] if value else []


def paragraphs(items, up):
    return "\n".join(f"<p>{rich(t, up)}</p>" for t in as_list(items))


def bullets(items, up, css=""):
    attr = f' class="{css}"' if css else ""
    rows = "\n".join(f"  <li>{rich(t, up)}</li>" for t in as_list(items))
    return f"<ul{attr}>\n{rows}\n</ul>" if rows else ""


def section(title, body):
    return f"<section>\n<h2>{html.escape(title)}</h2>\n{body}\n</section>" if body else ""


def split(title, aside, body, css=""):
    """Heading (and an optional note) on the left, content on the right."""
    return (f'<section class="split{css}">\n<div class="side">\n<h2>{html.escape(title)}</h2>\n{aside}\n</div>\n'
            f'<div>\n{body}\n</div>\n</section>') if body else ""


def centred(title, note, body):
    """Large centred heading with a short line under it."""
    return f'<section>\n<div class="centred">\n<h2>{html.escape(title)}</h2>\n<p>{note}</p>\n</div>\n{body}\n</section>' if body else ""


def rows(items, up):
    """Ruled rows. "**Title:** text" or "**Title.** text" puts the title on its own line."""
    out = []
    for item in as_list(items):
        m = re.match(r"\*\*(.+?)[:.]?\*\*\s*(.+)", item)
        text = m[2][0].upper() + m[2][1:] if m else item
        out.append(f'<li>{f"<h3>{rich(m[1], up)}</h3>" if m else ""}<p>{rich(text, up)}</p></li>')
    return '<ul class="rows">\n' + "\n".join(out) + "\n</ul>" if out else ""


def logo(j, up):
    """The company's logo on a small tile, or its first letter when there is no logo file."""
    dark = {"dark": " dark", "full": " cover"}.get(j.get("logo_background"), "")
    inside = (f'<img src="{up}logos/{html.escape(j["logo"], quote=True)}" alt="">' if j.get("logo")
              else html.escape(j["org"][0]))
    return f'<span class="logo{dark}" aria-hidden="true">{inside}</span>'


def job_box(j, up):
    return (f'<details class="box">\n<summary>{logo(j, up)}\n<h3>{rich(j["org"], up)}</h3>\n'
            f'<span class="role">{rich(j["title"], up)}</span>\n<time>{rich(j["dates"], up)}</time>\n'
            f'<span class="sum">{rich(j["summary"], up)}</span>\n<span class="more"></span></summary>\n'
            f'<div class="full">\n<p>{rich(j["about"], up)}</p>\n<h4>What I did</h4>\n{bullets(j["points"], up)}\n</div>\n</details>')


def company_list(me):
    """The companies in profile.txt, each written as  name | logo file | background."""
    out = {}
    for row in as_list(me["companies"]):
        name, file, back = ([p.strip() for p in row.split("|")] + ["", ""])[:3]
        out[name] = {"org": name, "logo": file, "logo_background": back}
    return out


def companies(me, up):
    cells = "\n".join(f'<li>{logo(c, up)}<b>{rich(c["org"], up)}</b></li>' for c in company_list(me).values())
    return (f'<section class="partners">\n<div>\n<h2>{html.escape(me["companies_title"])}</h2>\n<p>{rich(me["companies_text"], up)}</p>\n</div>\n'
            f'<ul class="logos">\n{cells}\n</ul>\n</section>')


def works(events):
    """Six large photos, name on the left and short labels on the right."""
    out = []
    for e in events:
        labels = "".join(f"<span>{rich(t.strip(), '')}</span>" for t in e.get("labels", "").split(","))
        out.append(f'<article>\n<img src="events/photos/{html.escape(photo_names(e)[0], quote=True)}" alt="{html.escape(e["title"], quote=True)}"'
                   f' style="object-position:{html.escape(e.get("position", "50%"), quote=True)}" loading="lazy">\n'
                   f'<div><h3>{rich(e["title"], "")}</h3><p>{labels}</p></div>\n</article>')
    return '<div class="works">\n' + "\n".join(out) + "\n</div>"


def service_rows(services):
    """The numbered list on the Home page: each with up to three photos."""
    out = []
    for n, s in enumerate(services, 1):
        pics = "".join(f'<img src="events/photos/{html.escape(p, quote=True)}" alt="" loading="lazy">' for p in photo_names(s)[:3])
        out.append(f'<li><span class="no">[{n:02}]</span><div><h3>{rich(s["title"], "")}</h3><p>{rich(s["text"], "")}</p></div>'
                   f'<span class="thumbs">{pics}</span></li>')
    return '<ol class="services">\n' + "\n".join(out) + "\n</ol>"


def feedback(items):
    """What people said. Longer recommendations open in place."""
    out = []
    for i in items:
        full = "".join(f"<p>{html.escape(t)}</p>" for t in as_list(i.get("full")))
        full = f'<details><summary></summary>{full}</details>' if full else ""
        initials = "".join(w[0] for w in i["name"].split()[:2])
        out.append(f'<li><blockquote><p class="lead">{html.escape(i["quote"])}</p>{full}</blockquote>\n<div class="who">'
                   f'<span class="face" aria-hidden="true">{html.escape(initials)}</span>'
                   f'<span><b>{html.escape(i["name"])}</b>{html.escape(i["relation"])}</span></div></li>')
    return '<ul class="feedback">\n' + "\n".join(out) + "\n</ul>"


def questions(items, up):
    return '<div class="folds">\n' + "\n".join(
        f'<details{" open" if n == 0 else ""}><summary><h3>{rich(q["question"], up)}</h3></summary><p>{rich(q["answer"], up)}</p></details>'
        for n, q in enumerate(items)) + "\n</div>"


def news(events):
    """Three bordered cards: photo, date and place, title, one line."""
    out = []
    for e in events:
        place, _, date = e["venue"].partition(", ")
        meta = "".join(f"<span>{rich(t, '')}</span>" for t in ((date, place) if date else (place,)))
        out.append(f'<article>\n<img src="events/photos/{html.escape(photo_names(e)[0], quote=True)}" alt="{html.escape(e["title"], quote=True)}" loading="lazy">\n'
                   f'<div><p class="when">{meta}</p><h3>{rich(e["title"], "")}</h3><p>{rich(e.get("text", ""), "")}</p></div>\n</article>')
    return '<div class="news">\n' + "\n".join(out) + "\n</div>"


def work_section(block, up):
    facts = [row.split("|", 1) for row in as_list(block.get("facts"))]
    facts = "\n".join(f"<div><dt>{rich(n.strip(), up)}</dt><dd>{rich(what.strip(), up)}</dd></div>" for n, what in facts)
    facts = f'<dl class="facts">\n{facts}\n</dl>\n' if facts else ""
    return split(block["title"], f'<p>{rich(block["text"], up)}</p>', facts + rows(block["points"], up))


def photo_names(event):
    return [n.strip() for n in event.get("photos", "").split(",") if n.strip()]


def card(event, up):
    """One event. On the Home page only the first photo is shown."""
    names, home = photo_names(event), up == ""
    title = html.escape(event["title"], quote=True)
    if not home:
        for name in names:
            if not (ROOT / "events" / "photos" / name).exists():
                print(f'  Note: events/photos/{name} is missing ("{event["title"]}")')
    photos = "".join(f'<img src="{up}events/photos/{html.escape(n, quote=True)}" alt="{title}, photo {i}" loading="lazy">'
                     for i, n in enumerate(names[:1] if home else names, 1))
    if len(names) > 1 and not home:
        photos = (f'<div class="photos" tabindex="0" role="group" aria-label="Photos of {title}">{photos}</div>\n'
                  f'<span class="count">{len(names)} photos</span>')
    photos = f'<div class="frame">{photos}</div>\n' if photos else ""
    tag = f'\n<span class="tag">{rich(event["tag"], up)}</span>' if event.get("tag") else ""
    text = f'\n<p class="text">{rich(event["text"], up)}</p>' if event.get("text") and not home else ""
    link = f'\n<p class="text">{rich("[See more](" + event["link"] + ")", up)}</p>' if event.get("link") and not home else ""
    return (f'<article class="card">\n{photos}<div class="body">\n<h3>{rich(event["title"], up)}</h3>\n'
            f'<p class="venue">{rich(event["venue"], up)}</p>{tag}{text}{link}\n</div>\n</article>')


def cards(events, up):
    return '<div class="cards">\n' + "\n".join(card(e, up) for e in events) + "\n</div>"


# ---------- the pages ----------

def footer(me, up):
    name, mail = html.escape(me["name"]), html.escape(me["email"], quote=True)
    links = [f'<a href="{up}{page_file(p)}">{l}</a>' for p, l in PAGES]
    social = [(key, label, html.escape(me[key], quote=True)) for key, label in (("linkedin", "LinkedIn"), ("x", "X (Twitter)")) if me.get(key)]
    icons = "".join(f'<a href="{url}" aria-label="{label}"><svg viewBox="{ICONS[key][0]}" aria-hidden="true"><path d="{ICONS[key][1]}"/></svg></a>'
                    for key, label, url in social)
    found = "".join(f'<a href="{url}">{label}</a>' for key, label, url in social)
    return f"""<footer class="foot" id="contact"><div class="in">
<div class="ask">
<h2>{html.escape(me["footer_title"])}</h2>
<a class="button" href="mailto:{mail}">Email me</a>
<div class="icons">{icons}</div>
</div>
<div>
<a class="mail" href="mailto:{mail}"><span>{mail}</span><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 19 19 5M7 5h12v12" fill="none" stroke="currentColor" stroke-width="2.6"/></svg></a>
<div class="cols">
<div><p>Main Pages</p>{"".join(links[:2])}</div>
<div><p>More Pages</p>{"".join(links[2:])}</div>
<div><p>Find Me On</p>{found}</div>
</div>
</div>
</div></footer>"""


def shell(me, page, body):
    up = "" if page == "home" else "../"
    label = dict(PAGES)[page]
    title = f'{me["name"]}, {me["tagline"]}' if page == "home" else f'{label}, {me["name"]}'
    title, desc = html.escape(title, quote=True), html.escape(me[f"{page}_description"], quote=True)
    site = f'https://{me["domain"]}/'
    url = site if page == "home" else f"{site}{page}/"
    name = html.escape(me["name"])
    nav = "\n".join(f'<a href="{up}{page_file(p)}"{" aria-current=page" if p == page else ""}>{l}</a>' for p, l in PAGES)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}og.png">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{up}styles.css">
</head>
<body>
<!-- Made by sync.py from the text files. Edit those, not this page. -->
<nav class="site-nav" aria-label="Main"><div class="in">
<span class="pages">
{nav}
</span>
<a class="button" href="#contact">Contact</a>
</div></nav>
<main{' class="home"' if page == "home" else ""}>
{body}
</main>
{footer(me, up)}
</body>
</html>
"""


def lead(me, page):
    return f'<header class="top">\n<h1>{dict(PAGES)[page]}</h1>\n<p>{rich(me[page + "_lead"], "../")}</p>\n</header>'


def build():
    me = read_blocks("content/profile.txt")[0]
    jobs, skills = read_blocks("content/experience.txt"), read_blocks("content/skills.txt")
    services, events = read_blocks("content/services.txt"), read_blocks("events/events.txt")
    up, name = "../", html.escape(me["name"], quote=True)

    meta = "\n".join("<div><dt>{}</dt><dd>{}</dd></div>".format(*(html.escape(p.strip()) for p in row.split("|", 1))) for row in as_list(me["meta"]))
    hero = (f'<header class="hero">\n<h1 class="fit"><span>{name}</span></h1>\n<dl class="meta">\n{meta}\n</dl>\n'
            f'<p class="statement">[{html.escape(me["statement"])}]</p>\n</header>')
    portrait = (f'<figure class="portrait"><img src="content/{html.escape(me["photo"], quote=True)}" alt="{name}"></figure>'
                if me.get("photo") else "")
    pick = lambda key: sorted((e for e in events if photo_names(e) and e.get(key)), key=lambda e: e[key])
    home = "\n".join([
        hero, portrait,
        centred("Selected Works", html.escape(me["works_text"]), works(pick("work"))),
        centred("Services", rich(me["services_text"], ""), service_rows(services)),
        companies(me, ""),
        centred("Highlights", rich(me["highlights_text"], ""), feedback(read_blocks("content/highlights.txt"))),
        '<section class="faq">\n<div>\n<h2>FAQ</h2>\n<p>' + rich(me["faq_text"], "") + '</p>\n</div>\n' + questions(read_blocks("content/faq.txt"), "") + '\n</section>',
        centred("Events", rich(me["news_text"], ""), news(pick("news")))])

    school = [[p.strip() for p in row.split("|")] for row in as_list(me["education"])]
    school = '<ul class="rows">' + "".join(f"<li><h3>{rich(t, up)}</h3><p>{rich(o, up)}, {rich(d, up)}</p></li>" for t, o, d in school) + "</ul>"
    work = "\n".join([lead(me, "work"), companies(me, up)] + [work_section(b, up) for b in read_blocks("content/work.txt")])

    history = '<section>\n<h2>Work history</h2>\n<div class="boxes">\n' + "\n".join(job_box(j, up) for j in jobs) + "\n</div>\n</section>"
    groups = "\n".join(f'<h3>{rich(s["heading"], up)}</h3>\n{bullets(s["tags"], up, "tags")}' for s in skills)
    experience = "\n".join([lead(me, "experience"), history, split("Skills", "", groups), split("Education", "", school)])

    def group(heading):
        mine = [e for e in events if e["section"] == heading]
        return section(heading, cards([e for e in mine if photo_names(e)] + [e for e in mine if not photo_names(e)], up))
    happenings = "\n".join([lead(me, "events")] + [group(h) for h in dict.fromkeys(e["section"] for e in events)])

    return {page: shell(me, page, body) for page, body in (("home", home), ("work", work),
            ("experience", experience), ("events", happenings))}


if __name__ == "__main__":
    for page, text in build().items():
        target = ROOT / page_file(page)
        target.parent.mkdir(exist_ok=True)
        target.write_text(text, encoding="utf-8")
        print("Built", page_file(page))
