#!/usr/bin/env python3
"""Build Achievers Picks (picks.achieverstechnology.com) — static Amazon Associates site.

Every Amazon link is generated from ONE tracking ID, so no link can ship
without it. Edit PICKS / GUIDES / TAG, then run:  python3 build.py
The build refuses to write if any Amazon link lacks the tag.
"""
import html, pathlib, re, sys
from urllib.parse import quote_plus

TAG = "amazonass0d8e-21"          # Amazon Associates tracking ID (store ID)
STORE = "https://www.amazon.in"
SITE = "https://picks.achieverstechnology.com"
DISCLOSURE = "As an Amazon Associate I earn from qualifying purchases."
UPDATED = "2 December 2026"
UPDATED_ISO = "2026-12-02"
OUT = pathlib.Path(__file__).parent


def amz_search(keywords):
    return f"{STORE}/s?k={quote_plus(keywords)}&tag={TAG}"


def amz_product(asin):
    return f"{STORE}/dp/{asin}/?tag={TAG}"


def link(item):
    return amz_product(item["asin"]) if item.get("asin") else amz_search(item["q"])


# Each item: name, why, look, and EITHER "asin" (exact product from SiteStripe) or "q" (search keywords).
PICKS = [
    {"id": "cameras", "title": "Home security cameras",
     "intro": "Wi-Fi cameras we suggest to friends and family for keeping an eye on home, elders, pets or the front gate from your phone.",
     "items": [
        {"name": "Qubo indoor Wi-Fi security camera", "asin": "B0G64G64YL",
         "why": "Watch rooms, kids, elders or pets live from your phone, with motion alerts when something moves.",
         "look": "Pan-tilt 360° view, night vision, two-way talk, microSD and cloud recording options, and a Made-in-India brand with local service."},
        {"name": "Qubo outdoor Wi-Fi security camera", "asin": "B0H2LW2B47",
         "why": "Covers the gate, parking or entrance, and alerts you on your phone when someone comes in.",
         "look": "Weatherproof body for Indian monsoons, colour night vision, person detection, and a strong Wi-Fi signal where you mount it."},
        {"name": "High-endurance microSD card", "q": "high endurance microsd card 128gb for cctv camera",
         "why": "Cameras write video all day; ordinary cards wear out quickly. A high-endurance card keeps recording reliably.",
         "look": "Marked 'High Endurance' or for surveillance, 64–128 GB, Class 10 / U3."},
     ]},
    {"id": "work-from-home", "title": "Work-from-home desk",
     "intro": "The kit we actually use while writing code eight hours a day. Comfort first, then speed.",
     "items": [
        {"name": "Mechanical keyboard", "q": "mechanical keyboard hot swappable",
         "why": "Tactile switches reduce typos and finger fatigue on long coding days.",
         "look": "Hot-swappable switches, USB-C, a 75% or TKL layout to keep the mouse close."},
        {"name": "Ergonomic wireless mouse", "q": "ergonomic vertical wireless mouse",
         "why": "A vertical grip keeps your wrist neutral and helps avoid strain.",
         "look": "Multi-device pairing, rechargeable battery, adjustable DPI."},
        {"name": "27-inch QHD monitor", "q": "27 inch QHD IPS monitor",
         "why": "2560×1440 fits two code panes side by side without squinting.",
         "look": "IPS panel, height-adjustable stand, USB-C with power delivery if you use a laptop."},
        {"name": "Laptop stand", "q": "aluminium adjustable laptop stand",
         "why": "Raising the screen to eye level is the cheapest posture fix there is.",
         "look": "Aluminium build, several height steps, folds flat for travel."},
        {"name": "Ergonomic office chair", "q": "ergonomic office chair lumbar support",
         "why": "You sit in it longer than you sleep in your bed — worth getting right.",
         "look": "Adjustable lumbar support, seat depth and armrests; breathable mesh back."},
     ]},
    {"id": "developer-gear", "title": "Developer gear",
     "intro": "Hardware that pays for itself in saved time when you build and test apps.",
     "items": [
        {"name": "Portable SSD (1 TB)", "q": "portable ssd 1tb usb c",
         "why": "Fast backups and moving large builds, VM images or video between machines.",
         "look": "USB 3.2 Gen 2 (1000 MB/s+), shock resistance, hardware encryption."},
        {"name": "USB-C hub / dock", "q": "usb c hub hdmi ethernet pd",
         "why": "One cable to connect monitor, network and peripherals to a thin laptop.",
         "look": "4K HDMI at 60 Hz, gigabit Ethernet, 100 W pass-through charging."},
        {"name": "Noise-cancelling headphones", "q": "active noise cancelling headphones",
         "why": "Focus time in a noisy home or office, and clear audio on client calls.",
         "look": "Good ANC, a built-in mic for calls, 30+ hours battery, multipoint Bluetooth."},
        {"name": "Webcam 1080p", "q": "1080p webcam with microphone",
         "why": "Laptop cameras are poor; a cheap external webcam makes meetings look professional.",
         "look": "1080p at 30 fps, autofocus, privacy shutter."},
        {"name": "Raspberry Pi starter kit", "q": "raspberry pi 5 starter kit",
         "why": "A tiny Linux box for home servers, IoT experiments and learning.",
         "look": "Kit with official power supply, case with cooling, and a microSD card."},
     ]},
    {"id": "books", "title": "Books for programmers",
     "intro": "Titles we recommend to every developer we train — from first job to tech lead.",
     "items": [
        {"name": "Clean Code", "q": "Clean Code Robert C Martin book",
         "why": "The classic on writing code other people can read and change.",
         "look": "Paperback or Kindle edition — content is the same."},
        {"name": "The Pragmatic Programmer", "q": "The Pragmatic Programmer 20th anniversary edition",
         "why": "Practical habits for a long, sane career in software.",
         "look": "The 20th anniversary edition is the updated one."},
        {"name": "Designing Data-Intensive Applications", "q": "Designing Data-Intensive Applications Kleppmann",
         "why": "The best single book on databases, distributed systems and scaling.",
         "look": "Read it slowly, one chapter at a time."},
        {"name": "Atomic Habits", "q": "Atomic Habits James Clear",
         "why": "Not a tech book, but the one our trainees say changed how they learn.",
         "look": "Available in English and Hindi editions."},
     ]},
    {"id": "learning", "title": "Learning & students",
     "intro": "For students and freshers starting out in tech on a budget.",
     "items": [
        {"name": "Budget laptop for coding", "q": "laptop 16gb ram ssd for programming",
         "why": "16 GB RAM is the real minimum for an IDE, browser and emulator together.",
         "look": "16 GB RAM, 512 GB SSD, a recent Ryzen 5 / Core i5 or better, IPS screen."},
        {"name": "Arduino starter kit", "q": "arduino uno starter kit",
         "why": "The friendliest way to learn electronics and embedded programming.",
         "look": "Genuine or well-reviewed compatible board, plenty of sensors, a project booklet."},
        {"name": "Kindle e-reader", "q": "Kindle e-reader",
         "why": "Carry a whole library of programming books; easy on the eyes at night.",
         "look": "Warm adjustable light and a 300 ppi screen."},
     ]},
]

