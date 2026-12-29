#!/usr/bin/env python3
"""Build the Bagholder Beacon static site.

Usage: python3 tools/build.py
Reads content/*.md and static/, writes the finished site to docs/
(GitHub Pages serves docs/ on the main branch).

Article file format:
    title: Headline
    section: crypto | markets | tech | economy | your-money
    date: YYYY-MM-DD
    image: name of a picture in static/img (without .jpg); og-<name>.jpg is the share preview
    deck: one-line summary (optional)
    ticker: Label | short joke   (feeds the black banner at the top of every page)
    draft: yes   (optional: skipped when building)
    ---
    Paragraphs separated by blank lines.
"""
import html, os, re, shutil, datetime, json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs"
SITE = "https://bagholderbeacon.com"
NAME = "The Bagholder Beacon"
TAGLINE = "Your bags aren't heavy, they're just misunderstood."
SECTIONS = {"crypto": "Crypto", "markets": "Markets", "tech": "Tech & AI",
            "economy": "Economy", "your-money": "Your Money"}
X_URL = "https://x.com/BagholderBeacon"
IG_URL = "https://www.instagram.com/bagholderbeacon/"
FB_URL = "https://www.facebook.com/search/top?q=The%20Bagholder%20Beacon"
# Visitor counter (cookie-free). Dashboard: https://bagholderbeacon.goatcounter.com
GOATCOUNTER = "https://bagholderbeacon.goatcounter.com/count"
TICKER_SIZE = 4  # lines in the top banner
TICKER_HTML = ""  # filled in by main()
e = html.escape


def load():
    arts = []
    for f in sorted((ROOT / "content").glob("*.md")):
        head, _, body = f.read_text(encoding="utf-8").partition("\n---\n")
        meta = dict(l.split(":", 1) for l in head.splitlines() if ":" in l)
        meta = {k.strip(): v.strip() for k, v in meta.items()}
        if meta.get("draft", "").lower() in ("yes", "true"):
            continue
        assert meta["section"] in SECTIONS, f"{f.name}: unknown section"
        meta["slug"] = f.stem
        meta["paras"] = [p.strip().replace("\n", " ") for p in body.split("\n\n") if p.strip()]
        meta["dt"] = datetime.date.fromisoformat(meta["date"])
        arts.append(meta)
    # newest first; within a day, keep file order stable by title
    arts.sort(key=lambda a: (a["dt"], int(a.get("order", "0"))), reverse=True)
    return arts


def ticker(arts):
    """Banner lines: the newest story with a ticker from each section, up to TICKER_SIZE."""
    picks = {}
    for a in arts:
        if a.get("ticker"):
            picks.setdefault(a["section"], a)
    chosen = list(picks.values())[:TICKER_SIZE]
    chosen.sort(key=lambda a: list(SECTIONS).index(a["section"]))
    lines = []
    for a in chosen:
        label, _, text = (x.strip() for x in a["ticker"].partition("|"))
        lines.append(f'<a href="{url(a)}"><b>{e(label)}</b> {e(text)}</a>')
    return " &nbsp;·&nbsp; ".join(lines)


def url(a):
    return f"/{a['slug']}/"


def nice_date(d):
    return f"{d.strftime('%B')} {d.day}, {d.year}"


def page(title, body, *, desc, path, image=None, active="", kind="website", extra_head=""):
    full_title = title if title == NAME else f"{title} | {NAME}"
    img = f"{SITE}/img/{image}" if image else f"{SITE}/img/og-default.jpg"
    nav = f'<a href="/"{" class=on" if active == "home" else ""}>Latest</a>' + "".join(
        f'<a href="/{k}/"{" class=on" if active == k else ""}>{e(v)}</a>' for k, v in SECTIONS.items()
    ) + f'<a href="/about/"{" class=on" if active == "about" else ""}>About</a>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full_title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{SITE}{path}">
<meta property="og:site_name" content="{NAME}">
<meta property="og:type" content="{kind}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{SITE}{path}">
<meta property="og:image" content="{img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@BagholderBeacon">
<link rel="icon" type="image/png" href="/img/favicon.png">
<link rel="apple-touch-icon" href="/img/apple-touch-icon.png">
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:opsz,wght@8..60,400;8..60,700;8..60,900&family=Inter:wght@400;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
{extra_head}</head>
<body>
<div class="strip"><div class="wrap"><span class="ticker">{TICKER_HTML}</span><span>Satire. Not financial advice. Obviously.</span></div></div>
<header class="mast"><div class="wrap">
 <span class="date" id="today"></span>
 <a href="/" class="logo" aria-label="{NAME} home"><img src="/img/logo-lockup-black.png" alt="{NAME}" width="800" height="292"></a>
 <a href="{X_URL}" class="btn">Follow on X</a>
