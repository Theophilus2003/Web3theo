#!/usr/bin/env python3
"""Builds the static site from _src/content.json.

Run from the repo root:  python3 _src/build.py
Writes index.html (the portfolio index and home story), writing.html,
builds.html, films.html, 404.html, sitemap.xml and robots.txt.
Edit _src/content.json for words. Stickers are drawn in this file.
"""
import json, os, html, datetime, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "_src", "content.json"), encoding="utf-8"))
DUR = json.load(open(os.path.join(ROOT, "_src", "durations.json"), encoding="utf-8"))
S = C["site"]
BASE = S["url"].rstrip("/")
E = html.escape

EMAIL_HTML = "Sodiipoabayomi2003&#64;gmail&#46;com"  # turned into a mailto by assets/js/site.js

# key, label, href, colour class, one line, door image
BANDS = [
    ("writing", "Writing", "/writing", "c-orange", "Long-form pieces on Solana, decentralization and payments.", "/assets/img/writing/from-1-to-100.jpg"),
    ("builds", "Builds", "/builds", "c-yellow", "A card game, an AI agent, a DeFi prototype and open source.", "/assets/img/theophilus-portrait.jpg"),
    ("films", "Films", "/films", "c-blue", "Brand films, launch films and explainers for Web3 teams.", "/videos/gloam-brand-film.jpg"),
    ("about", "About", "/about", "c-pink", "Who he is, what he has won, and how to reach him.", ""),
]
ROLE_OF = {"writing": "Writer", "builds": "Developer", "films": "AI motion video creator"}


def fmt_date(d, f="%b %-d, %Y"):
    return datetime.date.fromisoformat(d).strftime(f)