# Written guides. Body blocks: ("p", text) | ("h2", text) | ("ul", [items]) | ("pick", name, keywords, note)
GUIDES = [
    {"slug": "laptop-for-programming-students",
     "title": "How to choose a laptop for programming as a student in India",
     "desc": "What specs actually matter for coding, Android development and data science on a student budget.",
     "body": [
        ("p", "Every batch of trainees asks the same question in the first week: which laptop should I buy? After a decade of watching students code on everything from old netbooks to gaming laptops, here is what actually matters — and what you can safely ignore."),
        ("h2", "RAM matters more than the processor"),
        ("p", "A modern IDE, a browser with documentation tabs and an Android emulator or Docker container together use 10–14 GB of memory. With 8 GB the machine starts swapping to disk and everything feels slow, however good the CPU is. Treat 16 GB as the minimum, and check whether the RAM can be upgraded later."),
        ("h2", "Always an SSD, at least 512 GB"),
        ("p", "An SSD makes builds, installs and boot times several times faster than a hard disk. 256 GB fills up quickly once you add Android Studio, SDKs, a few virtual environments and node_modules folders. Aim for 512 GB."),
        ("h2", "Processor: any recent mid-range chip is fine"),
        ("p", "A Ryzen 5, Core i5 or Apple M-series chip from the last two or three generations is plenty for learning web, mobile and backend development. Paying extra for a Core i9 or a gaming GPU rarely helps a student — unless you are seriously into machine learning, where an NVIDIA GPU is useful."),
        ("h2", "Screen, keyboard and battery"),
        ("p", "You will stare at this screen for hours: prefer a Full HD IPS panel over a dim TN panel. Try the keyboard in a shop if you can. And look for real-world battery life of 6+ hours so you can code through a college day."),
        ("h2", "Our short checklist"),
        ("ul", ["16 GB RAM (upgradeable is a bonus)", "512 GB SSD", "Recent Ryzen 5 / Core i5 / Apple M-series", "Full HD IPS screen", "Backlit keyboard and 6+ hours battery"]),
        ("pick", "Laptops with 16 GB RAM and SSD", "laptop 16gb ram 512gb ssd", "Filter by the checklist above, then compare reviews."),
     ]},
    {"slug": "mechanical-keyboard-for-programmers",
     "title": "Mechanical keyboards for programmers: a beginner's guide",
     "desc": "Switch types, layouts and features explained simply, so you can pick your first mechanical keyboard.",
     "body": [
        ("p", "A good keyboard is the one tool a programmer touches all day. Mechanical keyboards last longer, feel more consistent and are easy to repair. The jargon can be confusing, so here is the short version."),
        ("h2", "Switches: linear, tactile or clicky"),
        ("ul", ["Linear (often red): smooth and quiet, popular for gaming.", "Tactile (often brown): a small bump tells you the key registered — our favourite for typing code.", "Clicky (often blue): loud click on every press. Fun at home, unpopular in shared offices."]),
        ("h2", "Layout: how many keys do you need?"),
        ("p", "Full-size boards include a number pad. TKL (tenkeyless) drops the number pad, and 75% boards squeeze the arrows and function row in tighter. Smaller layouts keep your mouse closer, which is kinder to your shoulder. Developers rarely need the number pad, so TKL or 75% is a good default."),
        ("h2", "Features worth paying for"),
        ("ul", ["Hot-swappable switches — change the feel later without soldering.", "USB-C, detachable cable.", "Wireless with multi-device pairing if you switch between a laptop and desktop.", "PBT keycaps, which don't get shiny with use."]),
        ("pick", "Hot-swappable mechanical keyboards", "mechanical keyboard hot swappable tactile", "A TKL or 75% board with tactile switches is a safe first choice."),
     ]},
    {"slug": "home-office-setup-for-developers",
     "title": "A comfortable home-office setup for developers",
     "desc": "The order in which to upgrade your work-from-home desk for comfort and fewer aches.",
     "body": [
        ("p", "Remote work is here to stay, and many developers spend years hunched over a laptop on a dining table. Neck and wrist pain creep in slowly. You don't need to spend a lot — you need to spend in the right order."),
        ("h2", "1. Raise your screen"),
        ("p", "The top of the screen should be roughly at eye level. A laptop stand plus a separate keyboard and mouse fixes the most common cause of neck pain for very little money."),
        ("pick", "Adjustable laptop stands", "aluminium adjustable laptop stand", "Look for several height steps and a sturdy base."),
        ("h2", "2. A separate keyboard and mouse"),
        ("p", "Once the laptop is raised you can't type on it comfortably, so add an external keyboard and an ergonomic mouse. A vertical mouse keeps the wrist in a handshake position."),
        ("h2", "3. A chair that supports your lower back"),
        ("p", "Adjustable seat height, seat depth and lumbar support matter more than looks. Your feet should rest flat on the floor with knees at about 90 degrees."),
        ("pick", "Ergonomic chairs with lumbar support", "ergonomic office chair lumbar support", "Check the adjustable height range against your own height."),
        ("h2", "4. A larger external monitor"),
        ("p", "A 27-inch QHD monitor gives you room for code, browser and terminal at once and reduces constant window switching."),
        ("h2", "5. Light and sound"),
        ("p", "Sit with a window to your side rather than behind the screen, and consider noise-cancelling headphones if your home is busy."),
     ]},
    {"slug": "books-every-programmer-should-read",
     "title": "Books every programmer should read (and in what order)",
     "desc": "A reading path from your first job to senior engineer, chosen from our training programmes.",
     "body": [
        ("p", "Tutorials teach you a framework; books teach you how to think about software. These are the books we hand to trainees, in roughly the order we suggest reading them."),
        ("h2", "First year: habits and clean code"),
        ("p", "Start with The Pragmatic Programmer for career-long habits — version control discipline, automation, learning continuously. Follow it with Clean Code for naming, small functions and readable structure. Don't treat either as rules; treat them as a vocabulary for discussing code with your team."),
        ("pick", "The Pragmatic Programmer", "The Pragmatic Programmer 20th anniversary edition", "Get the 20th anniversary edition."),
        ("h2", "Two to four years in: systems"),
        ("p", "Designing Data-Intensive Applications explains how databases, queues and distributed systems really behave. It is dense, so read a chapter a week and discuss it with colleagues."),
        ("pick", "Designing Data-Intensive Applications", "Designing Data-Intensive Applications Kleppmann", "Our most recommended book for backend developers."),
        ("h2", "Any time: learning how to learn"),
        ("p", "Atomic Habits isn't about programming, but building a small daily learning habit is how most of our strongest trainees improved fastest."),
     ]},
    {"slug": "raspberry-pi-projects-for-beginners",
     "title": "Getting started with Raspberry Pi: 5 beginner projects",
     "desc": "What to buy and five practical first projects to learn Linux, networking and electronics.",
     "body": [
        ("p", "A Raspberry Pi is a credit-card-sized Linux computer. It is the cheapest way to learn the server and hardware skills that classroom courses skip."),
        ("h2", "What to buy"),
        ("p", "Buy a kit rather than a bare board: you need the official power supply (cheap chargers cause random crashes), a case with a fan or heatsink, and a good microSD card. A Raspberry Pi 5 with 4 GB or 8 GB RAM covers every project below."),
        ("pick", "Raspberry Pi 5 starter kits", "raspberry pi 5 starter kit", "Make sure the kit includes the official power supply."),
        ("h2", "Five first projects"),
        ("ul", ["Network-wide ad blocker with Pi-hole — learn DNS.", "Personal file server with Samba — learn Linux users and permissions.", "Host your own website or API — learn nginx and deployment.", "Temperature and humidity monitor with a sensor — learn GPIO and Python.", "Home automation dashboard with Home Assistant — learn integrations and YAML."]),
        ("p", "Each one teaches something you will use at work, and together they make a strong portfolio for freshers."),
     ]},
]