</div>
<p class="tag">{e(TAGLINE)}</p>
</header>
<nav class="sections" aria-label="Sections"><div class="wrap">{nav}</div></nav>
{body}
<section class="follow"><div class="wrap">
 <div><h2>Get the Beacon in your feed</h2><p>A fresh headline every day on X, Instagram and Facebook. A newsletter is coming soon.</p></div>
 <div class="links"><a class="btn dark" href="{X_URL}">X</a><a class="btn dark" href="{IG_URL}">Instagram</a><a class="btn dark" href="{FB_URL}">Facebook</a></div>
</div></section>
<footer><div class="wrap">
 <div><img src="/img/logo-lockup-white.png" alt="{NAME}" width="800" height="292"><small>{NAME} is a satirical publication. All stories are fiction. Nothing here is financial advice.</small></div>
 <div><h4>Sections</h4>{''.join(f'<a href="/{k}/">{e(v)}</a>' for k, v in SECTIONS.items())}</div>
 <div><h4>Follow</h4><a href="{X_URL}">X</a><a href="{IG_URL}">Instagram</a><a href="{FB_URL}">Facebook</a><a href="/feed.xml">RSS</a></div>
 <div><h4>The Beacon</h4><a href="/about/">About</a><a href="/about/#advertise">Advertise</a><a href="/privacy/">Privacy</a></div>
