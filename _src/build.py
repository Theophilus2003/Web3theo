#!/usr/bin/env python3
"""Builds the static multi-page site from _src/content.json.

Run from the repo root:  python3 _src/build.py
It writes index.html, writings.html, writings/*.html, videos.html,
projects.html, projects/*.html, about.html, 404.html, sitemap.xml and robots.txt.
Edit _src/content.json to change words, then run it again.
"""
import json, os, html, datetime, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
C = json.load(open(os.path.join(ROOT, "_src", "content.json"), encoding="utf-8"))
S = C["site"]
BASE = S["url"].rstrip("/")
E = html.escape


def fmt_date(d):
    return datetime.date.fromisoformat(d).strftime("%b %-d, %Y")


def mmss(sec):
    sec = int(round(sec))
    return "%d:%02d" % (sec // 60, sec % 60)


def write(rel, text):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path) or ROOT, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


EMAIL_HTML = "Sodiipoabayomi2003&#64;gmail&#46;com"  # built into a mailto by assets/js/site.js

X_ICON = '<svg viewBox="0 0 24 24" aria-hidden="true" width="16" height="16"><path fill="currentColor" d="M18.9 2H22l-6.8 7.8L23 22h-6.2l-4.8-6.3L6.4 22H3.3l7.3-8.3L1 2h6.3l4.4 5.8L18.9 2Zm-1.1 18h1.7L6.3 3.9H4.5L17.8 20Z"/></svg>'


def head(title, desc, path, image=None, kind="website", jsonld=None):
    url = BASE + path
    img = BASE + (image or "/assets/img/og-default.jpg")
    full = title if title.startswith("Theophilus") else "%s | Theophilus (Web3Theo)" % title
    ld = '<script type="application/ld+json">%s</script>' % json.dumps(jsonld) if jsonld else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(full)}</title>
<meta name="description" content="{E(desc)}">
<link rel="canonical" href="{E(url)}">
<meta property="og:type" content="{kind}">
<meta property="og:site_name" content="Theophilus (Web3Theo)">
<meta property="og:title" content="{E(full)}">
<meta property="og:description" content="{E(desc)}">
<meta property="og:url" content="{E(url)}">
<meta property="og:image" content="{E(img)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="{E(S['x_handle'])}">
<meta name="twitter:creator" content="{E(S['x_handle'])}">
<meta name="twitter:title" content="{E(full)}">
<meta name="twitter:description" content="{E(desc)}">
<meta name="twitter:image" content="{E(img)}">
<meta name="theme-color" content="#0b0b0d">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300..900;1,9..144,300..900&family=DM+Sans:opsz,wght@9..40,300..600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/site.css">
{ld}
</head>
"""


NAV = [("Home", "/"), ("Writings", "/writings"), ("Videos", "/videos"), ("Projects", "/projects"), ("About", "/about")]


def nav(active):
    links = "".join(
        f'<li><a href="{h}"{" aria-current=\"page\"" if n == active else ""}>{n}</a></li>' for n, h in NAV)
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="nav" id="nav">
  <div class="nav-in">
    <a class="mark" href="/">Theophilus<span>Web3Theo</span></a>
    <nav aria-label="Main"><ul class="nav-links" id="navlinks">{links}
      <li class="nav-x"><a href="{S['x']}" target="_blank" rel="noopener" aria-label="Web3Theo on X">{X_ICON}<span>{E(S['x_handle'])}</span></a></li>
    </ul></nav>
    <button class="menu" id="menu" type="button" aria-expanded="false" aria-controls="navlinks">Menu</button>
  </div>
</header>
<main id="main">
"""