def esc(s):
    return html.escape(s, quote=True)


HEAD = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}/{path}">
<meta property="og:type" content="{ogtype}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{site}/{path}">
<link rel="icon" type="image/png" sizes="64x64" href="/assets/favicon.png">
<link rel="apple-touch-icon" sizes="180x180" href="/assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/style.css?v=2">
</head>
<body>
<p class="disclosure-bar">{disclosure} <a href="/disclosure.html">Learn more</a></p>
<header class="top">
  <a class="brand" href="/"><img src="/assets/favicon.png" alt="" width="28" height="28"> Achievers <span>Picks</span></a>
  <nav>
    <a href="/#cameras">Cameras</a>
    <a href="/#work-from-home">Desk</a>
    <a href="/#developer-gear">Gear</a>
    <a href="/#books">Books</a>
    <a href="/guides/">Guides</a>
    <a href="https://achieverstechnology.com/">Company</a>
  </nav>
</header>
"""

FOOT = """<footer class="foot">
  <p><strong>Affiliate disclosure:</strong> {disclosure} Achievers Technology is a participant in the Amazon Associates Programme, an affiliate advertising programme designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.in. Prices and availability are shown on Amazon and may change.</p>
  <p class="links"><a href="/">Home</a> · <a href="/guides/">Guides</a> · <a href="/about.html">About</a> · <a href="/disclosure.html">Affiliate disclosure</a> · <a href="/privacy.html">Privacy policy</a> · <a href="https://achieverstechnology.com/">Achievers Technology</a> · <a href="mailto:support@achieverstechnology.com">support@achieverstechnology.com</a></p>
  <p class="small">© 2026 Achievers Technology, Maharashtra, India. Amazon and the Amazon logo are trademarks of Amazon.com, Inc. or its affiliates.</p>
