#!/usr/bin/env python3
"""Builds the static site from _src/content.json.

Run from the repo root:  python3 _src/build.py
Writes index.html (the portfolio index and home story), writing.html,
builds.html, videos.html, 404.html, sitemap.xml and robots.txt.
Edit _src/content.json for words. Stickers are drawn in this file.
"""
import json, os, html, datetime, math, re, hashlib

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
    ("videos", "Videos", "/videos", "c-blue", "Brand films, launch films and explainers for Web3 teams.", "/media/gloam-brand-film.jpg"),
    ("about", "About", "/about", "c-pink", "Who he is, what he has won, and how to reach him.", ""),
]
ROLE_OF = {"writing": "Writer", "builds": "Developer", "videos": "AI motion video creator"}


def fmt_date(d, f="%b %-d, %Y"):
    return datetime.date.fromisoformat(d).strftime(f)


def mmss(sec):
    sec = int(round(sec))
    return "%d:%02d" % (sec // 60, sec % 60)


def _ver(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha1(f.read()).hexdigest()[:10]


def _minify_css():
    with open(os.path.join(ROOT, "assets/css/site.css"), encoding="utf-8") as f:
        css = f.read()
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    css = re.sub(r"\s+", " ", css)
    css = re.sub(r"\s*([{};,>])\s*", r"\1", css)
    css = css.replace(";}", "}")
    with open(os.path.join(ROOT, "assets/css/site.min.css"), "w", encoding="utf-8") as f:
        f.write(css.strip())


def _pictures(text):
    """Serve WebP where a copy exists, with the original as the fallback."""
    def sub(m):
        tag, src = m.group(0), m.group(2)
        webp = re.sub(r"\.(jpg|png)$", ".webp", src)
        if not os.path.isfile(os.path.join(ROOT, webp.lstrip("/"))):
            return tag
        if "decoding=" not in tag:
            tag = tag.replace("<img ", '<img decoding="async" ', 1)
        return f'<picture><source srcset="{webp}" type="image/webp">{tag}</picture>'
    return re.sub(r'<img ([^>]*?)src="(/assets/img/[^"]+\.(?:jpg|png))"[^>]*>', sub, text)


def write(rel, text):
    if rel.endswith(".html"):
        text = _pictures(text)
        text = text.replace('href="/assets/css/site.css"', 'href="/assets/css/site.min.css?v=%s"' % _ver("assets/css/site.min.css"))
        text = text.replace('src="/assets/js/site.js"', 'src="/assets/js/site.js?v=%s"' % _ver("assets/js/site.js"))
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
STK["pro"] = _badge("#1b1b1f", ["EARN PRO", "SUPERTEAM"], [15, 11], [60, 77]).replace('fill="#111">', 'fill="#fff">')
STK["fall"] = _badge("#c7e0ee", ["SOLANA", "FALL", "CLASS"], [16, 13, 13], [50, 67, 82])


def sticker(name, cls):
    return f'<span class="stk {cls}" aria-hidden="true">{STK[name]}</span>'


# ---------------------------------------------------------------- page frame
def head(title, desc, path, body_class, jsonld=None):
    url = BASE + path
    img = BASE + "/assets/img/og-default.jpg?v=" + _ver("assets/img/og-default.jpg")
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
<meta property="og:image:type" content="image/jpeg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Theophilus (Web3theo), writer, developer and AI motion video creator">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="{E(S['x_handle'])}">
<meta name="twitter:title" content="{E(full)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{E(img)}">
<meta name="twitter:image:alt" content="Theophilus (Web3theo), writer, developer and AI motion video creator">
<meta name="theme-color" content="#f2f2f2">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=IBM+Plex+Mono:wght@400;500&family=Caveat:wght@500&display=swap" rel="stylesheet">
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
    <a href="/contact">LET’S TALK →</a>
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
      <img src="/media/gloam-brand-film.jpg" alt="">
      <figcaption>now showing: gloam</figcaption>
    </figure>
    <figure class="taped" aria-hidden="true">
      <span class="tape tp1"></span><span class="tape tp2"></span>
      <img src="/assets/img/theophilus.jpg" alt="" fetchpriority="high">
      <figcaption class="taped-hand">hi, I’m Theophilus</figcaption>
    </figure>
    {sticker("star", "s-star")}{sticker("globe", "s-globe")}{sticker("wins", "s-wins")}{sticker("lp", "s-lp")}{sticker("turbin", "s-turbin")}{sticker("fall", "s-fall")}{sticker("pro", "s-pro")}
    <p class="index-foot">SOLANA · WEB3 · 25+ WINS</p>
  </div>
</section>
</main>
<script src="/assets/js/site.js" defer></script>
</body>
</html>
"""
    write("index.html", page)




# ---------------------------------------------------------------- inner page frame
TABS = [(k, l, h, c) for k, l, h, c, _a, _b in BANDS] + [("contact", "Contact", "/contact", "c-lilac")]


def tabnav(current):
    tabs = ""
    for i, (key, label, href, col) in enumerate(TABS):
        if key == current:
            tabs += f'<a class="tab-n cur" href="{href}" aria-current="page"><span class="bn">0{i + 1}</span> {E(label.upper())}</a>'
        else:
            tabs += f'<a class="tab-n {col}" href="{href}"><span class="bn">0{i + 1}</span> {E(label.upper())}</a>'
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

DOODLE = '<svg class="doodle" viewBox="0 0 120 60" aria-hidden="true"><path d="M10 34 C 20 10, 46 8, 58 26 S 96 50, 108 26" fill="none" stroke="#3b3ea8" stroke-width="3" stroke-linecap="round"/><ellipse cx="60" cy="40" rx="26" ry="11" fill="#a3a2f7" stroke="#111" stroke-width="2"/><circle cx="50" cy="40" r="3.5" fill="#111"/><circle cx="66" cy="40" r="3.5" fill="#111"/></svg>'


def grid(cards, cls="cards"):
    return f'<section class="cards-sec"><div class="wrap"><div class="{cls}">{cards}</div></div></section>'


def sr_title(text, intro):
    return f'<section class="slim"><div class="wrap"><h1 class="sr">{E(text)}</h1><p class="slim-intro">{intro}</p></div></section>'


def dcover(kind, label, title):
    if kind == "breakpoint":
        return ('<span class="dcover dc-bp" aria-hidden="true"><span class="dc-top">SUPERTEAM EARN / BREAKPOINT 2026</span>'
                '<strong>Breakpoint London <em>Starter Pack</em></strong>'
                '<span class="dc-bot">THE STARTER PACK / WEB3THEO</span><span class="dc-seal">5TH<br>PRIZE</span></span>')
    if kind == "oren":
        return ('<span class="dcover dc-oren" aria-hidden="true"><span class="dc-top">~/oren.finance/blog <i class="dc-cur"></i></span>'
                '<strong>Writing for the <em>Oren</em> blog</strong>'
                '<span class="dc-chips"><b>TOKENIZED STOCKS</b><b>AI TRADING AGENTS</b><b>GUIDES</b></span></span>')
    return f'<span class="tcover c-lilac"><span>{E(label)}</span><strong>{E(title)}</strong></span>'


# ---------------------------------------------------------------- writing: work grid
def writing_page():
    ws = sorted(C["writings"], key=lambda w: w["date"], reverse=True)
    cols = ["c-orange", "c-yellow", "c-blue", "c-pink"]
    cards = ""
    for i, w in enumerate(ws):
        media = f'<img src="/assets/img/writing/{w["cover"]}" alt="" loading="lazy">' if w.get("cover") else \
            f'<span class="tcover {cols[i % 4]}"><span>{E(w["category"])}</span><strong>{E(w["title"])}</strong></span>'
        win = ' · <span class="badge">Winner</span>' if w.get("winner") else ""
        clip = CLIP if i % 3 == 0 else ""
        cards += f"""<article class="wcard fade">
  <a class="wmedia" href="{w['url']}" target="_blank" rel="noopener" tabindex="-1">{media}</a>{clip}
  <div class="cap"><h2><a href="{w['url']}" target="_blank" rel="noopener">{E(w['title'])}</a></h2><span class="cap-c">{E(w['category'])}</span></div>
  <p class="meta">{fmt_date(w['date'])} · {w['read']} MIN READ{win}</p>
</article>"""
    wins_cards = ""
    for j, b in enumerate(C.get("bounty_wins", [])):
        cov = f'<img src="/assets/img/writing/{b["cover"]}" alt="" loading="lazy">' if b.get("cover") else dcover(b.get("design", ""), f'{b["category"]} · {b["prize"]}', b["title"])
        media = f'<a class="wmedia" href="{b["url"]}" target="_blank" rel="noopener" tabindex="-1">{cov}</a>' if b.get("url") else f'<div class="wmedia">{cov}</div>'
        h2 = f'<a href="{b["url"]}" target="_blank" rel="noopener">{E(b["title"])}</a>' if b.get("url") else E(b["title"])
        wins_cards += f"""<article class="wcard fade">
  {media}
  <div class="cap"><h2>{h2}</h2><span class="cap-c">{E(b['category'])}</span></div>
  <p class="meta">{E(b['when'].upper())} · {E(b['prize'].upper())} · <span class="badge">Winner</span></p>
</article>"""
    cards = wins_cards + cards
    for x in C.get("extra_writing", []):
        cards += f"""<article class="wcard fade">
  <a class="wmedia" href="{x['url']}" target="_blank" rel="noopener" tabindex="-1">{dcover(x.get('design', ''), x['category'], x['title'])}</a>
  <div class="cap"><h2><a href="{x['url']}" target="_blank" rel="noopener">{E(x['title'])}</a></h2><span class="cap-c">{E(x['category'])}</span></div>
  <p class="meta">{E(x['dek'])}</p>
</article>"""
    page = inner_head("Writing", "Long-form writing by Theophilus (Web3theo) on Solana, decentralization, payments and the SuperteamNG ecosystem.",
                      "/writing", "writing")
    page += sr_title("Writing by Theophilus (Web3theo)", "Long-form pieces on Solana, decentralization and payments, <mark>researched until they make sense.</mark>")
    page += grid(cards)
    page += quotes([(C["quotes"][2]["q"], C["quotes"][2]["by"]), (C["quotes"][1]["q"], C["quotes"][1]["by"])])
    page += footer()
    write("writing.html", page)


# ---------------------------------------------------------------- builds: work grid
def build_art(kind):
    I = "#111"
    if kind == "whot":
        def card(x, y, r, sym, n):
            return (f'<g transform="translate({x} {y}) rotate({r})"><rect x="-58" y="-82" width="116" height="164" rx="12" fill="#fffdf6" stroke="{I}" stroke-width="3"/>'
                    f'<text x="-44" y="-56" font-family="Space Mono, monospace" font-weight="700" font-size="20" fill="#9b1c2c">{n}</text>{sym}'
                    f'<text x="44" y="70" font-family="Space Mono, monospace" font-weight="700" font-size="20" fill="#9b1c2c" text-anchor="end">{n}</text></g>')
        circ = '<circle cx="0" cy="4" r="30" fill="#9b1c2c"/>'
        tri = '<path d="M0 -30 L32 30 L-32 30 Z" fill="#9b1c2c"/>'
        star = '<path d="M0 -34 L10 -10 L35 -10 L15 6 L22 32 L0 16 L-22 32 L-15 6 L-35 -10 L-10 -10 Z" fill="#9b1c2c"/>'
        return (f'<svg viewBox="0 0 400 250" preserveAspectRatio="xMidYMid slice"><rect width="400" height="250" fill="#14532d"/>'
                f'<g opacity=".18" stroke="#fff" stroke-width="1">' + "".join(f'<line x1="0" y1="{y}" x2="400" y2="{y}"/>' for y in range(10, 250, 20)) + '</g>'
                + card(130, 130, -16, circ, 5) + card(200, 118, 0, tri, 7) + card(270, 130, 16, star, 14)
                + '<text x="20" y="34" font-family="Space Mono, monospace" font-weight="700" font-size="14" letter-spacing="3" fill="#fffdf6">WHOT · ON SOLANA</text></svg>')
    if kind == "dca":
        pts = [(30, 170), (70, 150), (110, 176), (150, 132), (190, 146), (230, 108), (270, 124), (310, 86), (370, 70)]
        line = " ".join(f"{x},{y}" for x, y in pts)
        dots = "".join(f'<circle cx="{x}" cy="{y}" r="6" fill="#d8f57b" stroke="{I}" stroke-width="2"/>' for x, y in pts[1:-1:2])
        return (f'<svg viewBox="0 0 400 250" preserveAspectRatio="xMidYMid slice"><rect width="400" height="250" fill="#16161a"/>'
                '<g stroke="#2b2b33" stroke-width="1">' + "".join(f'<line x1="0" y1="{y}" x2="400" y2="{y}"/>' for y in range(40, 250, 30)) + '</g>'
                f'<polyline points="{line}" fill="none" stroke="#a3a2f7" stroke-width="4" stroke-linejoin="round"/>{dots}'
                '<text x="20" y="30" font-family="Space Mono, monospace" font-weight="700" font-size="13" letter-spacing="3" fill="#fffdf6">ADAPTIVE DCA AGENT</text>'
                '<rect x="20" y="200" width="150" height="30" rx="15" fill="#d8f57b"/><text x="95" y="220" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="12" fill="#111">BUY THE DIP</text>'
                '<rect x="182" y="200" width="198" height="30" rx="15" fill="none" stroke="#a3a2f7" stroke-width="2"/><text x="281" y="220" text-anchor="middle" font-family="Space Mono, monospace" font-size="12" fill="#a3a2f7">JUPITER · PREDICTION DATA</text></svg>')
    if kind == "pitch":
        return (f'<svg viewBox="0 0 400 250" preserveAspectRatio="xMidYMid slice"><rect width="400" height="250" fill="#1f7a3a"/>'
                + "".join(f'<rect x="{x}" y="0" width="40" height="250" fill="#22843f"/>' for x in range(0, 400, 80)) +
                '<g fill="none" stroke="#fffdf6" stroke-width="3"><rect x="20" y="20" width="360" height="210"/><line x1="200" y1="20" x2="200" y2="230"/><circle cx="200" cy="125" r="38"/><rect x="20" y="80" width="46" height="90"/><rect x="334" y="80" width="46" height="90"/></g>'
                '<circle cx="200" cy="125" r="5" fill="#fffdf6"/>'
                '<g transform="translate(232 54) rotate(6)"><rect width="132" height="34" rx="8" fill="#fff3b0" stroke="#111" stroke-width="2"/><text x="66" y="22" text-anchor="middle" font-family="Space Mono, monospace" font-weight="700" font-size="12" fill="#111">LIVE TABLE</text></g>'
                '<text x="36" y="212" font-family="Space Mono, monospace" font-weight="700" font-size="13" letter-spacing="2" fill="#fffdf6">WORLD CUP SWEEPSTAKE</text></svg>')
    if kind == "term":
        rows = ["$ t3n signup", "$ t3n quickstart", "$ build tee-contract", "$ register contract", "$ invoke contract"]
        t = "".join(f'<text x="28" y="{78 + i * 30}" font-family="Space Mono, monospace" font-size="15" fill="#fffdf6">{r}</text><text x="370" y="{78 + i * 30}" text-anchor="end" font-family="Space Mono, monospace" font-weight="700" font-size="15" fill="#d8f57b">OK</text>' for i, r in enumerate(rows))
        return (f'<svg viewBox="0 0 400 250" preserveAspectRatio="xMidYMid slice"><rect width="400" height="250" fill="#16161a"/>'
                '<rect width="400" height="34" fill="#26262c"/><circle cx="22" cy="17" r="6" fill="#ef7e4e"/><circle cx="42" cy="17" r="6" fill="#fff3b0"/><circle cx="62" cy="17" r="6" fill="#d8f57b"/>'
                '<text x="388" y="22" text-anchor="end" font-family="Space Mono, monospace" font-size="11" letter-spacing="2" fill="#8a8a92">TERMINAL3 ADK</text>' + t + '</svg>')
    return ""


def builds_page():
    P = {p["slug"]: p for p in C["projects"]}
    order = ["oren", "kingdomsol", "market-whisperer", "stablesave", "pollinet", "kickoff-pool", "cap", "bounty-builds"]
    cols = ["c-orange", "c-yellow", "c-blue", "c-pink"]
    stk = ["code", "star", "code", "nib", "globe", "play", "code", "star"]
    cards = ""
    for i, s in enumerate(order):
        p = P[s]
        rec = "".join(f'<li>{E(r)}</li>' for r in p.get("recognition", []))
        rec = f'<ul class="recs">{rec}</ul>' if rec else ""
        links = "".join(f'<a class="go" href="{l["url"]}" target="_blank" rel="noopener">{E(l["label"])} <span aria-hidden="true">↗</span></a>' for l in p.get("links", []))
        note = f'<p class="note">{E(p["note"])}</p>' if p.get("note") else ""
        clip = CLIP if i % 3 == 1 else ""
        shot = (f'<img class="bshot" src="/assets/img/builds/{p["image"]}" alt="{E(p["name"])} screenshot" loading="lazy">' if p.get("image")
                else f'<span class="bshot bart" aria-hidden="true">{build_art(p.get("design", ""))}</span>')
        cards += f"""<article class="wcard bcard fade" id="{s}">
  <div class="wmedia bface has-shot {cols[i % 4]}">{shot}<span class="bname">{E(p['name'])}</span><span class="bkind">{E(p['role'])}</span>{sticker(stk[i], "s-card")}</div>{clip}
  <div class="cap"><h2>{E(p['name'])}</h2><span class="cap-c">{E(p['kind'])}</span></div>
  <p class="dek">{E(p['overview'])}</p>
  {('<p class="dek"><strong>My part.</strong> ' + E(p["contribution"]) + "</p>") if p["slug"] == "oren" else ""}
  {rec}{note}
  <div class="golinks">{links}</div>
</article>"""
    page = inner_head("Builds", "Builds by Theophilus (Web3theo): Oren, KingdomSol, Market Whisperer, StableSave, Cap and more on Solana.",
                      "/builds", "builds")
    page += sr_title("Builds by Theophilus (Web3theo)", "An AI trading terminal, a Solana card game, an AI agent, a DeFi prototype and open-source work, <mark>shipped in hackathons, classes and bounties.</mark>")
    page += grid(cards)
    page += quotes([(C["quotes"][0]["q"], C["quotes"][0]["by"])])
    page += footer()
    write("builds.html", page)


# ---------------------------------------------------------------- films: archive tiles
def videos_page():
    V = C["videos"]
    feat = next(v for v in V if v.get("featured"))
    cols = ["c-orange", "c-yellow", "c-blue", "c-pink", "c-lilac", "c-lime"]
    tiles = f"""<button class="atile big" type="button" data-src="/media/{feat['slug']}.mp4" data-title="{E(feat['brand'])}: {E(feat['title'])}" aria-label="Play {E(feat['brand'])} {E(feat['title'])} with sound">
  <video autoplay muted loop playsinline preload="none" poster="/media/{feat['slug']}.jpg" src="/media/{feat['slug']}-preview.mp4"></video>
  <span class="acap c-lime">{E(feat['brand'].upper())} · {E(feat['type'].upper())} · {mmss(DUR.get(feat['slug'], 0))}</span>
  <span class="aplay">Tap for sound</span>
</button>"""
    wide = {3, 8}
    for i, v in enumerate([x for x in V if x is not feat]):
        cls = "atile wide" if i in wide else "atile"
        tiles += f"""<button class="{cls}" type="button" data-src="/media/{v['slug']}.mp4" data-title="{E(v['brand'])}: {E(v['title'])}" aria-label="Play {E(v['brand'])} {E(v['title'])}">
  <img src="/media/{v['slug']}.jpg" alt="" loading="lazy">
  <span class="acap {cols[i % 6]}">{E(v['brand'].upper())} · {E(v['type'].upper())} · {mmss(DUR.get(v['slug'], 0))}</span>
  <span class="aplay" aria-hidden="true">▶</span>
</button>"""
    page = inner_head("Videos", "AI motion videos by Theophilus (Web3theo) for Gloam, Sendra, Nuvion, Meteora, ROOT Wallet, Oren, Solflare and more.",
                      "/videos", "videos")
    page += sr_title("Videos by Theophilus (Web3theo)", "14 AI motion videos for teams across Web3. <mark>Tap any tile to watch.</mark>")
    page += f'<section class="arch"><div class="wrap"><div class="atiles">{tiles}</div></div></section>'
    page += """<dialog class="player" id="player" aria-label="Film player">
  <div class="player-in"><p class="player-t" id="player-title"></p><button class="player-x" type="button" id="player-close">Close</button>
  <video id="player-video" controls playsinline></video></div>
</dialog>
"""
    page += footer()
    write("videos.html", page)


# ---------------------------------------------------------------- about
def about_page():
    st = {s["l"]: s["n"] for s in C["stats"]}
    proof = [
        (st["competition wins"], "Competition wins", "Writing bounties and competitions across the Solana ecosystem.", "c-orange"),
        (st["published articles"], "Long-form articles", "Decentralization, payments, treasuries and the SuperteamNG story.", "c-yellow"),
        (st["films"], "AI motion videos", "Gloam, Sendra, Nuvion, Meteora, ROOT Wallet, Oren and more.", "c-blue"),
        (st["builds and products"], "Builds and products", "An AI trading terminal, a Solana card game, an AI agent, a DeFi prototype and open source.", "c-pink"),
    ]
    ws = sorted([w for w in C["writings"] if w.get("cover")], key=lambda w: w["date"], reverse=True)[:4]
    thumbs_w = "".join(f'<img src="/assets/img/writing/{w["cover"]}" alt="" loading="lazy">' for w in ws)
    vids = ["gloam-brand-film.jpg", "sendra-money-moves-like-a-message.jpg", "nuvion-money-has-no-borders.jpg", "oren-mcp-launch-film.jpg"]
    thumbs_v = "".join(f'<img src="/media/{v}" alt="" loading="lazy">' for v in vids)
    wins = [f'{b["category"]} · {b["prize"]}' for b in C.get("bounty_wins", [])] + ["Jupiter · Best DX Reports"]
    chips_w = "".join(f'<span class="chip">{E(x)}</span>' for x in wins) + '<span class="chip ghost">and more</span>'
    chips_b = "".join(f'<span class="chip">{E(x)}</span>' for x in ["Oren", "KingdomSol", "StableSave", "Cap"]) + '<span class="chip ghost">and more</span>'
    extras = [(f'<div class="pchips">{chips_w}</div>', "wins", "/writing"),
              (f'<div class="pthumbs">{thumbs_w}</div>', "nib", "/writing"),
              (f'<div class="pthumbs wide">{thumbs_v}</div>', "play", "/videos"),
              (f'<div class="pchips">{chips_b}</div>', "code", "/builds")]
    def cnt(n):
        d = "".join(ch for ch in n if ch.isdigit())
        return f'<span class="pc-n" data-count="{d}" data-suffix="{E(n[len(d):])}">{E(n)}</span>'
    proof_html = "".join(
        f'<a class="pcard fade {c}" href="{href}">{sticker(stk, "s-pc")}{cnt(n)}<h3>{E(h)}</h3><p>{E(t)}</p>{ex}<span class="pc-go">See them →</span></a>'
        for (n, h, t, c), (ex, stk, href) in zip(proof, extras))
    logos = "".join(
        f'<li class="tile fade"><img src="/assets/img/logos/{f}" alt="{E(n)}" loading="lazy"><span>{E(n)}</span></li>'
        for n, f in C["logos"])
    q = C["quotes"][2]
    qwords = " ".join(f'<span class="w">{E(w)}</span>' for w in q["q"].split())
    page = inner_head("About", "About Theophilus (Web3theo): writer, developer and AI motion video creator in the Solana ecosystem, with 25+ competition wins.",
                      "/about", "about")
    page += f"""<section class="me">
  <div class="wrap me-in">
    <figure class="me-pic" aria-hidden="true">
      <span class="tape tp1"></span>
      <img src="/assets/img/theophilus.jpg" alt="">
      <svg class="pclip me-clip" viewBox="0 0 40 110"><path d="M28 30 V86 a9 9 0 0 1 -18 0 V22 a14 14 0 0 1 28 0 V80" fill="none" stroke="#8a8a8a" stroke-width="3.4" stroke-linecap="round"/></svg>
      <figcaption class="me-hand">it’s me, Theophilus</figcaption>
      {sticker("wins", "s-me1")}{sticker("lp", "s-me2")}{sticker("pro", "s-me3")}
    </figure>
    <div class="me-txt">
      <h1 class="u-h">ABOUT ME</h1>
      <p>I’m Theophilus, also known as Web3theo: a <mark>writer</mark>, <mark>developer</mark> and <mark>AI motion video creator</mark> in the Solana ecosystem. I came into Web3 from graphic design and content writing. Now I write long-form pieces, build on Solana and make films for Web3 teams, with <mark>25+ competition wins</mark> along the way.</p>
      <p>Coach in the Bifrost Coaching Group. Solflare Guardian. SuperteamNG member. LP Army member for Meteora. Superteam Earn Pro member. Solana Fall Class and Turbin3 graduate.</p>
      <p class="me-links"><a href="/contact">Get in touch →</a><a href="/writing">View work →</a><a href="{S['linkedin']}" target="_blank" rel="noopener">LinkedIn ↗</a></p>
      {DOODLE}
    </div>
  </div>
</section>

<section class="proof">
  <div class="wrap">
    <p class="eyebrow">Proof of work</p>
    <div class="pgrid">{proof_html}</div>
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
    </div>
  </div>
</section>
"""
    page += footer()
    write("about.html", page)


# ---------------------------------------------------------------- contact
def contact_page():
    form_id = S.get("formspree_id", "")
    st = {s["l"]: s["n"] for s in C["stats"]}
    rows = [("LONG-FORM WRITING", st["published articles"]), ("BUILDS AND PRODUCTS", st["builds and products"]), ("AI MOTION VIDEOS", st["films"]), ("COMPETITION WINS", st["competition wins"])]
    items = "".join(f'<li><span>{a}</span><span class="dots"></span><span>{b}</span></li>' for a, b in rows)
    bars = "".join(f'<span style="width:{w}px"></span>' for w in [3, 1, 2, 1, 3, 2, 1, 1, 3, 1, 2, 3, 1, 2, 1, 3, 1, 2, 2, 1, 3, 1])
    links = [("Email", "#", EMAIL_HTML, True), ("X", S["x"], "@web3_theo", False), ("LinkedIn", S["linkedin"], "LinkedIn", False),
             ("Medium", S["medium"], "Medium", False), ("GitHub", S["github"], "GitHub", False)]
    lk = ""
    for label, href, shown, mail in links:
        attrs = ' class="js-email"' if mail else ' target="_blank" rel="noopener"'
        lk += f'<a href="{href}"{attrs}>{shown}</a>'
    page = inner_head("Contact", "Contact Theophilus (Web3theo) for writing, Solana builds and AI motion films.", "/contact", "contact")
    page += f"""<section class="talk">
  <div class="wrap talk-in">
    <h1 class="u-h big-h" data-scramble>LET’S TALK</h1>
    <div class="talk-grid">
      <div class="receipt" aria-hidden="true">
        <p class="r-head">WEB3THEO<br>PORTFOLIO INDEX</p>
        <p class="r-sub">THANK YOU FOR STOPPING BY</p>
        <p class="r-line">--------------------------------</p>
        <ul class="r-items">{items}</ul>
        <p class="r-line">--------------------------------</p>
        <p class="r-total"><span>TOTAL</span><span>ONE GOOD STORY</span></p>
        <p class="r-small">PAID IN CURIOSITY · NO REFUNDS ON IDEAS</p>
        <div class="r-bars">{bars}</div>
        <p class="r-small">KEEP THIS RECEIPT</p>
      </div>
      <div class="talk-txt">
        <p>Got a story to tell, a product to ship or a film to make? Send a note and I will get back to you fast.</p>
        <p>Open to freelance work: <mark>long-form writing</mark>, <mark>Solana builds</mark> and <mark>AI motion films</mark> for Web3 teams.</p>
        <h2 class="connect-h">Connect with me</h2>
        <p class="connect">{lk}</p>
        <form class="form" id="contact-form" data-formspree="{E(form_id)}" novalidate>
          <div class="form-row"><label>Name<input name="name" autocomplete="name" required></label>
          <label>Email<input name="email" type="email" autocomplete="email" required></label></div>
          <label>Message<textarea name="message" rows="4" required></textarea></label>
          <button class="send" type="submit">Send message</button>
          <p class="form-note" role="status" aria-live="polite"></p>
        </form>
      </div>
    </div>
  </div>
</section>
"""
    page += footer()
    write("contact.html", page)


def notfound():
    page = inner_head("Page not found", "This page does not exist.", "/404", "none")
    page += ptitle("WRONG DOOR", "This page does not exist.", "Pick a tab above.")
    page += footer()
    write("404.html", page)


def seo():
    urls = ["/", "/writing", "/builds", "/videos", "/about", "/contact"]
    today = datetime.date.today().isoformat()
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sm += "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls)
    sm += "</urlset>\n"
    write("sitemap.xml", sm)
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")


if __name__ == "__main__":
    _minify_css()
    home(); about_page(); contact_page(); writing_page(); builds_page(); videos_page(); notfound(); seo()
    print("built")