def footer():
    return f"""</main>
<footer class="foot">
  <div class="wrap foot-in">
    <div>
      <div class="foot-name">Theophilus <em>(Web3Theo)</em></div>
      <p class="foot-line">{E(S['role'])}.</p>
    </div>
    <ul class="foot-links">
      {''.join(f'<li><a href="{h}">{n}</a></li>' for n, h in NAV)}
    </ul>
    <ul class="foot-links">
      <li><a href="{S['x']}" target="_blank" rel="noopener">X</a></li>
      <li><a href="{S['medium']}" target="_blank" rel="noopener">Medium</a></li>
      <li><a href="{S['github']}" target="_blank" rel="noopener">GitHub</a></li>
      <li><a href="{S['linkedin']}" target="_blank" rel="noopener">LinkedIn</a></li>
      <li><a href="#" class="js-email">Email</a></li>
    </ul>
  </div>
  <div class="wrap foot-base">© 2026 Theophilus (Web3Theo)</div>
</footer>
<script src="/assets/js/site.js" defer></script>
</body>
</html>
"""


def cover(w, cls="cover"):
    if w.get("cover"):
        return f'<img class="{cls}" src="/assets/img/writing/{w["cover"]}" alt="" loading="lazy" width="720" height="405">'
    return f'<div class="{cls} tcover" aria-hidden="true"><span>{E(w["category"])}</span><strong>{E(w["title"])}</strong></div>'


def meta_line(w):
    win = '<span class="win">Winner</span>' if w.get("winner") else ""
    return f'<span>{fmt_date(w["date"])}</span><span>{E(w["category"])}</span><span>{w["read"]} min read</span>{win}'


def writing_row(w):
    return f"""<li class="wrow" data-cat="{E(w['category'])}">
  <a href="/writings/{w['slug']}">
    <div class="wrow-meta">{meta_line(w)}</div>
    <div class="wrow-main"><h3>{E(w['title'])}</h3><p>{E(w['dek'])}</p></div>
    <div class="wrow-img">{cover(w, 'cover sm')}</div>
  </a>
</li>"""


def video_card(v, big=False):
    dur = mmss(v["dur"])
    return f"""<figure class="film{' big' if big else ''}" id="{v['slug']}">
  <button class="film-play" type="button" data-src="/videos/{v['slug']}.mp4" data-title="{E(v['brand'] + ': ' + v['title'])}" aria-label="Play {E(v['brand'] + ' ' + v['title'])}">
    <img src="/videos/{v['slug']}.jpg" alt="" loading="lazy" width="960" height="540">
    <span class="film-btn" aria-hidden="true"></span><span class="film-dur">{dur}</span>
  </button>
  <figcaption><span class="film-k">{E(v['brand'])} · {E(v['type'])}</span><strong>{E(v['title'])}</strong><span class="film-d">{E(v['dek'])}</span></figcaption>
</figure>"""


def project_row(p):
    tags = "".join(f"<span>{E(t)}</span>" for t in p["tech"][:3])
    return f"""<li class="prow">
  <a href="/projects/{p['slug']}">
    <span class="prow-kind">{E(p['kind'])}</span>
    <span class="prow-name">{E(p['name'])}</span>
    <span class="prow-line">{E(p['line'])}</span>
    <span class="prow-tags">{tags}</span>
    <span class="prow-go" aria-hidden="true">→</span>
  </a>
</li>"""


PERSON = {"@context": "https://schema.org", "@type": "Person", "name": "Theophilus", "alternateName": "Web3Theo",
          "url": BASE, "image": BASE + "/assets/img/theophilus-portrait.jpg",
          "jobTitle": "Web3 content creator, writer and builder",
          "sameAs": [S["x"], S["medium"], S["github"], S["linkedin"]]}

# film durations
DUR = json.load(open(os.path.join(ROOT, "_src", "durations.json")))
for v in C["videos"]:
    v["dur"] = DUR.get(v["slug"], 0)

writings = sorted(C["writings"], key=lambda w: w["date"], reverse=True)
videos = C["videos"]
projects = C["projects"]