</footer>
</body>
</html>
"""


def page(path, title, desc, body, ogtype="website"):
    return (HEAD.format(title=esc(title), desc=esc(desc), path=path, site=SITE, ogtype=ogtype, disclosure=DISCLOSURE)
            + body + FOOT.format(disclosure=DISCLOSURE))


def buy(href, label="View options on Amazon.in →"):
    return f'<a class="buy" href="{esc(href)}" target="_blank" rel="sponsored nofollow noopener">{label}</a>'


def guide_cards(guides):
    out = ['<div class="grid">']
    for g in guides:
        out.append(f'  <a class="card guide" href="/guides/{g["slug"]}.html"><h3>{esc(g["title"])}</h3><p>{esc(g["desc"])}</p><span class="more">Read the guide →</span></a>')
    out.append("</div>")
    return "\n".join(out)


def build_index():
    parts = [f"""<main>
<section class="hero">
  <p class="kicker">Hand-picked by a software studio since 2013</p>
  <h1>Tech we <em>actually</em> use and recommend.</h1>
  <p class="lead">Achievers Picks is the shopping guide from Achievers Technology. We build software and train developers, and people keep asking what keyboard, monitor or book to buy. Here are our honest answers — each with what to look for, so you choose well even if you don't pick our suggestion.</p>
  <form class="search" action="{STORE}/s" method="get" target="_blank">
    <label for="k" class="sr">Search Amazon.in</label>
    <input id="k" name="k" type="search" placeholder="Search anything on Amazon.in…" required>
    <input type="hidden" name="tag" value="{TAG}">
    <button type="submit">Search Amazon</button>
  </form>
  <p class="note">Updated {UPDATED}. {DISCLOSURE}</p>