</div></footer>
<script>
document.getElementById('today').textContent=new Date().toLocaleDateString('en-US',{{weekday:'long',month:'long',day:'numeric',year:'numeric'}});
for(const b of document.querySelectorAll('[data-copy]'))b.addEventListener('click',async()=>{{try{{await navigator.clipboard.writeText(b.dataset.copy);b.textContent='Link copied'}}catch(err){{b.textContent=b.dataset.copy}}}});
</script>
<script data-goatcounter="{GOATCOUNTER}" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
"""


def kick(a):
    return f'<div class="kicker">{e(SECTIONS[a["section"]])}</div>'


def card(a):
    return (f'<a class="card" href="{url(a)}"><img src="/img/{a["image"]}.jpg" alt="" loading="lazy" width="900" height="757">'
            f'{kick(a)}<h3>{e(a["title"])}</h3></a>')


def front(arts, band):
    lead, rest = arts[0], arts[1:]
    side = "".join(
        f'<a href="{url(a)}"><div>{kick(a)}<h3>{e(a["title"])}</h3></div><img src="/img/{a["image"]}.jpg" alt="" loading="lazy" width="900" height="757"></a>'
        for a in rest[:4])
    out = (f'<main class="wrap"><section class="front{"" if side else " solo"}">'
           f'<a class="lead" href="{url(lead)}"><img src="/img/{lead["image"]}.jpg" alt="" width="900" height="757">{kick(lead)}'
           f'<h2>{e(lead["title"])}</h2><p>{e(lead.get("deck", ""))}</p></a>')
    if side:
        out += f'<div class="side">{side}</div>'
    out += "</section>"
    if rest[4:]:
        out += f'<h2 class="band">{e(band)}</h2><div class="grid">{"".join(card(a) for a in rest[4:])}</div>'
    return out + "</main>"


def article(a, arts):
    link = SITE + url(a)
    tweet = f"https://x.com/intent/post?text={_q(a['title'])}&url={_q(link)}"
    fb = f"https://www.facebook.com/sharer/sharer.php?u={_q(link)}"
    more = [x for x in arts if x is not a][:4]
    ld = json.dumps({"@context": "https://schema.org", "@type": "SatiricalArticle", "headline": a["title"],
                     "datePublished": a["date"], "image": f"{SITE}/img/og-{a['image']}.jpg",
                     "publisher": {"@type": "Organization", "name": NAME}}).replace("</", "<\\/")
    body = (f'<main><article>{kick(a)}<h1>{e(a["title"])}</h1>'
            f'<div class="by">By Beacon Staff · {nice_date(a["dt"])} · Satire</div>'
            f'<figure><img src="/img/{a["image"]}.jpg" alt="" width="900" height="757"></figure><figcaption>Photos: Pexels</figcaption>'
            f'<div class="body">{"".join(f"<p>{e(p)}</p>" for p in a["paras"])}</div>'
            f'<div class="share"><a href="{e(tweet)}">Share on X</a><a href="{e(fb)}">Share on Facebook</a>'
            f'<button type="button" data-copy="{e(link)}">Copy link</button></div></article>'
            f'<div class="wrap"><h2 class="band">More from the Beacon</h2><div class="grid">{"".join(card(x) for x in more)}</div></div></main>')
    return page(a["title"], body, desc=a.get("deck") or a["title"], path=url(a), image=f"og-{a['image']}.jpg",
                active=a["section"], kind="article",
                extra_head=f'<script type="application/ld+json">{ld}</script>\n')


def _q(s):
    from urllib.parse import quote
    return quote(s, safe="")


ABOUT = """<main class="page"><h1>About the Beacon</h1>
<p>The Bagholder Beacon is finance's newest satirical news outlet, reporting on crypto, markets, tech, AI and your money with the accuracy of a technical analyst and the confidence of a man who just bought the top.</p>
<p class="notice"><b>This is satire.</b> Everything on this site is made up for comedy. Quotes are invented and attributed to fictional people. Nothing here is financial advice, and if you trade based on it, that's on you.</p>
<p>We serve a global readership of holders, hodlers and people who meant to sell in 2021.</p>
<h2 id="advertise">Advertise and contact</h2>
<p>For sponsorships, advertising or tips, email <b>bagholderbeacon@protonmail.com</b>.</p>
</main>"""

PRIVACY = """<main class="page"><h1>Privacy</h1>
<p>Last updated: {date}</p>
<p>This site does not use accounts, tracking cookies or advertising trackers.</p>
<p>We count visits with <a href="https://www.goatcounter.com/privacy"><u>GoatCounter</u></a>, a privacy-friendly counter. It shows us totals such as which pages were read, which site or link visitors came from, and their country, language, browser, operating system and screen size. It uses no cookies. Your IP address and browser details are used briefly, for up to 8 hours in memory, to avoid counting the same visit twice and to work out your country, and your IP address is not stored.</p>
<p>Fonts are loaded from Google Fonts, which may receive your IP address as part of delivering them. The site is hosted on GitHub Pages, which may keep standard server logs.</p>
<p>If we add a newsletter or advertising later, we will update this page first.</p>
<p>Questions: bagholderbeacon@protonmail.com</p>
</main>"""


def main():
    global TICKER_HTML
    arts = load()
    TICKER_HTML = ticker(arts)
    if not any(a.get("ticker") for a in arts if a["dt"] == arts[0]["dt"]):
        print("NOTE: no story from the newest day has a ticker line, so the top banner is going stale.")
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)
    w = lambda p, s: (OUT / p).parent.mkdir(parents=True, exist_ok=True) or (OUT / p).write_text(s, encoding="utf-8")
    w("index.html", page(NAME, front(arts, "Latest"), path="/", active="home",
                         desc="Satirical news about crypto, markets, tech, AI and your money. " + TAGLINE))
    for k, v in SECTIONS.items():
        sec = [a for a in arts if a["section"] == k]
        body = front(sec, "More " + v) if sec else '<main class="page"><h1>Coming soon</h1><p>Our reporters are still waiting for this market to recover.</p></main>'
        w(f"{k}/index.html", page(v, body, path=f"/{k}/", active=k, desc=f"{v} news from {NAME}. Satire."))
    for a in arts:
        w(f"{a['slug']}/index.html", article(a, arts))
    w("about/index.html", page("About", ABOUT, path="/about/", active="about", desc=f"About {NAME}, a satirical finance news site."))
    w("privacy/index.html", page("Privacy", PRIVACY.format(date=nice_date(datetime.date.today())), path="/privacy/", desc="Privacy policy."))
    w("404.html", page("Page not found", '<main class="page"><h1>This page has been rugged</h1><p>It was here a minute ago. <a href="/"><u>Back to the front page</u></a>.</p></main>', path="/404.html", desc="Page not found."))
    urls = ["/", "/about/", "/privacy/"] + [f"/{k}/" for k in SECTIONS] + [url(a) for a in arts]
    w("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
      + "".join(f"<url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n")
    w("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    items = "".join(
        f"<item><title>{e(a['title'])}</title><link>{SITE}{url(a)}</link><guid>{SITE}{url(a)}</guid>"
        f"<pubDate>{a['dt'].strftime('%a, %d %b %Y')} 00:00:00 +0000</pubDate><description>{e(a.get('deck', ''))}</description></item>"
        for a in arts[:30])
    w("feed.xml", f'<?xml version="1.0" encoding="UTF-8"?>\n<rss version="2.0"><channel><title>{NAME}</title><link>{SITE}/</link>'
      f"<description>{e(TAGLINE)}</description>{items}</channel></rss>\n")
    w("CNAME", "bagholderbeacon.com\n")
    w(".nojekyll", "")
    print(f"Built {len(arts)} articles into {OUT}")


if __name__ == "__main__":
    main()