# ---------- HOME ----------
feat_w = [w for w in writings if w.get("featured")]
lead = feat_w[0]
others = [w for w in feat_w[1:]] + [w for w in writings if not w.get("featured")]
others = others[:3]
stats = "".join(f'<li><strong>{E(s["n"])}</strong><span>{E(s["l"])}</span></li>' for s in C["stats"])
logos = "".join(f'<li><img src="/assets/img/logos/{f}" alt="" width="28" height="28" loading="lazy"><span>{E(n)}</span></li>' for n, f in C["logos"])
home = head("Theophilus (Web3Theo) | Web3 content creator, writer & builder",
            "Theophilus (Web3Theo) writes, films and builds for Web3: long-form Solana research, AI motion films for crypto brands, and products on Solana.",
            "/", jsonld=PERSON) + nav("Home") + f"""
<section class="intro wrap">
  <div class="intro-text fade">
    <p class="kicker">Theophilus · Web3Theo</p>
    <h1>I write, film and build <em>for Web3.</em></h1>
    <p class="lede">I'm a Web3 content creator, writer and builder in the Solana ecosystem. I turn protocols into stories people finish reading, make films for crypto brands, and ship products on Solana.</p>
    <p class="intro-links"><a href="/writings">Read the writing</a><a href="/videos">Watch the films</a><a href="/projects">See the projects</a></p>
  </div>
  <div class="intro-photo"><img src="/assets/img/theophilus.jpg" alt="Theophilus, Web3Theo" width="1100" height="1478"></div>
</section>

<section class="wrap stats-band fade" aria-label="At a glance"><ul class="stats">{stats}</ul></section>

<section class="wrap block">
  <div class="block-head"><h2>Featured writing</h2><a class="more" href="/writings">All writings →</a></div>
  <div class="lead-story fade">
    <a href="/writings/{lead['slug']}" class="lead-img">{cover(lead)}</a>
    <div class="lead-text">
      <div class="meta">{meta_line(lead)}</div>
      <h3><a href="/writings/{lead['slug']}">{E(lead['title'])}</a></h3>
      <p>{E(lead['dek'])}</p>
    </div>
  </div>
  <ul class="wlist">{''.join(writing_row(w) for w in others)}</ul>
</section>

<section class="band">
  <div class="wrap block">
    <div class="block-head"><h2>Selected films</h2><a class="more" href="/videos">All 14 films →</a></div>
    <div class="films-home">{video_card(videos[0], True)}{''.join(video_card(v) for v in videos[1:3])}</div>
  </div>
</section>

<section class="wrap block">
  <div class="block-head"><h2>Featured projects</h2><a class="more" href="/projects">All projects →</a></div>
  <ul class="plist">{''.join(project_row(p) for p in projects if p.get('featured'))}</ul>
</section>

<section class="wrap block logos-block">
  <p class="kicker">Written for, written about and worked with</p>
  <ul class="logos">{logos}</ul>
</section>

<section class="wrap cta fade">
  <h2>Have a story worth telling?</h2>
  <p><a class="btn" href="/about#contact">Work with me</a><a class="btn ghost" href="{S['x']}" target="_blank" rel="noopener">Follow on X</a></p>
</section>
""" + footer()
write("index.html", home)

# ---------- WRITINGS ----------
cats = []
for w in writings:
    if w["category"] not in cats:
        cats.append(w["category"])
chips = '<button type="button" class="chip on" data-filter="all">All</button>' + "".join(
    f'<button type="button" class="chip" data-filter="{E(c)}">{E(c)}</button>' for c in cats)
onx = "".join(f'<li><a href="{x["url"]}" target="_blank" rel="noopener"><strong>{E(x["title"])} ↗</strong><span>{E(x["dek"])}</span></a></li>' for x in C["on_x"])
wpage = head("Writings", "Articles, explainers and research on Solana, stablecoins and Web3 by Theophilus (Web3Theo).", "/writings") + nav("Writings") + f"""
<section class="wrap page-head">
  <p class="kicker">Writings</p>
  <h1>Words that <em>work.</em></h1>
  <p class="lede">Long-form research, explainers and essays on Solana, stablecoins and the communities around them. {len(writings)} published articles, with 12+ competition wins between them and my threads.</p>
</section>
<section class="wrap block">
  <div class="chips" role="group" aria-label="Filter by category">{chips}</div>
  <ul class="wlist full" id="wlist">{''.join(writing_row(w) for w in writings)}</ul>
</section>
<section class="wrap block onx">
  <div class="block-head"><h2>On X</h2><a class="more" href="{S['x']}" target="_blank" rel="noopener">{E(S['x_handle'])} ↗</a></div>
  <ul class="xlist">{onx}</ul>
  <p class="placeholder">Thread archive coming soon. Until then, the threads live on X.</p>
</section>
""" + footer()
write("writings.html", wpage)