</section>
<section class="cat" id="guides">
  <h2>Buying guides</h2>
  <p class="intro">Short, practical guides written from our own experience building software and training developers.</p>
{guide_cards(GUIDES[:3])}
  <p class="note"><a href="/guides/">All guides →</a></p>
</section>
"""]
    for cat in PICKS:
        parts.append(f'<section class="cat" id="{cat["id"]}">\n  <h2>{esc(cat["title"])}</h2>\n  <p class="intro">{esc(cat["intro"])}</p>\n  <div class="grid">')
        for it in cat["items"]:
            parts.append(f"""    <article class="card">
      <h3>{esc(it["name"])}</h3>
      <p>{esc(it["why"])}</p>
      <p class="look"><strong>What to look for:</strong> {esc(it["look"])}</p>
      {buy(link(it), "View on Amazon.in →" if it.get("asin") else "View options on Amazon.in →")}
    </article>""")
        parts.append("  </div>\n</section>")
    parts.append("""<section class="how">
  <h2>How we choose</h2>
  <p>We only list product types our own team uses for work or has recommended to trainees. We don't accept payment from brands for placement. When you buy through our links, Amazon pays us a small commission at no extra cost to you — that's how we keep this guide free. <a href="/about.html">More about us</a>.</p>
</section>
</main>
""")
    return page("", "Achievers Picks — tech gear & books we recommend",
                "Honest recommendations and buying guides for developer gear, work-from-home desk setup and programming books, from Achievers Technology.",
                "\n".join(parts))


def render_block(b):
    kind = b[0]
    if kind == "p":
        return f"<p>{esc(b[1])}</p>"
    if kind == "h2":
        return f"<h2>{esc(b[1])}</h2>"
    if kind == "ul":
        return "<ul>" + "".join(f"<li>{esc(x)}</li>" for x in b[1]) + "</ul>"
    if kind == "pick":
        _, name, q, note = b
        return f'<aside class="pickbox"><div><strong>{esc(name)}</strong><p>{esc(note)}</p></div>{buy(amz_search(q), "See on Amazon.in →")}</aside>'
    raise ValueError(kind)


def build_guide(g):
    others = [o for o in GUIDES if o is not g][:3]
    body = f"""<main class="doc">