def mmss(sec):
    sec = int(round(sec))
    return "%d:%02d" % (sec // 60, sec % 60)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


# ---------------------------------------------------------------- stickers (drawn here)
def _burst(n, r1, r2, cx=60, cy=60, rot=0):
    pts = []
    for i in range(n * 2):
        r = r1 if i % 2 == 0 else r2
        a = math.pi * i / n + rot
        pts.append("%.1f,%.1f" % (cx + r * math.cos(a), cy + r * math.sin(a)))
    return " ".join(pts)


def _scallop(n, r, bump, cx=60, cy=60):
    d = ""
    for i in range(n):
        a1 = 2 * math.pi * i / n
        a2 = 2 * math.pi * (i + 1) / n
        am = (a1 + a2) / 2
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        xm, ym = cx + (r + bump) * math.cos(am), cy + (r + bump) * math.sin(am)
        d += ("M %.1f %.1f " % (x1, y1) if i == 0 else "") + "Q %.1f %.1f %.1f %.1f " % (xm, ym, x2, y2)
    return d + "Z"


STK = {
    "star": f'<svg viewBox="0 0 120 120"><polygon points="{_burst(12, 56, 30)}" fill="#a3a2f7" stroke="#111" stroke-width="2.5" stroke-linejoin="round"/>'
            + "".join(f'<line x1="60" y1="60" x2="{60 + 44 * math.cos(math.pi * i / 6):.1f}" y2="{60 + 44 * math.sin(math.pi * i / 6):.1f}" stroke="#111" stroke-width="5" stroke-linecap="round"/>' for i in range(12))
            + '<circle cx="60" cy="60" r="7" fill="#111"/></svg>',
    "wins": f'<svg viewBox="0 0 120 120"><polygon points="{_burst(16, 58, 48)}" fill="#d8f57b" stroke="#111" stroke-width="2.5" stroke-linejoin="round"/>'
            '<text x="60" y="58" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="30" fill="#111">25+</text>'
            '<text x="60" y="80" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="14" fill="#111">WINS</text></svg>',
    "nib": f'<svg viewBox="0 0 120 120"><path d="{_scallop(14, 50, 9)}" fill="#ef7e4e" stroke="#111" stroke-width="2.5"/>'
           '<path d="M60 26 L80 58 L66 92 L54 92 L40 58 Z" fill="#fff" stroke="#111" stroke-width="3" stroke-linejoin="round"/>'
           '<line x1="60" y1="40" x2="60" y2="70" stroke="#111" stroke-width="3"/><circle cx="60" cy="72" r="4" fill="#111"/></svg>',
    "code": '<svg viewBox="0 0 140 100"><rect x="4" y="6" width="132" height="88" rx="44" fill="#fff3b0" stroke="#111" stroke-width="2.5"/>'
            '<path d="M48 32 L28 50 L48 68 M92 32 L112 50 L92 68 M78 26 L62 74" fill="none" stroke="#111" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "play": f'<svg viewBox="0 0 120 120"><path d="{_scallop(18, 50, 7)}" fill="#c7e0ee" stroke="#111" stroke-width="2.5"/>'
            '<circle cx="60" cy="60" r="30" fill="#fff" stroke="#111" stroke-width="3"/><path d="M52 44 L76 60 L52 76 Z" fill="#111"/></svg>',
    "stamp": '<svg viewBox="0 0 170 120"><defs><pattern id="perf" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="3.2" fill="#f2f2f2"/></pattern></defs>'
             '<rect x="0" y="0" width="170" height="120" fill="#fff"/><rect x="0" y="0" width="170" height="6" fill="url(#perf)"/><rect x="0" y="114" width="170" height="6" fill="url(#perf)"/>'
             '<rect x="0" y="0" width="6" height="120" fill="url(#perf)"/><rect x="164" y="0" width="6" height="120" fill="url(#perf)"/>'
             '<circle cx="52" cy="60" r="34" fill="none" stroke="#111" stroke-width="2.5" stroke-dasharray="3 3"/>'
             '<text x="52" y="56" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="12" fill="#111">LP ARMY</text>'
             '<text x="52" y="72" text-anchor="middle" font-family="Space Mono, monospace" font-size="10" fill="#111">METEORA</text>'
             '<text x="98" y="46" font-family="Space Mono, monospace" font-weight="700" font-size="11" fill="#111">SOLANA</text>'
             '<text x="98" y="62" font-family="Space Mono, monospace" font-weight="700" font-size="11" fill="#111">FALL CLASS</text>'
             '<text x="98" y="78" font-family="Space Mono, monospace" font-size="10" fill="#111">+ TURBIN3</text></svg>',
    "globe": '<svg viewBox="0 0 100 80"><ellipse cx="50" cy="40" rx="46" ry="36" fill="#f6d3ea" stroke="#111" stroke-width="2.5"/>'
             '<circle cx="50" cy="40" r="22" fill="none" stroke="#111" stroke-width="2.5"/><ellipse cx="50" cy="40" rx="10" ry="22" fill="none" stroke="#111" stroke-width="2"/>'
             '<line x1="28" y1="40" x2="72" y2="40" stroke="#111" stroke-width="2"/><line x1="31" y1="30" x2="69" y2="30" stroke="#111" stroke-width="1.5"/><line x1="31" y1="50" x2="69" y2="50" stroke="#111" stroke-width="1.5"/></svg>',
}


def _badge(fill, lines, sizes, ys):
    t = "".join(f'<text x="60" y="{y}" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="{z}" fill="#111">{l}</text>' for l, z, y in zip(lines, sizes, ys))
    return f'<svg viewBox="0 0 120 120"><polygon points="{_burst(16, 58, 48)}" fill="{fill}" stroke="#111" stroke-width="2.5" stroke-linejoin="round"/>{t}</svg>'


STK["lp"] = _badge("#a3a2f7", ["LP ARMY", "METEORA"], [17, 12], [58, 76])
STK["turbin"] = _badge("#f6d3ea", ["TURBIN3", "GRAD"], [18, 14], [58, 78])
STK["fall"] = _badge("#c7e0ee", ["SOLANA", "FALL", "CLASS"], [16, 13, 13], [50, 67, 82])


def sticker(name, cls):
    return f'<span class="stk {cls}" aria-hidden="true">{STK[name]}</span>'


# ---------------------------------------------------------------- page frame
def head(title, desc, path, body_class, jsonld=None):
    url = BASE + path
    img = BASE + "/assets/img/og-default.jpg"
    full = title if title.startswith("Theophilus") else "%s | Theophilus (Web3theo)" % title
    ld = '<script type="application/ld+json">%s</script>' % json.dumps(jsonld) if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Theophilus (Web3theo)">
<meta property="og:title" content="{E(full)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{E(img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="{E(S['x_handle'])}">
<meta name="twitter:title" content="{E(full)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{E(img)}">
<meta name="theme-color" content="#f2f2f2">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:ital,wght@0,400;0,700;1,400&family=IBM+Plex+Mono:ital,wght@0,400;0,500;1,400&family=Caveat:wght@500&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
<script>document.documentElement.className="js";</script>
{ld}
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
"""


def topbar(home):
    left = '<a class="mark" href="/">WEB3THEO</a>'
    roles = '<span class="hroles">WRITER /<br>DEVELOPER / AI MOTION</span>'
    if home:
        right = '<span class="idx">PORTFOLIO INDEX<br>2026 · 4 DOORS</span>'
    else:
        right = '<a class="idx" href="/">← BACK TO<br>THE INDEX</a>'
    return f"""<header class="top">
  <div class="top-l">{left}{roles}</div>
  {right}
</header>
<main id="main">
"""


def bands(only=None, mini=False):
    """The numbered colour bands. only: list of keys to show."""
    out = ""
    for i, (key, label, href, col, line, _img) in enumerate(BANDS):
        if only and key not in only:
            continue
        side = "left" if i % 2 == 0 else "right"
        out += f"""<a class="band {col} {side}" href="{href}">
  <span class="tab"><span class="bl"><span class="bn">0{i + 1}</span> {E(label.upper())}</span></span>
  <span class="band-body"><span class="band-line">{E(line)}</span><span class="band-go" aria-hidden="true">→</span></span>
</a>"""
    return f'<nav class="bands{" mini" if mini else ""}" aria-label="Portfolio index">{out}</nav>'


def contact():
    links = [
        ("Email", "#", EMAIL_HTML, True),
        ("X", S["x"], E(S["x_handle"]), False),
        ("Medium", S["medium"], "@sodiipoabayomi2003", False),
        ("GitHub", S["github"], "Theophilus2003", False),
        ("LinkedIn", S["linkedin"], "web-iii-theo", False),
    ]
    rows = ""
    for label, href, shown, is_mail in links:
        cls = ' class="js-email"' if is_mail else ' target="_blank" rel="noopener"'
        copy = '<button class="copy js-copy-email" type="button">Copy</button>' if is_mail else '<span class="arrow" aria-hidden="true">↗</span>'
        rows += f'<li><a href="{href}"{cls}><span class="k">{label}</span><span class="v">{shown}</span></a>{copy}</li>'
    return f"""<section class="contact c-pink" id="contact">
  <div class="wrap contact-in">
    <div>
      <p class="eyebrow">04 · Contact</p>
      <h2 class="contact-h">A story to tell, a product to ship or a film to make? Let’s talk.</h2>
      <p class="hand">replies fast, promise.</p>
    </div>
    <ul class="reach">{rows}</ul>
  </div>
</section>
"""


def footer():
    return """</main>
<footer class="foot">
  <div class="wrap foot-in">
    <span>© 2026 THEOPHILUS (WEB3THEO)</span>
    <span>WRITER / DEVELOPER / AI MOTION VIDEO CREATOR</span>
  </div>
</footer>
<script src="/assets/js/site.js" defer></script>
</body>
</html>
"""


def polaroids(skip=None):
    out = ""
    tilt = ["t1", "t2", "t3"]
    for i, (key, label, href, col, line, img) in enumerate(BANDS[:3]):
        if key == skip:
            continue
        out += f"""<a class="pola {tilt[i]} fade" href="{href}">
  <span class="pola-pic {col}"><img src="{img}" alt="" loading="lazy"></span>
  <span class="pola-cap"><span class="bn">0{i + 1}</span> {E(ROLE_OF[key])}</span>
  <span class="pola-line">{E(line)}</span>
</a>"""
    return out


def more_doors(skip):
    keys = [b[0] for b in BANDS if b[0] != skip]
    return f"""<section class="more">
  <div class="wrap"><p class="eyebrow">More doors</p></div>
  {bands(only=keys, mini=True)}
</section>
"""


def quotes(qs):
    out = ""
    for q, by in qs:
        out += f"""<figure class="pull fade"><blockquote>“{E(q)}”</blockquote><figcaption>{E(by)}</figcaption></figure>"""
    return f'<section class="pulls"><div class="wrap pulls-in">{out}</div></section>'


def cover(w):
    if w.get("cover"):
        return f'<img class="cover" src="/assets/img/writing/{w["cover"]}" alt="" loading="lazy">'
    return f'<div class="cover tcover" aria-hidden="true"><span>{E(w["category"])}</span><strong>{E(w["title"])}</strong></div>'


# ---------------------------------------------------------------- landing (one screen)
def home():
    ld = {"@context": "https://schema.org", "@type": "Person", "name": "Theophilus", "alternateName": "Web3theo",
          "url": BASE + "/", "image": BASE + "/assets/img/theophilus.jpg",
          "jobTitle": "Writer, developer and AI motion video creator",
          "sameAs": [S["x"], S["medium"], S["github"], S["linkedin"]]}
    page = head("Theophilus (Web3theo): writer, developer and AI motion video creator",
                "Theophilus (Web3theo) writes about Solana, builds on it and makes AI motion films for Web3 teams. 25+ competition wins.",
                "/", "home", ld) + topbar(True)
    page += f"""<section class="index" id="top">
  <h1 class="sr">Theophilus (Web3theo): writer, developer and AI motion video creator</h1>
  <p class="note-hand" aria-hidden="true">write it.<br>build it.<br>film it.</p>
  {bands()}
  <div class="collage">
    <figure class="seam-film" aria-hidden="true">
      <svg class="pclip" viewBox="0 0 40 110"><path d="M28 30 V86 a9 9 0 0 1 -18 0 V22 a14 14 0 0 1 28 0 V80" fill="none" stroke="#8a8a8a" stroke-width="3.4" stroke-linecap="round"/></svg>
      <img src="/videos/gloam-brand-film.jpg" alt="">
      <figcaption>now showing: gloam</figcaption>
    </figure>
    <figure class="taped" aria-hidden="true">
      <span class="tape tp1"></span><span class="tape tp2"></span>
      <img src="/assets/img/theophilus.jpg" alt="" fetchpriority="high">
      <figcaption class="taped-hand">hi, I’m Theophilus</figcaption>
    </figure>
    {sticker("star", "s-star")}{sticker("globe", "s-globe")}{sticker("wins", "s-wins")}{sticker("lp", "s-lp")}{sticker("turbin", "s-turbin")}{sticker("fall", "s-fall")}
    <p class="index-foot">SOLANA · WEB3 · 25+ WINS</p>
  </div>
</section>
</main>
<script src="/assets/js/site.js" defer></script>
</body>
</html>
"""
    write("index.html", page)


# ---------------------------------------------------------------- about + contact
def about_page():
    st = {s["l"]: s["n"] for s in C["stats"]}
    proof = [
        (st["competition wins"], "Competition wins", "Writing bounties and competitions across the Solana ecosystem.", "c-orange"),
        (st["published articles"], "Long-form articles", "Decentralization, payments, treasuries and the SuperteamNG story.", "c-yellow"),
        (st["films"], "AI motion films", "Gloam, Sendra, Nuvion, Meteora, ROOT Wallet, Oren and more.", "c-blue"),
        (st["builds and products"], "Builds and products", "A Solana card game, an AI trading agent, a DeFi prototype and open-source work.", "c-pink"),
    ]
    proof_html = "".join(
        f'<div class="stat fade"><div class="stat-n">{E(n)}</div><div class="stat-t"><h3><span class="pip {c}"></span>{E(h)}</h3><p>{E(p)}</p></div></div>'
        for n, h, p, c in proof)
    logos = "".join(
        f'<li class="tile fade"><img src="/assets/img/logos/{f}" alt="{E(n)}" loading="lazy"><span>{E(n)}</span></li>'
        for n, f in C["logos"])
    q = C["quotes"][2]
    qwords = " ".join(f'<span class="w">{E(w)}</span>' for w in q["q"].split())
    socials = "".join(
        f'<li><a href="{u}" target="_blank" rel="noopener">{n} <span aria-hidden="true">↗</span></a></li>'
        for n, u in [("X", S["x"]), ("Medium", S["medium"]), ("GitHub", S["github"]), ("LinkedIn", S["linkedin"])])
    form_id = S.get("formspree_id", "")
    page = inner_head("About", "About Theophilus (Web3theo): writer, developer and AI motion video creator in the Solana ecosystem, with 25+ competition wins.",
                      "/about", "about")
    page += ptitle("ABOUT WEB3THEO", "Writer, developer and AI motion video creator,", "with 25+ competition wins.")
    page += f"""<section class="story">
  <div class="wrap story-in">
    <p class="big fade">I came into Web3 from graphic design and content writing. Now I write about Solana, build on it, and make AI motion films for the teams inside it.</p>
    <p class="big dim fade">Coach in the Bifrost Coaching Group. Solflare Guardian. SuperteamNG contributor. LP Army member for Meteora.</p>
  </div>
</section>

<section class="proof">
  <div class="wrap">
    <p class="eyebrow">Proof of work</p>
    <div class="stats">{proof_html}</div>
  </div>
</section>

<section class="brands">
  <div class="wrap">
    <p class="eyebrow">Teams and communities</p>
    <h2 class="sec-h">The brands behind the wins.</h2>
    <ul class="tiles">{logos}</ul>
  </div>
</section>

<section class="sides-sec">
  <div class="wrap">
    <p class="eyebrow">Three sides of Web3theo</p>
    <h2 class="sec-h">One person. Three sides.</h2>
    <div class="polas">{polaroids()}</div>
  </div>
</section>

<section class="ref c-yellow">
  <div class="wrap ref-in">
    <p class="eyebrow">What readers say</p>
    <blockquote class="ref-q" data-words>“{qwords}”</blockquote>
    <p class="ref-by fade">{E(q['by'])}</p>
  </div>
</section>

<section class="award">
  <div class="wrap award-in fade">
    <span class="badge-big" aria-hidden="true"><svg viewBox="0 0 120 120"><path d="{_scallop(20, 50, 8)}" fill="#a3a2f7" stroke="#111" stroke-width="2.5"/><circle cx="60" cy="60" r="36" fill="#fff" stroke="#111" stroke-width="2.5"/><text x="60" y="58" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="22" fill="#111">BEST</text><text x="60" y="80" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="22" fill="#111">DX</text></svg></span>
    <div>
      <p class="eyebrow">Recognition</p>
      <h2 class="award-h">Won Best DX Reports</h2>
      <p class="award-sub">Jupiter hackathon, with Market Whisperer, an AI trading agent built solo.</p>
      <ul class="socials">{socials}</ul>
    </div>
  </div>
</section>

{contact()}
<section class="form-sec c-pink">
  <div class="wrap">
    <form class="form" id="contact-form" data-formspree="{E(form_id)}" novalidate>
      <p class="eyebrow">Or leave a note</p>
      <div class="form-row"><label>Name<input name="name" autocomplete="name" required></label>
      <label>Email<input name="email" type="email" autocomplete="email" required></label></div>
      <label>Message<textarea name="message" rows="4" required></textarea></label>
      <button class="send" type="submit">Send message</button>
      <p class="form-note" role="status" aria-live="polite"></p>
    </form>
  </div>
</section>
"""
    page += more_doors("about") + footer()
    write("about.html", page)


# ---------------------------------------------------------------- inner pages
def tabnav(current):
    tabs = ""
    for i, (key, label, href, col, _l, _i) in enumerate(BANDS):
        name = "About + Contact" if key == "about" else label
        if key == current:
            tabs += f'<a class="tab-n cur" href="{href}" aria-current="page">{E(name.upper())}</a>'
        else:
            tabs += f'<a class="tab-n {col}" href="{href}"><span class="bn">0{i + 1}</span> {E(name.upper())}</a>'
    return f"""<header class="tnav-wrap">
  <nav class="tnav" aria-label="Main">
    <a class="pill-name" href="/">WEB3THEO</a>{tabs}
  </nav>
</header>
<span class="vtag" aria-hidden="true">2026 · VOL · 01</span>
<main id="main">
"""


def inner_head(title, desc, path, key):
    return head(title, desc, path, "inner p-" + key) + tabnav(key)


def ptitle(big, intro, hl):
    return f"""<section class="ptitle">
  <div class="wrap ptitle-in">
    <h1 class="giant">{E(big)}</h1>
    <p class="intro">{E(intro)} <mark>{E(hl)}</mark></p>
  </div>
</section>
"""


CLIP = '<svg class="clip" viewBox="0 0 40 110" aria-hidden="true"><path d="M28 30 V86 a9 9 0 0 1 -18 0 V22 a14 14 0 0 1 28 0 V80" fill="none" stroke="#9a9a9a" stroke-width="3.2" stroke-linecap="round"/></svg>'


def grid(cards):
    return f'<section class="cards-sec"><div class="wrap"><div class="cards">{cards}</div></div></section>'


def writing_page():
    ws = sorted(C["writings"], key=lambda w: w["date"], reverse=True)
    cols = ["c-orange", "c-yellow", "c-blue", "c-pink"]
    cards = ""
    for i, w in enumerate(ws):
        media = f'<img src="/assets/img/writing/{w["cover"]}" alt="" loading="lazy">' if w.get("cover") else \
            f'<span class="tcover {cols[i % 4]}"><span>{E(w["category"])}</span><strong>{E(w["title"])}</strong></span>'
        win = '<span class="badge">Winner</span>' if w.get("winner") else ""
        clip = CLIP if i % 3 == 0 else ""
        cards += f"""<article class="wcard fade">
  <a class="wmedia" href="{w['url']}" target="_blank" rel="noopener" tabindex="-1">{media}</a>{clip}
  <p class="meta">{fmt_date(w['date'])} · {E(w['category'])} · {w['read']} MIN {win}</p>
  <h2><a href="{w['url']}" target="_blank" rel="noopener">{E(w['title'])}</a></h2>
  <p class="dek">{E(w['dek'])}</p>
</article>"""
    wins = "".join(
        f'<article class="aw"><h3>{E(w["title"])}</h3><span>{fmt_date(w["date"], "%b %Y").upper()}</span></article>'
        for w in ws if w.get("winner"))
    onx = "".join(
        f'<a class="press" href="{x["url"]}" target="_blank" rel="noopener"><span class="k">X</span><span class="v">{E(x["title"])}</span><span aria-hidden="true">↗</span></a>'
        for x in C["on_x"])
    onx += f'<a class="press" href="{S["medium"]}" target="_blank" rel="noopener"><span class="k">Medium</span><span class="v">All articles on Medium</span><span aria-hidden="true">↗</span></a>'
    page = inner_head("Writing", "Long-form writing by Theophilus (Web3theo) on Solana, decentralization, payments and the SuperteamNG ecosystem.",
                      "/writing", "writing")
    page += ptitle("SELECTED WRITING", "Long-form pieces on Solana, decentralization and payments,", "researched until they make sense.")
    page += grid(cards)
    page += quotes([(C["quotes"][2]["q"], C["quotes"][2]["by"]), (C["quotes"][1]["q"], C["quotes"][1]["by"])])
    page += f"""<section class="lists"><div class="wrap lists-in">
  <div><h2 class="list-h">Winning pieces</h2><div class="aws">{wins}</div></div>
  <div><h2 class="list-h">Also on</h2><div class="presses">{onx}</div></div>
</div></section>
"""
    page += more_doors("writing") + contact() + footer()
    write("writing.html", page)


def builds_page():
    P = {p["slug"]: p for p in C["projects"]}
    order = ["kingdomsol", "market-whisperer", "stablesave", "pollinet", "kickoff-pool", "cap", "bounty-builds"]
    cols = ["c-orange", "c-yellow", "c-blue", "c-pink"]
    stk = ["star", "code", "nib", "globe", "play", "code", "star"]
    cards = ""
    for i, s in enumerate(order):
        p = P[s]
        rec = "".join(f'<li>{E(r)}</li>' for r in p.get("recognition", []))
        rec = f'<ul class="recs">{rec}</ul>' if rec else ""
        tech = "".join(f"<li>{E(t)}</li>" for t in p.get("tech", []))
        links = "".join(f'<a class="go" href="{l["url"]}" target="_blank" rel="noopener">{E(l["label"])} <span aria-hidden="true">↗</span></a>' for l in p.get("links", []))
        note = f'<p class="note">{E(p["note"])}</p>' if p.get("note") else ""
        clip = CLIP if i % 3 == 1 else ""
        cards += f"""<article class="wcard bcard fade" id="{s}">
  <div class="wmedia bface {cols[i % 4]}"><span class="bname">{E(p['name'])}</span><span class="bkind">{E(p['kind'])}</span>{sticker(stk[i], "s-card")}</div>{clip}
  <p class="meta">{E(p['role'])}</p>
  <p class="dek">{E(p['overview'])}</p>
  <p class="dek"><strong>What I did.</strong> {E(p['contribution'])}</p>
  {rec}{note}
  <ul class="chips">{tech}</ul>
  <div class="golinks">{links}</div>
</article>"""
    recog = []
    for s in order:
        for r in P[s].get("recognition", []):
            recog.append((r, P[s]["name"]))
    recog += [("Solana Fall Class graduate", "Education"), ("Turbin3 graduate", "Education")]
    aws = "".join(f'<article class="aw"><h3>{E(r)}</h3><span>{E(n).upper()}</span></article>' for r, n in recog)
    roles = "".join(f'<li class="tile txt"><span class="tag">{E(r["tag"])}</span><strong>{E(r["name"])}</strong></li>' for r in C["roles"])
    page = inner_head("Builds", "Builds by Theophilus (Web3theo): KingdomSol, Market Whisperer, StableSave, Cap and more on Solana.",
                      "/builds", "builds")
    page += ptitle("SELECTED BUILDS", "A Solana card game, an AI trading agent, a DeFi prototype and open-source work,", "shipped in hackathons, classes and bounties.")
    page += grid(cards)
    page += quotes([(C["quotes"][0]["q"], C["quotes"][0]["by"])])
    page += f"""<section class="lists"><div class="wrap lists-in">
  <div><h2 class="list-h">Recognition</h2><div class="aws">{aws}</div></div>
  <div><h2 class="list-h">Roles and communities</h2><ul class="tiles small">{roles}</ul></div>
</div></section>
"""
    page += more_doors("builds") + contact() + footer()
    write("builds.html", page)


def films_page():
    V = C["videos"]
    feat = next(v for v in V if v.get("featured"))
    cards = ""
    for i, v in enumerate([x for x in V if x is not feat]):
        d = mmss(DUR.get(v["slug"], 0))
        site = f'<a class="go" href="{v["site"]}" target="_blank" rel="noopener">{E(v["site"].replace("https://", ""))} <span aria-hidden="true">↗</span></a>' if v.get("site") else ""
        clip = CLIP if i % 4 == 0 else ""
        cards += f"""<article class="wcard fade">
  <div class="wmedia film"><video controls playsinline preload="none" poster="/videos/{v['slug']}.jpg" src="/videos/{v['slug']}.mp4"></video></div>{clip}
  <p class="meta">{E(v['type'])} · {d}</p>
  <h2>{E(v['brand'])}: {E(v['title'])}</h2>
  <p class="dek">{E(v['dek'])}</p>
  {site}
</article>"""
    brands = []
    for v in V:
        if v["brand"] not in brands:
            brands.append(v["brand"])
    tiles = "".join(f'<li class="tile txt"><strong>{E(b)}</strong></li>' for b in brands)
    page = inner_head("Films", "AI motion films by Theophilus (Web3theo) for Gloam, Sendra, Nuvion, Meteora, ROOT Wallet, Oren, Solflare and more.",
                      "/films", "films")
    page += ptitle("SELECTED FILMS", "14 AI motion films for teams across Web3: brand films, launch films and explainers,", "from first prompt to final cut.")
    page += f"""<section class="featured">
  <div class="wrap">
    <div class="feat-film" data-feature>
      <video autoplay muted loop playsinline preload="metadata" poster="/videos/{feat['slug']}.jpg" src="/videos/{feat['slug']}.mp4"></video>
      <button class="unmute" type="button" aria-pressed="false">Tap for sound</button>
      {CLIP}
    </div>
    <p class="meta">Featured · {E(feat['brand'])} · {E(feat['type'])} · {mmss(DUR.get(feat['slug'], 0))}</p>
    <p class="dek">{E(feat['dek'])}</p>
  </div>
</section>
"""
    page += grid(cards)
    page += f"""<section class="lists"><div class="wrap">
  <h2 class="list-h">Brands on the reel</h2><ul class="tiles small">{tiles}</ul>
</div></section>
"""
    page += more_doors("films") + contact() + footer()
    write("films.html", page)


def notfound():
    page = inner_head("Page not found", "This page does not exist.", "/404", "none")
    page += ptitle("WRONG DOOR", "This page does not exist.", "Pick a door from the tabs above.")
    page += footer()
    write("404.html", page)


def seo():
    urls = ["/", "/writing", "/builds", "/films", "/about"]
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    sm += "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")


if __name__ == "__main__":
    home(); about_page(); writing_page(); builds_page(); films_page(); notfound(); seo()
    print("built")