for i, w in enumerate(writings):
    page_url = BASE + "/writings/" + w["slug"]
    share_x = "https://x.com/intent/tweet?" + urllib.parse.urlencode({"text": w["title"] + " by @web3_theo", "url": page_url})
    share_li = "https://www.linkedin.com/sharing/share-offsite/?" + urllib.parse.urlencode({"url": page_url})
    more = [x for x in writings if x["slug"] != w["slug"]][:3]
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": w["title"], "datePublished": w["date"],
          "author": {"@type": "Person", "name": "Theophilus", "alternateName": "Web3Theo", "url": BASE},
          "description": w["dek"], "url": page_url, "sameAs": w["url"]}
    if w.get("cover"):
        ld["image"] = BASE + "/assets/img/writing/" + w["cover"]
    img = "/assets/img/writing/" + w["cover"] if w.get("cover") else None
    page = head(w["title"], w["dek"], "/writings/" + w["slug"], image=img, kind="article", jsonld=ld) + nav("Writings") + f"""
<article class="article">
  <header class="wrap-read art-head">
    <a class="back" href="/writings">← All writings</a>
    <div class="meta">{meta_line(w)}</div>
    <h1>{E(w['title'])}</h1>
    <p class="lede">{E(w['dek'])}</p>
  </header>
  <div class="wrap-wide art-cover">{cover(w, 'cover xl')}</div>
  <div class="wrap-read art-body">
    <p>Published on Medium. The full article lives there.</p>
    <p><a class="btn" href="{w['url']}" target="_blank" rel="noopener">Read the full article on Medium ↗</a></p>
    <div class="share">
      <span>Share</span>
      <a href="{E(share_x)}" target="_blank" rel="noopener">X</a>
      <a href="{E(share_li)}" target="_blank" rel="noopener">LinkedIn</a>
      <button type="button" class="js-copy" data-url="{E(page_url)}">Copy link</button>
    </div>
  </div>
</article>
<section class="wrap block">
  <div class="block-head"><h2>More writing</h2><a class="more" href="/writings">All writings →</a></div>
  <ul class="wlist">{''.join(writing_row(x) for x in more)}</ul>
</section>
""" + footer()
    write("writings/%s.html" % w["slug"], page)

# ---------- VIDEOS ----------
vf = videos[0]
total = sum(v["dur"] for v in videos)
vpage = head("Videos", "Brand films, launch films and explainers for Solana and fintech teams, made by Theophilus (Web3Theo) with AI motion tools.", "/videos", image="/videos/%s.jpg" % vf["slug"]) + nav("Videos") + f"""
<section class="wrap page-head">
  <p class="kicker">Videos</p>
  <h1>Films that <em>move.</em></h1>
  <p class="lede">Brand films, launch films and explainers for Solana and fintech teams, made with AI motion tools. {len(videos)} films, about {round(total / 60)} minutes in all.</p>
</section>
<section class="wrap block">
  <div class="feature-film">
    <video controls preload="none" playsinline poster="/videos/{vf['slug']}.jpg" src="/videos/{vf['slug']}.mp4"></video>
    <div class="ff-text">
      <p class="kicker">Featured film</p>
      <h2>{E(vf['brand'])}: {E(vf['title'])}</h2>
      <p>{E(vf['dek'])}</p>
      <div class="meta"><span>{E(vf['type'])}</span><span>{mmss(vf['dur'])}</span></div>
      {f'<p><a class="more" href="{vf["site"]}" target="_blank" rel="noopener">Visit {E(vf["brand"])} ↗</a></p>' if vf.get('site') else ''}
    </div>
  </div>
</section>
<section class="wrap block">
  <div class="films">{''.join(video_card(v) for v in videos[1:])}</div>
</section>
<dialog class="player" id="player" aria-label="Film player">
  <div class="player-in">
    <div class="player-bar"><strong id="player-title"></strong><button type="button" class="player-x" id="player-x" aria-label="Close player">Close</button></div>
    <video id="player-video" controls playsinline></video>
  </div>
</dialog>
""" + footer()
write("videos.html", vpage)