<p class="kicker"><a href="/guides/">Guides</a></p>
<h1>{esc(g["title"])}</h1>
<p class="meta">By the Achievers Technology team · Updated {UPDATED} · {DISCLOSURE}</p>
{"".join(render_block(b) for b in g["body"])}
<h2>More guides</h2>
{guide_cards(others)}
</main>
"""
    return page(f"guides/{g['slug']}.html", f"{g['title']} | Achievers Picks", g["desc"], body, "article")


def build_guides_index():
    body = f"""<main class="doc wide">
<h1>Buying guides</h1>
<p>Practical advice from a software studio that has been building apps and training developers in India since 2013.</p>
{guide_cards(GUIDES)}
</main>
"""
    return page("guides/", "Buying guides | Achievers Picks", "Practical buying guides for programmers, students and remote workers.", body)


def build_about():
    body = f"""<main class="doc">
<h1>About Achievers Picks</h1>
<p>Achievers Picks is run by <a href="https://achieverstechnology.com/">Achievers Technology</a>, an independent software development and training studio based in Maharashtra, India, founded in October 2013.</p>
<p>We build web, mobile, cloud and AI products, and we train developers — from college students to corporate teams. Over the years, the most common question outside of code has been: "What should I buy?" — which laptop for a student, which keyboard or monitor for working from home, which books to read next.</p>
<p>This site is our answer. We recommend product types and features our own team relies on, explain what to look for, and link to Amazon.in so you can compare current options and prices.</p>
<h2>How we make money</h2>
<p>{DISCLOSURE} If you buy through our links, we may earn a small commission at no extra cost to you. Brands do not pay us to be listed. See our <a href="/disclosure.html">affiliate disclosure</a>.</p>
<h2>Contact</h2>
<p>Email <a href="mailto:support@achieverstechnology.com">support@achieverstechnology.com</a> with questions or suggestions.</p>
</main>
"""
    return page("about.html", "About | Achievers Picks", "About Achievers Picks and Achievers Technology.", body)


def build_disclosure():
    body = f"""<main class="doc">
<h1>Affiliate disclosure</h1>
<p><strong>{DISCLOSURE}</strong></p>
<p>Achievers Technology (achieverstechnology.com), which runs picks.achieverstechnology.com, is a participant in the Amazon Associates Programme, an affiliate advertising programme designed to provide a means for sites to earn advertising fees by advertising and linking to Amazon.in.</p>
<p>Links on Achievers Picks that go to Amazon are affiliate links. If you click one and buy something, we may earn a commission. You pay the same price either way.</p>
<p>Our recommendations are our own. Brands do not pay us to be listed, and we do not show prices on this site because they change often — the current price is always the one on Amazon.in.</p>
<p>Questions? Email <a href="mailto:support@achieverstechnology.com">support@achieverstechnology.com</a>.</p>
<p class="small">Last updated {UPDATED}.</p>
</main>
"""
    return page("disclosure.html", "Affiliate disclosure | Achievers Picks",
                "Affiliate disclosure for Achievers Picks, a participant in the Amazon Associates Programme.", body)


def build_privacy():
    body = f"""<main class="doc">
<h1>Privacy policy</h1>
<p>This policy covers Achievers Picks at picks.achieverstechnology.com, run by Achievers Technology, Maharashtra, India.</p>
<h2>What we collect</h2>
<p>We do not ask you to create an account and we do not collect your name, address or payment details. Purchases happen on Amazon.in, under Amazon's own privacy notice.</p>
<h2>Cookies and third parties</h2>
<p>When you click a link to Amazon, Amazon may set cookies to record that the visit came from our site, so that qualifying purchases can be credited to us. This is how the Amazon Associates Programme works. Amazon's use of that data is covered by the <a href="https://www.amazon.in/gp/help/customer/display.html?nodeId=200534380" rel="noopener" target="_blank">Amazon.in Privacy Notice</a>.</p>
<p>This site does not use analytics or advertising scripts of its own. Fonts are loaded from Google Fonts.</p>
<h2>Contact</h2>
<p>For any privacy question, email <a href="mailto:support@achieverstechnology.com">support@achieverstechnology.com</a>.</p>
<p class="small">Last updated {UPDATED}.</p>
</main>
"""
    return page("privacy.html", "Privacy policy | Achievers Picks", "Privacy policy for Achievers Picks by Achievers Technology.", body)


def build_404():
    return page("404.html", "Page not found | Achievers Picks", "Page not found.",
                '<main class="doc"><h1>Page not found</h1><p>That page doesn\'t exist. Try the <a href="/">home page</a> or our <a href="/guides/">guides</a>.</p></main>\n')


def check(name, text):
    """Fail the build if any Amazon link or search form is missing the tracking ID."""
    bad = [u for u in re.findall(r'href="(https?://[^"]*amazon\.[^"]*)"', text)
           if "/gp/help/" not in u and f"tag={TAG}" not in html.unescape(u)]
    forms = re.findall(r'<form[^>]*amazon[^>]*>.*?</form>', text, re.S)
    bad += ["search form without tag" for f in forms if f'value="{TAG}"' not in f]
    if bad:
        sys.exit(f"{name}: Amazon links without tag={TAG}:\n  " + "\n  ".join(bad))


def main():
    pages = {"index.html": build_index(), "about.html": build_about(), "disclosure.html": build_disclosure(),
             "privacy.html": build_privacy(), "404.html": build_404(), "guides/index.html": build_guides_index()}
    for g in GUIDES:
        pages[f"guides/{g['slug']}.html"] = build_guide(g)
    for name, text in pages.items():
        check(name, text)
    for name, text in pages.items():
        p = OUT / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    urls = [SITE + "/" + n.replace("index.html", "") for n in pages if n != "404.html"]
    (OUT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{u}</loc><lastmod>{UPDATED_ISO}</lastmod></url>\n" for u in urls) + "</urlset>\n")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    n = len(re.findall(r'tag=' + TAG, "".join(pages.values())))
    print(f"Built {len(pages)} pages; {n} Amazon links/forms, all tagged {TAG}")


if __name__ == "__main__":
    main()