# ---------- PROJECTS ----------
ppage = head("Projects", "Products, hackathon builds and Web3 projects Theophilus (Web3Theo) has built or contributed to on Solana.", "/projects") + nav("Projects") + f"""
<section class="wrap page-head">
  <p class="kicker">Projects</p>
  <h1>Things I have <em>built.</em></h1>
  <p class="lede">Products, hackathon builds and Web3 projects I've built or helped grow, from a Solana card game to an AI trading agent.</p>
</section>
<section class="wrap block">
  <ul class="plist full">{''.join(project_row(p) for p in projects)}</ul>
</section>
""" + footer()
write("projects.html", ppage)


def section(label, body):
    if not body:
        body = '<p class="placeholder">To be added.</p>'
    return f'<section class="pd-sec"><h2>{label}</h2>{body}</section>'


for i, p in enumerate(projects):
    para = lambda t: f"<p>{E(t)}</p>" if t else ""
    rec = "".join(f"<li>{E(r)}</li>" for r in p["recognition"])
    links = "".join(f'<a class="btn ghost" href="{l["url"]}" target="_blank" rel="noopener">{E(l["label"])} ↗</a>' for l in p["links"])
    tech = "".join(f"<li>{E(t)}</li>" for t in p["tech"])
    nxt = projects[(i + 1) % len(projects)]
    note = f'<p class="note">{E(p["note"])}</p>' if p.get("note") else ""
    page = head(p["name"], p["line"] + " " + p["overview"][:120], "/projects/" + p["slug"]) + nav("Projects") + f"""
<article class="wrap pd">
  <header class="pd-head">
    <a class="back" href="/projects">← All projects</a>
    <p class="kicker">{E(p['kind'])}</p>
    <h1>{E(p['name'])}</h1>
    <p class="lede">{E(p['line'])}</p>
    <dl class="pd-facts"><div><dt>Role</dt><dd>{E(p['role'])}</dd></div><div><dt>Built with</dt><dd>{E(', '.join(p['tech']))}</dd></div></dl>
    {f'<p class="pd-links">{links}</p>' if links else ''}
  </header>
  <div class="pd-body">
    {section('Overview', para(p['overview']) + note)}
    {section('Problem', para(p['problem']))}
    {section('Solution', para(p['solution']))}
    {section('My contribution', para(p['contribution']))}
    {section('Recognition', f'<ul class="ticks">{rec}</ul>' if rec else '')}
    {section('Technologies', f'<ul class="taglist">{tech}</ul>')}
    {section('Links', f'<p class="pd-links">{links}</p>' if links else '')}
  </div>
  <a class="next" href="/projects/{nxt['slug']}"><span>Next project</span><strong>{E(nxt['name'])} →</strong></a>
</article>
""" + footer()
    write("projects/%s.html" % p["slug"], page)

# ---------- ABOUT ----------
roles = "".join(f'<li><span class="r-tag">{E(r["tag"])}</span><strong>{E(r["name"])}</strong><span>{E(r["line"])}</span></li>' for r in C["roles"])
svcs = "".join(f'<li><strong>{E(a)}</strong><span>{E(b)}</span></li>' for a, b in C["services"])
quotes = "".join(f'<figure><blockquote>“{E(q["q"])}”</blockquote><figcaption>{E(q["by"])}</figcaption></figure>' for q in C["quotes"])
opts = "".join(f"<option>{E(a)}</option>" for a, b in C["services"]) + "<option>Video or motion film</option><option>Other</option>"
apage = head("About", "The story of Theophilus (Web3Theo): from graphic design and content writing into Web3, writing, building and filming in the Solana ecosystem.", "/about", image="/assets/img/og-default.jpg", jsonld=PERSON) + nav("About") + f"""
<section class="wrap about-top">
  <div class="about-text">
    <p class="kicker">About</p>
    <h1>Hi, I'm <em>Theophilus.</em></h1>
    <p class="lede">Most people online know me as Web3Theo.</p>
    <p>I started out in graphic design and content writing. That path led me into Web3, and into the Solana ecosystem, where I've stayed.</p>
    <p>Today I write long-form research, explainers and threads, build on Solana, and make AI motion films for teams across the ecosystem. My work has won 12+ competitions, judged by people who know the space.</p>
    <p>I studied Computer Science at Glorious Vision University (B.Sc., 2022 to 2025) and I'm a graduate of the Solana Fall Class and Turbin3. I'm freelancing now and open to new work.</p>
  </div>
  <div class="about-photo"><img src="/assets/img/theophilus-portrait.jpg" alt="Theophilus, Web3Theo" width="720" height="828"></div>
</section>

<section class="wrap stats-band" aria-label="Numbers"><ul class="stats">
  <li><strong>12+</strong><span>competition wins</span></li>
  <li><strong>5+</strong><span>years in crypto</span></li>
  <li><strong>10k+</strong><span>followers grown</span></li>
  <li><strong>150%</strong><span>engagement growth</span></li>
</ul></section>

<section class="wrap block two">
  <h2>Where I show up</h2>
  <ul class="roles">{roles}</ul>
</section>

<section class="wrap block two">
  <h2>What I do</h2>
  <ul class="svcs">{svcs}</ul>
</section>

<section class="wrap block two">
  <h2>Kind words</h2>
  <div class="quotes">{quotes}</div>
</section>

<section class="band" id="contact">
  <div class="wrap block contact">
    <div>
      <h2>Let's build something <em>worth reading.</em></h2>
      <p class="avail"><span class="dot"></span>Taking on new projects now</p>
      <ul class="clinks">
        <li><a href="#" class="js-email">{EMAIL_HTML}</a></li>
        <li><a href="{S['x']}" target="_blank" rel="noopener">X · {E(S['x_handle'])}</a></li>
        <li><a href="{S['medium']}" target="_blank" rel="noopener">Medium</a></li>
        <li><a href="{S['github']}" target="_blank" rel="noopener">GitHub · Theophilus2003</a></li>
        <li><a href="{S['linkedin']}" target="_blank" rel="noopener">LinkedIn</a></li>
      </ul>
    </div>
    <form class="cform" id="cform" data-formspree="{E(S['formspree_id'])}" novalidate>
      <div class="hp" aria-hidden="true"><label for="f-gotcha">Leave this empty</label><input type="text" id="f-gotcha" name="_gotcha" tabindex="-1" autocomplete="off"></div>
      <div class="row2">
        <label>Your name<input type="text" name="name" required autocomplete="name"></label>
        <label>Email<input type="email" name="email" required autocomplete="email"></label>
      </div>
      <label>Company or brand<input type="text" name="company" autocomplete="organization" placeholder="Optional"></label>
      <label>What do you need?<select name="service"><option value="">Pick one</option>{opts}</select></label>
      <label>Tell me about the project<textarea name="message" required rows="5"></textarea></label>
      <button type="submit" class="btn" id="fsub">Send message</button>
      <p class="fnote" id="fnote" aria-live="polite">I reply within 24 hours.</p>
    </form>
  </div>
</section>
""" + footer()
write("about.html", apage)

# ---------- 404 ----------
write("404.html", head("Page not found", "This page does not exist.", "/404") + nav("") + """
<section class="wrap page-head">
  <p class="kicker">404</p>
  <h1>This page <em>wandered off.</em></h1>
  <p class="lede">Try the <a href="/writings">writings</a>, the <a href="/videos">films</a> or the <a href="/projects">projects</a>.</p>
</section>
""" + footer())

# ---------- sitemap + robots ----------
paths = ["/", "/writings", "/videos", "/projects", "/about"] + ["/writings/" + w["slug"] for w in writings] + ["/projects/" + p["slug"] for p in projects]
write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
      "".join(f"  <url><loc>{BASE}{p}</loc></url>\n" for p in paths) + "</urlset>\n")
write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
print("built", len(paths), "pages")
