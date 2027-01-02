#!/usr/bin/env python3
"""Build the Hoosier Softball Diamond Directory static site.

Copies the proven Hoosier Diamond Directory template (inline CSS, sticky navy
header, light theme) and assembles softball pages. Run: python3 build.py
"""
import re, os, json, html

HDD = "/home/hatch/workspace/hoosier-diamond-directory"
OUT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://hoosier-softball-diamond-directory.vercel.app"
SITE = "Hoosier Softball Diamond Directory"
EMAIL = "hoosierdiamonddirectory@gmail.com"
TODAY = "2026-12-17"  # sitemap lastmod; bump on content changes (was stale at Dec 9)
# CJ property for this site's links: 101952818 "Hoosier Softball Diamond
# Directory" (created Dec 7, 2026; per-site split, Eric-approved). The old
# shared property 101943790 is no longer used on this site.

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

def webp_size(path):
    """(width, height) from a WebP header (VP8/VP8L/VP8X), no PIL needed.
    Dec 13 night SEO/speed pass: heroes shipped with no width/height
    (layout shift) and og:image had no dimensions."""
    with open(path, "rb") as f:
        head = f.read(40)
    assert head[:4] == b"RIFF" and head[8:12] == b"WEBP", path
    chunk = head[12:16]
    if chunk == b"VP8X":
        w = int.from_bytes(head[24:27], "little") + 1
        h = int.from_bytes(head[27:30], "little") + 1
    elif chunk == b"VP8L":
        bits = int.from_bytes(head[21:25], "little")
        w = (bits & 0x3FFF) + 1
        h = ((bits >> 14) & 0x3FFF) + 1
    elif chunk == b"VP8 ":
        w = int.from_bytes(head[26:28], "little") & 0x3FFF
        h = int.from_bytes(head[28:30], "little") & 0x3FFF
    else:
        raise ValueError("unknown webp chunk %r in %s" % (chunk, path))
    return w, h

# --- template parts extracted from the baseball directory -------------------
_hdd_index = read(os.path.join(HDD, "index.html"))
_si = _hdd_index.find("<style>")
_sj = _hdd_index.find("</style>") + len("</style>")
STYLE = _hdd_index[_si:_sj]
# softball ball: yellow instead of white
STYLE = STYLE.replace("background: #f7f3e8; position: relative;",
                      "background: #f5e942; position: relative;")
# purchase-link pattern CSS (baseball directory's Dec 1, 2026 redesign)
STYLE = STYLE.replace("</style>", """  .buybtn { display:block; background:var(--navy); color:#f3efe3; text-align:center; font-weight:800; font-size:1rem; padding:12px 16px; border-radius:8px; text-decoration:none; margin-top:10px; }
  .buybtn:hover { background:var(--navy2); color:#fff; }
  .buybtn .pr { color:#e8b23a; }
  .why { margin:0 0 10px; padding-left:20px; font-size:.92rem; }
  .why li { margin-bottom:4px; }
  .keep { font-size:.88rem; color:var(--muted); margin-bottom:8px; }
  .keep strong { color:var(--ink); }
  .bottomline { font-size:.95rem; margin-bottom:4px; }
  .pricenote { font-size:.72rem; color:var(--muted); margin-top:6px; text-align:center; }
  .photo { margin:0 0 18px; }
  .photo img { width:100%; height:auto; display:block; border-radius:10px; }
  .photo figcaption { font-size:.78rem; color:var(--muted); margin-top:6px; }
  .nextstrip { display:grid; grid-template-columns:repeat(auto-fit,minmax(180px,1fr)); gap:10px; margin:14px 0 18px; }
  .nextcard { display:block; background:var(--surface); border:1px solid var(--line); border-radius:10px; padding:12px 14px; text-decoration:none; color:var(--ink); }
  .nextcard:hover { border-color:var(--navy); }
  .nextcard .t { display:block; font-weight:800; color:var(--navy); margin-bottom:3px; }
  .nextcard .d { display:block; font-size:.88rem; color:var(--muted); line-height:1.4; }
  .nextcard .cardimg { width:100%; height:110px; object-fit:cover; border-radius:8px; display:block; margin:0 0 10px; }
  .pickimg { width:100%; height:220px; object-fit:contain; background:#fff; border-radius:8px; display:block; margin:8px 0 4px; }
  .pathcards { grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); margin:18px 0 20px; }
  .pathcards .nextcard { padding:16px 18px; }
  .pathcards .t { font-size:1.1rem; }
  .cardfoot .afflink { display:inline-flex; align-items:center; min-height:44px; padding:8px 12px; border:1px solid var(--line); border-radius:8px; text-decoration:none; }
  .cardfoot .afflink:hover { border-color:var(--navy); }
  @media (max-width: 560px) { .nextstrip, .pathcards { grid-template-columns:1fr; } .nextcard { min-height:44px; } .cardfoot .afflink { flex:1 1 42%; justify-content:center; text-align:center; } }
  /* Dec 13 mobile first-screen fix (overnight bounce study): sticky header +
     full-height photo pushed H1/lede below the fold on every non-home page.
     Compress header + photo on mobile so headline, lede and first action
     land in the first screen; photo stays real, just cropped shorter. */
  @media (max-width: 860px) {
    .brandrow { padding:8px 0 2px; }
    .ball { width:28px; height:28px; }
    .brandname { font-size:1.08rem; }
    .nav-toggle { min-height:44px; margin:2px 0 8px; }
    nav.pages a { min-height:44px; }
    .page { padding:14px 0 54px; }
    .photo { margin-bottom:12px; }
    .photo img { height:150px; object-fit:cover; }
    .photo figcaption { font-size:.72rem; margin-top:4px; }
    .hero .searchbar input[type="search"], .searchbar input[type="search"] { min-height:44px; }
    .quicklinks a { min-height:44px; }
    .photo img { height:110px; }
    .hero img { height:110px; }
    .hero .overlay { padding:14px 16px 16px; }
  }
  /* Dec 16 bounce fixes (Eric approved; judge Dec 30 vs 94-100% per-landing
     baseline): desktop photo/hero filled the first screen and pushed the
     H1 + next-step CTA below the fold. Cap at ~32vh so headline, lede and
     the first next-step card land in the first screen; photo stays real. */
  .photo img { height:clamp(140px, 26vh, 240px); object-fit:cover; }
  .hero img { height:clamp(295px, 42vh, 320px); }
  .hero .overlay { padding:14px 20px; }
  .hero h1 { font-size:clamp(1.55rem, 3.6vw, 2rem); }
  .gearhero img { height:clamp(150px, 28vh, 230px); }
  .nextcard.primary { background:var(--navy); border-color:var(--navy); }
  .nextcard.primary .t { color:#e8b23a; }
  .nextcard.primary .d { color:#d8dee8; }
  .nextcard.primary:hover { border-color:#e8b23a; }
  /* Dec 16 v2 front page (Eric approved mockup v2): Picture of the Day hero
     + Featured Item of the Day, both rotating automatically by weekday in
     home_script. Rest of the front page unchanged. Judge bounce/clicks
     Dec 30 vs the 94-100% per-landing baseline. */
  .dailyhero { position:relative; border-radius:14px; overflow:hidden; background:var(--navy); box-shadow:0 10px 28px rgba(15,42,74,.22); }
  .dailyhero img { width:100%; height:clamp(330px,52vh,440px); object-fit:cover; display:block; }
  .dailyhero .shade { position:absolute; inset:auto 0 0 0; padding:56px 22px 18px; background:linear-gradient(transparent,rgba(10,24,43,.88)); color:#fff; }
  .dailyhero .badge { display:inline-block; background:#e8b23a; color:#231a04; font-weight:900; font-size:.72rem; letter-spacing:.09em; padding:6px 11px; border-radius:999px; text-transform:uppercase; }
  .dailyhero h1 { font-size:clamp(1.6rem,3.8vw,2.4rem); line-height:1.08; margin:10px 0 6px; max-width:680px; color:#fff; }
  .dailyhero .shade p { margin:0; max-width:620px; color:#eef2f7; }
  .dailyhero .datechip { position:absolute; top:14px; right:14px; background:rgba(255,253,247,.95); border-radius:12px; padding:8px 13px; text-align:center; line-height:1.1; }
  .dailyhero .datechip span { display:block; font-size:.68rem; font-weight:800; letter-spacing:.08em; color:#b23a26; text-transform:uppercase; }
  .dailyhero .datechip b { font-size:1.15rem; color:var(--navy); }
  .dailycaption { display:flex; justify-content:space-between; gap:12px; flex-wrap:wrap; padding:9px 2px 0; font-size:.85rem; color:var(--muted); }
  .homesearchrow { margin:14px 0 2px; }
  .featureditem { margin-top:22px; background:#fffdf7; border:2px solid #e8b23a; border-radius:14px; overflow:hidden; display:grid; grid-template-columns:1.05fr 1fr; box-shadow:0 8px 22px rgba(15,42,74,.12); }
  .featureditem .fimg { position:relative; min-height:280px; }
  .featureditem .fimg img { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; display:block; }
  .featureditem .fcredit { position:absolute; left:10px; bottom:8px; background:rgba(10,24,43,.72); color:#fff; font-size:.68rem; padding:3px 8px; border-radius:999px; }
  .featureditem .fbody { padding:22px 24px; }
  .featureditem .eyebrow2 { font-size:.72rem; font-weight:900; letter-spacing:.11em; color:#b23a26; text-transform:uppercase; }
  .featureditem h2 { font-size:1.7rem; line-height:1.12; margin:8px 0; color:var(--navy); }
  .featureditem .price { font-size:1.45rem; font-weight:900; color:#2e6b34; }
  .featureditem .price small { font-size:.8rem; color:var(--muted); font-weight:600; }
  .featureditem .fbody p { line-height:1.5; }
  .featureditem .fbtn { display:inline-block; background:var(--navy); color:#fff; font-weight:800; text-decoration:none; padding:12px 17px; border-radius:10px; margin:6px 8px 0 0; min-height:44px; }
  .featureditem .fbtn.alt { background:#fff; color:var(--navy); border:2px solid var(--navy); }
  .featureditem .week { display:flex; gap:7px; flex-wrap:wrap; margin-top:16px; }
  .featureditem .week span { font-size:.72rem; font-weight:700; background:#efe9da; border-radius:999px; padding:6px 10px; color:var(--muted); }
  .featureditem .week span.on { background:var(--navy); color:#fff; }
  @media (max-width:720px) {
    .dailyhero img { height:360px; }
    .dailyhero .badge { font-size:.62rem; letter-spacing:.05em; white-space:nowrap; }
    .dailyhero .shade { padding:44px 16px 14px; }
    .featureditem { grid-template-columns:1fr; }
    .featureditem .fimg { min-height:210px; }
    .featureditem .fbody { padding:18px; }
  }
</style>""")

_ni = _hdd_index.find("/* mobile nav toggle")
_nj = _hdd_index.find("</script>", _ni)
NAVJS = _hdd_index[_ni:_nj]

NAV = [
    ("index.html", "Home"),
    ("tournaments.html", "Tournaments"),
    ("tournaments-adult.html", "Adult Tournaments"),
    ("cages.html", "Cages Near Me"),
    ("best-bat.html", "Best Bats"),
    ("bat-sizing.html", "Bat Sizing"),
    ("hotels.html", "Hotels"),
    ("first-season.html", "First Season"),
    ("articles.html", "Articles"),
]

# pages written by this build run; nav/search only link these
BUILT = {"index.html", "cages.html", "first-season.html",
         "privacy.html", "disclosure.html", "tournaments.html", "tournament-calendar.html", "slowpitch-calendar.html",
         "tournaments-10u.html", "tournaments-12u.html",
         "tournaments-14u.html", "tournaments-adult.html", "hotels.html", "festivals.html", "this-weekend.html",
         "exposure.html", "sanctions.html", "rec-leagues.html", "tryouts.html", "travel-teams.html", "list-tournament.html",
         "best-bat.html", "bat-sizing.html", "bat-size-calculator.html", "tournament-cost-calculator.html", "league-age-calculator.html", "best-bat-11u.html", "best-glove.html", "best-catcher.html", "best-batting-gloves.html", "best-helmets.html", "best-practice-softballs.html", "best-slowpitch-bats.html", "glove-sizing.html", "packing-list.html", "articles.html",
         "article-2027-fastpitch-bats.html", "article-rv-tournament-weekend.html", "article-winter-cages-training.html", "article-indiana-winter-indoor-tournaments.html", "article-breaking-in-fastpitch-glove.html", "article-turf-shoes-vs-cleats.html", "contact.html"}

# --- next-click paths (bounce fix, Eric order Dec 11, 2026) -----------------
# Most visitors land deep from a Facebook post, get one answer, and leave.
# Every landing page gets an obvious, intent-matched next click: a compact
# strip near the top and a block at the natural exit point. Internal links
# only; hotel links stay on travel pages.
CARD_PHOTOS = {
    'bat-size-calculator.html': ('photo-bat-on-dirt-768.webp', 'A fastpitch bat lying on the dirt by home plate'),
    'bat-sizing.html': ('photo-bat-on-dirt-768.webp', 'A fastpitch bat lying on the dirt by home plate'),
    'best-glove.html': ('photo-glove-wall-768.webp', 'Rows of softball gloves on a shop display wall'),
    'glove-sizing.html': ('photo-fielder-768.webp', 'A young infielder in ready position with her glove up'),
    'article-breaking-in-fastpitch-glove.html': ('photo-glove-wall-768.webp', 'Rows of softball gloves on a shop display wall'),
    'cages.html': ('photo-batter-contact-768.webp', 'A fastpitch batter making contact at home plate'),
    'best-catcher.html': ('photo-catcher-768.webp', 'A fastpitch catcher in her crouch behind the plate'),
    'tournaments.html': ('photo-tournament-field-768.webp', 'A softball tournament field under a blue sky'),
    'tournament-calendar.html': ('photo-tournament-field-768.webp', 'A softball tournament field under a blue sky'),
    'best-helmets.html': ('photo-helmet-768.webp', 'A player looking through the faceguard of her batting helmet'),
    'best-batting-gloves.html': ('photo-batter-gloves-768.webp', 'A batter in her helmet gripping the bat, batting gloves on'),
    'best-practice-softballs.html': ('photo-softball-768.webp', 'A yellow fastpitch softball, close up'),
    'article-winter-cages-training.html': ('photo-batter-catcher-768.webp', 'A young batter at the plate with the catcher behind her'),
    'best-bat.html': ('photo-bat-swing-768.webp', 'A fastpitch batter mid-swing at home plate'),
    'this-weekend.html': ('photo-tournament-field-12u-768.webp', 'A youth softball tournament field during a game'),
    '#jan1-3-stays': ('photo-hotel-768.webp', 'A mid-range hotel exterior of the kind tournament families book'),
    'packing-list.html': ('photo-gear-rack-768.webp', 'A team bat rack and gear by the dugout fence'),
    'tournament-cost-calculator.html': ('photo-14u-batter.webp', 'A 14U batter at the plate during a tournament game'),
    'article-rv-tournament-weekend.html': ('photo-rv-park-768.webp', 'Rows of RVs parked at a campground'),
    'festivals.html': ('photo-fair-768.webp', 'A small-town fair game booth with stuffed-animal prizes'),
    'league-age-calculator.html': ('photo-league-age-768.webp', 'A youth softball team in a huddle with gloves up'),
    'travel-teams.html': ('photo-rec-leagues-768.webp', 'Youth softball players in a game on a dirt infield'),
}

def next_strip(items, cls="nextstrip", label="Your next step", primary=None):
    def _card(href, title, why):
        img = ""
        if href in CARD_PHOTOS:
            src, alt = CARD_PHOTOS[href]
            img = '<img class="cardimg" src="%s" alt="%s" loading="lazy" />' % (src, alt)
        return ('<a class="nextcard%s" href="%s">%s<span class="t">%s</span>'
                '<span class="d">%s</span></a>'
                % (" primary" if href == primary else "", href, img, title, why))
    cards = "".join(_card(href, title, why) for href, title, why in items)
    return '<nav class="%s" aria-label="%s">%s</nav>' % (cls, label, cards)

def next_block(title, sub, items, primary=None):
    return ('<section class="block"><h2>%s</h2><p class="sub">%s</p>%s</section>'
            % (title, sub, next_strip(items, label=title, primary=primary)))

# Jan 2, 2027 (Eric, stays felt slimy): content first — no hotel card in any
# top strip, no per-event hotel links. Stays live in STAYS_BLOCK at the
# bottom (optional) and on hotels.html, the travel page.
STAYS_BLOCK = """<section class="block" id="stays">
          <h2>Staying overnight? (optional)</h2>
          <p class="sub">Only if your team is traveling in: our <a href="hotels.html">hotels page</a> lists mid-range stays near the fields by tournament town, with date-matched searches for the Jan 1&ndash;3 weekend. Check your event&rsquo;s housing rules first &mdash; some tournaments are stay-to-play and require their approved hotels.</p>
          <p class="note">Paid links: the hotel and Vrbo links on the hotels page are tracked Expedia Group links &mdash; if you book through one, Expedia pays the site a small commission at no extra cost to you. See the <a href="disclosure.html">Affiliate Disclosure</a>.</p>
        </section>
        """

YOUTH_PLAN_ITEMS = [
    ("this-weekend.html", "This weekend",
     "The Indiana tournaments playing this Friday to Sunday."),
    ("tournament-cost-calculator.html", "What the weekend costs",
     "Entry fee, hotel, driving, and food, added up honestly."),
    ("packing-list.html", "Tournament packing list",
     "The night-before checklist, so nothing gets left at home."),
    ("league-age-calculator.html", "Which division is she?",
     "Her league age and division from one birthdate."),
]

ADULT_PLAN_ITEMS = [
    ("tournament-cost-calculator.html", "What the weekend costs",
     "Entry fee, hotel, driving, and food, added up honestly."),
    ("packing-list.html", "Tournament packing list",
     "The night-before checklist, so nothing gets left at home."),
    ("best-slowpitch-bats.html", "Best slowpitch bats",
     "The bats worth swinging, with prices checked."),
]

YOUTH_BETWEEN_ITEMS = [
    ("article-winter-cages-training.html", "Winter cage training",
     "Keep her swing alive between tournaments: lanes, memberships, lessons."),
    ("best-bat.html", "Bat Finder",
     "Four questions, one bat matched to her division and budget."),
    ("travel-teams.html", "Travel teams by county",
     "West-central Indiana travel teams, with contact links."),
    ("tryouts.html", "Tryouts &amp; open spots",
     "Verified tryout dates and programs to watch."),
]

ADULT_BETWEEN_ITEMS = [
    ("best-slowpitch-bats.html", "Best slowpitch bats",
     "The bats worth swinging, with prices checked."),
    ("slowpitch-calendar.html", "Slowpitch calendar",
     "Every 2027 Indiana slowpitch date, month by month."),
    ("hotels.html", "Hotels near the fields",
     "Where to stay in the tournament towns, if you need it."),
]


def header(current):
    links = "".join(
        '<a href="%s"%s>%s</a>' % ("./" if u == "index.html" else u,
                                   ' aria-current="page"' if u == current else "", label)
        for u, label in NAV if u in BUILT
    )
    return f"""<header class="site">
      <div class="wrap">
        <div class="brandrow">
          <div class="ball" aria-hidden="true"></div>
          <div class="brandname">Hoosier Softball <span>Diamond Directory</span></div>
          <div class="brandsub">Youth softball in Indiana &mdash; tournaments,<br />training, gear &amp; straight answers</div>
        </div>
        <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="topnav">&#9776; Menu</button>
        <nav class="pages" id="topnav" aria-label="Directory pages">{links}</nav>
      </div>
    </header>"""

FOOTER = f"""<footer class="site">
      <div class="wrap">
        <span>Hoosier Softball Diamond Directory &mdash; Indiana youth softball tournaments, cages, gear guides, and straight answers for parents and coaches.</span>
        <span>Contact: <a href="contact.html">Contact</a> &middot; <a href="mailto:{EMAIL}">{EMAIL}</a> &middot; <a href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Diamond Directory (baseball)</a> &middot; <a href="privacy.html">Privacy Policy</a> &middot; <a href="disclosure.html">Affiliate Disclosure</a></span>
        <span>Listings &amp; prices are typical ranges unless a host fee is shown, verified before anything goes public.</span>
      </div>
    </footer>"""

ADSENSE_SNIPPET = '    <script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5227007751752536" crossorigin="anonymous"></script>\n'

CALC_PAGES = {"bat-size-calculator.html", "tournament-cost-calculator.html",
              "league-age-calculator.html"}

def json_ld(title, description, filename, image_url, canonical):
    # SEO audit Dec 13, 2026: was bare WebPage on every page. Articles and
    # calculators now carry their real type; every non-home page gets a
    # BreadcrumbList; image + language included. No dates/authors invented
    # (site is anonymous; publisher is the site itself).
    org = {"@type": "Organization", "name": SITE, "url": DOMAIN + "/"}
    if filename.startswith("article-"):
        data = {"@context": "https://schema.org", "@type": "Article",
                "headline": title, "description": description,
                "image": image_url, "url": canonical,
                "mainEntityOfPage": canonical,
                "author": org, "publisher": org, "inLanguage": "en"}
        # Dec 13 night: real publish dates exist in ARTICLES; the audit
        # left them out rather than invent any. Emit the real one.
        for a in ARTICLES:
            if a["slug"] == filename:
                from datetime import datetime
                data["datePublished"] = datetime.strptime(
                    a["date"], "%B %d, %Y").strftime("%Y-%m-%d")
                break
    elif filename in CALC_PAGES:
        data = {"@context": "https://schema.org", "@type": "WebApplication",
                "name": title, "description": description,
                "url": canonical, "image": image_url,
                "applicationCategory": "UtilitiesApplication",
                "operatingSystem": "Web", "isAccessibleForFree": True,
                "inLanguage": "en",
                "isPartOf": {"@type": "WebSite", "name": SITE, "url": DOMAIN + "/"}}
    else:
        # Dec 13 night: listing/index pages are CollectionPage, not bare
        # WebPage. No ItemList/Product schema: picks and prices move and
        # a stale structured price is worse than none.
        collection = {"articles.html", "tournaments.html",
                      "tournament-calendar.html", "slowpitch-calendar.html",
                      "tournaments-10u.html", "tournaments-12u.html",
                      "tournaments-14u.html", "tournaments-adult.html",
                      "cages.html", "hotels.html", "festivals.html",
                      "rec-leagues.html", "travel-teams.html",
                      "this-weekend.html"}
        data = {"@context": "https://schema.org",
                "@type": "CollectionPage" if filename in collection else "WebPage",
                "name": title, "description": description,
                "url": canonical, "image": image_url, "inLanguage": "en",
                "isPartOf": {"@type": "WebSite", "name": SITE, "url": DOMAIN + "/"}}
    out = '    <script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>\n'
    if filename == "index.html":
        # WebSite entity for the home page (no SearchAction: the home
        # search is client-side only, there is no query URL to point at).
        site = {"@context": "https://schema.org", "@type": "WebSite",
                "name": SITE, "url": DOMAIN + "/",
                "description": description, "inLanguage": "en",
                "publisher": org}
        out += '    <script type="application/ld+json">' + json.dumps(site, ensure_ascii=False) + '</script>\n'
    if filename != "index.html":
        crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList",
                  "itemListElement": [
                      {"@type": "ListItem", "position": 1, "name": "Home",
                       "item": DOMAIN + "/"},
                      {"@type": "ListItem", "position": 2, "name": title,
                       "item": canonical}]}
        out += '    <script type="application/ld+json">' + json.dumps(crumbs, ensure_ascii=False) + '</script>\n'
    return out


# --- page photos (real, visually verified Wikimedia Commons photos) -----------
# Standing rule (Dec 7, 2026, Supervisor): no page gets pinned or posted until
# it carries a real photo, and the pin/post uses that photo. Never pin with
# the logo. Photos are CC-licensed; credit line is required (CC0 excepted).
PAGE_PHOTOS = {
    "best-bat.html": ("photo-bat-swing.webp",
        "A fastpitch batter mid-swing at home plate, catcher and umpire behind her",
        "Rick Obst via Wikimedia Commons (CC BY 2.0)", "68% 22%"),
    "best-bat-11u.html": ("photo-batter-catcher.webp",
        "A youth fastpitch batter at the plate with the catcher set behind her",
        "Terren Peterson via Wikimedia Commons (CC BY 2.0)"),
    "bat-size-calculator.html": ("photo-bat-swing.webp",
        "A fastpitch batter mid-swing at home plate, catcher and umpire behind her",
        "Rick Obst via Wikimedia Commons (CC BY 2.0)"),
    "tournament-cost-calculator.html": ("photo-tournament-field.webp",
        "A fastpitch tournament field during a game, seen from behind home plate",
        "Michael Barera via Wikimedia Commons (CC BY-SA 4.0)"),
    "league-age-calculator.html": ("photo-league-age.webp",
        "Youth fastpitch players in tan and green jerseys raising their gloves together in a team huddle on the dirt",
        "Aaron Hines via Wikimedia Commons (public domain)"),
    "best-batting-gloves.html": ("photo-batter-gloves.webp",
        "A fastpitch batter in a Rawlings helmet and batting gloves, bat on her shoulder",
        "2017 Canada Summer Games via Wikimedia Commons (CC BY 2.0)"),
    "best-catcher.html": ("photo-catcher.webp",
        "A youth fastpitch catcher in full gear, mitt ready at home plate",
        "KeithJJ via Wikimedia Commons (CC0)"),
    "best-glove.html": ("photo-fielder.webp",
        "A youth fastpitch infielder in ready position, glove on her left hand",
        "Kirt Edblom via Wikimedia Commons (CC BY-SA 2.0)"),
    "best-helmets.html": ("photo-helmet.webp",
        "A fastpitch player in a batting helmet with a face mask",
        "Osmium_Dog via Wikimedia Commons (CC BY-SA 3.0)"),
    "best-practice-softballs.html": ("photo-softball.webp",
        "A yellow 12-inch fastpitch softball with red seams",
        "Oknazevad via Wikimedia Commons (CC BY-SA 4.0)"),
    "best-slowpitch-bats.html": ("photo-slowpitch-calendar.webp",
        "An adult slowpitch team in orange jerseys on the bench at a tournament, bats and gear bags beside them",
        "Daieuxetdailleurs via Wikimedia Commons (CC BY-SA 4.0)"),
    "tournaments.html": ("photo-tournament-field.webp",
        "A fastpitch tournament field during a game, seen from behind home plate",
        "Michael Barera via Wikimedia Commons (CC BY-SA 4.0)"),
    "tournament-calendar.html": ("photo-tournament-field.webp",
        "A fastpitch tournament field during a game, seen from behind home plate",
        "Michael Barera via Wikimedia Commons (CC BY-SA 4.0)"),
    "slowpitch-calendar.html": ("photo-slowpitch-calendar.webp",
        "An adult slowpitch team in orange jerseys on the bench at a tournament, bats and gear bags beside them",
        "Daieuxetdailleurs via Wikimedia Commons (CC BY-SA 4.0)"),
    "cages.html": ("photo-batter-contact.webp",
        "A fastpitch batter making contact with a yellow softball, catcher reaching for the pitch",
        "dave_hensley via Wikimedia Commons (CC BY-SA 2.0)"),
    "article-winter-cages-training.html": ("photo-batter-contact.webp",
        "A fastpitch batter making contact with a yellow softball, catcher reaching for the pitch",
        "dave_hensley via Wikimedia Commons (CC BY-SA 2.0)"),
    "hotels.html": ("photo-hotel.webp",
        "A Hampton Inn hotel exterior, the kind of stay tournament families book near Indiana fields",
        "Harrison Keely via Wikimedia Commons (CC BY 4.0)"),
    "article-rv-tournament-weekend.html": ("photo-rv-park.webp",
        "Dozens of motorhomes and travel trailers parked in rows at a large RV park under a clear blue sky",
        "Robert Ashworth via Wikimedia Commons (CC BY 2.0)"),
    "packing-list.html": ("photo-gear-rack.webp",
        "Bats and helmets on a rolling gear rack at a youth softball tournament, players huddling behind it",
        "Mitsutoshi Misawa via Wikimedia Commons (CC BY 2.0)"),
    "bat-sizing.html": ("photo-bat-swing.webp",
        "A fastpitch batter mid-swing at home plate, catcher and umpire behind her",
        "Rick Obst via Wikimedia Commons (CC BY 2.0)"),
    "glove-sizing.html": ("photo-glove-wall.webp",
        "Rows of gloves in many colors and sizes hanging on a shop display wall",
        "hairyeggg via Wikimedia Commons (CC BY-SA 2.0)"),
    "tournaments-10u.html": ("photo-batter-catcher.webp",
        "A youth fastpitch batter at the plate with the catcher set behind her",
        "Terren Peterson via Wikimedia Commons (CC BY 2.0)"),
    "tournaments-12u.html": ("photo-tournament-field-12u.webp",
        "A fastpitch tournament field during a game, seen from behind home plate",
        "Michael Barera via Wikimedia Commons (CC BY-SA 4.0)"),
    "tournaments-14u.html": ("photo-14u-batter.webp",
        "A youth fastpitch batter at the plate after a swing, with the catcher and umpire behind her",
        "Rick Obst via Wikimedia Commons (CC BY 2.0)"),
    "tournaments-adult.html": ("photo-slowpitch-team-adult.webp",
        "An adult slowpitch team in orange jerseys on the bench at a tournament, bats and gear bags beside them",
        "Daieuxetdailleurs via Wikimedia Commons (CC BY-SA 4.0)"),
    "festivals.html": ("photo-fair.webp",
        "Carnival game booths with giant teddy bear prizes at the Indiana State Fair",
        "Valerie Everett via Wikimedia Commons (CC BY-SA 2.0)"),
    "exposure.html": ("photo-college-pitcher.webp",
        "A Texas A&M college softball pitcher mid-delivery with the yellow ball in hand",
        "StuSeeger via Wikimedia Commons (CC BY 2.0)"),
    "sanctions.html": ("photo-sanctions.webp",
        "A Japan batter mid-swing against Team USA with the catcher and umpire behind the plate",
        "Edomura no Tokuzo via Wikimedia Commons (CC BY-SA 4.0)"),
    "rec-leagues.html": ("photo-rec-leagues.webp",
        "Youth fastpitch players in a rec-league game, a runner sprinting as the first baseman waits for the throw",
        "Rick Obst via Wikimedia Commons (CC BY 2.0)"),
    "tryouts.html": ("photo-tryouts-slide.webp",
        "A fastpitch runner sliding into home plate as the catcher applies the tag, the ball loose on the dirt",
        "KeithJJ via Wikimedia Commons (CC0)"),
    "travel-teams.html": ("photo-league-age.webp",
        "Youth fastpitch players in tan and green jerseys raising their gloves together in a team huddle on the dirt",
        "Aaron Hines via Wikimedia Commons (public domain)"),
    "list-tournament.html": ("photo-tournament-field.webp",
        "A fastpitch tournament field during a game, seen from behind home plate",
        "Michael Barera via Wikimedia Commons (CC BY-SA 4.0)"),
    "this-weekend.html": ("photo-tournament-field.webp",
        "A fastpitch tournament field during a game, seen from behind home plate",
        "Michael Barera via Wikimedia Commons (CC BY-SA 4.0)"),
    "first-season.html": ("photo-batter-catcher.webp",
        "A youth fastpitch batter at the plate with the catcher set behind her",
        "Terren Peterson via Wikimedia Commons (CC BY 2.0)"),
    "article-2027-fastpitch-bats.html": ("photo-bat-on-dirt.webp",
        "A blue fastpitch bat lying on the dirt next to a catcher's shin guards",
        "Grunkcommons via Wikimedia Commons (CC BY-SA 3.0)"),
    "article-indiana-winter-indoor-tournaments.html": ("photo-14u-batter.webp",
        "A youth fastpitch batter at the plate after a swing, with the catcher and umpire behind her",
        "Rick Obst via Wikimedia Commons (CC BY 2.0)"),
    "article-breaking-in-fastpitch-glove.html": ("photo-glove-wall.webp",
        "Rows of gloves in many colors and sizes hanging on a shop display wall",
        "hairyeggg via Wikimedia Commons (CC BY-SA 2.0)"),
    "article-turf-shoes-vs-cleats.html": ("photo-cleats-runner.webp",
        "A youth fastpitch runner crouched on a base in red, white and blue cleats on the infield dirt",
        "KeithJJ via Wikimedia Commons (CC0)"),
    "articles.html": ("photo-rec-leagues.webp",
        "Youth fastpitch players in a rec-league game, a runner sprinting as the first baseman waits for the throw",
        "Rick Obst via Wikimedia Commons (CC BY 2.0)"),
}

# og:image-only photos (Dec 13, 2026 og:image audit): pages that already carry
# a hero (index) or are utility pages (contact/privacy/disclosure) get no
# extra visible figure, but their link card still carries a real, visually
# verified photo from the pool above -- never the bare logo (Dec 7 rule).
OG_PHOTOS = {
    "index.html": "photo-tournament-field.webp",
    "contact.html": "photo-league-age.webp",
    "privacy.html": "photo-softball.webp",
    "disclosure.html": "photo-gear-rack.webp",
}

# SEO audit Dec 13, 2026: core titles/descriptions that were too long for
# search results (>~62 title / >160 description chars) or too thin (<~110
# description chars on money pages). Overrides replace the passed strings
# for <title>/meta/og/schema only; visible H1s are unchanged.
TITLE_OVERRIDES = {
    "index.html": "Hoosier Softball Diamond Directory: Indiana Tournaments & Gear",
    "article-winter-cages-training.html": "Winter Fastpitch Training in Indiana: Cages, Costs & Lessons",
    "article-2027-fastpitch-bats.html": "2027 Fastpitch Bats Indiana Travel-Ball Parents Are Buying",
    "sanctions.html": "USSSA vs USA Softball vs NSA, PGF & Alliance Guide",
    "tournament-cost-calculator.html": "Softball Tournament Weekend Cost Calculator",
    "packing-list.html": "Fastpitch Tournament Packing List for Indiana Weekends",
    "article-indiana-winter-indoor-tournaments.html": "Indiana Indoor Softball Tournaments: January 2027 Guide",
}
DESC_OVERRIDES = {
    "article-winter-cages-training.html": "Where Indiana fastpitch families train all winter: indoor cages, lane and membership prices, lessons, and the setup that keeps her swing alive until March.",
    "article-2027-fastpitch-bats.html": "What Indiana travel-ball parents are actually buying for 2027: the fastpitch bats selling now, what they cost, and where the money gets wasted.",
    "exposure.html": "Indiana events college coaches actually attend \u2014 AFCS, PGF Top 50 at Notre Dame, USSSA Nationals in Evansville \u2014 plus winter prospect camps at IU and more.",
    "travel-teams.html": "Travel fastpitch teams in west-central Indiana by county \u2014 Montgomery, Tippecanoe, Boone, Hendricks and more \u2014 with ages, home fields, coaches, and team links.",
    "festivals.html": "Five 2027 weekends where an Indiana youth softball tournament and a town festival share a town \u2014 Seymour, South Bend, Noblesville, Kokomo, Northwest Indiana.",
    "best-helmets.html": "The best fastpitch batting helmets with face guards by age: Easton ALPHA, Rawlings COOLFLO Highlighter, and Rawlings MACH Hi-Viz \u2014 plus sizing help.",
    "best-practice-softballs.html": "The best practice softballs by job: bucket-filling dozens, game-spec Dream Seam, 11-inch for 10U, and machine balls \u2014 prices and picks for Indiana teams.",
    "tournaments-10u.html": "2027 Indiana 10U fastpitch softball tournaments: dates, cities, entry fees and formats, plus how to pick the right weekend for her team.",
    "tournaments-12u.html": "2027 Indiana 12U fastpitch softball tournaments: dates, cities, entry fees and formats, plus how to pick the right weekend for her team.",
    "tournaments-14u.html": "2027 Indiana 14U fastpitch softball tournaments: dates, cities, entry fees and formats, plus how to pick the right weekend for her team.",
    "best-bat.html": "The best fastpitch softball bats by age and division: drop -10 and -11 picks, real prices, sizing help, and which bats to skip this season.",
    "rec-leagues.html": "Indiana youth softball rec leagues by county, with registration links, ages, and seasons \u2014 a first-season starting point for new families.",
    "article-indiana-winter-indoor-tournaments.html": "January indoor fastpitch in Indiana: Fort Wayne, Noblesville, Lebanon, Lafayette and Columbus weekends, entry fees checked Dec 14, and how to pick one.",
    "first-season.html": "Rec vs travel, evaluations, gear, and costs: a parent\u2019s guide to a daughter\u2019s first fastpitch softball season in Indiana, step by step.",
    "bat-sizing.html": "Size a fastpitch bat by age, height, and division: length, drop weight, and barrel rules, so you pick the right bat the first time.",
    "this-weekend.html": "The Indiana softball tournaments playing this weekend: dates, cities, entry fees, registration links.",
    "tournaments-adult.html": "2027 Indiana adult slowpitch softball tournaments: USSSA dates, senior nationals, Conference events, entry fees, and how to enter your team.",
    "articles.html": "One article a week on Indiana youth fastpitch softball: bats and gear, tournaments, winter training, and tournament travel for parents.",
}
BRAND_SUFFIX = " | " + SITE
SHORT_SUFFIX = " | Hoosier Softball"

def seo_title(filename, title):
    """Keyword-first core title; full brand suffix only when it fits,
    short suffix when that fits, bare core otherwise (Google appends the
    site name itself). Dec 13 audit: 37 of 41 titles ran 69-116 chars."""
    core = TITLE_OVERRIDES.get(filename)
    if core is None:
        core = title[:-len(BRAND_SUFFIX)] if title.endswith(BRAND_SUFFIX) else title
    if len(core + BRAND_SUFFIX) <= 65:
        return core + BRAND_SUFFIX, core
    if len(core + SHORT_SUFFIX) <= 62:
        return core + SHORT_SUFFIX, core
    return core, core

def srcset_attrs(src):
    """Responsive hero attrs (Dec 14 PSI: image-delivery 64-226 KiB/page).
    768w variant generated q78 beside each 960-1200w hero; sizes = .wrap
    (max 1060px, 18px padding). Empty when no variant exists."""
    variant = src[:-5] + "-768.webp"
    if not os.path.exists(os.path.join(OUT, variant)):
        return "", ""
    w, _ = webp_size(os.path.join(OUT, src))
    ss = f"{variant} 768w, {src} {w}w"
    sizes = "(max-width: 1060px) calc(100vw - 36px), 1024px"
    return ss, sizes

def attribute_links(html_text, filename):
    """Per-page affiliate attribution (Jan 1, 2027 audit; judge Jan 31 clicks).

    Amazon tag hoosierdiamon-20 alone cannot tell which page earned a click,
    so add ascsubtag=softball-<page>; CJ (property 101952818) gets
    sid=softball-<page> like fishing's sid=fishing-<lake>; Fanatics/Impact
    shortlink already encodes sub-ID hoosier-softball, add subId1 for the
    page. Awin links already carry clickref=softball-calendar/hotels and
    Expedia long links carry camref=1100l6A87P (shortlinks encode it), so
    those are left untouched. Idempotent: safe to re-run on built HTML.
    """
    slug = filename[:-5] if filename.endswith(".html") else filename
    if slug == "index":
        slug = "home"

    def add_param(url, param):
        sep = "&" if "?" in url else "?"
        return url + sep + param

    def amazon(m):
        url = m.group(0)
        if "tag=hoosierdiamon-20" in url and "ascsubtag=" not in url:
            return add_param(url, "ascsubtag=softball-" + slug)
        return url

    def cj(m):
        url = m.group(0)
        if "sid=" not in url:
            return add_param(url, "sid=softball-" + slug)
        return url

    def fanatics(m):
        url = m.group(0)
        if "subId1=" not in url:
            return add_param(url, "subId1=hoosier-softball-" + slug)
        return url

    def awin(m):
        url = m.group(0)
        if "clickref=" not in url:
            return add_param(url, "clickref=softball-" + slug)
        return url

    html_text = re.sub(r"https://www\.amazon\.com/[^\"'\s<>\\]+", amazon, html_text)
    html_text = re.sub(r"https://www\.tkqlhce\.com/click-101952818-[^\"'\s<>\\]+", cj, html_text)
    html_text = re.sub(r"https://fanatics\.93n6tx\.net/[^\"'\s<>\\]+", fanatics, html_text)
    html_text = re.sub(r"https://www\.awin1\.com/[^\"'\s<>\\]+", awin, html_text)
    return html_text

def page(filename, title, description, body, extra_head=""):
    title, core_title = seo_title(filename, title)
    description = DESC_OVERRIDES.get(filename, description)
    # canonical/og:url: home is the root URL, matching the sitemap
    # (was /index.html, splitting signals from /).
    canonical = DOMAIN + ("/" if filename == "index.html" else "/" + filename)
    photo = PAGE_PHOTOS.get(filename)
    # og:image is the page's real photo (visible figure, or OG_PHOTOS for
    # hero/utility pages); logo.webp is only a last-resort fallback.
    og_image = photo[0] if photo else OG_PHOTOS.get(filename, "logo.webp")
    ld = json_ld(core_title, description, filename, DOMAIN + "/" + og_image, canonical)
    og_w, og_h = webp_size(os.path.join(OUT, og_image))
    # preload the visible hero only (home hero / page photo); utility
    # pages have no visible hero, so nothing to preload there.
    # v2 front page: home hero is the Picture of the Day (Wednesday default
    # in the HTML, swapped by weekday in home_script).
    hero_src = photo[0] if photo else ("photo-batter-contact.webp"
                                       if filename == "index.html" else None)
    if hero_src:
        _ss, _sizes = srcset_attrs(hero_src)
        _resp = f' imagesrcset="{_ss}" imagesizes="{_sizes}"' if _ss else ""
        preload = f'    <link rel="preload" as="image" href="{hero_src}"{_resp} fetchpriority="high" />\n'
    else:
        preload = ""
    if photo:
        src, alt, credit = photo[:3]
        _pos = f' style="object-position:{photo[3]}"' if len(photo) > 3 else ""
        img_w, img_h = webp_size(os.path.join(OUT, src))
        _ss, _sizes = srcset_attrs(src)
        _resp = f' srcset="{_ss}" sizes="{_sizes}"' if _ss else ""
        fig = (f"""<figure class="photo"><img{_pos} src="{src}"{_resp} alt="{alt}" width="{img_w}" height="{img_h}" loading="eager" fetchpriority="high" />"""
               f"""<figcaption>Photo: {credit}</figcaption></figure>""")
        j = body.find("<section")
        k = body.find(">", j)
        body = body[:k + 1] + "\n        " + fig + body[k + 1:]
    html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <meta name="color-scheme" content="light" />
    <link rel="icon" href="favicon-192.webp" />
{preload}    <title>{title}</title>
    <meta name="description" content="{description}" />
    <link rel="canonical" href="{canonical}" />
    <meta property="og:title" content="{title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:type" content="{"article" if filename.startswith("article-") else "website"}" />
    <meta property="og:url" content="{canonical}" />
    <meta property="og:site_name" content="{SITE}" />
    <meta property="og:image" content="{DOMAIN}/{og_image}" />
    <meta property="og:image:width" content="{og_w}" />
    <meta property="og:image:height" content="{og_h}" />
    <meta property="og:image:type" content="image/webp" />
    <meta property="og:image:alt" content="{core_title}" />
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="{title}" />
    <meta name="twitter:description" content="{description}" />
    <meta name="twitter:image" content="{DOMAIN}/{og_image}" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,900&family=Public+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" />
    <script defer src="/_vercel/insights/script.js"></script>
    <script type="text/javascript">(function(c,l,a,r,i,t,y){{c[a]=c[a]||function(){{(c[a].q=c[a].q||[]).push(arguments)}};t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);}})(window, document, "clarity", "script", "zt4oh2dgz1");</script>
{extra_head}{ADSENSE_SNIPPET}{ld}{STYLE}
  </head>
  <body>
{header(filename)}
    <main class="wrap">
{body}
    </main>
{FOOTER}
    <script>
{NAVJS}
    </script>
</body>
</html>
"""
    html = attribute_links(html, filename)
    with open(os.path.join(OUT, filename), "w", encoding="utf-8") as f:
        f.write(html)
    print("wrote", filename, len(html), "bytes")

def write_raw(filename, content):
    with open(os.path.join(OUT, filename), "w", encoding="utf-8") as f:
        f.write(content)
    print("wrote", filename, len(content), "bytes")

# --- cages page: reuse the baseball directory's verified facility data ------
def cages_script():
    html = read(os.path.join(HDD, "cages.html"))
    si = html.find("var CAGES")
    sj = html.find("</script>", si)
    script = html[si:sj]
    # softball framing: the Diamond note said "baseball-only" but the facility
    # itself is the Baseball and Softball Academy and hosts Lady Diamondbacks.
    script = script.replace(
        "Fort Wayne's baseball-only indoor facility: 13,000 square feet",
        "Fort Wayne's indoor facility for baseball and softball: 13,000 square feet")
    return script

def cages_body():
    html = read(os.path.join(HDD, "cages.html"))
    si = html.find('<section class="page active"')
    mi = html.find("</main>", si)
    sj = html.rfind("</section>", si, mi)  # outer close (nested block section inside)
    section = html[si:sj]
    section = section.replace(
        "Batting Cages &amp; Training Facilities Near You",
        "Batting Cages &amp; Training Facilities for Fastpitch")
    section = section.replace(
        "Find a batting cage or training facility near you &mdash; Indianapolis, Fort Wayne, Evansville, South Bend, and everywhere in between. Search by town, filter by area, and check hours before you drive over. Memberships almost always beat walk-in tokens if your player goes twice a week or more.",
        "Find a batting cage or training facility near you &mdash; Indianapolis, Fort Wayne, Evansville, South Bend, and everywhere in between. Search by town, filter by area, and check hours before you drive over. Most of these tunnels run fastpitch machines alongside baseball &mdash; call ahead if your daughter needs a specific speed or a pitching lane. Memberships almost always beat walk-in tokens if your player goes twice a week or more.")
    section = section.replace("data-page=\"cages\"", "data-page=\"cages\"")
    # Dec 14 PSI a11y 99: facility cards are h3 directly under the h1.
    section = section.replace(
        '<div class="searchbar">',
        '<h2>Indiana batting cages and training facilities</h2>\n        <div class="searchbar">', 1)
    # baseball cages hero image file does not exist in this repo; strip it
    # (this page's photo comes from PAGE_PHOTOS) so builds don't ship a 404 img
    section = re.sub(r'\s*<div class="gearhero">.*?</div>', "", section, flags=re.S)
    section = re.sub(r'\s*<p style="font-size:\.8rem;opacity:\.75[^>]*>Photo:.*?</p>', "", section, flags=re.S)
    # softball gear block: the baseball block's balls are baseballs; swap in
    # the fastpitch equivalent (JUGS Lite-Flite 12-inch softballs, ASIN
    # B001CF4YE0, verified Nov 30, 2026) and reword the intro.
    section = section.replace(
        "JUGS Lite-Flite Baseballs \u2014 12 Pack",
        "JUGS Lite-Flite Softballs \u2014 12 Pack")
    section = section.replace(
        "https://www.amazon.com/dp/B001CF3KTA?tag=hoosierdiamon-20",
        "https://www.amazon.com/dp/B001CF4YE0?tag=hoosierdiamon-20")
    section = section.replace("$54.99", "~$55")
    section = section.replace(
        "Light, sting-free training balls, easy on pitching-machine wheels.",
        "Light, sting-free training softballs, easy on pitching-machine wheels.")
    section = section.replace(
        "The standard training ball for tee work, soft toss, and machines.",
        "The standard training softball for tee work, soft toss, and machines.")
    section = section.replace(
        "light poly balls, not game balls \u2014 for practice, not games. An 18-ball bucket runs about $99.99.",
        "light poly softballs, not game balls \u2014 for practice, not games.")
    section = section.replace(
        "the practice balls that keep machines running and arms fresh.",
        "the practice softballs that keep machines running and arms fresh.")
    section = section.replace(
        "The five things cage regulars actually buy \u2014 the same picks from the site's gear guides. A tee and a net turn a driveway into a cage; balls, gloves, and a helmet cover the rest.",
        "The five things cage regulars actually buy. A tee and a net turn a driveway into a cage; softballs, gloves, and a helmet cover the rest.")
    # Dec 13 night internal-link pass: the cage gear block names softballs,
    # gloves, and a helmet but linked none of the guides (each had 1 inbound
    # link site-wide, from best-bat). Link all three from this strong page.
    section = section.replace(
        "The five things cage regulars actually buy. A tee and a net turn a driveway into a cage; softballs, gloves, and a helmet cover the rest.",
        'The five things cage regulars actually buy. A tee and a net turn a driveway into a cage; softballs, gloves, and a helmet cover the rest. Full guides: <a href="best-practice-softballs.html">best practice softballs</a>, <a href="best-batting-gloves.html">best batting gloves</a>, and <a href="best-helmets.html">best batting helmets</a>.', 1)
    # Dec 16 audit: baseball cages.html added a winter-training-indiana.html
    # link (page does not exist on softball) - rewrite to softball article.
    section = section.replace(
        '<p>Planning the whole off-season? Our <a href="winter-training-indiana.html">winter training guide</a> rounds up eight indoor spots across Indiana plus the holiday camps on the calendar right now.</p>',
        '<p>Planning the whole off-season? Our <a href="article-winter-cages-training.html">winter cage training guide</a> breaks down lanes, memberships, and lessons across Indiana.</p>', 1)
    # trend application Dec 12: winter-training guide link from cages intro
    section = section.replace(
        "Memberships almost always beat walk-in tokens if your player goes twice a week or more.",
        "Memberships almost always beat walk-in tokens if your player goes twice a week or more. Planning the winter? Our <a href=\"article-winter-cages-training.html\">winter cage training guide</a> breaks down walk-in lanes vs memberships vs lessons, and what each one really costs.", 1)
    # Dec 31 bounce fix: first-screen next-step strip (was hand-edit only in
    # cages.html; mirrored here so a rebuild keeps it). No hotel links.
    _cages_strip = ('<nav class="nextstrip" aria-label="Start here">'
        '<a class="nextcard primary" href="article-winter-cages-training.html"><img class="cardimg" src="photo-batter-catcher-768.webp" alt="A young batter at the plate with the catcher behind her" loading="lazy" /><span class="t">Winter training plan &rarr;</span><span class="d">Walk-in lanes vs memberships vs lessons, and what each one really costs.</span></a>'
        '<a class="nextcard" href="bat-size-calculator.html"><img class="cardimg" src="photo-bat-on-dirt-768.webp" alt="A fastpitch bat lying on the dirt by home plate" loading="lazy" /><span class="t">Bat size check &rarr;</span><span class="d">Before a winter of reps, make sure the bat in her bag still fits.</span></a>'
        '<a class="nextcard" href="tournament-calendar.html"><img class="cardimg" src="photo-tournament-field-768.webp" alt="A softball tournament field under a blue sky" loading="lazy" /><span class="t">January deadlines &rarr;</span><span class="d">Entry closings Jan 1, Jan 3 and Jan 22 &mdash; check the calendar before a door closes.</span></a></nav>')
    if 'class="nextstrip"' not in section:
        section = section.replace(
            "what each one really costs.</p>",
            "what each one really costs.</p>\n        " + _cages_strip, 1)
    # Dec 14 FAQ content (Supervisor go-ahead; research_notes/
    # softball-nightly-20261213-cages-seo): visible Q&As after "The winter
    # math", facts only from the facility cards / winter-math copy already
    # on this page. NO FAQPage schema (Google deprecated FAQ rich results
    # for non-authoritative sites; feature removed May 2026) and NO
    # LocalBusiness schema (anonymous directory, no address/phone of its own).
    faq = """
        <section class="block">
          <h2>Batting cage questions, answered</h2>
          <div class="prose">
            <h3>How much does a batting cage cost in Indiana?</h3>
            <p>It depends on how you buy the swings. On this page, token rounds start at $2 at Southern Indiana Batting Cages in Jeffersonville (outdoor and seasonal &mdash; closed for winter, reopening spring 2027), a lane at Raker&rsquo;s in Greenwood rents for $20 an hour, and the D-BATs run $25 per 30 minutes for a cage rental in Schererville and from $30 per half hour for team cages in Zionsville. Hours and prices change, so confirm with the facility before you drive over.</p>
            <h3>Snow day &mdash; can she still get swings in?</h3>
            <p>Usually, yes &mdash; but call before you drive. On a snow day the indoor lanes fill with cancelled-practice teams, and a few facilities shorten hours when the roads go bad. Ask three things: is a fastpitch lane open, is the machine set for her age group, and do they want turf shoes or sneakers only on their turf? Bring the bat, helmet, and a water bottle, and leave the cleats and the outdoor balls at home. The 32 facilities on this page are the starting list &mdash; filter by your town, then confirm hours with the facility.</p>
            <h3>Walk-in or membership?</h3>
            <p>If she goes once in a while, walk in and pay by the round or the half hour. If she goes twice a week or more, a membership usually wins: a $50&ndash;$80 monthly membership with unlimited or near-unlimited cage time pays for itself by the second visit of the month. For a whole team, splitting a tunnel block across the roster is usually cheaper still. Our <a href="article-winter-cages-training.html">winter cage training guide</a> breaks down walk-in lanes vs memberships vs lessons in full.</p>
            <h3>Where are the cages near Indianapolis and Fort Wayne?</h3>
            <p>Ten of the 32 facilities listed here are in the Indianapolis area and six are in Fort Wayne, with the rest spread across Northwest Indiana, Bloomington, Evansville, Jeffersonville, South Bend, Goshen, Columbus, and statewide options. Use the town search or the area filter at the top of this page to narrow the list to your drive.</p>
            <h3>Do I need to book ahead?</h3>
            <p>For team blocks, yes &mdash; D-BAT Zionsville&rsquo;s machine cages are first-come, first-served, so call ahead for a team block, and Grand Park&rsquo;s indoor space in Westfield books up around tournament weekends. Walk-ins vary by facility: Upper Deck in Fort Wayne is walk-in daily, 8am&ndash;10pm, with no membership needed. When in doubt, call the facility first &mdash; especially if she needs a fastpitch machine speed or a pitching lane. And before a winter of reps, make sure the bat fits with the <a href="bat-size-calculator.html">bat size calculator</a>.</p>
          </div>
        </section>
"""
    anchor = '        <section class="block">\n          <h2>Your next three steps</h2>'  # baseball cages renamed Dec 22
    assert anchor in section, "cages FAQ anchor missing - baseball cages.html changed"
    # Dec 16 bounce fix: Own-a-facility callout sat between lede and search,
    # pushing the search below the first screen; move it to the bottom.
    _m = re.search(r'\s*<div class="callout"><strong>Own a facility\?</strong>.*?</div>\s*<div style="height:16px"></div>', section, flags=re.S)
    assert _m, "cages own-facility callout missing"
    _callout = _m.group(0)
    section = section.replace(_callout, "\n", 1)
    section = section.replace(anchor, faq + _callout + "\n" + anchor, 1)
    # Dec 17 nightly education (cage facility value): the value math was
    # buried in "The winter math" below 32 cards + gear. Compact value
    # check above the search so a parent can judge a price before picking.
    # Facts only from cards on this page + CageAtlas Aug 2026 median
    # ($55/hr across 120 facilities publishing an hourly rate).
    value_check = """
        <div class="callout"><strong>The 10-second value check &mdash; before you pick a cage</strong>
          <ul style="margin:6px 0 0;padding-left:20px;">
            <li><strong>Do the break-even:</strong> membership &divide; walk-in price = visits to pay off. Diamond Dynamics (Bloomington) is $50/mo vs $15 per 30 minutes &mdash; the membership wins on the 4th half-hour visit. D-BAT Schererville&rsquo;s $48 Gold membership vs $25 per 30 minutes wins on the 2nd. Confirm what each membership actually includes before you buy.</li>
            <li><strong>Ask what&rsquo;s included:</strong> Batting Champs (Crown Point, $55/90 min) includes JUGS machines, Tanner tees and a soft-toss machine; Tier Ten (Spencer, $25/hour) includes balls, tees and a machine. A cheaper lane that is cage-only can cost more once the machine and balls are added.</li>
            <li><strong>Judge Indiana prices against Indiana:</strong> the national median cage rental is $55 an hour (CageAtlas, Aug 2026), while lanes below start at $20 an hour at Raker&rsquo;s in Greenwood. Hours and prices change &mdash; confirm with the facility before you drive over.</li>
          </ul>
        </div>
"""
    _anchor = "<h2>Indiana batting cages and training facilities</h2>"
    assert _anchor in section, "cages h2 anchor missing for value check"
    section = section.replace(_anchor, value_check + "        " + _anchor, 1)
    # Dec 16 bounce fix: cages was a dead end at the bottom.
    section += next_block(
        "Keep training",
        "Cage picked? Plan the winter and the next tournament around it.",
        [("article-winter-cages-training.html", "Winter cage training",
          "Lanes, memberships, and lessons, and what each one really costs."),
         ("bat-sizing.html", "Bat sizing guide",
          "Length and drop weight by age, height, and division."),
         ("tournament-calendar.html", "Full tournament calendar",
          "All 180 upcoming Indiana events, month by month.")],
        primary="article-winter-cages-training.html") + "</section>"
    return section

# --- page bodies -------------------------------------------------------------
def home_body():
    # Dec 16 v2 front page (Eric approved): Picture of the Day + Featured
    # Item of the Day. Defaults below are Wednesday (launch day); home_script
    # swaps both by the visitor's weekday, so the rotation needs no daily
    # hand-editing. Photos are the real, visually verified pool already on
    # the site, credits shown. Featured prices/dates are copied from the
    # gear guides they link to -- update them there first, then here.
    return """<section class="page active" data-page="home">
        <section class="dailyhero" aria-label="Picture of the day">
          <img id="dailyimg" src="photo-batter-contact.webp" srcset="photo-batter-contact-768.webp 768w, photo-batter-contact.webp 1200w" sizes="(max-width: 1060px) calc(100vw - 36px), 1024px" width="1200" height="730" fetchpriority="high" style="object-position:72% center" alt="A fastpitch batter making contact with a yellow softball, catcher reaching for the pitch" />
          <div class="datechip"><span id="dailyday">Wednesday</span><b id="dailydate">Dec 16</b></div>
          <div class="shade">
            <span class="badge">Picture of the day &mdash; new every morning</span>
            <h1>Every youth softball answer in Indiana, in one place.</h1>
            <p>Tournaments worth the drive, cages worth the money, gear that fits the rules &mdash; written for parents, not marketers.</p>
          </div>
        </section>
        <div class="dailycaption"><span id="dailycap"><strong>Today:</strong> Contact. The swing she brings to March is built in winter.</span><span id="dailycredit">Photo: dave_hensley via Wikimedia Commons (CC BY-SA 2.0)</span></div>

        <nav class="nextstrip pathcards" aria-label="Start here">
          <a class="nextcard primary" href="tournaments.html"><img class="cardimg" src="photo-tournament-field-768.webp" alt="A softball tournament field under a blue sky" loading="lazy" /><span class="t">Tournaments &rarr;</span><span class="d">180 upcoming Indiana youth tournaments listed, January to October &mdash; dates, fees, and divisions.</span></a>
          <a class="nextcard" href="cages.html"><img class="cardimg" src="photo-batter-contact-768.webp" alt="A fastpitch batter making contact at home plate" loading="lazy" /><span class="t">Cages near you &rarr;</span><span class="d">32 indoor cages and training facilities across Indiana, with hours and what each one costs.</span></a>
          <a class="nextcard" href="best-bat.html"><img class="cardimg" src="photo-bat-swing-768.webp" alt="A fastpitch batter mid-swing at home plate" loading="lazy" /><span class="t">Best bats &amp; Bat Finder &rarr;</span><span class="d">Six verified fastpitch bat picks by division, swing, and budget &mdash; start with the Bat Finder.</span></a>
        </nav>

        <div class="searchbar homesearchrow" role="search">
          <input type="search" id="homesearch" placeholder="Search &mdash; try &ldquo;bats&rdquo; or &ldquo;cages&rdquo;&hellip;" aria-label="Search the directory" />
          <button class="btn" id="homesearchbtn" type="button">Search</button>
        </div>

        <section class="featureditem" aria-label="Featured item of the day">
          <div class="fimg"><img id="featimg" src="photo-glove-wall.webp" srcset="photo-glove-wall-768.webp 768w, photo-glove-wall.webp 1200w" sizes="(max-width: 720px) calc(100vw - 36px), 520px" width="1200" height="800" loading="lazy" alt="Rows of gloves in many colors and sizes hanging on a shop display wall" /><span class="fcredit" id="featcredit">Photo: hairyeggg via Wikimedia Commons (CC BY-SA 2.0)</span></div>
          <div class="fbody">
            <div class="eyebrow2" id="feateyebrow">Featured item of the day &mdash; Wednesday</div>
            <h2 id="featname">Rawlings Liberty Advanced 12&Prime;</h2>
            <div class="price"><span id="featprice">$229.99</span> <small id="featchecked">&middot; price checked Dec 10, 2026</small></div>
            <p id="featblurb">Our best-overall glove for most travel players &mdash; game-ready feel without the flagship price. See how it stacks up against the other five gloves we checked, from a $42 first glove to the $330 top end.</p>
            <a class="fbtn" id="featlink" href="best-glove.html">See today&rsquo;s featured item &rarr;</a><a class="fbtn alt" id="featalt" href="glove-sizing.html">Glove sizing first</a>
            <div class="week" id="featweek" aria-label="Featured item rotation by weekday"><span>Mon &middot; Bat</span><span>Tue &middot; Helmet</span><span class="on">Wed &middot; Glove</span><span>Thu &middot; Catcher</span><span>Fri &middot; Batting gloves</span><span>Sat &middot; Practice balls</span><span>Sun &middot; Bat</span></div>
            <p style="font-size:.82rem;color:var(--muted);margin:10px 0 0">One item a day, pulled from the gear guides already verified on this site &mdash; with the price-checked date showing, so it never looks stale.</p>
          </div>
        </section>


        <div class="quicklinks" aria-label="Popular searches">
          <span>Popular:</span>
          <a href="this-weekend.html">This weekend</a>
          <a href="tournaments.html">Tournaments</a>
          <a href="tournaments-adult.html">Adult tournaments</a>
          <a href="best-bat.html">Best fastpitch bat</a>
          <a href="bat-sizing.html">Bat sizing</a>
          <a href="cages.html">Cages near me</a>
          <a href="hotels.html">Hotels</a>
          <a href="first-season.html">First season</a>
        </div>
        <div id="searchresults"></div>

        <div class="feature" aria-label="Featured topic: bat sizing by age">
          <div>
            <h2>Featured: Bat sizing by age &mdash; length and drop, 8U to 14U</h2>
            <p>Indiana fastpitch softball parents: get length from her height first, then drop from age and strength &mdash; 8U usually 26&ndash;28&Prime; at -11 to -13, 10U 28&ndash;29&Prime;, 12U 29&ndash;31&Prime;, and 14U 30&ndash;32&Prime;. Between two lengths, go shorter: a bat she can swing fast beats a bigger bat she has to drag. Our guide has the age cards, the height table, and two fit checks you can do in the store &mdash; and the <a href="bat-size-calculator.html">bat size calculator</a> does the looking-up for you.</p>
          </div>
          <div class="cta">
            <a class="btn light" href="bat-sizing.html" style="text-decoration:none; display:inline-flex; align-items:center;">See the bat sizing guide</a>
          </div>
        </div>

        <div class="feature" aria-label="Featured: sister site">
          <div>
            <h2>Coaching a baseball player too?</h2>
            <p><strong>Hoosier Diamond Directory</strong> is the sister site for Indiana youth baseball &mdash; 48 tournaments, 32 cages, bat and glove guides by age, rec leagues in 40 counties, and the same straight answers.</p>
          </div>
          <div class="cta">
            <a class="btn light" href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener" style="text-decoration:none; display:inline-flex; align-items:center;">Visit the baseball directory</a>
          </div>
        </div>

        <section class="block">
          <h2>Start here</h2>
          <p class="sub">Tournaments, cages, hotels, and gear guides &mdash; verified on host, facility, and retailer pages before anything goes public.</p>
          <div class="tiles" id="hometiles"></div>
          <p class="golinks">More: <a href="tournaments.html">Tournaments</a> &middot; <a href="tournaments-adult.html">Adult Tournaments</a> &middot; <a href="best-bat.html">Best Fastpitch Bat</a> &middot; <a href="bat-sizing.html">Bat Sizing</a> &middot; <a href="cages.html">Cages Near Me</a> &middot; <a href="hotels.html">Hotels</a> &middot; <a href="first-season.html">First Season</a></p>
        </section>

        <div class="stats" aria-label="Directory at a glance">
          <div><strong>180</strong><span>upcoming tournaments</span></div>
          <div><strong>32</strong><span>cages &amp; facilities</span></div>
          <div><strong>27</strong><span>hotels near the fields</span></div>
          <div><strong>5</strong><span>hotel hubs covered</span></div>
        </div>

      </section>"""

def home_script(pages):
    entries = ",\n        ".join(
        '{ id: "%s", url: "%s", label: "%s", title: "%s", blurb: "%s", keys: "%s" }'
        % (p["id"], p["url"], p["label"], p["title"], p["blurb"], p["keys"])
        for p in pages)
    featured = ["cages", "tournaments", "bat-sizing", "best-bat", "first-season"]
    featured = [f for f in featured if any(p["id"] == f for p in pages)]
    fmeta = {
        "cages": ("Cages", "Indianapolis to Evansville \u00b7 Updated Nov 2026"),
        "tournaments": ("Tournaments", "2027 fastpitch \u00b7 Updated Nov 2026"),
        "bat-sizing": ("Sizing", "Ages 8\u201314 \u00b7 Updated Dec 2026"),
        "best-bat": ("Bats", "Fastpitch picks \u00b7 Updated Nov 2026"),
        "first-season": ("First Season", "Rec vs travel \u00b7 Updated Nov 2026"),
    }
    fmeta_js = ",\n        ".join(
        '"%s": { eyebrow: "%s", meta: "%s" }' % (fid, fmeta[fid][0], fmeta[fid][1])
        for fid in featured)
    return f"""
    <script>
      var PAGES = [
        {entries}
      ];
      var tiles = document.getElementById("hometiles");
      var FEATURED = {featured!r}.map(function (x) {{ return x; }});
      var FMETA = {{
        {fmeta_js}
      }};
      FEATURED.forEach(function (id) {{
        var p = PAGES.filter(function (x) {{ return x.id === id; }})[0];
        if (!p) return;
        var a = document.createElement("a");
        a.className = "tile"; a.href = p.url;
        a.innerHTML = '<span class="eyebrow"></span><span class="t"></span><span class="d"></span><span class="meta"></span>';
        a.querySelector(".eyebrow").textContent = FMETA[id].eyebrow;
        a.querySelector(".t").textContent = p.title.replace(" | Hoosier Softball Diamond Directory", "");
        a.querySelector(".d").textContent = p.blurb;
        a.querySelector(".meta").textContent = FMETA[id].meta;
        tiles.appendChild(a);
      }});
      function runSearch() {{
        var q = document.getElementById("homesearch").value.trim().toLowerCase();
        var box = document.getElementById("searchresults");
        box.innerHTML = "";
        if (!q) return;
        var hits = PAGES.filter(function (p) {{
          return p.id !== "home" && (p.title + " " + p.blurb + " " + p.keys).toLowerCase().indexOf(q) !== -1;
        }});
        if (!hits.length) {{
          box.innerHTML = '<div class="empty">No page matches &ldquo;' + q.replace(/</g, "&lt;") + '&rdquo; yet &mdash; that search is exactly the kind of page this site adds next.</div>';
          return;
        }}
        var wrap = document.createElement("div");
        wrap.className = "tiles";
        hits.forEach(function (p) {{
          var a = document.createElement("a");
          a.className = "tile"; a.href = p.url;
          a.innerHTML = '<span class="t"></span><span class="d"></span>';
          a.querySelector(".t").textContent = p.title.replace(" | Hoosier Softball Diamond Directory", "");
          a.querySelector(".d").textContent = p.blurb;
          wrap.appendChild(a);
        }});
        box.appendChild(wrap);
      }}
      document.getElementById("homesearchbtn").addEventListener("click", runSearch);
      document.getElementById("homesearch").addEventListener("keydown", function (e) {{ if (e.key === "Enter") runSearch(); }});
    </script>
    <script>
      /* Dec 16 v2 front page: Picture of the Day + Featured Item of the Day
         rotate by the visitor's weekday (0=Sunday). No daily hand-editing.
         Featured prices/dates copied from the linked gear guides. */
      (function () {{
        var DAILY = [
          {{ img: "photo-bat-swing", pos: "68% center", alt: "A fastpitch batter mid-swing at home plate, catcher and umpire behind her", cap: "Full swing. Size the bat to her swing, not her age group alone.", credit: "Rick Obst via Wikimedia Commons (CC BY 2.0)" }},
          {{ img: "photo-league-age", pos: "50% center", alt: "Youth fastpitch players in tan and green jerseys raising their gloves together in a team huddle on the dirt", cap: "Team first. Winter is when next season\u2019s roster starts to take shape.", credit: "Aaron Hines via Wikimedia Commons (public domain)" }},
          {{ img: "photo-gear-rack", pos: "38% center", alt: "Bats and helmets on a rolling gear rack at a youth softball tournament, players huddling behind it", cap: "Gear check. The bag she packs the night before is the game she plays.", credit: "Mitsutoshi Misawa via Wikimedia Commons (CC BY 2.0)" }},
          {{ img: "photo-batter-contact", pos: "72% center", alt: "A fastpitch batter making contact with a yellow softball, catcher reaching for the pitch", cap: "Contact. The swing she brings to March is built in winter.", credit: "dave_hensley via Wikimedia Commons (CC BY-SA 2.0)" }},
          {{ img: "photo-catcher", pos: "50% 30%", alt: "A youth fastpitch catcher in full gear, mitt ready at home plate", cap: "Behind the plate. Catcher gear that actually fits \u2014 sized by age, not guesswork.", credit: "KeithJJ via Wikimedia Commons (CC0)" }},
          {{ img: "photo-tournament-field", pos: "50% center", alt: "A fastpitch tournament field during a game, seen from behind home plate", cap: "Tournament morning. 180 Indiana events listed, January to October.", credit: "Michael Barera via Wikimedia Commons (CC BY-SA 4.0)" }},
          {{ img: "photo-fielder", pos: "62% center", alt: "A youth fastpitch infielder in ready position, glove on her left hand", cap: "Ready in the field. First-season answers for new fastpitch families.", credit: "Kirt Edblom via Wikimedia Commons (CC BY-SA 2.0)" }}
        ];
        var FEAT = [
          {{ name: "2027 Louisville Slugger LXT", price: "$399.99", checked: "Dec 25, 2026", blurb: "One of the six verified fastpitch bat picks in our guide, by division, swing, and budget \u2014 with the bats to skip named too.", link: "best-bat.html", alt: "bat-sizing.html", altlabel: "Bat sizing first", img: "photo-bat-swing", imgalt: "A fastpitch batter mid-swing at home plate, catcher and umpire behind her", credit: "Rick Obst via Wikimedia Commons (CC BY 2.0)" }},
          {{ name: "2027 Easton Ghost OG", price: "$449.99", checked: "Dec 25, 2026", blurb: "The first pick in our best fastpitch bat guide. Six verified picks by division, swing, and budget \u2014 start with the Bat Finder if you are not sure.", link: "best-bat.html", alt: "bat-sizing.html", altlabel: "Bat sizing first", img: "photo-bat-swing", imgalt: "A fastpitch batter mid-swing at home plate, catcher and umpire behind her", credit: "Rick Obst via Wikimedia Commons (CC BY 2.0)" }},
          {{ name: "Easton ALPHA Fastpitch Batting Helmet with Facemask", price: "About $44", checked: "Dec 4, 2026", blurb: "The first pick in our helmet guide \u2014 a batting helmet with the face guard attached, the way youth fastpitch requires it, plus how to size one.", link: "best-helmets.html", alt: "best-batting-gloves.html", altlabel: "Batting gloves next", img: "photo-helmet", imgalt: "A fastpitch player in a batting helmet with a face mask", credit: "Osmium_Dog via Wikimedia Commons (CC BY-SA 3.0)" }},
          {{ name: "Rawlings Liberty Advanced 12\u2033", price: "$229.99", checked: "Dec 10, 2026", blurb: "Our best-overall glove for most travel players \u2014 game-ready feel without the flagship price. See how it stacks up against the other five gloves we checked, from a $42 first glove to the $330 top end.", link: "best-glove.html", alt: "glove-sizing.html", altlabel: "Glove sizing first", img: "photo-glove-wall", imgalt: "Rows of gloves in many colors and sizes hanging on a shop display wall", credit: "hairyeggg via Wikimedia Commons (CC BY-SA 2.0)" }},
          {{ name: "Easton Jen Schro The Very Best Fastpitch Catcher\u2019s Set", price: "$349.99", checked: "Dec 3, 2026", blurb: "The first pick in our catcher\u2019s gear guide \u2014 full sets by age, from first sets under $200 to the top end, and how to size them.", link: "best-catcher.html", alt: "best-glove.html", altlabel: "Best gloves next", img: "photo-catcher", imgalt: "A youth fastpitch catcher in full gear, mitt ready at home plate", credit: "KeithJJ via Wikimedia Commons (CC0)" }},
          {{ name: "Franklin Youth Grow to Pro Batting Gloves", price: "About $20", checked: "Dec 4, 2026", blurb: "The first pick in our batting gloves guide \u2014 picks by age, how to size them, and how they should fit before she steps in.", link: "best-batting-gloves.html", alt: "bat-sizing.html", altlabel: "Bat sizing first", img: "photo-batter-gloves", imgalt: "A fastpitch batter in a Rawlings helmet and batting gloves, bat on her shoulder", credit: "2017 Canada Summer Games via Wikimedia Commons (CC BY 2.0)" }},
          {{ name: "Champro 12\u2033 Recreational Fastpitch Softballs (12 Pack)", price: "About $74", checked: "Dec 5, 2026", blurb: "The first pick in our practice softballs guide \u2014 bucket-filling dozens, game-spec balls, 11-inch for 10U, and machine balls, by job.", link: "best-practice-softballs.html", alt: "packing-list.html", altlabel: "Tournament packing list", img: "photo-softball", imgalt: "A yellow 12-inch fastpitch softball with red seams", credit: "Oknazevad via Wikimedia Commons (CC BY-SA 4.0)" }}
        ];
        var now = new Date();
        var day = now.getDay();
        var dayName = now.toLocaleDateString("en-US", {{ weekday: "long" }});
        var d = DAILY[day], f = FEAT[day];
        var img = document.getElementById("dailyimg");
        img.src = d.img + ".webp";
        img.srcset = d.img + "-768.webp 768w, " + d.img + ".webp " + (d.img === "photo-gear-rack" ? "960w" : "1200w");
        img.alt = d.alt;
        img.style.objectPosition = d.pos;
        document.getElementById("dailyday").textContent = dayName;
        document.getElementById("dailydate").textContent =
          now.toLocaleDateString("en-US", {{ month: "short", day: "numeric" }});
        document.getElementById("dailycap").innerHTML = "<strong>Today:</strong> ";
        document.getElementById("dailycap").appendChild(document.createTextNode(d.cap));
        document.getElementById("dailycredit").textContent = "Photo: " + d.credit;
        var fimg = document.getElementById("featimg");
        fimg.src = f.img + ".webp";
        fimg.srcset = f.img + "-768.webp 768w, " + f.img + ".webp 1200w";
        fimg.alt = f.imgalt;
        document.getElementById("featcredit").textContent = "Photo: " + f.credit;
        document.getElementById("feateyebrow").textContent =
          "Featured item of the day \u2014 " + dayName;
        document.getElementById("featname").textContent = f.name;
        document.getElementById("featprice").textContent = f.price;
        document.getElementById("featchecked").textContent =
          "\u00b7 price checked " + f.checked;
        document.getElementById("featblurb").textContent = f.blurb;
        document.getElementById("featlink").href = f.link;
        var alt = document.getElementById("featalt");
        alt.href = f.alt;
        alt.textContent = f.altlabel;
        var chips = document.getElementById("featweek").children;
        for (var i = 0; i < chips.length; i++) {{
          chips[i].className = i === (day + 6) % 7 ? "on" : "";
        }}
      }})();
    </script>"""

def prose_page(crumb, title, lede, prose_html):
    return f"""<section class="page active">
        <div class="crumb">{crumb}</div>
        <h1 class="pagetitle">{title}</h1>
        <p class="lede">{lede}</p>
        <div style="height:16px"></div>
        <div class="prose">
{prose_html}
        </div>
      </section>"""

PRIVACY_PROSE = f"""<p>Last updated: December 14, 2026.</p>
<h2>Short version</h2>
<p>This site does not collect your personal information directly, and it does not sell or share anything for marketing.</p>
<h2>What this site collects</h2>
<p>One form on this site collects information you choose to give. The &ldquo;List your tournament&rdquo; form asks for tournament details and a contact email so the listing can be verified; it is sent to the directory&rsquo;s inbox, the contact email is never published, and it is never added to a mailing list. There are no accounts on this site.</p>
<h2>If you email us</h2>
<p>Contact is by email at <a href="mailto:{EMAIL}">{EMAIL}</a>. If you write to us, we receive only what you send, and we use it only to reply to you. We do not add your address to a mailing list and we do not share it.</p>
<h2>Hosting and analytics</h2>
<p>The site is hosted on Vercel. The hosting provider may keep standard server logs (pages visited, approximate location, browser type) to keep the site running and secure. The site runs Vercel&rsquo;s privacy-friendly analytics, which count page visits without cookies and without identifying you. It also runs Microsoft Clarity, which uses cookies to record anonymous, aggregated usage patterns (such as clicks, scrolling, and heatmaps) so we can see which pages are confusing and fix them; Clarity masks text you type and does not identify you by name.</p>
<h2>What we never do with your information</h2>
<p>We do not sell, rent or share personal information for marketing, and we do not run ads that track you across other sites.</p>
<h2>Children&rsquo;s privacy</h2>
<p>This site is written for parents and coaches. We do not knowingly collect information from children under 13, and no child should email us directly &mdash; a parent or guardian should write instead.</p>
<h2>Links to other sites</h2>
<p>This directory links to tournament hosts, retailers, and its sister site, Hoosier Diamond Directory (baseball). Those sites have their own privacy policies; this policy covers only Hoosier Softball Diamond Directory.</p>
<h2>Changes</h2>
<p>If this policy changes, the &ldquo;last updated&rdquo; date above changes with it. Questions: <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""

DISCLOSURE_PROSE = f"""<p>Last updated: November 30, 2026.</p>
<h2>The plain version first</h2>
<p>Some links on this site may earn the site a small commission if you buy through them. It never costs you extra, and it never changes what we recommend. As an Amazon Associate, Hoosier Softball Diamond Directory earns from qualifying purchases.</p>
<h2>How it works</h2>
<p>Some of the product links on the gear pages &mdash; bats, gloves, helmets &mdash; are affiliate links. If you click one and buy, the retailer pays this site a small commission at no extra cost to you. The price you pay is the same either way. Picks are chosen first, for fit and value; the link is added second. A link never makes a bad bat a good pick.</p>
<h2>Current status &mdash; read this before you click</h2>
<p>As of November 30, 2026, this site uses the same affiliate accounts as our sister site, Hoosier Diamond Directory (baseball) — one Amazon Associates account, one CJ account, one Impact account, one Awin account — so purchases and commissions pool together under the same accounts. Product links on the gear pages that point to Amazon carry the shared Amazon tracking tag (hoosierdiamon-20), and if you buy through one, Amazon pays a small commission at no extra cost to you. Dick&rsquo;s Sporting Goods via the shared CJ account is still to come &mdash; applied on November 27, 2026 and awaiting Dick&rsquo;s manual review, so Dick&rsquo;s links are plain shop links for now and earn nothing. Rawlings (CJ) is also pending on the same shared account. RVShare (CJ) was approved on December 6, 2026, and the hotels page links to Indiana RV rentals through it; Priceline was declined on December 8, 2026, and Booking.com was declined on December 4, 2026, so there are no Priceline or Booking.com links on this site. Hotel links on the hotels page are tracked links from the Expedia Group Travel Creator Program (approved November 30, 2026), and the page also links to Vrbo stay searches through the same program; if you book through one, Expedia pays a small commission at no extra cost to you. Campground links to Campspot run through the shared Awin account (Campspot joined December 18, 2026); if you book a site through one, Campspot pays a small commission at no extra cost to you. JustBats (Refersion) was denied on November 30, 2026, so there are no JustBats links on this site. This page will be updated when any of that changes.</p>
<h2>Featured listings and sponsorships</h2>
<p>No tournament, facility or business currently pays for a featured spot on this site. If one ever does, it will be labeled as featured or sponsored on the listing itself &mdash; a paid spot never reads as an earned recommendation.</p>
<h2>Questions</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""

FIRST_SEASON_PROSE = """<h2>Rec or travel?</h2>
<p>Most Indiana girls start in a rec league &mdash; Little League Softball, Babe Ruth Softball, or a town park league &mdash; and play one or two seasons there before anyone says the word &ldquo;travel.&rdquo; Rec is the right call for a first season: one or two practices a week, games close to home, every kid plays. Travel ball (usually called travel fastpitch) means weekend tournaments, a bigger time commitment, and tryouts. If your daughter is under 10 and still deciding whether she likes the game, rec is the answer. Travel can wait. If you need one near you, the <a href="rec-leagues.html">rec league finder</a> lists 85 verified Indiana youth softball rec leagues by county, with a registration link for each.</p>
<h2>What the age groups mean</h2>
<p>Fastpitch age groups are 8U, 10U, 12U, 14U, 16U and 18U, by the player&rsquo;s age on a cutoff date (usually January 1 or September 1, depending on the sanctioning body &mdash; check the tournament, not the rumor). 8U is coach pitch in most leagues; 10U is the first real kid-pitch division, with a 35-foot pitching distance; 12U moves to 40 feet; 14U and up play 43 feet with a 12-inch ball.</p>
<h2>What she actually needs</h2>
<ul>
<li><strong>Bat:</strong> fastpitch bats are drop -10 to -13 and lighter than baseball bats. For a first season, a -11 or -12 in the right length beats an expensive -10 she can&rsquo;t swing.</li>
<li><strong>Glove:</strong> 11 to 12 inches for most 8U&ndash;12U players; 12 to 12.5 for 14U. A fielder&rsquo;s glove, not a first-base mitt, unless she catches or plays first. See the <a href="best-glove.html">best fastpitch glove guide</a> for picks by age and position, and the <a href="glove-sizing.html">glove sizing guide</a> for the size chart by age before you buy.</li>
<li><strong>Helmet:</strong> a batting helmet with a faceguard &mdash; required in youth fastpitch. Most leagues require the faceguard; buy the helmet with it attached. Picks by age are in our <a href="best-helmets.html">best fastpitch helmets guide</a>.</li>
<li><strong>Cleats:</strong> molded plastic cleats for 8U&ndash;12U. Metal cleats are not allowed until 14U in most sanctioning bodies.</li>
<li><strong>Bag and pants:</strong> any bat bag that fits her gear; sliding shorts under the pants are worth it from day one.</li>
</ul>
<p>What not to buy yet: a $300+ composite bat, a catcher&rsquo;s set (the team usually provides one), or a second glove. A first-season player outgrows gear faster than she wears it out.</p>
<h2>Evaluations and tryouts</h2>
<p>Rec leagues hold evaluations, not cuts &mdash; they exist to balance teams. Travel teams hold tryouts and do cut. If a travel coach pressures you to commit the same night as a tryout, that is a data point about the team, not about your daughter.</p>
<h2>Pitching and catching</h2>
<p>Fastpitch pitching is an underhand windmill motion, and it is a skill that takes years &mdash; most 10U pitchers are still learning it. If she wants to pitch, a weekly lesson with a real pitching coach beats a bucket of balls in the backyard. If she catches, the team provides the gear; her job is learning to block, frame, and throw down to second.</p>
<h2>What a season costs</h2>
<p>Rec ball is usually a registration fee plus gear. Travel ball adds team fees, tournament entries, hotels, and gas &mdash; the honest move is to ask any travel team for its all-in number for the season before you commit, in writing. If a team won&rsquo;t give you one, keep looking.</p>
<div class="callout"><strong>The one rule that matters</strong>She is 8, 10, or 12. The season is a success if she wants to play again next year. Everything else &mdash; the bat, the team, the record &mdash; is a distant second.</div>"""

PACKING_PROSE = """<p>Checked December 3, 2026. A travel tournament weekend in Indiana means three or four games in two days, a hotel or a long drive, and weather that changes between the first pitch and the last. This is the list that keeps a family from driving home for a forgotten glove &mdash; print it, or run through it the night before.</p>
<h2>The gear bag</h2>
<ul>
<li><strong>Bat:</strong> her game bat, sized right &mdash; and a backup if she has one. If you are still deciding, the <a href="best-bat.html">best fastpitch bats</a> page has the picks by age, and the <a href="bat-sizing.html">bat sizing guide</a> walks through length and drop.</li>
<li><strong>Glove:</strong> her fielder&rsquo;s glove, broken in. A second glove only if she plays first or catches. The <a href="best-glove.html">best fastpitch glove guide</a> and the <a href="glove-sizing.html">glove sizing guide</a> cover size by age and position.</li>
<li><strong>Helmet with faceguard:</strong> required in youth fastpitch &mdash; check the faceguard is attached and the screws are tight before you leave. Replacing one? See the <a href="best-helmets.html">best fastpitch helmets</a> guide.</li>
<li><strong>Cleats:</strong> molded plastic for 8U&ndash;12U; metal only from 14U, where the sanctioning body allows it. Pack a second pair of socks.</li>
<li><strong>Batting gloves:</strong> one pair in the bag, one spare in the car. They wear out mid-tournament more often than anyone expects. The <a href="best-batting-gloves.html">best batting gloves</a> guide has picks by age and how to size them.</li>
<li><strong>Catcher&rsquo;s gear:</strong> only if she catches and the team doesn&rsquo;t provide it &mdash; ask the coach first; most teams supply the set.</li>
<li><strong>Practice softballs:</strong> two or three for warmups. Game balls are provided by the tournament. Stocking the bucket? See <a href="best-practice-softballs.html">best practice softballs</a> by job &mdash; dozens, game-spec, and machine balls.</li>
<li><strong>Bat bag:</strong> one that actually fits the bat, glove, helmet, and cleats &mdash; if the helmet rides on the outside, it gets rained on.</li>
</ul>
<h2>Uniform and extras</h2>
<ul>
<li><strong>Two jerseys and two pairs of pants</strong> if the team has them &mdash; Saturday&rsquo;s mud is Sunday&rsquo;s first game otherwise.</li>
<li><strong>Sliding shorts</strong> under the pants, from day one.</li>
<li><strong>Warmups and a hoodie:</strong> Indiana mornings in March and October are cold even when the afternoon is warm.</li>
<li><strong>A second pair of shoes</strong> for between games &mdash; cleats off, feet dry.</li>
<li><strong>Hair ties, a visor or cap, and sunscreen.</strong> Sunglasses if she wears them on the field.</li>
</ul>
<h2>Food, water, and the cooler</h2>
<ul>
<li><strong>Water and a refillable bottle:</strong> a full case of water for a two-day weekend, more in July. Most complexes have fountains, but lines are long between games.</li>
<li><strong>Snacks that travel:</strong> fruit, sandwiches, granola bars, crackers. Skip the concession stand as a meal plan &mdash; it is slow, expensive, and closed between games at some fields.</li>
<li><strong>A small cooler with ice:</strong> keeps the water cold and the sandwiches safe in a hot car.</li>
<li><strong>Cash and a card:</strong> many Indiana tournaments charge a weekend gate pass, and some concessions are cash-only.</li>
</ul>
<h2>Weather and the fields</h2>
<ul>
<li><strong>Rain gear:</strong> a poncho and a big trash bag for the bat bag. Tournaments play through light rain and delay for lightning &mdash; check the forecast the night before and the tournament&rsquo;s rain-out policy.</li>
<li><strong>A pop-up canopy or a folding chair:</strong> shade is scarce at most Indiana complexes. If you bring a canopy, check the complex rules first &mdash; some fields restrict them behind the fences.</li>
<li><strong>Towels:</strong> one for the gear, one for the player. Wet gloves and wet seats are the same problem.</li>
</ul>
<h2>Packing for an RV tournament weekend</h2>
<ul>
<li><strong>Hookups and power:</strong> an RV site is not a hotel room &mdash; confirm the campground&rsquo;s hookups (electric, water, sewer) before you leave, and pack the hoses and adapters the rig needs.</li>
<li><strong>Kitchen and food:</strong> the RV&rsquo;s fridge and stove are the whole point &mdash; stock them before the first game, since most complexes don&rsquo;t allow overnight parking at the fields and you&rsquo;ll be cooking at the campground.</li>
<li><strong>Laundry and towels:</strong> one rig sleeps the whole crew, so pack extra towels and a small laundry bag &mdash; Saturday&rsquo;s mud doesn&rsquo;t stay on the field.</li>
<li><strong>Chairs and a canopy at the site:</strong> the same folding chairs and canopy from the fields list, plus a camp mat for the rig&rsquo;s door.</li>
</ul>
<p>Our <a href="article-rv-tournament-weekend.html">RV tournament weekend guide</a> walks through how it works and what it costs (Indiana rentals average $171 a night), and the <a href="hotels.html">hotels page</a> has the RV rental link.</p>
<h2>Playing indoors this winter? Pack for a building, not a ballpark</h2>
<p>Updated December 17, 2026, ahead of the December 18&ndash;20 indoor weekend &mdash; four Indiana events in Lebanon, Noblesville, Lafayette, and Fort Wayne, all entry-closed. Indoor ball changes the bag in five ways:</p>
<ul>
<li><strong>Turf shoes, not cleats:</strong> most Indiana fieldhouses bar metal and many bar molded cleats on the turf &mdash; pack turf shoes or clean trainers, and check your facility&rsquo;s rule before you leave.</li>
<li><strong>Layers you can shed:</strong> fieldhouses run warm on the turf and cold in the stands. A hoodie over the uniform beats a heavy coat she has to play in.</li>
<li><strong>Leave the canopy and cooler plan at home:</strong> seating is bleachers, shade is not a problem, and many buildings limit outside food &mdash; bring water and small snacks, and plan on the concession stand between games.</li>
<li><strong>A change of socks and a small towel:</strong> indoor turf dust and sweat, not mud &mdash; same fix, different reason.</li>
<li><strong>Gate money and a charged phone:</strong> indoor weekends still charge gate passes, and brackets move fast when games run on a clock.</li>
</ul>
<div class="callout"><strong>Your next steps this weekend</strong>See who is playing where on <a href="this-weekend.html">This Weekend in Indiana Softball</a>, run the full <a href="article-indiana-winter-indoor-tournaments.html">indoor-weekend checklist</a> before you zip the bag, and if you are staying over, the <a href="hotels.html">hotels page</a> has where to stay near each fieldhouse.</div>
<h2>Paperwork and the night before</h2>
<ul>
<li><strong>Hotel confirmation and field address:</strong> if it is an away weekend, the <a href="hotels.html">hotels page</a> has where to stay near the Indiana fields, and each event on the <a href="tournaments.html">tournaments page</a> links to its registration page with the facility.</li>
<li><strong>Team schedule and coach&rsquo;s number:</strong> game times move when rain hits &mdash; know how the team communicates.</li>
<li><strong>Medication, inhaler, or allergy gear:</strong> in the bag, not in the hotel room.</li>
<li><strong>Charge the phone:</strong> the schedule, the bracket, and the rain delay all live on it.</li>
</ul>
<div class="callout"><strong>The night-before rule</strong>Pack the bag the night before, then check it against this list in the morning. The thing you forgot is always the thing she needs in the first inning.</div>
<p>New to travel ball? Start with <a href="first-season.html">your daughter&rsquo;s first season</a> &mdash; rec vs travel, what the league provides, and what not to buy yet. Training through the winter? The <a href="cages.html">cages page</a> has the indoor facilities across Indiana.</p>"""

# --- build ------------------------------------------------------------------
PAGES = [
    {"id": "home", "url": "index.html", "label": "Home",
     "title": "Hoosier Softball Diamond Directory | Indiana Youth Softball Tournaments, Cages & Gear",
     "blurb": "Indiana youth softball in one place: 2027 tournaments, batting cages, bat and glove sizing guides, and gear picks for parents and coaches.",
     "keys": "home softball indiana fastpitch"},
    {"id": "tournaments", "url": "tournaments.html", "label": "Tournaments",
     "title": "Indiana Youth Softball Tournaments 2027 | Hoosier Softball Diamond Directory",
     "blurb": "2027 Indiana youth softball tournaments: Grand Park, USSSA and USA Softball events and more \u2014 fees, ages, and formats.",
     "keys": "tournaments"},
    {"id": "tournaments-adult", "url": "tournaments-adult.html", "label": "Adult Tournaments",
     "title": "Indiana Adult Softball Tournaments 2027 | Hoosier Softball Diamond Directory",
     "blurb": "2027 Indiana adult slowpitch tournaments: USSSA dates, senior nationals, and Conference events \u2014 fees, cities, and divisions.",
     "keys": "adult slowpitch senior men women coed tournaments"},
    {"id": "cages", "url": "cages.html", "label": "Cages Near Me",
     "title": "Batting Cages & Training Facilities for Fastpitch Near Me | Hoosier Softball Diamond Directory",
     "blurb": "Find a batting cage or training facility near you \u2014 Indianapolis, Fort Wayne, Evansville, South Bend and Goshen. Hours, prices, and what each one is good for.",
     "keys": "cages"},
    {"id": "best-bat", "url": "best-bat.html", "label": "Best Bats",
     "title": "Best Fastpitch Softball Bat (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best fastpitch softball bats by age: drop -10 and -11 picks, prices, and which bats to skip.",
     "keys": "best bat fastpitch"},
    {"id": "best-bat-11u", "url": "best-bat-11u.html", "label": "None",
     "title": "Best Fastpitch Bat for 11U (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best fastpitch bats for 11U players, ages 10\u201311: drop -11 and -10 picks, 29\u201331 inch sizing, and when to make the jump to drop -10.",
     "keys": "best bat 11u fastpitch bat 11 year old -11 -10"},
    {"id": "best-glove", "url": "best-glove.html", "label": "Best Gloves",
     "title": "Best Fastpitch Softball Glove (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best fastpitch softball gloves by age and position: Liberty Advanced, A2000, A1000, MVP Prime, Heart of the Hide, and a first glove under $50.",
     "keys": "best glove fastpitch softball glove sizing"},
    {"id": "best-catcher", "url": "best-catcher.html", "label": "Catcher's Gear",
     "title": "Best Fastpitch Catcher's Gear (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best fastpitch catcher's gear sets by age: Jen Schro, Mizuno Samurai, Rawlings Velo, and first sets under $200.",
     "keys": "catchers gear catcher's gear helmet chest protector leg guards"},
    {"id": "best-batting-gloves", "url": "best-batting-gloves.html", "label": "Batting Gloves",
     "title": "Best Fastpitch Batting Gloves (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best fastpitch batting gloves by age: Grow to Pro, Glyde, Ghost Ethos, CFX Pro, Finch, and Fundamental 2.0 \u2014 plus how to size them.",
     "keys": "batting gloves fastpitch batting gloves girls youth softball glove sizing"},
    {"id": "best-helmets", "url": "best-helmets.html", "label": "Best Helmets",
     "title": "Best Fastpitch Softball Helmet (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best fastpitch softball batting helmets with face guards by age: Easton ALPHA, Rawlings COOLFLO Highlighter, and Rawlings MACH Hi-Viz \u2014 plus how to size one.",
     "keys": "helmet fastpitch helmet batting helmet face mask face guard"},
    {"id": "best-practice-softballs", "url": "best-practice-softballs.html", "label": "Practice Softballs",
     "title": "Best Practice Softballs (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best practice softballs by job: bucket-filling dozens, game-spec Dream Seam, 11-inch for 10U, and machine balls \u2014 prices and picks for Indiana fastpitch teams.",
     "keys": "practice softballs fastpitch practice balls practice softball dozen"},
    {"id": "best-slowpitch-bats", "url": "best-slowpitch-bats.html", "label": "None",
     "title": "Best Slowpitch Softball Bats 2027 | Hoosier Softball Diamond Directory",
     "blurb": "The best slowpitch softball bats for Indiana adult leagues: USSSA and USA/ASA picks, endload vs balanced, and what each one costs \u2014 prices checked Dec 9, 2026.",
     "keys": "best slowpitch bat slowpitch bats adult softball USSSA USA ASA endload"},
    {"id": "bat-sizing", "url": "bat-sizing.html", "label": "Bat Sizing",
     "title": "Fastpitch Bat Sizing Guide: Length, Drop & Weight by Age | Hoosier Softball Diamond Directory",
     "blurb": "Size a fastpitch bat by age and height, understand drop weight, and pick the right length the first time.",
     "keys": "bat sizing"},
    {"id": "bat-size-calculator", "url": "bat-size-calculator.html", "label": "None",
     "title": "Fastpitch Bat Size Calculator: What Size Bat Does She Need? | Hoosier Softball Diamond Directory",
     "blurb": "Answer three questions — age, height, league — and get the right fastpitch bat length, drop weight, and stamp, plus the guide that matches her age.",
     "keys": "bat size calculator what size bat fastpitch bat calculator"},
    {"id": "tournament-cost-calculator", "url": "tournament-cost-calculator.html", "label": "None",
     "title": "Tournament Weekend Cost Calculator: What Does a Softball Weekend Really Cost? | Hoosier Softball Diamond Directory",
     "blurb": "Add up a tournament weekend before you book it — real entry fees from our tournament lists, plus your hotel, driving, and food.",
     "keys": "tournament cost calculator weekend cost how much tournament hotel cost"},
    {"id": "league-age-calculator", "url": "league-age-calculator.html", "label": "None",
     "title": "League Age Calculator: What Division Is My Daughter in 2027? | Hoosier Softball Diamond Directory",
     "blurb": "One birthdate gives you her league age and division for the 2027 season — USSSA and USA Softball both use her age on August 31, 2026.",
     "keys": "league age calculator what division age group 8U 10U 12U 14U 16U 18U age cutoff"},
    {"id": "glove-sizing", "url": "glove-sizing.html", "label": "Glove Sizing",
     "title": "Fastpitch Glove Sizing Guide: Size by Age & Position | Hoosier Softball Diamond Directory",
     "blurb": "Size a fastpitch glove by age and position, learn how gloves are measured, and pick youth vs adult patterns \u2014 with the gloves that fit each size.",
     "keys": "glove sizing fastpitch glove size by age position"},
    {"id": "hotels", "url": "hotels.html", "label": "Hotels",
     "title": "Hotels for Indiana Softball Tournaments | Hoosier Softball Diamond Directory",
     "blurb": "Where to stay for an Indiana softball tournament weekend \u2014 mid-range hotels near the fields in Indianapolis, Fort Wayne, Evansville, South Bend, and Columbus.",
     "keys": "hotels stay sleep where to stay"},
    {"id": "festivals", "url": "festivals.html", "label": "None",
     "title": "Indiana Softball Tournaments & Town Festivals 2027 | Hoosier Softball Diamond Directory",
     "blurb": "Five 2027 weekends where an Indiana youth softball tournament and a town festival land in the same place \u2014 Seymour, South Bend, Noblesville, Kokomo, and Northwest Indiana.",
     "keys": "festivals town festivals county fair"},
    {"id": "exposure", "url": "exposure.html", "label": "None",
     "title": "College Exposure & Showcase Softball Events in Indiana (2027) | Hoosier Softball Diamond Directory",
     "blurb": "The Indiana events college coaches actually attend \u2014 AFCS, PGF Top 50 at Notre Dame, USSSA Nationals in Evansville \u2014 plus winter college prospect camps.",
     "keys": "exposure showcase college recruiting AFCS PGF Top 50 camps"},
    {"id": "sanctions", "url": "sanctions.html", "label": "None",
     "title": "USSSA vs USA Softball vs NSA vs PGF vs Alliance: Softball Sanctioning Guide | Hoosier Softball Diamond Directory",
     "blurb": "What USSSA, USA Softball, NSA, PGF, and Alliance actually are, which bat stamp each one needs, and the questions to ask your daughter\u2019s coach.",
     "keys": "sanctions USSSA USA Softball NSA PGF Alliance bat stamp rules"},
    {"id": "rec-leagues", "url": "rec-leagues.html", "label": "None",
     "title": "Indiana Youth Softball Rec Leagues: Find One Near You | Hoosier Softball Diamond Directory",
     "blurb": "Indiana youth softball rec leagues by county, with registration links for first-season families.",
     "keys": "rec leagues little league softball near me sign up register"},
    {"id": "tryouts", "url": "tryouts.html", "label": "None",
     "title": "Indiana Fastpitch Softball Tryouts & Open Roster Spots | Hoosier Softball Diamond Directory",
     "blurb": "Indiana fastpitch softball tryouts and open roster spots, verified on the team's own page, plus programs to watch for the next tryout cycle.",
     "keys": "tryouts open roster spots travel team tryout"},
    {"id": "travel-teams", "url": "travel-teams.html", "label": "None",
     "title": "West Central Indiana Travel Softball Teams | Hoosier Softball Diamond Directory",
     "blurb": "Travel fastpitch softball teams in west-central Indiana by county \u2014 Clay, Clinton, Fountain, Montgomery, Parke, Putnam, Tippecanoe, Vermillion, Boone, Hendricks \u2014 with ages, home fields, coaches, and team links.",
     "keys": "travel teams travel softball teams near me west central indiana teams list"},
    {"id": "this-weekend", "url": "this-weekend.html", "label": "None",
     "title": "This Weekend in Indiana Softball | Hoosier Softball Diamond Directory",
     "blurb": "The Indiana softball tournaments playing this weekend \u2014 dates, cities, fees, registration links.",
     "keys": "this weekend indiana softball tournaments this weekend weekend tournaments december"},
    {"id": "list-tournament", "url": "list-tournament.html", "label": "None",
     "title": "List Your Tournament | Hoosier Softball Diamond Directory",
     "blurb": "List your Indiana youth fastpitch or adult slowpitch tournament on the directory — free, verified within 48 hours.",
     "keys": "list tournament submit tournament add tournament indiana softball event listing"},
    {"id": "packing-list", "url": "packing-list.html", "label": "None",
     "title": "Tournament Packing List: What to Pack for an Indiana Fastpitch Weekend | Hoosier Softball Diamond Directory",
     "blurb": "The full tournament-weekend packing list for Indiana fastpitch families: gear bag, uniform, cooler, weather, and the night-before check.",
     "keys": "packing list tournament checklist what to pack fastpitch weekend bag"},
    {"id": "first-season", "url": "first-season.html", "label": "First Season",
     "title": "Your Daughter's First Season: A Parent's Guide to Fastpitch | Hoosier Softball Diamond Directory",
     "blurb": "Rec vs travel, evaluations, and what she actually needs \u2014 a parent's guide to a first fastpitch season.",
     "keys": "first season"},
    {"id": "privacy", "url": "privacy.html", "label": "None",
     "title": "Privacy Policy | Hoosier Softball Diamond Directory",
     "blurb": "What Hoosier Softball Diamond Directory collects (nothing, directly) and how to reach us.",
     "keys": "privacy"},
    {"id": "disclosure", "url": "disclosure.html", "label": "None",
     "title": "Affiliate Disclosure | Hoosier Softball Diamond Directory",
     "blurb": "How Hoosier Softball Diamond Directory earns from gear links \u2014 and what it does not earn yet.",
     "keys": "disclosure"},
    {"id": "articles", "url": "articles.html", "label": "Articles",
     "title": "Softball Articles: Indiana Fastpitch Gear, Tournaments & Tips | Hoosier Softball Diamond Directory",
     "blurb": "One article a week on Indiana youth fastpitch \u2014 bats, tournaments, training, and tournament travel.",
     "keys": "articles blog news"},
    {"id": "article-bats-2027", "url": "article-2027-fastpitch-bats.html", "label": "None",
     "title": "The 2027 fastpitch bats Indiana travel-ball parents are actually buying | Hoosier Softball Diamond Directory",
     "blurb": "Tryouts are done and the bat she swung last spring is either outgrown or dead. Here's what's actually selling for 2027, what it costs, and where the money is wasted.",
     "keys": "bats 2027 ghost advanced lxt kryo mantra cf"},
    {"id": "article-rv-tournament", "url": "article-rv-tournament-weekend.html", "label": "None",
     "title": "A Tournament Weekend in an RV Beats Two Hotel Rooms | Hoosier Softball Diamond Directory",
     "blurb": "One family, one RV, no hotel checkout on game day — how renting an RV for a softball tournament weekend works, what it costs, and why it beats two hotel rooms.",
     "keys": "rv rental tournament weekend rvshare camper campground"},
    {"id": "article-winter-cages", "url": "article-winter-cages-training.html", "label": "None",
     "title": "Winter training in Indiana: where to hit, what it costs, and how to pick a cage | Hoosier Softball Diamond Directory",
     "blurb": "The season's over, the garage is freezing, and her swing is going to rust by March if nothing happens. Here's where Indiana fastpitch families actually train all winter — the cages, the prices, and the setup that works.",
     "keys": "winter training cages batting cages indoor hitting lessons"},
    {"id": "article-winter-indoor", "url": "article-indiana-winter-indoor-tournaments.html", "label": "None",
     "title": "Indiana's Indoor Tournament Season: The January Weekends Worth Entering | Hoosier Softball Diamond Directory",
     "blurb": "Twenty January indoor events across five Indiana cities, entry fees checked December 14 \u2014 which weekends fit which teams, and why the good brackets fill before Christmas.",
     "keys": "indoor tournaments january winter fastpitch fort wayne plex noblesville lebanon columbus lafayette"},
    {"id": "article-glove-break-in", "url": "article-breaking-in-fastpitch-glove.html", "label": "None",
     "title": "How to Size and Break In a Fastpitch Glove Before Spring | Hoosier Softball Diamond Directory",
     "blurb": "A stiff new glove under the tree is only half the gift. Size it by age and position, then break it in over the winter so it closes on a January ground ball \u2014 prices checked December 21.",
     "keys": "glove break in how to break in fastpitch glove sizing christmas glove"},
    {"id": "article-turf-shoes-cleats", "url": "article-turf-shoes-vs-cleats.html", "label": "None",
     "title": "Turf Shoes or Cleats for Fastpitch? January Indoor Ball and When Metal Is Legal | Hoosier Softball Diamond Directory",
     "blurb": "Turf shoes, molded cleats, or metal \u2014 what she actually needs for January indoor tournaments in Indiana, what USSSA and USA Softball allow by age, and what the right pairs cost, checked December 28.",
     "keys": "turf shoes vs cleats fastpitch cleats metal cleats age molded cleats indoor softball shoes"},
    {"id": "contact", "url": "contact.html", "label": "None",
     "title": "Contact | Hoosier Softball Diamond Directory",
     "blurb": "How to reach the Hoosier Softball Diamond Directory — corrections, missing tournaments, gear questions.",
     "keys": "contact email"},
]

# --- articles: one a week, human-voiced, tied to the directory + affiliates --
# Rotation for the weekly run: gear/bats, tournaments, winter cages/training,
# tournament travel/hotels, sizing/how-to, then fresh angles. Never repeat a
# published topic within 8 weeks. Voice: a parent who knows Indiana fastpitch
# — concrete prices, real places, no AI tells.
ARTICLES = [
    dict(slug="article-2027-fastpitch-bats.html",
         title="The 2027 fastpitch bats Indiana travel-ball parents are actually buying",
         date="November 30, 2026",
         blurb="Tryouts are done and the bat she swung last spring is either outgrown or dead. Here's what's actually selling for 2027, what it costs, and where the money is wasted.",
         body="""<p>It's the last weekend of November. Tryouts are over, the winter schedule is out, and every travel-ball parent in Indiana is doing the same math. The bat she swung last spring is either outgrown or dead, and Christmas is coming. So here's what's actually selling for 2027, what it costs, and where the money gets wasted.</p>
<p>The bat everyone asks about first is the 2027 Easton Ghost OG, $449.99. Easton brought back the original Ghost recipe — Double Barrel, Sonic Comp, the sound that made the Ghost the Ghost. If your daughter is 14U and hits for power, this is the bat she wants, and there's nothing wrong with that. But $450 is $450, and most families don't need to spend it. <a href="https://www.dickssportinggoods.com/p/easton-ghost-og-fastpitch-bat-2027-11-26easwsofttwllu8qcemy/26easwsofttwllu8qcemy" target="_blank" rel="noopener">Ghost OG at Dick's &rarr;</a></p>
<p>The buy most families should actually make is the 2026 Ghost Advanced. Same Ghost pop, third-generation Double Barrel 3, and it was $399.98 on sale when we checked November 30 — list is $499.99, and several retailers were back to $449.99 when we re-checked December 15, so check the link before you count on the sale price. It's the default pick for serious travel players at 12U and 14U, and it's the bat we'd hand a kid who needs one bat for the whole year. <a href="https://www.amazon.com/dp/B0CS12QSXZ?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Ghost Advanced on Amazon &rarr;</a></p>
<p>For 10U and 12U, or any hitter who needs something lighter and more forgiving, the Louisville Slugger LXT at $399.99 is the safest pick in the whole lineup — balanced, fast through the zone, and it fits more kids than any other bat on this list. The DeMarini CF, also $399.99, is the most consistent-feeling bat year after year, and here's the trick nobody tells you: the 2025 CF is a closeout at about $125 in some shops right now. Same feel, a third of the price. <a href="https://www.dickssportinggoods.com/p/louisville-slugger-lxt-fastpitch-bat-2027-11-26louwsoft9izb1i6fsfu/26louwsoft9izb1i6fsfu" target="_blank" rel="noopener">LXT at Dick's &rarr;</a> <a href="https://www.amazon.com/dp/B0FJJNQK5Z?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">CF on Amazon &rarr;</a></p>
<p>The value pick is the Rawlings Mantra. List is $399.99, but street prices are running $180 to $230, which puts flagship feel in reach of families who aren't spending four hundred bucks on a bat. If your daughter is 10U or 12U and this is her first composite, start here. <a href="https://www.amazon.com/dp/B0FFNY3GFG?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Mantra on Amazon &rarr;</a></p>
<p>Slappers and contact hitters should look at the Louisville Slugger Kryo — $349.99 on sale, list $449.95 — and the -11 is its sweet spot for 10U and 12U. It's got the biggest sweet spot Louisville makes, and it forgives the mishits younger hitters still have. <a href="https://www.dickssportinggoods.com/p/louisville-slugger-kryo-fastpitch-bat-2026-11-25louwsoftkryfp112eti/25louwsoftkryfp112eti?recid=DS_PDP_YMAL_1" target="_blank" rel="noopener">Kryo at Dick's &rarr;</a></p>
<p>Two things before you buy. First, get the size right — a $450 bat in the wrong length is worse than a $200 bat that fits. Our <a href="bat-sizing.html">bat sizing guide</a> walks through it by age and height. Second, the -11 drop isn't approved for college play, which doesn't matter for a 12U kid but is worth knowing if you're buying for a high schooler. And if she's playing winter ball — the Plex in Fort Wayne has <a href="tournaments.html">USSSA events running all winter</a> — that's the place to find out whether the bat fits before spring. Full picks, prices, and drops are on our <a href="best-bat.html">best fastpitch bats</a> page.</p>"""),
    dict(slug="article-rv-tournament-weekend.html",
         title="A Tournament Weekend in an RV Beats Two Hotel Rooms",
         date="December 6, 2026",
         prices_date="December 6, 2026",
         blurb="One family, one RV, no hotel checkout on game day — how renting an RV for a softball tournament weekend works, what it costs, and why it beats two hotel rooms.",
         body="""<p>Friday afternoon, a family picks up a rented RV, loads the bats and the cooler, and drives to the tournament town. Instead of checking into a hotel, they park at a campground a few minutes from the fields — and the RV becomes the hotel, the kitchen, and the place everybody gathers between games. By Sunday, most families who try it once don't go back to hotel rooms.</p>
<p>The math is the first thing that sells it. RV rentals in Indiana average $171 a night on RVShare, with 400+ rentals listed (checked December 6, 2026) — Class A motorhomes average about $185 a night, Class B camper vans about $149. One rig sleeps the whole family, so there's no second room to book, and the fridge and stove mean you're not eating every meal out for two days. <a href="https://www.tkqlhce.com/click-101952818-15734916?url=https%3A%2F%2Frvshare.com%2Frv-rental%2Findiana" target="_blank" rel="noopener sponsored">Browse RV rentals in Indiana on RVShare &rarr;</a></p>
<p>The part that actually wins the weekend is between games. Shade instead of bleachers in the sun. A real bathroom instead of the porta-potty line. Lunch from your own fridge instead of the concession stand. The little ones nap while the older one's team waits for the next bracket game, and all the gear lives in the RV instead of getting hauled in and out of the car four times a day. A rain delay stops being miserable — you're dry, with a roof and a bathroom, watching the radar.</p>
<p>One honest note: you can't just park at the ballpark overnight. Most complexes don't allow overnight parking at the fields, so the move is a campground near the fields — most Indiana tournament towns have one within a few minutes' drive — and you drive in for games. Check the campground's hookups and the tournament's parking rules before you book. And if driving a big rig isn't your thing, plenty of RVShare owners will deliver the RV to your campground and pick it up after the weekend.</p>
<p>Book early for tournament weekends — the good rigs near Grand Park and the big USSSA weekends go first. If you're new to it, a smaller Class B or a travel trailer is the easiest first rental. The full list of where to stay is on our <a href="hotels.html">hotels page</a>, the <a href="tournaments.html">tournaments page</a> has the 2027 schedule, and the <a href="packing-list.html">packing list</a> covers what to bring. And if the RV life fits your family, it's the best tournament weekend upgrade there is — no 11 AM checkout on game day, ever.</p>"""),
    dict(slug="article-winter-cages-training.html",
         title="Winter training in Indiana: where to hit, what it costs, and how to pick a cage",
         date="December 7, 2026",
         prices_date="December 7, 2026",
         blurb="The season's over, the garage is freezing, and her swing is going to rust by March if nothing happens. Here's where Indiana fastpitch families actually train all winter — the cages, the prices, and the setup that works.",
         body="""<p>It's the first week of December. The season ended in October, the garage is freezing, and the bat she swung all summer is sitting in the bag. Here's the thing nobody tells a first-year travel parent: the swing she brings to March is the swing she keeps alive all winter. Three months off is a long time for a 12-year-old's muscle memory, and the families who treat winter like a season — not a break — are the ones whose daughters show up in spring already hitting.</p>
<p>The good news is Indiana is not short on places to hit. There are 32 indoor facilities on our <a href="cages.html">cages page</a>, from Grand Park's campus in Westfield to small walk-in tunnels in Jeffersonville, and they fall into three buckets: walk-in cages you pay for by the half hour, memberships that make sense if she goes twice a week or more, and lessons. Most families end up mixing two of the three — a membership or a standing lane rental for reps, plus a lesson now and then to fix what the reps are grooving wrong.</p>
<p>Around Indianapolis, the D-BATs in Zionsville and Avon are the default: climate-controlled machine lanes with real balls, pitching lanes, and team cages from $30 a half hour. If you want cheaper reps, Raker's Hitting and Pitching in Greenwood rents a lane for $20 an hour, and Samp's Hack Shack in Brownsburg runs memberships from $30. Down in Bloomington, Diamond Dynamics has cages from $15 a half hour and memberships from $50 a month — that's the cheapest unlimited-style setup in the Indy area if you're willing to drive south. Prices are what each facility lists on our <a href="cages.html">cages page</a>; call ahead, because winter hours and rates move.</p>
<p>Fort Wayne is the winter capital, and not just for cages. The Plex runs USSSA indoor tournaments all winter — the Confetti Classic January 2–3 ($575), the Big Chill January 8–10 ($680), and the Ice Breaker January 22–24 ($680) — so a Fort Wayne family can train and play without leaving town. For pure reps, Upper Deck on State Boulevard is the easiest first stop in the city: walk-in cages, open 8am to 10pm every day, no membership, no lesson, just swings. And World Baseball Academy's small-group training runs $225 for six weeks, which is the right shape for a kid who needs structure more than she needs another bucket of balls. All three are on the <a href="tournaments.html">tournaments page</a> and the <a href="cages.html">cages page</a>.</p>
<p>Elsewhere in the state, the numbers stay friendly. D-BAT Schererville rents a cage for $25 a half hour with a Gold membership at $48 a month; McKee's Baseball &amp; Softball Academy in Goshen is $40 an hour; Southern Indiana Batting Cages in Jeffersonville still runs tokens from $2, with lane rentals at $30 a half hour; Tier Ten Sports Campus in Spencer is $25 an hour with free cage use built into memberships. And don't sleep on the cheapest hitting in Indiana: a lot of high schools and rec departments open their fieldhouse cages in winter, often free to $10 a session. Ask your rec league director first — that lane is how a lot of families afford a whole winter of swings.</p>
<p>Lessons are the other half of the equation, and the honest math is this: one lesson a month plus cage reps beats weekly lessons with no reps. Private hitting instructors across Indiana typically run $30 to $60 a half hour — Batting Champs in Crown Point lists lessons at $50 a half hour — and a good instructor's real job in winter is to give her one thing to work on, then send her to the cages to work on it. Before you spend a dollar on winter training, get the bat size right: a winter of reps with a bat that's too long grooves a slow swing. Our <a href="bat-sizing.html">bat sizing guide</a> walks through it by age and height, and the <a href="best-bat.html">best fastpitch bats</a> page has the picks if she's outgrown last year's. Buying new for 2027? Start with <a href="article-2027-fastpitch-bats.html">the 2027 bats Indiana parents are actually buying</a>.</p>
<p>And if the house has a garage or a basement, the home setup is the cheapest winter training there is. A Tanner Tee at $99.99 and a SKLZ Quickster 7&prime; &times; 7&prime; net at $169.99 turn a driveway into a cage, and a 12-pack of JUGS Lite-Flite softballs for about $55 means she can hit without leaving the house on the nights you can't get to a facility. <a href="https://www.amazon.com/dp/B00D3PNZB0?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">Tanner Tee on Amazon &rarr;</a> <a href="https://www.amazon.com/dp/B0047YQ2JS?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">SKLZ net on Amazon &rarr;</a> <a href="https://www.amazon.com/dp/B001CF4YE0?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">JUGS softballs on Amazon &rarr;</a></p>
<p>The plan that actually works is boring: pick one facility, book a standing slot on the same night every week, and protect it like a practice. Two half-hour sessions a week from now to March is roughly two dozen sessions — that's the difference between a kid who remembers how to hit and a kid who has to relearn it in April. The full list of facilities, prices, and hours is on our <a href="cages.html">cages page</a>, and the winter tournament dates are on the <a href="tournaments.html">tournaments page</a>. Pick the place, pick the night, and start this week.</p>"""),
    dict(slug="article-indiana-winter-indoor-tournaments.html",
         title="Indiana's indoor tournament season is here: the January weekends worth entering",
         date="December 14, 2026",
         prices_date="December 14, 2026",
         blurb="Twenty January indoor events across five Indiana cities, entry fees checked December 14 \u2014 which weekends fit which teams, and why the good brackets fill before Christmas.",
         body="""<p>It's mid-December, the fields are frozen, and most parents think softball is done until March. It isn't. Indiana's indoor season starts January 1, and there are 20 January events on our <a href="tournaments.html">tournaments page</a> across five cities \u2014 Fort Wayne, Noblesville, Lebanon, Lafayette, and Columbus. By weekend that is four events Jan 1\u20133, four Jan 8\u201310, five Jan 15\u201317, four Jan 22\u201324, and three Jan 29\u201331. The catch is timing: the weekends worth entering fill before Christmas, not after it. If your daughter's team is even thinking about playing in January, this is the week to decide.</p>
<p>Fort Wayne is the center of it, like it is all winter. The Plex runs the Confetti Classic January 2\u20133 for 10U through 18U at $575 a team, then the Big Chill January 8\u201310 at $680, and the Ice Breaker Invitational January 22\u201324 for 12U through 18U. Those are USSSA qualifiers with real brackets, not glorified scrimmages, and they're the weekends the stronger northern Indiana and Ohio teams circle. If her team wants to find out where it stands before spring, Fort Wayne in January will tell them honestly.</p>
<p>Closer to Indianapolis, the choice is Noblesville or Lebanon, and they're different products. Finch Creek Fieldhouse in Noblesville opens the year with the 8th Annual Holiday Classic January 1\u20133, 8U through high school, $340 to $590 depending on division, then Battle at the Creek January 8\u201310 at $499 to $625. Lebanon's Farmers Bank Fieldhouse runs the C-only weekends \u2014 the Winter Championship January 8\u201310 is $445 to $499 \u2014 which is exactly where a newer travel team or a first-year 10U group belongs. Same indoor game, gentler bracket, and nobody's season gets wrecked by running into a national-level 12U team in pool play.</p>
<p>Two more January options are worth knowing about. Lafayette hosts the C Winter State event January 2\u20133 at $475, 8U through high school, and it's a 4x points weekend, which matters if her team chases USSSA points. And in Lebanon that same weekend, USFA's Ring in the Swing runs January 2\u20133 as a four-game guarantee \u2014 two pool games into a double-elimination bracket, 70-minute games, Saturday afternoon through Sunday noon \u2014 with a $300 team gate fee due at check-in. That Saturday-to-Sunday-noon shape is the friendliest schedule in indoor ball: no Friday night drive, no Sunday evening bracket, home for dinner.</p>
<p>Columbus is the warning label. Circle K Fieldhouse weekends are popular enough that the January 8\u201310 Winter Hitfest ($475, 10U\u201314U) is listed sold out, the January 15\u201317 Freeze Out joined it as sold out when we rechecked December 21, and the January 29 Winter Blast at the same fieldhouse is now listed sold out too (checked December 23). Three Columbus weekends gone before Christmas \u2014 and USFA's Ring in the Swing, January 2\u20133 in Lebanon, closed registration December 30. That's the pattern everywhere, just faster there: indoor fieldhouses hold a fraction of the teams an outdoor complex does, so a bracket that looks wide open in November is full by the time school lets out for Christmas. Entry fees and dates here were checked December 14, 2026 on the USSSA Indiana and USFA event pages; confirm on the registration link before you enter, because spots and fees both move.</p>
<p>How to pick: match the bracket to the team, not the trophy. A C-only Lebanon weekend for a developing team, a Plex qualifier for a team that wants a measuring stick, and one January weekend total for most 10U and 12U families \u2014 two is plenty, three is how kids burn out before April. Budget the whole weekend, not just the entry fee: our <a href="tournament-cost-calculator.html">tournament cost calculator</a> adds hotel, driving, and food to the entry fee, and the <a href="hotels.html">hotels page</a> has where to stay near each fieldhouse. Indoor ball also means turf shoes instead of cleats at most facilities and a bag packed for a building, not a ballpark \u2014 the <a href="packing-list.html">packing list</a> covers the difference.</p>
<h2>Save this: the indoor-weekend checklist</h2>
<p>Indoor ball is packed differently from a summer Saturday &mdash; no canopy, no cooler hauled to a fence, and the one item families forget is footwear. Screenshot this list the night before and check the bag against it in the morning:</p>
<ul>
<li><strong>Turf shoes or sneakers, not metal cleats</strong> &mdash; most fieldhouses require them on turf; confirm on the event page before you drive.</li>
<li><strong>Full uniform plus a spare pair of socks</strong> &mdash; indoor turf dust and a long day are hard on feet.</li>
<li><strong>Bat, glove, helmet with face guard, batting gloves</strong> &mdash; the same core four as outdoors, checked the night before.</li>
<li><strong>A layer she can shed</strong> &mdash; fieldhouses run cold in the stands and warm on the turf; a hoodie over the jersey solves both.</li>
<li><strong>Water bottle and between-game snacks</strong> &mdash; check the facility&rsquo;s outside-food rule first; some fieldhouses restrict it.</li>
<li><strong>Gate money or a card, plus the parking plan</strong> &mdash; indoor venues charge admission and lots fill fast between brackets.</li>
<li><strong>Schedule and bracket screenshotted offline</strong> &mdash; fieldhouse signal is unreliable exactly when game times move.</li>
<li><strong>Phone charger or power bank</strong> &mdash; the bracket, the team chat, and the drive home all live on that phone.</li>
<li><strong>Roster paperwork the event requires</strong> &mdash; birth certificate or roster card if the sanction asks for it, in the bag, not the car.</li>
</ul>
<div class="callout"><strong>The indoor rule</strong>Pack for a building, not a ballpark. If it is on this list and in the bag Friday night, Saturday morning is just driving.</div>
<p>And if January tournaments aren't in the plan, the winter still counts. Our <a href="article-winter-cages-training.html">winter cage training guide</a> and the <a href="cages.html">cages page</a> cover where to hit until March, and the full month-by-month slate \u2014 all 180 events \u2014 is on the <a href="tournament-calendar.html">2027 tournament calendar</a>. Either way, don't wait for spring to think about spring. The teams that play one good indoor weekend in January show up in April already knowing how to play together.</p>"""),
    dict(slug="article-breaking-in-fastpitch-glove.html",
         title="A new glove for Christmas? Size it right, then break it in before January ball",
         date="December 21, 2026",
         prices_date="December 21, 2026",
         blurb="A stiff new glove under the tree is only half the gift. Size it by age and position, then break it in over the winter so it closes on a January ground ball \u2014 prices checked December 21.",
         body="""<p>Four days from now, a lot of Indiana fastpitch players are going to tear the paper off a new glove. That is a great gift \u2014 and, if nobody touches it until the first January practice, a frustrating one. A stiff glove that will not close turns a routine ground ball into a story she tells all spring. The fix is not complicated, but it does take the one thing December actually gives you: time. Buy the right size this week, then spend the winter making it hers.</p>
<p>Size first, because no amount of break-in saves a glove that is too big. Our <a href="glove-sizing.html">glove sizing guide</a> lays it out by age and position, but the short version is this: most 8U and 10U players belong in an 11.5-inch youth glove, most 12U infielders in a 12-inch, and outfielders go longer \u2014 12.5 or 13 inches \u2014 for the reach. When she is between two sizes, go smaller. A glove she can squeeze shut beats a glove she has to fight, every single time, and "she will grow into it" is how a kid spends a season with balls popping out of a pocket she cannot close. Catchers and first basemen are the exception to all of this: they need mitts, not fielding gloves, and the <a href="best-catcher.html">catcher&rsquo;s gear guide</a> has those sets by age.</p>
<p>Three gloves cover most of the decisions, and we re-checked all three prices today, December 21. The default pick for a travel player is the Rawlings Liberty Advanced 12-inch at $229.99 at Dick&rsquo;s \u2014 full-grain leather, a pull-strap wrist she can snug down, and a quick break-in for a glove at that level. The value pick is the Wilson A1000 IF12, on sale for $139.87 (list $199.95) at SPC Sports when we checked; it is made in Wilson&rsquo;s A2000 factory, and at that price it is hard to argue with for a 12U or 14U infielder. And if her position and hand size are settled and this is the glove she will wear through high school, the Wilson A2000 fastpitch 12-inch is $329.95 at Wilson \u2014 real money, and the stiffest of the three out of the box, which is exactly why it should not be bought in March. <a href="https://www.dickssportinggoods.com/p/rawlings-12-liberty-advanced-color-sync-series-fastpitch-glove-26rawwbase0m3lhqjxbb0/26rawwbase0m3lhqjxbb0?color=White/Berry/Gold" target="_blank" rel="noopener">Liberty Advanced at Dick&rsquo;s &rarr;</a> <a href="https://spcsports.com/collections/wilson-baseball-fastpitch-softball-gloves/products/2025-wilson-a1000-12-if12-fastpitch-softball-glove-wbw10259112" target="_blank" rel="noopener">A1000 at SPC Sports &rarr;</a> <a href="https://www.amazon.com/dp/B0GNDB5K36?tag=hoosierdiamon-20" target="_blank" rel="noopener sponsored">A2000 on Amazon &rarr;</a></p>
<p>Here is the break-in that actually works, and it is boring on purpose. Play catch with it \u2014 real catch, with a real softball, ten or fifteen minutes at a time, several days a week. That is the whole secret. The pocket forms where the ball lands, the hinge forms where her hand squeezes, and by February the glove closes the way she closes it, not the way a factory in a hurry thought she might. A stiff pro-grade glove wants two to three weeks of that; a youth glove that comes mostly game-ready wants a few days. Either way, Christmas to the January indoor weekends on our <a href="tournaments.html">tournaments page</a> is enough time \u2014 if the glove comes out of the box on December 26 instead of staying in it.</p>
<p>Between sessions, store it with a ball in the pocket and the glove wrapped or banded shut around it, sitting on its side rather than flattened under the gear bag. That keeps the pocket deep and round instead of creased flat. If the leather feels dry, a light coat of glove conditioner, worked in thin, is fine \u2014 but go easy. Soaking a glove in oil makes it heavy and floppy, and the shortcuts you will see online \u2014 the oven, the microwave, driving over it, steaming it in a store machine again and again \u2014 trade a week of catch for leather that gives up early. A $230 glove should last seasons, not one spring.</p>
<p>Two fit checks before the first game. First, the wrist: snug enough that the glove does not wobble when she shakes her hand, loose enough that she can get it on and off without a wrestling match \u2014 most fastpitch gloves adjust with a pull strap or drawstring, so use it. Second, try the two-in-the-pinky grip, where her ring and pinky fingers share the pinky stall and her index finger moves over. Plenty of infielders and outfielders swear by the bigger pocket and stronger squeeze it gives; plenty hate it. Winter catch in the driveway or a lane at one of the facilities on our <a href="cages.html">cages page</a> is where she finds out, not the third inning of a bracket game.</p>
<p>And keep the old glove in the bag. Until the new one closes on a hard throw without her thinking about it, the old one is the game glove and the new one is the practice glove \u2014 that is not a demotion, it is how every college player you have ever watched did it. The full picks, with sizes by age and position, are on our <a href="best-glove.html">best fastpitch gloves</a> page, and if the bat is also on the Christmas list, start with the <a href="bat-sizing.html">bat sizing guide</a> before you spend anything. Get the size right, play catch all winter, and by the time Indiana fields thaw out, the glove will feel like she has owned it for years.</p>"""),
    dict(slug="article-turf-shoes-vs-cleats.html",
         title="Turf shoes or cleats? What she needs for January indoor ball \u2014 and when metal is actually legal",
         date="December 28, 2026",
         prices_date="December 28, 2026",
         blurb="Turf shoes, molded cleats, or metal \u2014 what she actually needs for January indoor tournaments in Indiana, what USSSA and USA Softball allow by age, and what the right pairs cost, checked December 28.",
         body="""<p>Indiana indoor ball starts this weekend &mdash; the Confetti Classic at the Plex in Fort Wayne opens January 2 &mdash; and the question landing in the parent groups right now is a footwear one: turf shoes or cleats? It is a better question than it sounds. The pair that is perfect on a dirt infield in June can be banned in a fieldhouse in January, and the metal spikes a 14U player is allowed to wear in one sanction can get her sent back to the dugout in another. Here is how to sort it out before you spend anything. The January weekends themselves are in our <a href="article-indiana-winter-indoor-tournaments.html">indoor tournament guide</a>.</p>
<p>There are really three soles, and they are built for three different surfaces. Molded cleats &mdash; rubber or TPU studs fixed to the sole &mdash; are the standard youth shoe: they bite into dirt and grass, they are legal at every age, and they are what most 8U through 12U players should own first. Turf shoes swap the studs for a flat sole covered in short rubber nubs; they grip artificial turf, cage floors, and hard ground without tearing any of it up, and they are far kinder on her feet over a long practice. Metal cleats bite hardest of all on dirt, which is exactly why the rules ration them by age and why turf facilities ban them outright.</p>
<p>The age rules first, because this is where families waste money. Under USSSA fastpitch rules, players 12U and younger cannot wear metal cleats or metal toe plates at all; rectangular metal cleats become legal at 13U and up. USA Softball draws the line one step later: no metal in 10U and 12U Junior Olympic fastpitch, legal from 14U. So a 13U player can be legal in metal on a USSSA weekend and illegal the next weekend at a USA Softball event &mdash; if she plays both, molded is the pair that never gets questioned. Our <a href="sanctions.html">sanctioning guide</a> breaks down the bodies themselves. And the facility always has the last word: Finch Creek Fieldhouse in Noblesville posts no metal cleats for its indoor events, and the indoor rules posted for USSSA weekends at the Plex in Fort Wayne have banned molded cleats too, not just metal. That is the whole case for turf shoes in January &mdash; they are the one sole nobody sends back. Read the event packet before you drive; it outranks every general rule, including this article.</p>
<p>So what should she actually own? If her team plays even one January indoor weekend or trains in cages all winter, the honest answer is two pairs: turf shoes for indoors, cages, and turf fields, and molded cleats for dirt in the spring. That sounds like an upsell until you price it against the alternative &mdash; one pair of cleats worn everywhere wears out faster, grips worse indoors, and still might be the wrong shoe at the fieldhouse door. If the budget only stretches to one pair and she is 12U or younger, buy molded cleats that fit now and check whether her January facility allows them; if it does not, a plain pair of court sneakers she already owns will get her through one indoor weekend better than banned cleats will. Older players who are legal in metal should still keep the turf or molded pair in the bag, because the first turf complex on the schedule will ask for it.</p>
<p>Three pairs cover most of the decisions, and we checked every price today, December 28. For older elementary and up, the Ringor Pro 2 Turf is $81 at RIP-IT right now, down from $95, built on a women&rsquo;s last with a toe guard where pitchers drag &mdash; sizes start at women&rsquo;s 5.5, which is a youth 3.5, and Ringor says to order a half size up from her usual athletic shoe. The same shoe as a molded TPU cleat is $76, down from $95, which makes the two-pair setup $157 before tax for a player big enough to fit them. Younger or smaller players are better served by the New Balance Youth Velo v5 molded cleat at $64.99 in youth sizes 3.5 to 7, and for a first-season 8U or 10U player still deciding whether she loves this, the DSG Speed Viper multi-sport cleat at Dick&rsquo;s is $44.99 and will survive softball, soccer, and the walk to the concession stand. <a href="https://www.ripit.com/collections/ringor-pro-collection/products/womens-ringor-pro-2-turf-softball-shoe" target="_blank" rel="noopener">Ringor Pro 2 Turf at RIP-IT &rarr;</a> <a href="https://www.ripit.com/products/womens-ringor-pro-2-tpu-softball-cleat" target="_blank" rel="noopener">Ringor Pro 2 TPU at RIP-IT &rarr;</a> <a href="https://www.sportsbasement.com/products/g-velo-v5" target="_blank" rel="noopener">New Balance Youth Velo v5 &rarr;</a> <a href="https://www.dickssportinggoods.com/p/dsg-kids-speed-viper-multi-sport-cleats-26qyfydsgmltsprtcclt/26qyfydsgmltsprtcclt" target="_blank" rel="noopener">DSG Speed Viper at Dick&rsquo;s &rarr;</a></p>
<p>Fit matters more than brand, and December is when families get it wrong by buying a size to grow into. She should try them on in the socks she plays in, with a thumb&rsquo;s width in front of her longest toe and no heel slip when she jogs and cuts &mdash; a shoe she slides inside is how blisters and rolled ankles happen. Pitchers should look hard at the toe: the drag foot eats a plain toe cap in a season, so a reinforced toe guard is not a luxury for them. And whatever you buy, get a few cage sessions in them before the first bracket game; the facilities on our <a href="cages.html">cages page</a> are where a new pair stops feeling new, not the third inning in Fort Wayne.</p>
<p>The short version to save: 12U and younger, molded cleats for dirt and turf shoes for January; 13U and 14U, metal only where her sanction and the facility both allow it, with the non-metal pair still in the bag; everybody, read the event packet, because the building decides. The full January slate is on the <a href="tournaments.html">tournaments page</a>, and the <a href="packing-list.html">packing list</a> has the rest of the indoor-weekend bag. Buy the right soles this week and footwear is one thing you will not be thinking about when the first pitch goes up indoors.</p>"""),
]

ARTICLE_NEXT = {
    "article-winter-cages-training.html": [
        ("cages.html", "Cages near you", "32 Indiana facilities, hours and prices."),
        ("tournaments.html", "2027 tournament calendar", "180 events to aim the winter work at."),
        ("best-bat.html", "Bat Finder", "Is the bat in her bag still the right one?"),
    ],
    "article-2027-fastpitch-bats.html": [
        ("best-bat.html", "Bat Finder", "Four questions, one of the six picks matched to her."),
        ("bat-sizing.html", "Bat sizing guide", "Length and drop before you spend."),
        ("tournaments.html", "2027 tournament calendar", "Where she will swing it this season."),
    ],
    "article-indiana-winter-indoor-tournaments.html": [
        ("tournament-calendar.html", "2027 tournament calendar", "All 180 Indiana events, month by month."),
        ("hotels.html", "Hotels near the fields", "Where to stay in the tournament towns."),
        ("cages.html", "Cages near you", "Keep hitting between January weekends."),
    ],
    "article-rv-tournament-weekend.html": [
        ("hotels.html", "Hotels &amp; RV stays", "Where to stay near the Indiana fields."),
        ("packing-list.html", "Tournament packing list", "The night-before checklist."),
        ("tournaments.html", "2027 tournament calendar", "Pick the weekends worth the drive."),
    ],
    "article-breaking-in-fastpitch-glove.html": [
        ("best-glove.html", "Best fastpitch gloves", "Six picks by age and position, prices checked."),
        ("glove-sizing.html", "Glove sizing guide", "Size by age and position before you buy."),
        ("cages.html", "Cages near you", "Winter lanes to break it in with real throws."),
    ],
    "article-turf-shoes-vs-cleats.html": [
        ("article-indiana-winter-indoor-tournaments.html", "January indoor tournaments", "The weekends these shoes are for, fees checked."),
        ("packing-list.html", "Tournament packing list", "The rest of the indoor-weekend bag."),
        ("cages.html", "Cages near you", "Break the new pair in before bracket play."),
    ],
}
ARTICLE_NEXT_DEFAULT = [
    ("tournaments.html", "2027 tournament calendar", "180 Indiana events, verified."),
    ("cages.html", "Cages near you", "32 indoor facilities across Indiana."),
    ("best-bat.html", "Bat Finder", "One bat matched to her division and budget."),
]

def article_body(a):
    pd = a.get("prices_date", a["date"])
    # Jan 2, 2027 (Eric, stays felt slimy): stay note sits BELOW the article
    # prose as an optional bottom section, never a first-screen CTA.
    bottom_callout = """<div class="callout"><strong>Staying overnight in January? (optional)</strong> The first weekend is Jan 1&ndash;3, 2027 &mdash; Noblesville, Lafayette, Fort Wayne, and Lebanon (Ring in the Swing, Jan 2&ndash;3, closed registration Dec 30). If you need a room, our <a href="hotels.html">hotels page</a> lists where to stay by tournament town, with date-matched searches for that weekend. Paid links: the hotel links on the hotels page are tracked Expedia Group links &mdash; if you book through one, Expedia pays the site a small commission at no extra cost to you (<a href="disclosure.html">Affiliate Disclosure</a>). Check your event&rsquo;s housing rules first &mdash; some tournaments are stay-to-play and require their approved hotels.</div>
        <nav class="nextstrip" aria-label="Your next step"><a class="nextcard primary" href="this-weekend.html"><img class="cardimg" src="photo-tournament-field-12u-768.webp" alt="A youth softball tournament field during a game" loading="lazy" /><span class="t">Playing Jan 1&ndash;3? &rarr;</span><span class="d">The four tournaments opening the year, with registration links.</span></a><a class="nextcard" href="hotels.html"><span class="t">Hotels near the fields &rarr;</span><span class="d">Where to stay by tournament town &mdash; check stay-to-play rules first.</span></a><a class="nextcard" href="cages.html"><img class="cardimg" src="photo-batter-contact-768.webp" alt="A fastpitch batter making contact at home plate" loading="lazy" /><span class="t">Cages near you &rarr;</span><span class="d">Keep hitting between January weekends.</span></a></nav>
        """ if a["slug"] == "article-indiana-winter-indoor-tournaments.html" else ""
    next_items = ARTICLE_NEXT.get(a["slug"], ARTICLE_NEXT_DEFAULT)
    return f"""<section class="page active">
        <div class="crumb"><a href="articles.html">Articles</a></div>
        <h1 class="pagetitle">{a["title"]}</h1>
        <p class="lede">{a["blurb"]}</p>
        <p class="meta">{a["date"]}</p>
        <div style="height:16px"></div>
        <div class="prose">
{a["body"]}
        </div>
        {bottom_callout}{next_block("Your next step", "Where Indiana fastpitch families go from here.", next_items)}
        <p class="affnote">Prices as seen {pd}; they change. Some links on this page may earn the site a small commission at no extra cost to you &mdash; see the <a href="disclosure.html">Affiliate Disclosure</a>. Dick&rsquo;s links are plain shop links for now while that application is pending.</p>
      </section>"""

def articles_index_body():
    items = ""
    for a in ARTICLES:
        items += f"""<article class="card">
          <h3><a href="{a["slug"]}">{a["title"]}</a></h3>
          <p class="meta">{a["date"]}</p>
          <p>{a["blurb"]}</p>
        </article>
"""
    return f"""<section class="page active">
        <div class="crumb">Articles</div>
        <h1 class="pagetitle">Softball articles</h1>
        <p class="lede">One article a week on Indiana youth fastpitch &mdash; bats, tournaments, training, and tournament travel. Written for parents, not marketers.</p>
        <div style="height:16px"></div>
{items}
      </section>"""

def main():
    # home (search registry covers all planned pages; tiles only render existing ones)
    home = home_body()
    page("index.html",
         PAGES[0]["title"], PAGES[0]["blurb"], home,
         extra_head="    <meta name=\"impact-site-verification\" value=\"fdbc05fa-84b8-4a88-9315-841aa4a264bb\" />\n")
    # append the home search script into index.html before </body>
    idx = os.path.join(OUT, "index.html")
    html = read(idx)
    html = html.replace("    </script>\n</body>", "    </script>" + home_script([p for p in PAGES if p["url"] in BUILT]) + "\n</body>", 1)
    with open(idx, "w", encoding="utf-8") as f:
        f.write(html)
    print("index search script added")

    # cages: body + data script from the baseball directory
    cages = cages_body() + "\n    <script>\n" + cages_script() + "\n    </script>"
    page("cages.html",
         "Batting Cages & Training Facilities for Fastpitch Near Me | Hoosier Softball Diamond Directory",
         "Find a batting cage or training facility near you \u2014 Indianapolis, Fort Wayne, Evansville, South Bend and Goshen. Hours, prices, and what each one is good for.",
         cages)

    page("privacy.html",
         "Privacy Policy | Hoosier Softball Diamond Directory",
         "What Hoosier Softball Diamond Directory collects (nothing, directly) and how to reach us.",
         prose_page("Site info", "Privacy Policy",
                    "Last updated: December 9, 2026. Short version: this site does not sell or share anything for marketing &mdash; the tournament form collects only what you choose to give.",
                    PRIVACY_PROSE))

    page("disclosure.html",
         "Affiliate Disclosure | Hoosier Softball Diamond Directory",
         "How Hoosier Softball Diamond Directory earns from gear links \u2014 and what it does not earn yet.",
         prose_page("Site info", "Affiliate Disclosure",
                    "The plain version first: some links on this site may earn the site a small commission if you buy through them. It never costs you extra, and it never changes what we recommend.",
                    DISCLOSURE_PROSE))

    page("first-season.html",
         "Your Daughter's First Season: A Parent's Guide to Fastpitch | Hoosier Softball Diamond Directory",
         "Rec vs travel, evaluations, and what she actually needs \u2014 a parent's guide to a first fastpitch season.",
         prose_page("Parents", "Your daughter's first season",
                    "Rec or travel, evaluations, and what the league provides \u2014 a parent's guide to a first fastpitch season.",
                    FIRST_SEASON_PROSE))

    page("contact.html",
         "Contact | Hoosier Softball Diamond Directory",
         "How to reach the Hoosier Softball Diamond Directory \u2014 corrections, missing tournaments, gear questions.",
         prose_page("Site info", "Contact",
                    "Email is the way to reach this site \u2014 corrections, a tournament we missed, a cage that closed, a gear question, or a broken link.",
                    f"""<p>This site is a small independent directory for Indiana youth fastpitch softball \u2014 tournaments, cages, gear guides, and straight answers. It is not a team, a league, or a store.</p>
<h2>Email</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>. Say which page you are writing about and what it should say, and it gets fixed and re-checked on the live page.</p>
<h2>What not to expect</h2>
<p>No phone number and no mailing address \u2014 email is the only contact. The site does not run tournaments, sell gear, or take bookings; it links to the people who do.</p>"""))

    # List-your-tournament page (Eric approved Dec 9, 2026): free listings,
    # verified against the organizer's own page within 48 hours. Form posts
    # to Web3Forms (free plan, 250 submissions/month, account
    # hoosierdiamonddirectory@gmail.com, form "List Your Tournament") ->
    # directory inbox. Swapped from FormSubmit Dec 10, 2026: FormSubmit
    # never sent its activation email, so submissions were held.
    page("list-tournament.html",
         "List Your Tournament | Hoosier Softball Diamond Directory",
         "List your Indiana youth fastpitch or adult slowpitch tournament on the directory — free, verified within 48 hours.",
         prose_page("Directory", "List Your Tournament",
                    "Run an Indiana softball tournament? List it here &mdash; free. Every submission is verified against the organizer&rsquo;s own page and answered within 48 hours.",
                    """<div id="listthanks" style="display:none;border:1px solid var(--line);border-radius:8px;padding:14px 16px;margin-bottom:16px;"><strong>Thanks &mdash; your tournament is in.</strong> We verify every submission against the organizer&rsquo;s own page and reply within 48 hours. Families coming to town can find optional stay ideas on our hotels page.</div>
<p>Listings are free, for youth fastpitch and adult slowpitch. Your contact email is only used to verify the listing &mdash; it is never published and never added to the monthly email list. See the <a href="privacy.html">Privacy Policy</a>.</p>
<p>Correcting a listing? Choose &ldquo;Correction to a listed tournament&rdquo; below, put the event name in, and say what should change.</p>
<p>Families coming to town can find optional stay ideas on our hotels page.</p>
<form action="https://api.web3forms.com/submit" method="POST">
<input type="hidden" name="access_key" value="85b0a548-2e27-4c4f-bcf2-4698eb891802">
<input type="hidden" name="subject" value="New tournament listing for the directory">
<input type="hidden" name="from_name" value="Softball Directory form">
<input type="hidden" name="redirect" value="https://hoosier-softball-diamond-directory.vercel.app/list-tournament.html?sent=1">
<input type="checkbox" name="botcheck" style="display:none">
<label style="display:block;font-weight:700;margin:14px 0 4px;">What are you sending?</label>
<select name="submission_type" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<option>New tournament</option>
<option>Correction to a listed tournament</option>
</select>
<label style="display:block;font-weight:700;margin:14px 0 4px;">Tournament name *</label>
<input type="text" name="tournament_name" required style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Organization / sanctioning body *</label>
<input type="text" name="organization" required placeholder="USSSA, USA Softball, NSA, PGF, Alliance, Little League, Independent&hellip;" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Dates *</label>
<input type="text" name="dates" required placeholder="June 12&ndash;14, 2027" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">City *</label>
<input type="text" name="city" required style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Facility / fields</label>
<input type="text" name="facility" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Age divisions *</label>
<input type="text" name="ages" required placeholder="10U, 12U, 14U" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Entry fee</label>
<input type="text" name="fee" placeholder="$450 per team" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Game guarantee</label>
<input type="text" name="guarantee" placeholder="4 games" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Registration link *</label>
<input type="url" name="registration_link" required placeholder="https://&hellip;" style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Your name *</label>
<input type="text" name="director_name" required style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Your email *</label>
<input type="email" name="email" required style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;min-height:40px;">
<label style="display:block;font-weight:700;margin:14px 0 4px;">Anything else</label>
<textarea name="notes" rows="4" placeholder="Hotel info, gate fee, divisions by day, or what should change on a listed event." style="width:100%;padding:10px 12px;border:1px solid var(--line);border-radius:8px;background:var(--bg);color:var(--ink);font:inherit;box-sizing:border-box;"></textarea>
<div style="height:16px"></div>
<button class="btn" type="submit">Send tournament</button>
</form>
<script>if (new URLSearchParams(location.search).get('sent') === '1') { document.getElementById('listthanks').style.display = 'block'; }</script>"""))

    # robots + sitemap + readme
    write_raw("robots.txt",
              f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    # IndexNow (free, Bing/Yandex/etc.) — key file must stay at site root.
    write_raw("ec74ea4eeeeaff8153388f5ccbcc403f.txt", "ec74ea4eeeeaff8153388f5ccbcc403f")
    # tournament + gear pages
    hub = tournament_body(
        TOURNAMENTS,
        "Indiana Youth Softball Tournaments 2027",
        "2027 Indiana youth softball tournaments: Grand Park, USSSA and USA Softball events, PGF and NSA showcases and more \u2014 fees, ages, and formats. Filter by age, region, or sanction \u2014 or search by town.",
        "<strong>January indoor deadlines are this week:</strong> three Columbus Circle K weekends are listed sold out and Lebanon Ring in the Swing (Jan 2\u20133) closes Dec 30 \u2014 our <a href=\"article-indiana-winter-indoor-tournaments.html\">January indoor guide</a> sorts the 20 January events by which teams they fit. Prefer a month-by-month view? See <a href=\"tournament-calendar.html\">Tournament Calendar 2027</a> \u2014 every event by month, month by month. 180 upcoming tournaments listed now \u2014 January 2027 to October 2027, Fort Wayne to Evansville. Playing this weekend? See <a href=\"this-weekend.html\">This Weekend in Indiana Softball</a>. Fees and dates change; confirm on the registration link before you enter. Packing for the weekend? See <a href=\"packing-list.html\">Tournament Packing List</a>. Adult slowpitch? See <a href=\"tournaments-adult.html\">Adult Tournaments 2027</a>. Planning a weekend around the ballpark? See <a href=\"festivals.html\">Tournaments &amp; Town Festivals 2027</a> \u2014 five weekends where a festival lands on a tournament. College-bound? See <a href=\"exposure.html\">Exposure &amp; Showcase Events in Indiana</a> \u2014 the AFCS, the PGF Top 50 at Notre Dame, and winter college camps. New to travel ball? See <a href=\"sanctions.html\">USSSA vs USA Softball vs NSA vs PGF vs Alliance</a>. Starting out? See <a href=\"rec-leagues.html\">Indiana Rec Softball Leagues</a> \u2014 85 verified leagues by county, with registration links. Looking for a team? See <a href=\"tryouts.html\">Indiana Fastpitch Tryouts &amp; Open Roster Spots</a>. Playing indoors this winter? Our <a href=\"article-indiana-winter-indoor-tournaments.html\">Indiana indoor tournament guide</a> walks through the January weekends worth entering, with entry fees checked December 14.",
        finder=True, city_hotels=True)
    page("tournaments.html",
         "Indiana Youth Softball Tournaments 2027 | Hoosier Softball Diamond Directory",
         "2027 Indiana youth softball tournaments: Grand Park, USSSA and USA Softball events and more \u2014 fees, ages, and formats.",
         hub)
    page("tournament-calendar.html",
         "2027 Indiana Fastpitch Tournament Calendar | Hoosier Softball Diamond Directory",
         "Every 2027 Indiana youth fastpitch tournament, month by month \u2014 dates, cities, fees, registration links.",
         calendar_body(TOURNAMENTS,
                       "2027 Indiana Fastpitch Tournament Calendar",
                       "Every Indiana youth fastpitch tournament, month by month \u2014 January 2027 to October 2027, 180 events from Fort Wayne to Evansville. Each entry has dates, city, fields, divisions, fee, and a registration link.",
                       "180 upcoming tournaments listed now \u2014 January 2027 to October 2027 (the December 2026 events have been played and are off the calendar). Dates and fees verified on host and organizer pages November 30, 2026, except the December 2026 and January 2027 indoor events, verified December 10, 2026, the January\u2013February 2027 USSSA indoor events and the March\u2013July 2027 USSSA events added and verified December 11, 2026, the Little League Central Regional, verified against Little League's own announcement December 7, 2026, five Northern Indiana USFA events added and verified December 13, 2026, and eight Indiana NSA indoor events and three PGF Indiana showcases added and verified December 13, 2026 against official NSA and PGF pages (the NSA Northern World Series and PGF Top 50 were already listed and were re-confirmed the same day), and six Elkhart USSSA events added and verified December 25, 2026 against USSSA Indiana event pages; fees and dates change \u2014 confirm on the registration link before you enter. This calendar is built from the same verified list as the <a href=\"tournaments.html\">tournaments page</a>, so the two never drift apart \u2014 when a date changes there, it changes here. Adult slowpitch? See <a href=\"slowpitch-calendar.html\">Slowpitch Calendar 2027</a>. Making a weekend of it? Five 2027 weekends pair a tournament with a town festival &mdash; see <a href=\"festivals.html\">Tournaments &amp; Town Festivals 2027</a>. Choosing a January indoor weekend? Start with our <a href=\"article-indiana-winter-indoor-tournaments.html\">guide to Indiana&rsquo;s indoor tournament season</a> &mdash; which weekends are worth entering and what they cost.",
                       FASTPITCH_PLAN))
    page("this-weekend.html",
         "This Weekend in Indiana Softball | Hoosier Softball Diamond Directory",
         "The Indiana softball tournaments playing this weekend \u2014 dates, cities, fees, registration links.",
         this_weekend_body())
    page("slowpitch-calendar.html",
         "2027 Indiana Slowpitch Tournament Calendar | Hoosier Softball Diamond Directory",
         "Every 2027 Indiana adult slowpitch tournament, month by month \u2014 dates, cities, fees, registration links.",
         calendar_body(ADULT_TOURNAMENTS,
                       "2027 Indiana Slowpitch Tournament Calendar",
                       "Every 2027 Indiana adult slowpitch tournament, month by month \u2014 March to September, 17 events from Indianapolis to Evansville. Each entry has dates, city, fee, and a registration link.",
                       "17 tournaments listed now \u2014 March to September 2027. Fourteen of the seventeen come from the USSSA Indiana slowpitch calendar; as of Dec 18, 2026 director Richard Foltz has published names, facilities, and divisions for some of them (Ice Breaker NIT, Title on the Turf, Blue Berry Festival NIT, D and Low E/Rec State), and the rest still list dates, city, and fee only until he publishes more. NSA, One Nation, and WSL 2027 schedules were not published as of Nov 30, 2026; they get re-checked Jan\u2013Feb 2027. Fees and dates change \u2014 confirm on the registration link before you enter. This calendar is built from the same verified list as the <a href=\"tournaments-adult.html\">Adult Tournaments page</a>, so the two never drift apart \u2014 when a date changes there, it changes here. Youth fastpitch? See <a href=\"tournament-calendar.html\">Tournament Calendar 2027</a>.",
                       SLOWPITCH_PLAN, audience="adult"))
    adult = tournament_body(
        ADULT_TOURNAMENTS,
        "Indiana Adult Softball Tournaments 2027",
        "2027 Indiana adult slowpitch tournaments \u2014 USSSA dates, senior nationals, and Conference events. Fees, cities, and what the calendar does and doesn\u2019t say yet.",
        "Prefer a month-by-month view? See <a href=\"slowpitch-calendar.html\">Slowpitch Calendar 2027</a> \u2014 every event by month, month by month. 17 adult tournaments listed now \u2014 March to September 2027. Fourteen of the seventeen come from the USSSA Indiana slowpitch calendar; names, facilities, and divisions are now published for some (verified Dec 18, 2026) and land here as director Richard Foltz publishes the rest. NSA, One Nation, and WSL 2027 schedules were not published as of Nov 30, 2026; they get re-checked Jan\u2013Feb 2027. Youth fastpitch? See <a href=\"tournaments.html\">Youth Tournaments 2027</a>.", audience="adult", city_hotels=True)
    page("tournaments-adult.html",
         "Indiana Adult Softball Tournaments 2027 | Hoosier Softball Diamond Directory",
         "2027 Indiana adult slowpitch tournaments: USSSA dates, senior nationals, and Conference events.",
         adult)
    page("rec-leagues.html",
         "Indiana Youth Softball Rec Leagues: Find One Near You | Hoosier Softball Diamond Directory",
         "Indiana youth softball rec leagues by county, with registration links for first-season families.",
         rec_leagues_body())
    page("tryouts.html",
         "Indiana Fastpitch Softball Tryouts & Open Roster Spots | Hoosier Softball Diamond Directory",
         "Indiana fastpitch softball tryouts and open roster spots, verified on the team's own page, plus programs to watch for the next tryout cycle.",
         tryouts_body())
    # PUBLISHED Dec 9, 2026 (Eric approved): travel-teams page is live on main,
    # in the sitemap and homepage search. No nav link (nav/clutter rule); the
    # tryouts page links to it as the related parent page.
    page("travel-teams.html",
         "West Central Indiana Travel Softball Teams | Hoosier Softball Diamond Directory",
         "Travel fastpitch softball teams in west-central Indiana by county \u2014 Putnam, Fountain, Tippecanoe, Parke, Clay, Clinton, Montgomery, Boone, Hendricks \u2014 with ages, home fields, coaches, and team links.",
         travel_teams_body())
    page("hotels.html",
         "Hotels for Indiana Softball Tournaments | Hoosier Softball Diamond Directory",
         "Where to stay for an Indiana softball tournament weekend \u2014 mid-range hotels near the fields in Indianapolis, Fort Wayne, Evansville, South Bend, and Columbus.",
         hotels_body())
    page("festivals.html",
         "Indiana Softball Tournaments & Town Festivals 2027 | Hoosier Softball Diamond Directory",
         "Five 2027 weekends where an Indiana youth softball tournament and a town festival land in the same place \u2014 Seymour, South Bend, Noblesville, Kokomo, and Northwest Indiana.",
         festivals_body())
    page("exposure.html",
         "College Exposure & Showcase Softball Events in Indiana (2027) | Hoosier Softball Diamond Directory",
         "The Indiana events college coaches actually attend \u2014 AFCS, PGF Top 50 at Notre Dame, USSSA Nationals in Evansville \u2014 plus winter college prospect camps at IU, Indiana State, and Indiana Wesleyan.",
         exposure_body(),
         extra_head=exposure_faq_jsonld())
    page("sanctions.html",
         "USSSA vs USA Softball vs NSA vs PGF vs Alliance: Softball Sanctioning Guide | Hoosier Softball Diamond Directory",
         "What USSSA, USA Softball, NSA, PGF, and Alliance actually are, which bat stamp each one needs, and the questions to ask your daughter\u2019s coach.",
         prose_page("Parents", "USSSA vs USA Softball vs NSA vs PGF vs Alliance",
                    "Five acronyms, one confused parent. Here is what each organization actually is \u2014 and which bat stamp each one needs.",
                    SANCTIONS_PROSE))
    for age, label in [("10u", "10U"), ("12u", "12U"), ("14u", "14U")]:
        evs = [e for e in TOURNAMENTS if age in e["tags"]]
        body = tournament_body(
            evs,
            "Indiana %s Softball Tournaments 2027" % label,
            "2027 Indiana %s fastpitch softball tournaments \u2014 dates, fees, and how to pick one." % label,
            "%d %s tournaments listed now \u2014 verified on host and organizer pages Nov 30 and Dec 10, 2026%s. Month-by-month view: <a href=\"tournament-calendar.html\">Tournament Calendar 2027</a>.%s" % (len(evs), label, "; the Little League Central Regional was verified Dec 7, 2026" if any(e["name"].startswith("Little League") for e in evs) else "", " College-bound? See <a href=\"exposure.html\">Exposure &amp; Showcase Events in Indiana</a> \u2014 the weekends college coaches actually attend." if age == "14u" else ""), city_hotels=True)
        page("tournaments-%s.html" % age,
             "Indiana %s Softball Tournaments 2027 | Hoosier Softball Diamond Directory" % label,
             "2027 Indiana %s fastpitch softball tournaments: dates, fees, and how to pick one." % label,
             body)
    page("best-bat.html",
         "Best Fastpitch Softball Bat (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best fastpitch softball bats by age: drop -10 and -11 picks, prices, and which bats to skip.",
         best_bat_body())
    page("best-bat-11u.html",
         "Best Fastpitch Bat for 11U (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best fastpitch bats for 11U players, ages 10\u201311: drop -11 and -10 picks, 29\u201331 inch sizing, and when to make the jump to drop -10.",
         best_bat_11u_body())
    page("best-glove.html",
         "Best Fastpitch Softball Glove (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best fastpitch softball gloves by age and position: Liberty Advanced, A2000, A1000, MVP Prime, Heart of the Hide, and a first glove under $50.",
         best_glove_body())
    page("best-catcher.html",
         "Best Fastpitch Catcher's Gear (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best fastpitch catcher's gear sets by age: Jen Schro, Mizuno Samurai, Rawlings Velo, and first sets under $200.",
         best_catcher_body())
    page("best-batting-gloves.html",
         "Best Fastpitch Batting Gloves (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best fastpitch batting gloves by age: Grow to Pro, Glyde, Ghost Ethos, CFX Pro, Finch, and Fundamental 2.0 \u2014 plus how to size them.",
         best_batting_gloves_body())
    page("best-helmets.html",
         "Best Fastpitch Softball Helmet (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best fastpitch softball batting helmets with face guards by age: Easton ALPHA, Rawlings COOLFLO Highlighter, and Rawlings MACH Hi-Viz \u2014 plus how to size one.",
         best_helmets_body())
    page("best-practice-softballs.html",
         "Best Practice Softballs (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best practice softballs by job: bucket-filling dozens, game-spec Dream Seam, 11-inch for 10U, and machine balls \u2014 prices and picks for Indiana fastpitch teams.",
         best_practice_softballs_body())
    page("best-slowpitch-bats.html",
         "Best Slowpitch Softball Bats 2027 | Hoosier Softball Diamond Directory",
         "The best slowpitch softball bats for Indiana adult leagues: USSSA and USA/ASA picks, endload vs balanced, and what each one costs \u2014 prices checked Dec 9, 2026.",
         best_slowpitch_bats_body())
    page("bat-sizing.html",
         "Fastpitch Bat Sizing Guide: Length, Drop & Weight by Age | Hoosier Softball Diamond Directory",
         "Size a fastpitch bat by age and height, understand drop weight, and pick the right length the first time.",
         bat_sizing_body())
    page("bat-size-calculator.html",
         "Fastpitch Bat Size Calculator: What Size Bat Does She Need? | Hoosier Softball Diamond Directory",
         "Answer three questions — age, height, league — and get the right fastpitch bat length, drop weight, and stamp, plus the guide that matches her age.",
         bat_size_calculator_body())
    page("tournament-cost-calculator.html",
         "Tournament Weekend Cost Calculator: What Does a Softball Weekend Really Cost? | Hoosier Softball Diamond Directory",
         "Add up a tournament weekend before you book it — real entry fees from our tournament lists, plus your hotel, driving, and food.",
         tournament_cost_calculator_body())
    page("league-age-calculator.html",
         "League Age Calculator: What Division Is My Daughter in 2027? | Hoosier Softball Diamond Directory",
         "One birthdate gives you her league age and division for the 2027 season — USSSA and USA Softball both use her age on August 31, 2026.",
         league_age_calculator_body())
    page("glove-sizing.html",
         "Fastpitch Glove Sizing Guide: Size by Age & Position | Hoosier Softball Diamond Directory",
         "Size a fastpitch glove by age and position, learn how gloves are measured, and pick youth vs adult patterns \u2014 with the gloves that fit each size.",
         glove_sizing_body())
    page("packing-list.html",
         "Tournament Packing List: What to Pack for an Indiana Fastpitch Weekend | Hoosier Softball Diamond Directory",
         "The full tournament-weekend packing list for Indiana fastpitch families: gear bag, uniform, cooler, weather, and the night-before check.",
         prose_page("Parents", "Tournament packing list",
                    "Three games in two days, a hotel or a long drive, and weather that changes between the first pitch and the last. Here is the list that keeps a family from driving home for a forgotten glove.",
                    PACKING_PROSE))
    page("articles.html",
         "Softball Articles: Indiana Fastpitch Gear, Tournaments & Tips | Hoosier Softball Diamond Directory",
         "One article a week on Indiana youth fastpitch — bats, tournaments, training, and tournament travel.",
         articles_index_body())
    for a in ARTICLES:
        page(a["slug"],
             a["title"] + " | Hoosier Softball Diamond Directory",
             a["blurb"], article_body(a))

    urls = ["index.html", "tournaments.html", "tournament-calendar.html", "slowpitch-calendar.html", "tournaments-10u.html",
            "tournaments-12u.html", "tournaments-14u.html",
            "tournaments-adult.html", "hotels.html", "festivals.html", "exposure.html", "sanctions.html", "rec-leagues.html", "tryouts.html", "travel-teams.html", "list-tournament.html", "this-weekend.html", "cages.html",
            "best-bat.html", "bat-sizing.html", "bat-size-calculator.html", "tournament-cost-calculator.html", "league-age-calculator.html", "best-bat-11u.html", "best-glove.html", "best-catcher.html", "best-batting-gloves.html", "best-helmets.html", "best-practice-softballs.html", "best-slowpitch-bats.html", "glove-sizing.html", "packing-list.html", "privacy.html",
            "disclosure.html", "first-season.html", "articles.html", "contact.html"] + [a["slug"] for a in ARTICLES]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for u in urls:
        loc = DOMAIN + ("/" if u == "index.html" else "/" + u)
        sm.append(f'  <url><loc>{loc}</loc><lastmod>{TODAY}</lastmod><changefreq>weekly</changefreq></url>')
    sm.append("</urlset>")
    write_raw("sitemap.xml", "\n".join(sm) + "\n")
    write_raw("README.md",
              "# Hoosier Softball Diamond Directory\n\n"
              "Indiana youth softball (fastpitch) in one place: tournaments, batting cages,\n"
              "gear guides, and straight answers for parents and coaches.\n\n"
              "Sister site of Hoosier Diamond Directory (baseball).\n"
              "Static site, built by `python3 build.py`, deployed on Vercel (free Hobby).\n"
              f"Live: {DOMAIN}\n"
              f"Contact: {EMAIL}\n")

# --- tournaments: 26 verified 2027 Indiana fastpitch events -----------------
# Source: research/tournaments.md (verified Nov 30, 2026 on host/org pages).
# ages: display string. tags: which age pages include this event.
TOURNAMENTS = [
    dict(name="2nd Annual USSSA Santa Classic", dates="Dec 11\u201313, 2026", month="December",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="10U, 12U, 14U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$475",
         link="https://softballtourneys.com/tournaments/usssa-2nd-annual-usssa-santa-classic",
         note="3 games guaranteed, pool to single elimination. Director: Tim Foster. Sold out \u2014 entry closed Nov 29, 2026."),
    dict(name="Arctic Attack", dates="Dec 11\u201313, 2026", month="December",
         city="Fort Wayne", facility="The Plex, 5702 Engle Rd",
         ages="10U, 12U, 14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473\u2013$575",
         link="https://www.truetourney.com/event/arctic-attack-418798",
         note="10U $473; 12U\u201318U $575. 3 games guaranteed, pool to single elimination. Director: Mark Feller. 3 spots left as of Dec 8 (TrueTourney); 10U, 14U, 16U sold out."),
    dict(name="CHILL FACTOR\u2013C ONLY", dates="Dec 11\u201313, 2026", month="December",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="8U, 10U, 12U, 14U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$263\u2013$394",
         link="https://infastpitch.usssa.com/event/chill-factor-c-only/",
         note="8U $263; 10U/12U/14U $394. 3 games guaranteed, pool to single elimination. Director: John Reynolds. Only 1 team entered as of Dec 8 (TrueTourney) \u2014 wide open."),
    dict(name="WINTER BLAST", dates="Dec 11\u201313, 2026", month="December",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="12U, 18U", tags=["12u"],
         org="USSSA (Qualifier)", fee="$473\u2013$599",
         link="https://www.traveltourney.com/tournaments/2026/winter-blast-noblesville-in/",
         note="12U $473; 18U $599. 3 games guaranteed, pool to single elimination. Director: John Reynolds. Status unclear \u2014 sources disagree on whether divisions are sold out; check with the director before entering."),
    dict(name="Christmas at Home Plate", dates="Dec 11\u201313, 2026", month="December",
         city="Lafayette", facility="FSC Athletics, 3242 W. 250 N., West Lafayette",
         ages="11U, 12U, 14U, 18U, HS", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$460",
         link="https://www.truetourney.com/event/christmas-at-home-plate-420012",
         note="11U/12U/14U/18U C + HS Open, all $460. 3 games guaranteed. Director: Jason Kleber. Sold out \u2014 all 5 divisions full (TrueTourney, Dec 8)."),
    dict(name="HOLIDAY CLASSIC\u2013C ONLY", dates="Dec 18\u201320, 2026", month="December",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="10U, 12U, 14U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$394",
         link="https://www.truetourney.com/event/holiday-classic-c-only-419231",
         note="10U/12U/14U C, $394. 3 games guaranteed, pool to single elimination. Director: John Reynolds. Entry closed Dec 12, 2026 — confirm with the director. 1 team entered, 35 spots open (TrueTourney)."),
    dict(name="REINDEER GAMES", dates="Dec 18\u201320, 2026", month="December",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="10U, 12U, 14U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$394\u2013$510",
         link="https://www.truetourney.com/event/reindeer-games-419562",
         note="10U/12U $394; 14U/18U $510. 3 games guaranteed, pool to single elimination. Director: John Reynolds. Entry closed Dec 12, 2026 — confirm with the director. 19\u201324 spots open."),
    dict(name="3rd Annual Runs for Rudolph", dates="Dec 18\u201320, 2026", month="December",
         city="Lafayette", facility="Legacy Sports Club, 2920 Conservation Club Rd",
         ages="9U, 10U, 11U, 12U, 14U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$465",
         link="https://www.truetourney.com/event/3rd-annual-runs-for-rudolph-420307",
         note="9U/10U/11U/12U/14U/18U C + HS Open, $465. 3 games guaranteed. Director: Jason Kleber. Entry deadline was Dec 9 \u2014 confirm availability with the director before entering."),
    dict(name="Candy Cane Classic", dates="Dec 18\u201320, 2026", month="December",
         city="Fort Wayne", facility="The Plex, 5702 Engle Rd",
         ages="10U, 12U, 14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$604",
         link="https://infastpitch.usssa.com",
         note="10U/12U/14U/16U/18U, $604. 3 games guaranteed, pool to single elimination. Director: Mark Feller. Entry closed Dec 12, 2026 — confirm with the director. About 40 team openings."),
    dict(name="8th Annual Holiday Classic", dates="Jan 1\u20133, 2027", month="January",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$340\u2013$590",
         link="https://www.commitbound.com/softball/tournaments/event/cw2wx7zchp99r3y3n",
         note="Indoor event. Director: John Reynolds."),
    dict(name="C Winter State 4x Points", dates="Jan 2\u20133, 2027", month="January",
         city="Lafayette", facility="Indoor facility in Lafayette (venue on the event page)",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (State)", fee="$475",
         link="https://www.commitbound.com/softball/tournaments/event/cw3qydsgu97vhq3b4",
         note="Indoor C-division state event, 4x points. Director: Jason Kleber."),
    dict(name="Confetti Classic", dates="Jan 2\u20133, 2027", month="January",
         city="Fort Wayne", facility="The Plex (Plex South)",
         ages="10U, 12U, 14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$575",
         link="https://www.commitbound.com/softball/tournaments/event/cw2myea3bamvk0ag3"),
    dict(name="Ring in the Swing (USFA)", dates="Jan 2\u20133, 2027", month="January",
         city="Lebanon", facility="Facility on registration page",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="USFA (Northern Indiana)", fee="Check the registration page",
         link="https://usfaevents.com/details.aspx?tid=USFA46069&tab=1",
         note="4 games guaranteed, 2 pool to double elimination, ring event. Team gate fee $300. Entry deadline Dec 30, 2026. Directors: Brian and Lori Knipp. Verified Dec 13, 2026 on the USFA event page."),
    dict(name="WINTER CHAMPIONSHIP\u2013C ONLY", dates="Jan 8\u201310, 2027", month="January",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$445\u2013$499",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor C-division event. Director: John Reynolds."),
    dict(name="Battle at the Creek", dates="Jan 8\u201310, 2027", month="January",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$499\u2013$625",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor event. Director: John Reynolds."),
    dict(name="USSSA Winter Hitfest", dates="Jan 8\u201310, 2027", month="January",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="10U, 11U, 12U, 14U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$475",
         link="https://infastpitch.usssa.com",
         note="3 games guaranteed, pool to single elimination. Sold out (TrueTourney + TravelTourney). Entry closed Dec 30, 2026."),
    dict(name="The Big Chill", dates="Jan 8\u201310, 2027", month="January",
         city="Fort Wayne", facility="The Plex (Plex South)",
         ages="10U, 12U, 14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA", fee="$680",
         link="https://www.facebook.com/MadDogSportsLLC/posts/pfbid028nhGaym38WoP7cCDyg7FKBCc53gkYMmXkoV1mLyB4uoqqp4tw6zV24viywRFVKTpl",
         note="Flyer lists all six Plex winter events; registration via usssa.com."),
    dict(name="Mr Freeze Tournament (NSA)", dates="Jan 15\u201317, 2027", month="January",
         city="Fort Wayne", facility="Plex South (The Plex), 5702 Engle Rd",
         ages="13U/14U, 16U, 18U", tags=["14u"],
         org="NSA (Indiana)", fee="$500 + $200 team gate fee",
         link="https://nationalsoftballassociation.com/pages/event/6840735728",
         note="Indoor, limited availability \u2014 call for entry. 3 games guaranteed, 2 pool to single elimination. 14U/16U shown closed Nov 16, 2026 on the NSA page; 18U sign-up by Jan 14, 2027. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="WINTER CLASSIC\u2013C ONLY", dates="Jan 15\u201317, 2027", month="January",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$315\u2013$415",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor C-division event. Director: John Reynolds."),
    dict(name="Jack Frost", dates="Jan 15\u201317, 2027", month="January",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$630",
         link="https://www.commitbound.com/softball/tournaments/event/cw2wx7zjna9a0mglg",
         note="Indoor event. Director: John Reynolds."),
    dict(name="Winter Wonderland Warriors Showdown", dates="Jan 15\u201317, 2027", month="January",
         city="Lafayette", facility="Indoor facility in Lafayette (venue on the event page)",
         ages="10U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$460",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor event. Director: Jason Kleber."),
    dict(name="3rd Annual USSSA Freeze Out", dates="Jan 15\u201317, 2027", month="January",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="11U, 13U, 16U, 18U", tags=[],
         org="USSSA (Qualifier)", fee="$475",
         link="https://infastpitch.usssa.com",
         note="3 games guaranteed, pool to single elimination. Sold out (TrueTourney + TravelTourney). Entry closes Jan 3, 2027."),
    dict(name="MIDWEST MAYHEM\u2013C ONLY", dates="Jan 22\u201324, 2027", month="January",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="9U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$499",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor C-division event. Director: John Reynolds."),
    dict(name="Winter Championship 4x Points", dates="Jan 22\u201324, 2027", month="January",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$420\u2013$630",
         link="https://www.commitbound.com/softball/tournaments/event/cw2wx7zndc7lehjay",
         note="Indoor event, 4x points. Director: John Reynolds."),
    dict(name="Ice Breaker Invitational", dates="Jan 22\u201324, 2027", month="January",
         city="Fort Wayne", facility="The Plex",
         ages="12U, 14U, 16U, 18U", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$680",
         link="https://www.commitbound.com/softball/tournaments/event/cw2myea8kwmedm963"),
    dict(name="USSSA Indoor Battle At Nexus", dates="Jan 22\u201324, 2027", month="January",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="9U, 11U, 12U, 14U, 16U", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$390",
         link="https://infastpitch.usssa.com",
         note="3 games guaranteed, pool to single elimination. Sold out (TrueTourney + TravelTourney + SoftballTourneys). Entry closes Jan 1, 2027."),
    dict(name="Blizzard Bash (NSA, Indoor)", dates="Jan 29\u201331, 2027", month="January",
         city="Fort Wayne", facility="Plex South (The Plex), 5702 Engle Rd",
         ages="9U/10U, 11U/12U, 13U/14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="NSA (Indiana)", fee="$475\u2013$500 + $200 team gate fee (fee differs by page \u2014 see note)",
         link="https://nationalsoftballassociation.com/pages/event/6840800332",
         note="Indoor. 3 games guaranteed, 2 pool to single elimination. Sign up by Jan 22, 2027. Fee discrepancy flagged: Indiana NSA page lists $475, NSA national page lists $500 \u2014 confirm with the director before paying. Indiana page lists 10U\u201314U only; national page also lists 16U/18U. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="USSSA Winter Blast", dates="Jan 29, 2027", month="January",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="14U\u201318U", tags=["14u"],
         org="USSSA (Qualifier)", fee="$390",
         link="https://infastpitch.usssa.com/events/",
         note="One-day indoor event (Friday). Director: Tim Foster. Sold out per USSSA Indiana."),
    dict(name="THUNDER IN THE FIELDHOUSE\u2013C ONLY", dates="Jan 29\u201331, 2027", month="January",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$489",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor C-division event. Director: John Reynolds."),
    dict(name="NSA Cabin Fever", dates="Feb 5\u20137, 2027", month="February",
         city="Fort Wayne", facility="Plex South (The Plex), 5702 Engle Rd",
         ages="13U/14U, 16U, 18U", tags=["14u"],
         org="NSA (Indiana)", fee="$500 + $200 team gate fee",
         link="https://nationalsoftballassociation.com/pages/event/6840864228",
         note="Indoor, limited \u2014 call for entry. 2 pool to single elimination; NSA pages disagree on the guarantee (3gg in the format text, 4 in the minimum-games column) \u2014 confirm with the director. All divisions shown closed Nov 5, 2026 on the NSA page. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="NSA Winter Walk Off", dates="Feb 6\u20137, 2027", month="February",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="13U/14U, 16U, 18U", tags=["14u"],
         org="NSA (Indiana)", fee="$500 + $200 team gate fee",
         link="https://nationalsoftballassociation.com/pages/event/6840913872",
         note="Indoor, limited \u2014 call for entry. 2 pool to single elimination; NSA pages disagree on the guarantee (3gg in the format text, 4 in the minimum-games column) \u2014 confirm with the director. All divisions shown closed Nov 17, 2026 on the NSA page. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="Mardi Gras Madness 4GG", dates="Feb 5\u20137, 2027", month="February",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$489",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor event, 4 games guaranteed. Director: John Reynolds."),
    dict(name="5th Annual Snowball Slam", dates="Feb 5\u20137, 2027", month="February",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$525\u2013$625",
         link="https://www.commitbound.com/softball/tournaments/event/cw2wx7zq2aoxomq9o",
         note="Indoor event. Director: John Reynolds."),
    dict(name="Blustery Bombs Battle", dates="Feb 5\u20137, 2027", month="February",
         city="Lafayette", facility="Indoor facility in Lafayette (venue on the event page)",
         ages="10U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$460",
         link="https://www.commitbound.com/softball/tournaments/event/cw3gyb4a4hc2mz7gi",
         note="Indoor event. Director: Jason Kleber."),
    dict(name="USSSA 2nd Annual Hearts On Fire (Friday Only)", dates="Feb 12, 2027", month="February",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="10U\u201312U", tags=["10u", "12u"],
         org="USSSA (Qualifier)", fee="$390",
         link="https://infastpitch.usssa.com/events/",
         note="One-day indoor event (Friday). Director: Tim Foster."),
    dict(name="SWEETHEART JAM\u2013C ONLY", dates="Feb 12\u201314, 2027", month="February",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$394\u2013$520",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor C-division event. Director: John Reynolds."),
    dict(name="Frosty Friday", dates="Feb 19, 2027", month="February",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="14U\u201316U", tags=["14u"],
         org="USSSA (Qualifier)", fee="$390",
         link="https://infastpitch.usssa.com/events/",
         note="One-day indoor event (Friday). Director: Tim Foster."),
    dict(name="FROZEN FURY\u2013C ONLY", dates="Feb 19\u201321, 2027", month="February",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="12U\u201314U", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$510",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor C-division event. Director: John Reynolds."),
    dict(name="Finch Creek Classic", dates="Feb 19\u201321, 2027", month="February",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$525\u2013$635",
         link="https://www.commitbound.com/softball/tournaments/event/cw2wx7zxsxmgj7acv",
         note="Indoor event. Director: John Reynolds."),
    dict(name="High School Kick-Off", dates="Feb 26\u201328, 2027", month="February",
         city="Fort Wayne", facility="The Plex, 5702 Engle Rd",
         ages="14U\u201318U", tags=["14u"],
         org="USSSA (Qualifier)", fee="$680",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor event. Director: Mark Feller."),
    dict(name="LAST BLAST\u2013C ONLY", dates="Feb 26\u201328, 2027", month="February",
         city="Lebanon", facility="Farmers Bank Fieldhouse, 645 Fieldhouse Way",
         ages="14U\u2013HS", tags=["14u"],
         org="USSSA (Qualifier)", fee="$594",
         link="https://infastpitch.usssa.com/events/",
         note="Indoor C-division event. Director: John Reynolds."),
    dict(name="The Game", dates="Feb 26\u201328, 2027", month="February",
         city="Noblesville", facility="Finch Creek Fieldhouse, 16289 Boden Rd",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$599\u2013$640",
         link="https://www.commitbound.com/softball/tournaments/event/cw2wx7z0b28ajqyq3",
         note="Indoor event. Director: John Reynolds."),
    dict(name="7th Annual Early Bird", dates="Feb 27\u201328, 2027", month="February",
         city="Columbus / Greensburg", facility="Ceraland Sports Complex & Decatur County Youth Sports Complex",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/7th-annual-early-bird/",
         note="4 games guaranteed. Director: Jason Kleber."),
    dict(name="Indoor Finale 26/27", dates="Feb 27\u201328, 2027", month="February",
         city="Lafayette", facility="Indoor facility in Lafayette (venue on the event page)",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$477",
         link="https://www.commitbound.com/softball/tournaments/event/cw3qydttb0hhvo0oe",
         note="Indoor event. Director: Jason Kleber."),
    dict(name="NSA March Madness", dates="Mar 5\u20137, 2027", month="March",
         city="Fort Wayne", facility="Plex South (The Plex), 5702 Engle Rd",
         ages="9U/10U, 11U/12U, 13U/14U", tags=["10u", "12u", "14u"],
         org="NSA (Indiana)", fee="$500 + $200 team gate fee",
         link="https://nationalsoftballassociation.com/pages/event/6840950943",
         note="Indoor. 3 games guaranteed, 2 pool to single elimination. Sign up by Feb 26, 2027. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="NSA Pot-O-Gold Tournament", dates="Mar 6\u20137, 2027", month="March",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="9U/10U, 11U/12U, 13U/14U, HS Open", tags=["10u", "12u", "14u"],
         org="NSA (Indiana)", fee="$500 + $200 team gate fee",
         link="https://nationalsoftballassociation.com/pages/event/6841003606",
         note="Indoor. 3 games guaranteed, 2 pool to single elimination. Sign up by Feb 27, 2027. Indiana NSA page lists 10U\u201314U; NSA national page also lists HS Open \u2014 confirm divisions with the director. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="Sandlot Slugfest", dates="Mar 5\u20137, 2027", month="March",
         city="Lafayette", facility="FSC Athletics, 3242 W. 250 N., West Lafayette",
         ages="10U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$460",
         link="https://infastpitch.usssa.com/event/sandlot-slugfest/",
         note="Director: Jason Kleber."),
    dict(name="USSSA March Madness Indoor", dates="Mar 5, 2027", month="March",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="16U\u201318U", tags=[],
         org="USSSA (Qualifier)", fee="$385",
         link="https://infastpitch.usssa.com/event/usssa-march-madness-indoor/",
         note="One-day indoor event. Director: Tim Foster."),
    dict(name="6th Annual Spring Attack", dates="Mar 6\u20137, 2027", month="March",
         city="Greensburg", facility="Decatur County Youth Sports Complex",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/6th-annual-spring-attack/",
         note="4 games guaranteed. Director: Jason Kleber."),
    dict(name="2027 Spring Bats and Balls Opener", dates="Mar 6\u20137, 2027", month="March",
         city="Indianapolis", facility="Indy Sports Park",
         ages="9U, 10U, 11U, 12U, 13U, 14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$390",
         link="https://infastpitch.usssa.com/event/2027-spring-bats-and-balls-opener/",
         note="4 games guaranteed, pool to single elimination. Director: Tim Foster."),
    dict(name="USSSA March to Outdoors", dates="Mar 6\u20137, 2027", month="March",
         city="North Vernon", facility="North Vernon City Park, 604 North State Street",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-march-to-outdoors/",
         note="Director: Tim Foster."),
    dict(name="CABIN FEVER \u2013 SATURDAY", dates="Mar 6, 2027", month="March",
         city="Columbus", facility="Dunn Stadium, 876 Spears Street",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$205\u2013$310",
         link="https://infastpitch.usssa.com/event/cabin-fever-saturday/",
         note="One-day event. Director: John Reynolds."),
    dict(name="CABIN FEVER \u2013 SUNDAY", dates="Mar 7, 2027", month="March",
         city="Columbus", facility="Dunn Stadium, 876 Spears Street",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$205\u2013$310",
         link="https://infastpitch.usssa.com/event/cabin-fever-sunday/",
         note="One-day event. Director: John Reynolds."),
    dict(name="NSA Shamrock Classic", dates="Mar 12\u201314, 2027", month="March",
         city="Fort Wayne", facility="Plex South (The Plex), 5702 Engle Rd",
         ages="9U/10U, 11U/12U, 13U/14U", tags=["10u", "12u", "14u"],
         org="NSA (Indiana)", fee="$500 + $200 team gate fee",
         link="https://nationalsoftballassociation.com/pages/event/6841058383",
         note="Indoor. 3 games guaranteed, 2 pool to single elimination. Sign up by Mar 5, 2027. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="Softball Madness 4GG", dates="Mar 13\u201314, 2027", month="March",
         city="Evansville", facility="Deaconess Sports Park",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/softball-madness/",
         note="4 games guaranteed. Gate: weekend pass $20, Saturday-only $15."),
    dict(name="St Patrick's Day Slugfest 2027", dates="Mar 13\u201314, 2027", month="March",
         city="Columbus / Seymour", facility="Ceraland Sports Complex, Dunn Stadium & Kasting Park",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/st-patricks-day-slugfest-2027/",
         note="4 games guaranteed. Director: Jason Kleber."),
    dict(name="7th Annual USSSA St Patty Classic NIT 3X Points", dates="Mar 13\u201314, 2027", month="March",
         city="Columbus", facility="Lincoln Park, 2501 Lincoln Park Dr",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-st-patty-classic/",
         note="Director: Tim Foster. Separate event from the St Patrick's Day Slugfest the same weekend."),
    dict(name="KRYO ME A RIVER (Win a KRYO)", dates="Mar 13\u201314, 2027", month="March",
         city="TBA", facility="Venue TBA (see event page)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$263\u2013$420",
         link="https://infastpitch.usssa.com/event/kryo-me-a-river-win-a-kryo/",
         note="Director: John Reynolds."),
    dict(name="NSA Dinger in the Dome", dates="Mar 19\u201321, 2027", month="March",
         city="Fort Wayne", facility="Plex South (The Plex), 5702 Engle Rd",
         ages="9U/10U, 11U/12U, 13U/14U, HS Open", tags=["10u", "12u", "14u"],
         org="NSA (Indiana)", fee="$500 + $200 team gate fee",
         link="https://nationalsoftballassociation.com/pages/event/6841092111",
         note="Indoor. 3 games guaranteed, 2 pool to single elimination. Sign up by Mar 5, 2027. Indiana NSA page lists 10U\u201314U; NSA national page also lists HS Open \u2014 confirm divisions with the director. Director: Karl Swihart. Verified Dec 13, 2026 on official NSA pages."),
    dict(name="USSSA Friendly Friday", dates="Mar 19, 2027", month="March",
         city="Columbus", facility="Circle K Fieldhouse, 2224 25th St",
         ages="10U\u201311U", tags=["10u"],
         org="USSSA (Qualifier)", fee="$390",
         link="https://infastpitch.usssa.com/event/usssa-friendly-friday/",
         note="One-day indoor event. Director: Tim Foster."),
    dict(name="USSSA Fastpitch Spring Fling", dates="Mar 19\u201321, 2027", month="March",
         city="Columbus", facility="Lincoln Park, 2501 Lincoln Park Dr",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-fastpitch-spring-fling/",
         note="Director: Tim Foster."),
    dict(name="11th Annual Softball Madness in March", dates="Mar 19\u201321, 2027", month="March",
         city="Greensburg", facility="Decatur County Youth Sports Complex",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/11th-annual-softball-madness-in-march/",
         note="Director: Jason Kleber."),
    dict(name="March Mayhem (USFA, free event)", dates="Mar 20\u201321, 2027", month="March",
         city="Logansport", facility="Facility on registration page",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USFA (Northern Indiana)", fee="Free ($105 deposit)",
         link="https://softballtourneys.com/tournaments/usfa-march-mayhem-free-event",
         note="3 games guaranteed, ring awards. $105 deposit becomes credit to a future Northern Indiana USFA event. Registration deadline Mar 17, 2027. Director: Brian Knipp. Verified Dec 13, 2026."),
    dict(name="Bunny Bash (USFA, free event)", dates="Mar 27, 2027", month="March",
         city="Logansport", facility="Facility on registration page",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USFA (Northern Indiana)", fee="Free ($105 deposit)",
         link="https://softballtourneys.com/tournaments/usfa-bunny-bash-free-event-saturday-only-logansport-in",
         note="Saturday only, 3 games guaranteed, ring awards. $105 deposit becomes credit to a future Northern Indiana USFA event. Registration deadline Mar 24, 2027. Director: Brian Knipp. Verified Dec 13, 2026."),
    dict(name="SWING INTO SPRING \u2013 SATURDAY", dates="Mar 20, 2027", month="March",
         city="Yorktown", facility="Yorktown Sports Park, S. 600 W. Rd.",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$210\u2013$300",
         link="https://infastpitch.usssa.com/event/swing-into-spring-saturday/",
         note="One-day event. Director: John Reynolds."),
    dict(name="SWING INTO SPRING \u2013 SUNDAY", dates="Mar 21, 2027", month="March",
         city="Yorktown", facility="Yorktown Sports Park, S. 600 W. Rd.",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$300",
         link="https://infastpitch.usssa.com/event/swing-into-spring-sunday/",
         note="One-day event. Director: John Reynolds."),
    dict(name="8th Annual Ice Breaker", dates="Mar 26\u201328, 2027", month="March",
         city="Greensburg", facility="Decatur County Youth Sports Complex",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/8th-annual-ice-breaker/",
         note="Director: Jason Kleber."),
    dict(name="4th Annual Crack The Egg One Day", dates="Mar 27, 2027", month="March",
         city="Indianapolis", facility="Indy Sports Park, 6701 S. Harding Street",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/crack-the-egg-one-day-all-turf/",
         note="One-day event. Director: Tim Foster."),
    dict(name="Easter Bunny Classic 1 Day", dates="Mar 27, 2027", month="March",
         city="Shelbyville / Columbus", facility="Blue River Memorial Park & Sunrise Park (Shelbyville), Dunn Stadium (Columbus)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$345",
         link="https://infastpitch.usssa.com/event/easter-bunny-classic-1-day-2/",
         note="One-day event. Director: Jason Kleber."),
    dict(name="HIDE YOUR EGGS", dates="Mar 27, 2027", month="March",
         city="Evansville", facility="Deaconess Sports Park, 4300 Heckel Rd",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$368",
         link="https://infastpitch.usssa.com/event/hide-your-eggs/",
         note="One-day event. Director: Clint Sefton (Prime Time FP)."),
    dict(name="USSSA Crossroads Classic", dates="Apr 2\u20134, 2027", month="April",
         city="Greensburg", facility="Decatur County Youth Sports Complex",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-crossroads-classic/",
         note="Director: Tim Foster."),
    dict(name="11th Annual Field of Dreams", dates="Apr 2\u20134, 2027", month="April",
         city="Shelbyville", facility="Blue River Memorial Park & Sunrise Park",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/11th-annual-field-of-dreams/",
         note="Director: Jason Kleber."),
    dict(name="AUTISM ACCEPTANCE", dates="Apr 2\u20134, 2027", month="April",
         city="Yorktown", facility="Yorktown Sports Park, S. 600 W. Rd.",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$415",
         link="https://infastpitch.usssa.com/event/autism-acceptance/",
         note="Director: John Reynolds."),
    dict(name="Go Bananas 4GG", dates="Apr 3\u20134, 2027", month="April",
         city="Evansville", facility="Deaconess Sports Park, 4300 Heckel Rd",
         ages="8U, 10U, 12U, 14U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://www.commitbound.com/softball/tournaments/event/cw5yyx3l3iauk6ieq"),
    dict(name="13th Annual Indiana USSSA Angels 4 Autism", dates="Apr 9\u201311, 2027", month="April",
         city="Greenwood", facility="Center Grove Lassie League (Greenwood) & Dunn Stadium (Columbus)",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/13th-annual-indiana-usssa-angels-4-autism/",
         note="Director: Tim Foster."),
    dict(name="Angels for Autism (C-ONLY Ring Event)", dates="Apr 9\u201311, 2027", month="April",
         city="Shelbyville / Greensburg", facility="Blue River Memorial Park & Sunrise Park (Shelbyville), Decatur County Youth Sports Complex (Greensburg)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/angels-for-autism-c-only-ring-event-4/",
         note="C-only ring event. Director: Jason Kleber."),
    dict(name="Angels for Autism \u2013 Decatur, Indiana", dates="Apr 9\u201311, 2027", month="April",
         city="Decatur", facility="REV Sports Complex, 1320 N. Washington St.",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473",
         link="https://infastpitch.usssa.com/event/angels-for-autism/",
         note="Director: Mark Feller."),
    dict(name="Angels for Autism \u2013 Rochester, Indiana", dates="Apr 9, 2027", month="April",
         city="Rochester", facility="Blacketor Sports Complex, 311 Blacketor Dr.",
         ages="9U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473",
         link="https://infastpitch.usssa.com/event/angels-for-autism-rochester-indiana/",
         note="One-day event. Director: Mark Feller."),
    dict(name="HIT RUN SCORE (TEAM APPRECIATION ONE DAY)", dates="Apr 10, 2027", month="April",
         city="Boonville", facility="Boonville Youth Park, 400 N. Pine Street",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$150\u2013$250",
         link="https://infastpitch.usssa.com/event/hit-run-score-team-appreciation-one-day/",
         note="One-day event. Director: Clint Sefton (Prime Time FP)."),
    dict(name="War On The Diamond", dates="Apr 10\u201311, 2027", month="April",
         city="Elkhart", facility="Riverview Park, 340 Riverview Ave",
         ages="8U\u201315U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$125\u2013$275",
         link="https://infastpitch.usssa.com/event/war-on-the-diamond/",
         note="Director: Kentuckiana Elite. Added and verified Dec 25, 2026."),
    dict(name="2nd Annual Wonder Woman Classic (NIT)", dates="Apr 16\u201318, 2027", month="April",
         city="Shelbyville", facility="Blue River Memorial Park & Sunrise Park",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="$415",
         link="https://infastpitch.usssa.com/event/2nd-annual-wonder-woman-classic-n-i-t/"),
    dict(name="Region Rumble (Heartland Park)", dates="Apr 16\u201318, 2027", month="April",
         city="Dyer", facility="Heartland Sports Complex, 10600 White Oak Ave",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$475",
         link="https://infastpitch.usssa.com/event/region-rumble-2/",
         note="Director: Mark Feller."),
    dict(name="5th Annual Hoosier Hysteria", dates="Apr 16\u201318, 2027", month="April",
         city="Bloomington", facility="Twin Lakes Complex & Winslow Sports Complex",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$452",
         link="https://infastpitch.usssa.com/event/5th-annual-hoosier-hysteria/",
         note="Director: Jason Kleber."),
    dict(name="USSSA C div DUDLEY CLASSIC", dates="Apr 16\u201318, 2027", month="April",
         city="Greenwood", facility="Center Grove Lassie League, 110 Morgantown Road",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/usssa-c-div-dudley-classic-2/",
         note="C division. Director: Jason Kleber."),
    dict(name="12th Annual Spring Blast 1 DAY Events", dates="Apr 16\u201318, 2027", month="April",
         city="Terre Haute", facility="Wabash Valley Girls Softball League, 2601 North 19th Street",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/12th-annual-spring-blast-1-day-events/",
         note="Director: Jason Kleber."),
    dict(name="Swing into Spring", dates="Apr 16\u201318, 2027", month="April",
         city="Syracuse", facility="Harold Schrock Athletic Complex, 12166 N Kern Rd",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473",
         link="https://infastpitch.usssa.com/event/swing-into-spring/",
         note="Director: Mark Feller."),
    dict(name="USSSA Playing Against All Odds, Odd years only", dates="Apr 16, 2027", month="April",
         city="Fishers", facility="Fishers",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/events/",
         note="Listed on USSSA Indiana's lodging calendar; details on the registration page."),
    dict(name="10th Annual C-Division Super NIT 3X Points 6GG", dates="Apr 23\u201325, 2027", month="April",
         city="Seymour", facility="Freeman Field Complex, Kasting Park & Kessler Park",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$245\u2013$450",
         link="https://infastpitch.usssa.com/event/10th-annual-c-division-super-nit-3x-points-6gg/",
         note="6 games guaranteed. Director: Jason Kleber."),
    dict(name="15th Annual Battle of Bats NIT Dbl Pts 6x", dates="Apr 23\u201325, 2027", month="April",
         city="Greensburg / Shelbyville", facility="Decatur County Youth Sports Complex & Blue River Memorial Park",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="$450",
         link="https://infastpitch.usssa.com/event/15th-annual-battle-of-bats/",
         note="6 games guaranteed."),
    dict(name="High \u201c5\u201d Spring Invitational (5 Game Guarantee)", dates="Apr 23\u201325, 2027", month="April",
         city="Dyer", facility="Central Park & Heartland Sports Complex",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/high-5-spring-invitational-5-game-guarantee/",
         note="5 games guaranteed. Director: Mark Feller."),
    dict(name="Muddy Cleats Invitational", dates="Apr 23\u201325, 2027", month="April",
         city="Delphi", facility="Abby and Libby Memorial Park, 6062 St. Road 218 West",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/muddy-cleats-invitational/",
         note="Director: Mark Feller."),
    dict(name="15th Annual Battle of the Bats 2x points (C-ONLY)", dates="Apr 23\u201325, 2027", month="April",
         city="Greenwood", facility="Center Grove Lassie League (Greenwood) & Sunrise Park (Shelbyville)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/15th-annual-battle-of-the-bats-2x-points-c-only/",
         note="C-only. Director: Jason Kleber."),
    dict(name="Kendallville Spring Showcase", dates="Apr 23\u201325, 2027", month="April",
         city="Kendallville", facility="Kendallville Outdoor Recreation Complex, 524 S. Allen Chapel Road",
         ages="12U\u201314U", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/kendallville-spring-showcase/",
         note="Director: Jason Meade."),
    dict(name="USA Softball of Indiana Spring Starter", dates="Apr 24\u201325, 2027", month="April",
         city="Jasper", facility="Jasper Youth Sports Complex",
         ages="9U\u201314U", tags=["10u", "12u", "14u"],
         org="USA Softball", fee="$295\u2013$408",
         link="https://in.registerplay.com/pages/events",
         note="No gate fee. Teams must be sanctioned with USA Softball of Indiana."),
    dict(name="LOVE AND HOPE 4 AUTISM 4GG", dates="Apr 24\u201325, 2027", month="April",
         city="Boonville", facility="Boonville Youth Park, 400 N. Pine Street",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/love-and-hope-4-autisim-4gg/",
         note="4 games guaranteed. Director: Clint Sefton (Prime Time FP)."),
    dict(name="USSSA 17th Annual Spring Slam NIT 3X Points", dates="Apr 30\u2013May 2, 2027", month="April",
         city="Greensburg / Shelbyville", facility="Decatur County Youth Sports Complex (Greensburg) & Blue River Memorial Park (Shelbyville)",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-spring-slam/",
         note="Director: Tim Foster."),
    dict(name="Swingo De Mayo", dates="Apr 30\u2013May 2, 2027", month="April",
         city="Lafayette", facility="Crosser Sports Complex, 2200 Breckenridge St",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/swingo-de-mayo-2/",
         note="Director: Mark Feller."),
    dict(name="5th Annual Ed Loweth Memorial -Super C", dates="Apr 30\u2013May 2, 2027", month="April",
         city="Columbus / Seymour", facility="Dunn Stadium (Columbus) & Kasting Park (Seymour)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/5th-annual-ed-loweth-memorial-super-c/",
         note="Director: Jason Kleber."),
    dict(name="\u201cBig League\u201d Bubble Bash", dates="Apr 30\u2013May 2, 2027", month="April",
         city="Rochester", facility="Blacketor Sports Complex, 311 Blacketor Dr.",
         ages="9U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$394",
         link="https://infastpitch.usssa.com/event/big-league-bubble-bash/",
         note="Director: Mark Feller."),
    dict(name="11th Annual 2X points Battle of the Rings C Only", dates="Apr 30\u2013May 2, 2027", month="April",
         city="Fishers", facility="HSE - Olio Fields, 14181 126th Street",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$460",
         link="https://infastpitch.usssa.com/event/11th-annual-2x-points-battle-of-the-rings-c-only-2/",
         note="C-only ring event. Director: Jason Kleber."),
    dict(name="Fastpitch Fever \u2013 Class C Only (USFA)", dates="Apr 23\u201325, 2027", month="April",
         city="Logansport", facility="Facility on registration page",
         ages="8U\u201314U (Class C)", tags=["10u", "12u", "14u"],
         org="USFA (Northern Indiana)", fee="Check the registration page",
         link="https://softballtourneys.com/tournaments/usfa-fastpitch-fever-class-c-only",
         note="Class C only, 2 pool to double elimination, ring awards. Registration deadline Apr 20, 2027. Directors: Brian and Lori Knipp. Verified Dec 13, 2026."),
    dict(name="Springtide 7 (USFA)", dates="Apr 23\u201325, 2027", month="April",
         city="Highland / Dyer", facility="Two venues \u2014 see registration page",
         ages="9U\u201314U", tags=["10u", "12u", "14u"],
         org="USFA (Northern Indiana)", fee="Check the registration page",
         link="https://softballtourneys.com/tournaments/usfa-springtide-7-7gg",
         note="7 games guaranteed, ring awards. Team gate fee $300. Registration deadline Apr 20, 2027. Director: Brian Knipp. Verified Dec 13, 2026."),
    dict(name="SOFTBALL DE MAYO 4GG", dates="May 1\u20132, 2027", month="May",
         city="Boonville", facility="Boonville Youth Park & Newburgh Sports Complex",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/softball-de-mayo-3x-points-4gg/",
         note="4 games guaranteed. Director: Clint Sefton (Prime Time FP)."),
    dict(name="Bases Loaded", dates="May 1\u20132, 2027", month="May",
         city="Elkhart", facility="Riverview Park, 340 Riverview Ave",
         ages="8U\u201315U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$125\u2013$275",
         link="https://infastpitch.usssa.com/event/bases-loaded/",
         note="Director: Kentuckiana Elite. Added and verified Dec 18, 2026."),
    dict(name="27th Annual Mother\u2019s Day Classic", dates="May 7\u20139, 2027", month="May",
         city="Columbus", facility="Clifty Park & Dunn Stadium",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/27th-annual-mothers-day-classic/",
         note="Director: Tim Foster."),
    dict(name="Mama Bear Bash", dates="May 7\u20139, 2027", month="May",
         city="Portage", facility="Imagination Glen Park, 2275 McCool Road",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/mama-bear-bash/",
         note="Director: Mark Feller."),
    dict(name="14th Annual Mother\u2019s Day Classic", dates="May 7\u20139, 2027", month="May",
         city="Shelbyville", facility="Blue River Memorial Park (Shelbyville) & Decatur County Youth Sports Complex (Greensburg)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/14th-annual-mothers-day-classic/",
         note="Director: Jason Kleber."),
    dict(name="Mother\u2019s Day Mania", dates="May 7\u20139, 2027", month="May",
         city="Syracuse", facility="Harold Schrock Athletic Complex, 12166 N Kern Rd",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473",
         link="https://infastpitch.usssa.com/event/mothers-day-madness/",
         note="Director: Mark Feller."),
    dict(name="Kendallville Mother\u2019s Day Showcase", dates="May 7\u20139, 2027", month="May",
         city="Kendallville", facility="Kendallville Outdoor Recreation Complex, 524 S. Allen Chapel Road",
         ages="12U\u201314U", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/kendallville-mothers-day-showcase/",
         note="Director: Jason Meade."),
    dict(name="QUEEN OF DIAMONDS 5GG", dates="May 7\u20139, 2027", month="May",
         city="Yorktown", facility="Yorktown Sports Park, S. 600 W. Rd.",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$310\u2013$494",
         link="https://infastpitch.usssa.com/event/queen-of-diamonds-5gg/",
         note="5 games guaranteed. Director: John Reynolds."),
    dict(name="PGF Spring Showdown", dates="May 8\u20139, 2027", month="May",
         city="Crown Point", facility="Crown Point Sports Complex, 1313 E North St",
         ages="10U, 12U", tags=["10u", "12u"],
         org="PGF (Premier Girls Fastpitch)", fee="$850",
         link="https://softball.tournamentconnect.premiergirlsfastpitch.com/events/register/tournaments/provider/premiergirlsfastpitch",
         note="4+ games guaranteed, 3 pool to single elimination. Entry deadline Apr 30, 2027. Gate: adults $15/day or $25 tournament pass; students/seniors $10/$15. Register on the official PGF list (PGF publishes no per-event page). Verified Dec 13, 2026 on the official PGF registration list."),
    dict(name="7th Annual Mother\u2019s Day Runs-N-Roses", dates="May 8, 2027", month="May",
         city="Terre Haute", facility="Wabash Valley Girls Softball League, 2601 North 19th Street",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/7th-annual-mothers-day-runs-n-roses/",
         note="One-day event. Director: Jason Kleber."),
    dict(name="HITTING BOMBS FOR MOM (SAT ONLY)", dates="May 8, 2027", month="May",
         city="Newburgh", facility="Newburgh Sports Complex, 5433 Vann Road",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/hitting-bombs-for-mom-sat-only/",
         note="One-day event (Saturday only). Director: Clint Sefton (Prime Time FP)."),
    dict(name="Battle For Mom", dates="May 8\u20139, 2027", month="May",
         city="Elkhart", facility="Riverview Park, 340 Riverview Ave",
         ages="8U\u201315U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$125\u2013$275",
         link="https://infastpitch.usssa.com/event/battle-for-mom/",
         note="Director: Kentuckiana Elite. Added and verified Dec 25, 2026."),
    dict(name="16th Annual Thunder Classic", dates="May 14\u201316, 2027", month="May",
         city="Seymour", facility="Freeman Field Complex, Kasting Park & Kessler Park",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/16th-annual-thunder-classic/",
         note="Director: Jason Kleber."),
    dict(name="7th Annual USSSA Dudley Classic $750 3X points", dates="May 14\u201316, 2027", month="May",
         city="Columbus", facility="Clifty Park, Lincoln Park & Dunn Stadium (Columbus), Blue River Memorial Park (Shelbyville)",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/7th-annual-usssa-dudley-classic-750-to-winners/",
         note="Director: Tim Foster."),
    dict(name="Easton Classic", dates="May 14\u201316, 2027", month="May",
         city="Warsaw", facility="CCAC, 3215 W Old Rd 30",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/easton-classic-2/",
         note="Director: Mark Feller."),
    dict(name="Great Lakes Bash (Heartland Park)", dates="May 14\u201316, 2027", month="May",
         city="Dyer", facility="Heartland Sports Complex, 10600 White Oak Ave",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/great-lakes-bash-2/",
         note="Director: Mark Feller."),
    dict(name="9th Annual USSSA May Mayhem", dates="May 14\u201316, 2027", month="May",
         city="Indianapolis", facility="Center Grove Lassie League (Greenwood) & Winslow Sports Complex (Bloomington)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/9th-annual-usssa-may-mayhem/",
         note="Director: Jason Kleber."),
    dict(name="SALUTE THE TROOPS 4GG", dates="May 15\u201316, 2027", month="May",
         city="Evansville / Henderson", facility="Deaconess Sports Park (Evansville) & Deaconess Henderson Sports Complex (Henderson, KY)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/salute-the-troops-2x-points-4gg/",
         note="4 games guaranteed. Director: Clint Sefton (Prime Time FP)."),
    dict(name="USSSA Fastpitch Frenzy", dates="May 21\u201323, 2027", month="May",
         city="Shelbyville", facility="Shelbyville",
         ages="10U, 12U, 14U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://www.commitbound.com/softball/tournaments/event/cw2myeccme2v0oq80",
         note="Pool play then single-elimination bracket."),
    dict(name="Spring Swing Invitational (Central Park)", dates="May 21\u201323, 2027", month="May",
         city="Dyer", facility="Central Park & Heartland Sports Complex",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/spring-swing-invitational-central-park/",
         note="Director: Mark Feller."),
    dict(name="The Sandlot", dates="May 21\u201323, 2027", month="May",
         city="Delphi", facility="Abby and Libby Memorial Park, 6062 St. Road 218 West",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/the-sandlot-2/",
         note="Director: Mark Feller."),
    dict(name="6th Annual USSSA Fallen Officer Memorial", dates="May 21\u201323, 2027", month="May",
         city="Terre Haute", facility="Wabash Valley Girls Softball League & Terre Haute South Vigo High School",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/6th-annual-usssa-fallen-officer-memorial/",
         note="Director: Jason Kleber."),
    dict(name="Toon Squad Showdown", dates="May 21\u201323, 2027", month="May",
         city="Greenwood", facility="Center Grove Lassie League (Greenwood), Dunn Stadium (Columbus), Decatur County Youth Sports Complex (Greensburg) & Kasting Park (Seymour)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/12th-annual-2x-points-battle-of-the-rings-c-only/",
         note="Director: Jason Kleber."),
    dict(name="QUEENS OF THE TRI-STATE 3X POINTS NIT 4GG", dates="May 22\u201323, 2027", month="May",
         city="Evansville / Henderson", facility="Deaconess Sports Park (Evansville) & Deaconess Henderson Sports Complex (Henderson, KY)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (NIT)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/queens-of-the-tri-state-4x-points-4gg/",
         note="4 games guaranteed. Director: Clint Sefton (Prime Time FP)."),
    dict(name="USSSA Super 7", dates="May 28\u201330, 2027", month="May",
         city="Columbus", facility="Clifty Park, Lincoln Park & Dunn Stadium",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-super-7-2/",
         note="Director: Tim Foster."),
    dict(name="Legends of the Lakes (Heartland Park)", dates="May 28\u201330, 2027", month="May",
         city="Dyer", facility="Heartland Sports Complex, 10600 White Oak Ave",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/legends-of-the-lakes-heartland-park/",
         note="Director: Mark Feller."),
    dict(name="9th Annual Memorial Day 7 game", dates="May 28\u201330, 2027", month="May",
         city="Greenwood", facility="Center Grove Lassie League, 110 Morgantown Road",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$245\u2013$575",
         link="https://infastpitch.usssa.com/event/9th-annual-memorial-day-7-game/",
         note="7 games guaranteed. Director: Jason Kleber."),
    dict(name="Salute to Freedom", dates="May 28\u201330, 2027", month="May",
         city="Decatur", facility="REV Sports Complex, 1320 N. Washington St.",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473",
         link="https://infastpitch.usssa.com/event/memorial-madness/",
         note="Director: Mark Feller."),
    dict(name="2nd Annual BRING THE THUNDER C ONLY", dates="May 29\u201330, 2027", month="May",
         city="Greenfield", facility="Brandywine Park, 900 E Davis Rd.",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$445",
         link="https://infastpitch.usssa.com/event/2nd-annual-bring-the-thunder-c-only/",
         note="C-only. Director: John Reynolds."),
    dict(name="Indiana USSSA 8U\u201314U State Tournament (4X Points)", dates="June 4\u20136, 2027", month="June",
         city="Columbus / Greensburg", facility="Ceraland, Clifty Park, Lincoln Park, Dunn Stadium & Decatur County",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (State Tournament)", fee="$450",
         link="https://infastpitch.usssa.com/event/indiana-usssa-state-championships-4/",
         note="Brackets seeded on points. Gate: weekend pass $25, daily $15, under 12 free."),
    dict(name="DeMarini\u2019s Field of Dreams", dates="June 4\u20136, 2027", month="June",
         city="Warsaw", facility="CCAC, 3215 W Old Rd 30",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/demarinis-field-of-dreams/",
         note="Director: Mark Feller."),
    dict(name="NWI Showdown (Heartland Park)", dates="June 4\u20136, 2027", month="June",
         city="Dyer", facility="Heartland Sports Complex, 10600 White Oak Ave",
         ages="10U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/nwi-showdown/",
         note="Director: Mark Feller."),
    dict(name="9th Annual Tri-State Cup (C-Only)", dates="June 4\u20136, 2027", month="June",
         city="Shelbyville", facility="Blue River Memorial Park, Sunrise Park & Shelbyville High School",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/9th-annual-tri-state-cup-c-only/",
         note="C-only. Director: Jason Kleber."),
    dict(name="THE BEAST NO CLOCK 5 INNING GAMES", dates="June 4\u20136, 2027", month="June",
         city="Yorktown", facility="Yorktown Sports Park, S. 600 W. Rd.",
         ages="12U\u2013HS", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$457",
         link="https://infastpitch.usssa.com/event/the-beast-no-clock-5-inning-games/",
         note="No-clock, 5-inning games."),
    dict(name="SUMMER SLAM 4GG", dates="June 5\u20136, 2027", month="June",
         city="Newburgh", facility="Vann Road Park (Newburgh) & Boonville Youth Park (Boonville)",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/summer-slam-4gg/",
         note="4 games guaranteed. Director: Clint Sefton (Prime Time FP)."),
    dict(name="Heat Unleashed", dates="June 5\u20136, 2027", month="June",
         city="Elkhart", facility="Riverview Park, 340 Riverview Ave",
         ages="8U\u201315U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$125\u2013$275",
         link="https://infastpitch.usssa.com/event/heat-unleashed/",
         note="Director: Kentuckiana Elite. Added and verified Dec 25, 2026."),
    dict(name="USSSA Marucci Softball Classic NIT 2X Points", dates="June 11\u201313, 2027", month="June",
         city="Shelbyville / Greenwood", facility="Blue River Memorial Park, Center Grove Lassie League, Sunrise Park & Shelbyville HS",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="$450",
         link="https://infastpitch.usssa.com/event/usssa-marucci-softball-classic/"),
    dict(name="PGF 12th Annual Top 50 Showcase", dates="June 11\u201313, 2027", month="June",
         city="South Bend", facility="Melissa Cook Stadium (Notre Dame), Byers Softball Complex, Newton Park (Lakeville), St. Mary\u2019s College, Edwardsburg Sports Complex (MI)",
         ages="12U, 14U, 16U, 18U", tags=["12u", "14u"],
         org="PGF (Premier Girls Fastpitch)", fee="12U $820; 14U/16U/18U $1,499 (gate included)",
         note="5-game guarantee. Camp June 10 at Byers, $275. 24 teams max in 12U; 100 teams total across 14U\u201318U.",
         link="https://www.tourney-magic.com/softball/t/pgf-12th-annual-top-50-showcase-south-bend-in-2027-292c87f3"),
    dict(name="Diamond Domination", dates="June 12\u201313, 2027", month="June",
         city="Elkhart", facility="Riverview Park, 340 Riverview Ave",
         ages="8U\u201315U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$125\u2013$275",
         link="https://infastpitch.usssa.com/event/diamond-domination/",
         note="Director: Kentuckiana Elite. Added and verified Dec 25, 2026."),
    dict(name="The Girls of Summer", dates="June 11\u201313, 2027", month="June",
         city="Portage", facility="Imagination Glen Park (Portage) & Aim-Hi Field of Dreams (Logansport)",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/june-jam/",
         note="Director: Mark Feller."),
    dict(name="Lightning Bug Bash", dates="June 11\u201313, 2027", month="June",
         city="Delphi", facility="Abby and Libby Memorial Park (Delphi) & Aim-Hi Field of Dreams (Logansport)",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/lightning-bug-bash/",
         note="Director: Mark Feller."),
    dict(name="Indiana USSSA C State", dates="June 11\u201313, 2027", month="June",
         city="Shelbyville / Greenwood / Greensburg", facility="Blue River Memorial Park & Sunrise Park (Shelbyville), Center Grove Lassie League (Greenwood), Decatur County Youth Sports Complex (Greensburg)",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (State)", fee="$245\u2013$450",
         link="https://infastpitch.usssa.com/event/indiana-usssa-c-state-4/",
         note="C-division state tournament. Director: Jason Kleber."),
    dict(name="Northern Indiana C State (Friday Midday Start)", dates="June 18\u201320, 2027", month="June",
         city="Dyer", facility="Central Park & Heartland Sports Complex",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (State)", fee="$425",
         link="https://www.truetourney.com/event/northern-indiana-c-state-friday-midday-start-416090",
         note="3 games guaranteed. Director: Mark Feller."),
    dict(name="USSSA 9th Annual Stars and Stripes", dates="June 18\u201320, 2027", month="June",
         city="Greenwood", facility="Center Grove Lassie League (Greenwood) & Indy Sports Park (Indianapolis)",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-9th-annual-stars-and-stripes/",
         note="Director: Tim Foster."),
    dict(name="USSSA 16U and 18U State Championship 4X Points", dates="June 18\u201320, 2027", month="June",
         city="Indianapolis", facility="Indy Sports Park, 6701 S. Harding Street",
         ages="16U, 18U", tags=[],
         org="USSSA (State)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/usssa-16u-and-18u-state-championship/",
         note="Director: Tim Foster."),
    dict(name="Northern Indiana B State (Friday Midday Start)", dates="June 18\u201320, 2027", month="June",
         city="Dyer", facility="Central Park & Heartland Sports Complex",
         ages="Check the registration page", tags=[],
         org="USSSA (State)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/northern-indiana-b-state-friday-morning-start/",
         note="Director: Mark Feller."),
    dict(name="11th Annual Big League Blowout", dates="June 18\u201320, 2027", month="June",
         city="Shelbyville", facility="Blue River Memorial Park, Sunrise Park & Shelbyville High School",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/11th-annual-stars-and-strikes/",
         note="Director: Jason Kleber."),
    dict(name="10th Annual USSSA Border Wars 2x points", dates="June 18\u201320, 2027", month="June",
         city="Terre Haute", facility="Wabash Valley Girls Softball League, 2601 North 19th Street",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/10th-annual-usssa-border-wars-2x-points/",
         note="Director: Jason Kleber."),
    dict(name="MIDWEST CLASSIC-NO CLOCK", dates="June 18\u201320, 2027", month="June",
         city="Columbus", facility="Dunn Stadium, 876 Spears Street",
         ages="9U\u201313U", tags=["10u", "12u"],
         org="USSSA (Qualifier)", fee="$394",
         link="https://infastpitch.usssa.com/event/2nd-annual-midwest-classic-c-only/",
         note="No-clock games. Director: John Reynolds."),
    dict(name="USA Softball Indiana Tri-State Region Championship", dates="June 19\u201320, 2027", month="June",
         city="Jasper", facility="Jasper",
         ages="Check the registration page", tags=[],
         org="USA Softball", fee="Check the registration page",
         link="https://in.registerplay.com/pages/events",
         note="2 pool to double elimination, 100 minutes for bracket play, 7-inning championship game."),
    dict(name="DINGERS FOR DAD 4GG", dates="June 19\u201320, 2027", month="June",
         city="Evansville", facility="Deaconess Sports Park, 4300 Heckel Rd",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/dingers-for-dad-sat-only/",
         note="4 games guaranteed. Director: Clint Sefton (Prime Time FP)."),
    dict(name="PGF Midwest Sparkler Showcase", dates="June 25\u201327, 2027", month="June",
         city="Evansville", facility="Evansville Sports Complex (Deaconess), 4300 Heckel Rd",
         ages="12U, 14U, 16U, 18U", tags=["12u", "14u"],
         org="PGF (Premier Girls Fastpitch)", fee="12U $525; 14U/16U/18U $895",
         link="https://softball.tournamentconnect.premiergirlsfastpitch.com/events/register/tournaments/provider/premiergirlsfastpitch",
         note="4th annual. 5+ games guaranteed; bracket format not published on the PGF listing. Entry deadline June 20, 2027. Gate: $15/day or $30 pass; seniors $10/$20; kids 10 and under free. Stay-to-play event. Register on the official PGF list (PGF publishes no per-event page). Verified Dec 13, 2026 on the official PGF registration list."),
    dict(name="Bash Championships (BT Bash Tournaments)", dates="June 25\u201327, 2027", month="June",
         city="South Bend / Granger", facility="Multiple fields",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="BT Bash Tournaments (independent)", fee="$499",
         link="https://www.facebook.com/bashtournaments/posts/pfbid028u27DEbzJasMhPoyKFM9PTYWW7oWe9TKXGNiaZ9QDvJJzXC4YjGB51UgAb5ufiUxl",
         note="5-game guarantee, college camp and skills day June 24, two umpires per game, no pay at the plate."),
    dict(name="Indiana USSSA 10th Firecracker NIT Dbl Pts 6X", dates="June 25\u201327, 2027", month="June",
         city="Columbus", facility="Clifty Park, Lincoln Park & Dunn Stadium (Columbus), Kasting Park (Seymour)",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/indiana-usssa-10th-annual-stars-and-stripes/",
         note="Director: Tim Foster."),
    dict(name="Game Day USA", dates="June 25\u201327, 2027", month="June",
         city="Warsaw", facility="CCAC, 3215 W Old Rd 30",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/game-day-usa/",
         note="Director: Mark Feller."),
    dict(name="Mid Summer Classic (Central Park)", dates="June 25\u201327, 2027", month="June",
         city="Dyer", facility="Central Park & Heartland Sports Complex",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/event/mid-summer-classic-central-park/",
         note="Director: Mark Feller."),
    dict(name="USSSA 9th Annual Firecracker Spectacular", dates="June 25\u201327, 2027", month="June",
         city="Greenwood / Shelbyville", facility="Center Grove Lassie League (Greenwood), Blue River Memorial Park & Sunrise Park (Shelbyville)",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/usssa-9th-annual-firecracker-spectacular/",
         note="Director: Jason Kleber."),
    dict(name="USSSA Looney Toon Classics", dates="June 25, 2027", month="June",
         city="Fishers", facility="Fishers",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/events/",
         note="Listed on USSSA Indiana's lodging calendar; details on the registration page."),
    dict(name="BE A LEGEND (VISIT HOLIDAY WORLD)", dates="June 26\u201327, 2027", month="June",
         city="Jasper", facility="Jasper Youth Sports Complex, 1401 West 12th Ave",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$366",
         link="https://infastpitch.usssa.com/event/be-a-legend-visit-holiday-world/",
         note="Director: Clint Sefton (Prime Time FP)."),
    dict(name="Liberty Bell Bash", dates="July 2\u20134, 2027", month="July",
         city="Syracuse", facility="Harold Schrock Athletic Complex, 12166 N Kern Rd",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473",
         link="https://infastpitch.usssa.com/event/liberty-bell-bash/",
         note="Director: Mark Feller."),
    dict(name="11th Annual Summer Sizzler (C-ONLY)", dates="July 3, 2027", month="July",
         city="Columbus", facility="Ceraland Sports Complex, 3989 South 525 East",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$350",
         link="https://infastpitch.usssa.com/event/11th-annual-summer-sizzler-c-only/",
         note="One-day, C-only. Director: Jason Kleber."),
    dict(name="Freedom Fest", dates="July 3\u20134, 2027", month="July",
         city="Elkhart", facility="Riverview Park, 340 Riverview Ave",
         ages="8U\u201315U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$125\u2013$275",
         link="https://infastpitch.usssa.com/event/freedom-fest/",
         note="Director: Kentuckiana Elite. Added and verified Dec 25, 2026."),
    dict(name="USSSA Great Lakes Nationals", dates="July 5\u201310, 2027", month="July",
         city="Evansville", facility="Deaconess Sports Park (Evansville), Jack C. Fisher Park (Owensboro, KY) & Deaconess Henderson Sports Complex (Henderson, KY)",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Nationals)", fee="$720",
         link="https://infastpitch.usssa.com/event/usssa-great-lakes-nationals-4/",
         note="National championship event. Director: Tim Foster."),
    dict(name="Shamrock Invitational (Friday Morning Start)", dates="July 9\u201311, 2027", month="July",
         city="South Bend", facility="Maurice Matthys Ball Park",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$475",
         link="https://www.truetourney.com/event/shamrock-invitational-friday-morning-start-416562",
         note="4 games guaranteed, pool to single elimination. Director: Mark Feller."),
    dict(name="Hoosier Invitational", dates="July 9\u201311, 2027", month="July",
         city="Bloomington", facility="Winslow Sports Complex & Twin Lakes Complex",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="$615",
         link="https://infastpitch.usssa.com/event/hoosier-invitational-3/",
         note="Director: Mark Feller."),
    dict(name="8th Annual Summer Slam B Division and C division", dates="July 9\u201311, 2027", month="July",
         city="Fishers", facility="HSE - Olio Fields (Fishers) & Blue River Memorial Park (Shelbyville)",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/8th-annual-summer-slam-b-division-and-c-division/",
         note="B and C divisions. Director: Jason Kleber."),
    dict(name="9th Annual Bring on the Heat C-ONLY", dates="July 9\u201311, 2027", month="July",
         city="Columbus", facility="Dunn Stadium, 876 Spears Street",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/9th-annual-bring-on-the-heat-c-only/",
         note="C-only. Director: Jason Kleber."),
    dict(name="STARS AND STRIPES 4GG", dates="July 10\u201311, 2027", month="July",
         city="Newburgh", facility="Newburgh Sports Complex (Newburgh) & Boonville Youth Park (Boonville)",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/stars-and-stripes-4gg/",
         note="4 games guaranteed. Director: Clint Sefton (Prime Time FP)."),
    dict(name="Diamond Supremacy", dates="July 10\u201311, 2027", month="July",
         city="Elkhart", facility="Riverview Park, 340 Riverview Ave",
         ages="8U\u201315U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$125\u2013$275",
         link="https://infastpitch.usssa.com/event/diamond-supremacy/",
         note="Director: Kentuckiana Elite. Added and verified Dec 25, 2026."),
    dict(name="Alliance Fastpitch Championship Series (AFCS)", dates="July 12\u201330, 2027", month="July",
         city="Westfield / Kokomo / Noblesville", facility="Grand Park, Championship Park & Noblesville Park",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="Alliance Fastpitch", fee="$1,395 (10U/11U qualified) \u00b7 $2,295 (12U qualified) \u00b7 $2,750 (14U\u201318U qualified)",
         link="https://thealliancefastpitch.com/afcs-2027/",
         note="Hosted by Bullpen Tournaments. Qualification required \u2014 teams earn berths through Alliance league championships and qualifiers. 10U/11U/12U July 12\u201319; 16U/18U July 18\u201325; 14U July 23\u201330. All athletes and coaches must be Alliance Fastpitch members."),
    dict(name="NSA Northern World Series", dates="July 13\u201318, 2027", month="July",
         city="Northwest Indiana", facility="Crown Point Sportsplex, Central Park (Dyer), Kesling Park (LaPorte), Rohrman Park (Schererville)",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="NSA", fee="$900 ($600 entry + $300 deposit, includes gate); 8U Modified $600 total",
         link="https://nsanorth.com/products/2027-nsa-northern-world-series-fastpitch-tournament",
         note="~150+ teams expected. Entry deadline July 1, 2027. $100 early-payment discount if paid in full by Mar 10, 2027. All games Central Time."),
    dict(name="Little League Softball Central Region Tournament", dates="Jul 16\u201321, 2027", month="July",
         city="Whitestown", facility="Little League Central Region Complex, 7185 S. Indianapolis Rd",
         ages="Little League Softball, ages 10\u201312 (Majors)",
         org="Little League International", fee="No entry fee",
         link="https://www.littleleague.org/news/2027-little-league-u-s-region-and-world-series-tournament-dates-announced/",
         tags=["10u", "12u"], link_label="Details \u2192",
         note="Regional championship \u2014 not an open registration event; teams qualify by winning their state tournament. Winner advances to the Little League Softball World Series, Aug 1\u20138, 2027, in Greenville, North Carolina. Dates are anticipated and subject to change (Little League, Aug 31, 2026)."),
    dict(name="PGF Super 7 Elite Showcase", dates="July 16\u201318, 2027", month="July",
         city="Evansville", facility="Evansville Sports Complex (Deaconess), 4300 Heckel Rd",
         ages="14U, 16U, 18U", tags=["14u"],
         org="PGF (Premier Girls Fastpitch)", fee="$925",
         link="https://softball.tournamentconnect.premiergirlsfastpitch.com/events/register/tournaments/provider/premiergirlsfastpitch",
         note="8th annual. 4+ games guaranteed; bracket format not published on the PGF listing. Entry deadline July 11, 2027. Gate: $15/day or $30 pass; students/seniors $10/$20. Stay-to-play event. Register on the official PGF list (PGF publishes no per-event page). Verified Dec 13, 2026 on the official PGF registration list."),
    dict(name="3rd Annual Summer Blast", dates="July 16\u201318, 2027", month="July",
         city="Greensburg", facility="Decatur County Youth Sports Complex",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/3rd-annual-summer-blast-2/",
         note="Director: Tim Foster."),
    dict(name="8th Annual USSSA Midwest Classic", dates="July 16\u201318, 2027", month="July",
         city="Terre Haute", facility="Wabash Valley Girls Softball League, 2601 North 19th Street",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/8th-annual-usssa-midwest-classic/",
         note="Director: Jason Kleber."),
    dict(name="Dog Days of Summer", dates="July 16\u201318, 2027", month="July",
         city="Syracuse", facility="Harold Schrock Athletic Complex, 12166 N Kern Rd",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$473",
         link="https://infastpitch.usssa.com/event/dog-days-of-summer/",
         note="Director: Mark Feller."),
    dict(name="REC ALL STAR SUMMER SHOWDOWN", dates="July 16\u201318, 2027", month="July",
         city="Columbus", facility="Dunn Stadium, 876 Spears Street",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$378",
         link="https://infastpitch.usssa.com/event/rec-all-star-summer-showdown/",
         note="Rec all-star divisions. Director: John Reynolds."),
    dict(name="CHRISTMAS IN JULY (VISIT HOLIDAY WORLD)", dates="July 17\u201318, 2027", month="July",
         city="Jasper", facility="Jasper Youth Sports Complex, 1401 West 12th Ave",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$366",
         link="https://infastpitch.usssa.com/event/christmas-in-julyvisit-holiday-world/",
         note="Director: Clint Sefton (Prime Time FP)."),
    dict(name="19th Annual Back 2 School Bash", dates="July 18, 2027", month="July",
         city="Seymour", facility="Seymour",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://infastpitch.usssa.com/events/",
         note="Listed on USSSA Indiana's lodging calendar; details on the registration page."),
    dict(name="REC All Star State Championship", dates="July 23\u201325, 2027", month="July",
         city="Columbus", facility="Dunn Stadium",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA", fee="$395",
         link="https://thetourneylist.com/tournaments/softball/rec-all-star-state-championship-027ee4f1b5",
         note="Director: John Reynolds."),
    dict(name="USSSA Circle City Classic", dates="July 23\u201325, 2027", month="July",
         city="Brownsburg", facility="Canes Midwest Sports Complex, 10440 US Hwy 136",
         ages="Check the registration page", tags=[],
         org="USSSA (Qualifier)", fee="$450",
         link="https://infastpitch.usssa.com/event/usssa-circle-city-classic/",
         note="Director: Tim Foster."),
    dict(name="5th Annual Farewell to Summer 2027", dates="July 23\u201325, 2027", month="July",
         city="Seymour", facility="Kasting Park, 800 Kasting Road",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/5th-annual-farewell-to-summer-2026/",
         note="Director: Jason Kleber."),
    dict(name="6th Annual USSSA OFF The wall", dates="July 23\u201325, 2027", month="July",
         city="Shelbyville", facility="Blue River Memorial Park & Sunrise Park",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/6th-annual-usssa-off-the-wall/",
         note="Director: Jason Kleber."),
    dict(name="LAST BATS", dates="July 24\u201325, 2027", month="July",
         city="Evansville", facility="Deaconess Sports Park, 4300 Heckel Rd",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$250\u2013$425",
         link="https://infastpitch.usssa.com/event/last-bats-2/",
         note="Director: Clint Sefton (Prime Time FP)."),
    dict(name="Toon Town Throwdown (Looney Tunes Ring event)", dates="July 30\u2013Aug 1, 2027", month="July",
         city="Crown Point", facility="Crown Point Sportsplex, 1313 E. North St.",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$667",
         link="https://infastpitch.usssa.com/event/high-5-heatwave-classic-5-game-guarantee/",
         note="Ring event. Director: Mark Feller."),
    dict(name="ALL STAR NATIONAL CHAMPIONSHIP", dates="July 30\u2013Aug 1, 2027", month="July",
         city="Columbus", facility="Dunn Stadium, 876 Spears Street",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$399",
         link="https://infastpitch.usssa.com/event/all-star-world-series/",
         note="Director: John Reynolds."),
    dict(name="Great Lakes Premier Fall Showcase", dates="Oct 23\u201324, 2027", month="October",
         city="Westfield", facility="Grand Park, Greenwood Sports Park, Championship Park (Kokomo) & Monon Sports Complex",
         ages="12U\u201318U", tags=["12u", "14u"],
         org="Prep Fastpitch / D1 Fastpitch (showcase)", fee="12U $825; 14U $1,125; 16U\u201318U $1,195",
         link="https://www.prepfastpitchtournaments.com/page/show/9492246-great-lakes-fall-showcase",
         note="5 showcase games, 90-minute finish-the-inning, college coaches in attendance. Limited to ~140 teams."),
]

# Dec 16/21, 2026 bounce/stale fix: the Dec 11-13 and Dec 18-20 events have
# been played; drop them so the calendar/tournaments pages lead with
# upcoming events (180 upcoming; copy below says 180).
TOURNAMENTS = [e for e in TOURNAMENTS if not e["dates"].startswith(("Dec 11", "Dec 18"))]

MONTHS = ["December", "January", "February", "March", "April", "May", "June", "July", "August", "September", "October"]
# December events are 2026; every other month on the calendar is 2027.
MONTH_YEAR = {"December": "2026"}

# hotels page hubs: city -> anchor on hotels.html (nearest hub with listings)
HOTEL_HUB = {
    "Indianapolis": "indianapolis-westfield",
    "Westfield": "indianapolis-westfield",
    "Noblesville": "indianapolis-westfield",
    "Greenwood": "indianapolis-westfield",
    "Shelbyville": "indianapolis-westfield",
    "Kokomo": "indianapolis-westfield",
    "Fort Wayne": "fort-wayne",
    "Evansville": "evansville",
    "South Bend": "south-bend",
    "Granger": "south-bend",
    "Columbus": "columbus",
    "Bloomington": "columbus",
    "Greensburg": "columbus",
    "Seymour": "columbus",
    "Jasper": "evansville",
    "Lebanon": "indianapolis-westfield",
    "Lafayette": "indianapolis-westfield",
    "Whitestown": "indianapolis-westfield",
}

def hotel_link(e):
    first = e["city"].split("/")[0].split(",")[0].strip()
    hub = HOTEL_HUB.get(first)
    return "hotels.html#" + hub if hub else "hotels.html"

# Expedia city hotel searches (Dec 10, 2026, Eric: same setup as baseball).
# Tracked Expedia Creator links, one per city — copied verbatim from the
# baseball directory's live tournaments page HOTELS map (same shared
# Creator account, camref 1100l6A87P / creativeref 1100l68075, one adref
# per city). The landing page is an Expedia Hotel-Search for the city with
# a sample Jun 4-5, 2027 weekend; families change dates on Expedia. No new
# codes needed generating — baseball's 16 cover softball's geography
# except Jasper (nearest codes ~1 hr away), which keeps the hotels.html
# fallback.
EXPEDIA_CITY_LINKS = {
    "Brownsburg": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DBrownsburg%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D55072%26latLong%3D39.843374%252C-86.397781%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZHqLddVJt",
    "Clarksville": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DClarksville%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D9727%26latLong%3D38.296733%252C-85.759929%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZ8TqyXOp8",
    "Columbus": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DColumbus%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D6059773%26latLong%3D39.201441%252C-85.92138%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZNbaRM1CP",
    "Covington": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DCovington%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D3000435899%26latLong%3D40.140335%252C-87.395691%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZANInzRlY",
    "Crown Point": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DCrown%2BPoint%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D94141%26latLong%3D41.416981%252C-87.365313%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZVLtZc0DZ",
    "Evansville": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DEvansville%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D1179%26latLong%3D37.971335%252C-87.56942%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZXLAyk_RS",
    "Fort Wayne": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DFort%2BWayne%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D1268%26latLong%3D41.079273%252C-85.139351%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZdK3oi1tb",
    "Greenwood": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DGreenwood%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D8046%26latLong%3D39.613659%252C-86.106651%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZTr0dRw2c",
    "Indianapolis": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DIndianapolis%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D1598%26latLong%3D39.768402%252C-86.158066%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZqiS4ew0_",
    "Kokomo": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DKokomo%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D6059761%26latLong%3D40.486427%252C-86.133606%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZ2S5gPBKv",
    "Lafayette": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DLafayette%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D6059760%26latLong%3D40.416702%252C-86.87529%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZhRSuiD8T",
    "Michigan City": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DMichigan%2BCity%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D8727%26latLong%3D41.707539%252C-86.895027%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZ8maRyNuo",
    "North Vernon": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DNorth%2BVernon%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D55874%26latLong%3D39.006165%252C-85.623581%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZmRyIKmI_",
    "South Bend": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DSouth%2BBend%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D6023340%26latLong%3D41.676365%252C-86.251953%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZuHTPVnp9",
    "Warsaw": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DWarsaw%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D6212969%26latLong%3D41.238102%252C-85.853054%26startDate%3D2027-06-04%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1%26sort%3DRECOMMENDED&camref=1100l6A87P&creativeref=1100l68075&adref=PZhxjcDRXs",
    "Westfield": "https://expedia.com/affiliate?siteid=1&landingPage=https%3A%2F%2Fwww.expedia.com%2FHotel-Search%3Fdestination%3DWestfield%252C%2BIndiana%252C%2BUnited%2BStates%2Bof%2BAmerica%26regionId%3D6023663%26latLong%3D40.042816%252C-86.127487%26flexibility%3D0_DAY%26d1%3D2027-06-04%26startDate%3D2027-06-04%26d2%3D2027-06-05%26endDate%3D2027-06-05%26adults%3D2%26rooms%3D1&camref=1100l6A87P&creativeref=1100l68075&adref=PZMksWcXeV",
}

# Event city -> Expedia link city. Exact match where baseball has the city;
# otherwise the nearest baseball city with a code (Dyer and Northwest
# Indiana events play in/around Crown Point; Noblesville sits next to
# Westfield; Lebanon/Whitestown sit nearest Brownsburg; Greensburg nearest
# North Vernon; Seymour nearest Columbus; Shelbyville nearest Greenwood).
EXPEDIA_CITY_FOR_EVENT_CITY = {
    "Columbus": "Columbus",
    "Dyer": "Crown Point",
    "Evansville": "Evansville",
    "Fort Wayne": "Fort Wayne",
    "Greensburg": "North Vernon",
    "Indianapolis": "Indianapolis",
    "Lafayette": "Lafayette",
    "Lebanon": "Brownsburg",
    "Noblesville": "Westfield",
    "Northwest Indiana": "Crown Point",
    "Seymour": "Columbus",
    "Shelbyville": "Greenwood",
    "South Bend": "South Bend",
    "Westfield": "Westfield",
    "Whitestown": "Brownsburg",
    "North Vernon": "North Vernon",
    "Greenwood": "Greenwood",
    "Decatur": "Fort Wayne",
    "Rochester": "Warsaw",
    "Boonville": "Evansville",
    "Bloomington": "Columbus",
    "Syracuse": "Warsaw",
    "Fishers": "Indianapolis",
    "Kendallville": "Fort Wayne",
    "Delphi": "Lafayette",
    "Portage": "Crown Point",
    "Newburgh": "Evansville",
    "Warsaw": "Warsaw",
    "Brownsburg": "Brownsburg",
    "Crown Point": "Crown Point",
    "Greenfield": "Indianapolis",
    "Elkhart": "South Bend",
}

def expedia_city_for(first):
    return EXPEDIA_CITY_FOR_EVENT_CITY.get(first)

# City-level tracked Expedia link for a tournament (Dec 10, 2026, Eric: one
# short link per event on the tournaments page instead of the hotels-page
# blocks). Falls back to hotels.html where no Expedia city code covers the
# event city (Jasper).
# Date-matched Dec 11, 2026 (Eric-approved): the city templates carry sample
# dates (Jun 4-5, 2027); substitute each event's actual dates into the
# landingPage so the search lands bookable. Tracking refs sit outside
# landingPage and are preserved (verified live Dec 11: landing search shows
# the event dates, prices load, refs transform into affcid/affdtl).
_EVENT_MONTHS = {"Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "May": 5, "Jun": 6,
                 "June": 6, "Jul": 7, "July": 7, "Aug": 8, "Sep": 9,
                 "Oct": 10, "Nov": 11, "Dec": 12}

def _event_stay_dates(e):
    import datetime
    m = re.match(r"([A-Za-z]+) (\d+)(?:[\u2013-](?:([A-Za-z]+) )?(\d+))?, (\d{4})", e["dates"])
    if not m:
        return None
    mon = _EVENT_MONTHS.get(m.group(1))
    if not mon:
        return None
    start = datetime.date(int(m.group(5)), mon, int(m.group(2)))
    end_mon = _EVENT_MONTHS.get(m.group(3)) if m.group(3) else mon
    end = datetime.date(int(m.group(5)), end_mon, int(m.group(4) or m.group(2)))
    today = datetime.date.today()
    checkout = min(end, start + datetime.timedelta(days=7))
    if checkout < today:
        return None  # event over; leave template dates
    checkin = max(start - datetime.timedelta(days=1), today)
    if checkin >= checkout:
        checkin = checkout - datetime.timedelta(days=1)
    return checkin.isoformat(), checkout.isoformat()

def city_stay_link(e):
    first = e["city"].split("/")[0].split(",")[0].strip()
    target = expedia_city_for(first)
    if target and target in EXPEDIA_CITY_LINKS:
        link = EXPEDIA_CITY_LINKS[target]
        dates = _event_stay_dates(e)
        if dates:
            link = link.replace("startDate%3D2027-06-04",
                                "startDate%3D" + dates[0])
            link = link.replace("endDate%3D2027-06-05",
                                "endDate%3D" + dates[1])
            link = link.replace("d1%3D2027-06-04", "d1%3D" + dates[0])
            link = link.replace("d2%3D2027-06-05", "d2%3D" + dates[1])
        return link
    return "hotels.html"

def hotel_card_link(e):
    """(href, label, attrs) for an event card's hotel link: date-matched
    tracked Expedia city search where a hub exists, hotels.html fallback
    otherwise. Dec 12, 2026: calendar/this-weekend/age/adult cards used
    generic hotels.html anchors while tournaments.html had the tracked
    links -- same card, same intent, no click value. One helper now."""
    href = city_stay_link(e)
    first = e["city"].split("/")[0].split(",")[0].strip()
    if href.startswith("http"):
        return href, "Hotels near %s \u2192" % first, ' target="_blank" rel="noopener sponsored"'
    return href, "Hotels \u2192", ""

def _js_str(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")

# --- tournament finder: region + sanction derived from the verified data --
CITY_REGION = {
    "Fort Wayne": "North", "South Bend": "North", "South Bend / Granger": "North",
    "Dyer": "North", "Northwest Indiana": "North",
    "Indianapolis": "Central", "Westfield": "Central",
    "Westfield / Kokomo / Noblesville": "Central", "Kokomo": "Central",
    "Bloomington": "Central",
    "Greensburg": "Central", "Greensburg / Shelbyville": "Central",
    "Shelbyville": "Central", "Shelbyville / Greenwood": "Central",
    "Columbus": "Central", "Columbus / Greensburg": "Central",
    "Columbus / Seymour": "Central", "Columbus & Shelbyville": "Central", "Seymour": "Central",
    "Evansville": "South", "Jasper": "South",
    "Decatur": "North", "Rochester": "North", "Syracuse": "North",
    "Kendallville": "North", "Portage": "North", "Warsaw": "North",
    "Crown Point": "North", "Boonville": "South", "Newburgh": "South",
    "North Vernon": "South",
}

def region_of(city):
    return CITY_REGION.get(city, "Central")

def sanction_of(org):
    if org.startswith("USSSA"):
        return "USSSA"
    if org.startswith("USA Softball"):
        return "USA Softball"
    if org.startswith("NSA"):
        return "NSA"
    if org.startswith("PGF"):
        return "PGF"
    if org.startswith("Alliance"):
        return "Alliance"
    if org.startswith("Little League"):
        return "Little League"
    if org.startswith("ISA") or org.startswith("ISSA"):
        return "Independent"
    if "independent" in org.lower():
        return "Independent"
    return "Showcase"

def tournament_script(events, city_hotels=False):
    # Jan 2, 2027: no per-event hotel links (Eric) — stays are the optional
    # bottom STAYS_BLOCK + hotels.html only.
    items = ",\n        ".join(
        '{ name: "%s", dates: "%s", month: "%s", city: "%s", facility: "%s", ages: "%s", org: "%s", fee: "%s", link: "%s", label: "%s", note: "%s", tags: "%s", region: "%s", sanction: "%s" }'
        % (_js_str(e["name"]), _js_str(e["dates"]), e["month"], _js_str(e["city"]),
           _js_str(e["facility"]), _js_str(e["ages"]), _js_str(e["org"]),
           _js_str(e["fee"]), _js_str(e["link"]), _js_str(e.get("link_label", "Register \u2192")),
           _js_str(e.get("note", "")),
           _js_str(" ".join(e.get("tags", []))),
           region_of(e["city"]), sanction_of(e["org"]))
        for e in events)
    return """
    <script>
      var EVENTS = [
        %s
      ];
      function esc(s) { var d = document.createElement("div"); d.textContent = s; return d.innerHTML; }
      function card(e) {
        var note = e.note ? '<p class="note">' + esc(e.note) + '</p>' : '';
        return '<article class="card"><h3>' + esc(e.name) + '</h3>' +
          '<p class="meta">' + esc(e.dates) + ' &middot; ' + esc(e.city) + ' &middot; ' + esc(e.facility) + '</p>' +
          '<p class="note">' + esc(e.org) + ' &middot; Divisions: ' + esc(e.ages) + '</p>' + note +
          '<div class="cardfoot"><span class="fee">' + esc(e.fee) + '</span>' +
          '<a class="afflink" href="' + esc(e.link) + '" target="_blank" rel="noopener">' + esc(e.label) + '</a>' +
          '</div>' +
          '<p class="note">Run this event? <a href="list-tournament.html">Claim or correct this listing</a> &mdash; free.</p></article>';
      }
      var ae = document.getElementById("tage"), re = document.getElementById("tregion"), se = document.getElementById("tsanction");
      function render() {
        var q = (document.getElementById("tsearch").value || "").trim().toLowerCase();
        var m = document.getElementById("tmonth").value;
        var a = ae ? ae.value : "all", r = re ? re.value : "all", s = se ? se.value : "all";
        var hits = EVENTS.filter(function (e) {
          var hay = (e.name + " " + e.city + " " + e.facility + " " + e.org + " " + e.ages).toLowerCase();
          return (!q || hay.indexOf(q) !== -1) && (m === "all" || e.month === m)
            && (a === "all" || (" " + e.tags + " ").indexOf(" " + a + " ") !== -1)
            && (r === "all" || e.region === r)
            && (s === "all" || e.sanction === s);
        });
        document.getElementById("tgrid").innerHTML = hits.map(card).join("") ||
          '<div class="empty">No tournaments match that search yet &mdash; that search is exactly the kind of event this site adds next.</div>';
        document.getElementById("tcount").textContent = hits.length + (hits.length === 1 ? " tournament" : " tournaments") + " listed";
      }
      document.getElementById("tsearch").addEventListener("input", render);
      document.getElementById("tmonth").addEventListener("change", render);
      if (ae) ae.addEventListener("change", render);
      if (re) re.addEventListener("change", render);
      if (se) se.addEventListener("change", render);
      document.getElementById("tclear").addEventListener("click", function () {
        document.getElementById("tsearch").value = "";
        document.getElementById("tmonth").value = "all";
        if (ae) ae.value = "all";
        if (re) re.value = "all";
        if (se) se.value = "all";
        render();
      });
      render();
    </script>""" % items

def tournament_body(events, title, lede, count_note, finder=False, city_hotels=False, audience="youth"):
    opts = "".join('<option value="%s">%s</option>' % (m, m) for m in MONTHS)
    sel = 'style="border:1px solid var(--line);border-radius:8px;padding:9px 12px;background:var(--bg);color:var(--ink);font:inherit;min-height:40px;"'
    finder_html = ""
    if finder:
        finder_html = f"""<select id="tage" aria-label="Filter by age" {sel}>
            <option value="all">All ages</option>
            <option value="10u">10U</option>
            <option value="12u">12U</option>
            <option value="14u">14U</option>
          </select>
          <select id="tregion" aria-label="Filter by region" {sel}>
            <option value="all">All regions</option>
            <option value="North">Northern Indiana</option>
            <option value="Central">Central Indiana</option>
            <option value="South">Southern Indiana</option>
          </select>
          <select id="tsanction" aria-label="Filter by sanction" {sel}>
            <option value="all">All sanctions</option>
            <option value="USSSA">USSSA</option>
            <option value="USA Softball">USA Softball</option>
            <option value="NSA">NSA</option>
            <option value="PGF">PGF</option>
            <option value="Alliance">Alliance</option>
            <option value="Little League">Little League</option>
            <option value="Independent">Independent</option>
            <option value="Showcase">Showcase</option>
          </select>
"""
    plan_items = YOUTH_PLAN_ITEMS if audience == "youth" else ADULT_PLAN_ITEMS
    between = next_block(
        "Between tournaments",
        "The season is more than the bracket. Keep her swing alive, sort the gear, and know where the next roster spot is.",
        YOUTH_BETWEEN_ITEMS) if audience == "youth" else next_block(
        "Between tournaments",
        "Gear up and line up the next weekend before the bracket fills.",
        ADULT_BETWEEN_ITEMS)
    age_line = ('<p class="sub">By age: <a href="tournaments-10u.html">10U tournaments</a> &middot; '
                '<a href="tournaments-12u.html">12U tournaments</a> &middot; '
                '<a href="tournaments-14u.html">14U tournaments</a></p>') if audience == "youth" else ""
    return f"""<section class="page active" data-page="tournaments">
        <div class="crumb">Directory</div>
        <h1 class="pagetitle">{title}</h1>
        <p class="lede">{lede}</p>
        {next_strip(plan_items, label="Plan the weekend", primary="this-weekend.html" if audience == "youth" else "tournament-cost-calculator.html")}
        {age_line}
        <div class="searchbar">
          <input type="search" id="tsearch" placeholder="Search by town or tournament &mdash; try &ldquo;Grand Park&rdquo;, &ldquo;USSSA&rdquo;, &ldquo;Evansville&rdquo;&hellip;" aria-label="Search tournaments" />
          <select id="tmonth" aria-label="Filter by month" style="border:1px solid var(--line);border-radius:8px;padding:9px 12px;background:var(--bg);color:var(--ink);font:inherit;min-height:40px;">
            <option value="all">All months</option>
            {opts}
          </select>
          {finder_html}<button class="btn ghost" type="button" id="tclear">Clear filters</button>
        </div>
        <p class="resultcount" id="tcount"></p>
        <div class="grid" id="tgrid"></div>
        <p class="note" style="margin-top:10px;">{count_note}</p>
        <section class="block">
          <h2>How to pick a tournament</h2>
          <p class="sub">Four questions before you enter: is it a qualifier or a state event (points matter for seeding), how many games are guaranteed, what does the gate cost a family for the weekend, and how far is the drive from your fields. A $450 entry with a $25 gate and a two-hour drive is a different weekend than a $450 entry with free gate ten minutes away. Not sure which division she plays? The <a href="league-age-calculator.html">league age calculator</a> gives it from one birthdate.</p>
        </section>
        {STAYS_BLOCK}{between}
      </section>""" + tournament_script(events, city_hotels=city_hotels)

FASTPITCH_PLAN = """<section class="block">
          <h2>Staying overnight? (optional)</h2>
          <p class="sub">Only if your team is traveling in: our <a href="hotels.html">hotels page</a> lists where to stay in all five hubs, with date-matched searches for the Jan 1&ndash;3 weekend. Check your event&rsquo;s housing rules first &mdash; some tournaments are stay-to-play and require their approved hotels. The the <a href="packing-list.html">packing list</a> covers what to bring; the <a href="article-rv-tournament-weekend.html">RV guide</a> walks through renting a rig instead of two hotel rooms; and the <a href="cages.html">cages page</a> has where to get swings in before the first game. Wondering what the weekend costs? The <a href="tournament-cost-calculator.html">tournament cost calculator</a> adds it up &mdash; entry fee, hotel, driving, and food. Not sure which division she plays? The <a href="league-age-calculator.html">league age calculator</a> sorts it out from one birthdate.</p>
          <p class="sub">Playing this weekend? <a href="this-weekend.html">This Weekend in Indiana Softball</a> has just the coming Friday\u2013Sunday\u2019s events.</p>
          <p class="note">Paid links: the hotel and Vrbo links on the hotels page are tracked Expedia Group links &mdash; if you book through one, Expedia pays the site a small commission at no extra cost to you. See the <a href="disclosure.html">Affiliate Disclosure</a>.</p>
          <p class="sub">Run an Indiana tournament that is not listed? <a href="list-tournament.html">List your tournament</a> &mdash; free, verified within 48 hours.</p>
        </section>"""

SLOWPITCH_PLAN = """<section class="block">
          <h2>Staying overnight? (optional)</h2>
          <p class="sub">Only if your team is traveling in: our <a href="hotels.html">hotels page</a> lists where to stay in all five hubs. Check your event&rsquo;s housing rules first &mdash; some tournaments are stay-to-play and require their approved hotels. The the <a href="packing-list.html">packing list</a> covers what to bring; and the <a href="article-rv-tournament-weekend.html">RV guide</a> walks through renting a rig instead of two hotel rooms. Wondering what the weekend costs? The <a href="tournament-cost-calculator.html">tournament cost calculator</a> adds it up &mdash; entry fee, hotel, driving, and food. Youth fastpitch? See the <a href="tournament-calendar.html">fastpitch calendar</a>.</p>
          <p class="note">Paid links: the hotel and Vrbo links on the hotels page are tracked Expedia Group links &mdash; if you book through one, Expedia pays the site a small commission at no extra cost to you. See the <a href="disclosure.html">Affiliate Disclosure</a>.</p>
          <p class="sub">Run an Indiana tournament that is not listed? <a href="list-tournament.html">List your tournament</a> &mdash; free, verified within 48 hours.</p>
        </section>"""

def calendar_body(events, title, lede, data_note, plan_html, audience="youth"):
    # Month-by-month calendar view, built from the same verified list as the
    # matching tournaments page — one source of truth, so the two pages can
    # never drift apart. A tournament edit rebuilds both. Hotel link on
    # every entry comes from hotel_link() (hotels.html hub anchor).
    months = [m for m in MONTHS if any(e["month"] == m for e in events)]
    nav = " &middot; ".join(
        '<a href="#%s">%s (%d)</a>' % (m.lower(), m, sum(1 for e in events if e["month"] == m))
        for m in months)
    sections = []
    for m in months:
        evs = [e for e in events if e["month"] == m]
        cards = []
        for e in evs:
            note = '<p class="note">' + html.escape(e["note"]) + '</p>' if e.get("note") else ""
            cards.append(
                '<article class="card"><h3>' + html.escape(e["name"]) + '</h3>' +
                '<p class="meta">' + html.escape(e["dates"]) + ' &middot; ' + html.escape(e["city"]) + ' &middot; ' + html.escape(e["facility"]) + '</p>' +
                '<p class="note">' + html.escape(e["org"]) + ' &middot; Divisions: ' + html.escape(e["ages"]) + '</p>' + note +
                '<div class="cardfoot"><span class="fee">' + html.escape(e["fee"]) + '</span>' +
                '<a class="afflink" href="' + html.escape(e["link"], quote=True) + '" target="_blank" rel="noopener">' + html.escape(e.get("link_label", "Register \u2192")) + '</a></div>' +
                '<p class="note">Run this event? <a href="list-tournament.html">Claim or correct this listing</a> &mdash; free.</p></article>')
        sections.append(
            '<section class="block" id="%s"><h2>%s %s</h2><p class="sub">%d tournament%s</p><div class="grid">%s</div></section>'
            % (m.lower(), m, MONTH_YEAR.get(m, "2027"), len(evs), "" if len(evs) == 1 else "s", "".join(cards)))
    plan_items = YOUTH_PLAN_ITEMS if audience == "youth" else ADULT_PLAN_ITEMS
    between = next_block(
        "Between tournaments",
        "The season is more than the bracket. Keep her swing alive, sort the gear, and know where the next roster spot is.",
        YOUTH_BETWEEN_ITEMS) if audience == "youth" else next_block(
        "Between tournaments",
        "Gear up and line up the next weekend before the bracket fills.",
        ADULT_BETWEEN_ITEMS)
    # Education round 3 (Dec 13, 2026): real indoor deadlines were buried in
    # card notes, so calendar traffic saw no reason to act now. One honest
    # strip (no countdown, no invented scarcity) + cages cross-sell for
    # families not playing that weekend. Update/expire with the dates.
    deadline_strip = """<section class="block">
          <h2>Indoor deadlines to know</h2>
          <p class="sub">The December indoor weekends are played; January is next. Real deadlines: Ring in the Swing (Jan 2&ndash;3, Lebanon) closed Dec 30, 2026; the sold-out Winter Hitfest (Jan 8&ndash;10, Columbus) closed Dec 30; the sold-out Indoor Battle at Nexus (Jan 22&ndash;24, Columbus) closes Jan 1, 2027; the sold-out Freeze Out (Jan 15&ndash;17, Columbus, sold out as of Dec 21) closes Jan 3; and Blizzard Bash (Jan 29&ndash;31, Fort Wayne) sign-up is by Jan 22. Sold out means ask about a waitlist, not that a spot is waiting.</p>
          <nav class="nextstrip" aria-label="Deadline reminders"><a class="nextcard primary" href="january-deadlines.ics" download><span class="t">Add the January deadlines to your phone calendar</span><span class="d">Dec 30, Jan 1, Jan 3 and Jan 22 entry closings, with a reminder 3 days before and again the day before each one. No email signup &mdash; the reminder lives on your phone, and it links back here. Then make Friday your check-back day: we refresh these listings on Fridays, so a Friday look catches new tournaments before the next deadline closes.</span></a></nav>
          <p class="sub">Entered a weekend and staying over? Check the event&rsquo;s housing rules first &mdash; some tournaments are stay-to-play and require their approved hotels. Optional stay ideas are at the bottom of this page.</p>
          <p class="sub">Not playing indoors this month? Winter reps still count &mdash; the <a href="cages.html">cages page</a> lists 30 Indiana indoor facilities, and the <a href="article-winter-cages-training.html">winter cage training guide</a> sorts lanes, memberships, and lessons.</p>
        </section>""" if audience == "youth" else ""
    return """<section class="page active" data-page="tournaments">
        <div class="crumb">Directory</div>
        <h1 class="pagetitle">%s</h1>
        <p class="lede">%s</p>
        %s
        %s
        <p class="sub">Jump to a month: %s</p>
        %s
        <p class="note" style="margin-top:10px;">%s</p>
        %s
        %s
      </section>""" % (title, lede, next_strip(plan_items, label="Plan the weekend", primary="this-weekend.html" if audience == "youth" else "tournament-cost-calculator.html"), deadline_strip, nav, "\n        ".join(sections), data_note, plan_html, between)

# "This Weekend in Indiana Softball" (Dec 10, 2026, research round 2 application):
# the current weekend's events, by name, looked up in TOURNAMENTS so the page
# can never drift from the calendar. Update the label + names every Thursday;
# in a week with no Indiana events, list the next weekend's events instead.
THIS_WEEKEND_LABEL = "Jan 1\u20133, 2027"
THIS_WEEKEND = ["8th Annual Holiday Classic", "C Winter State 4x Points", "Confetti Classic", "Ring in the Swing (USFA)"]
THIS_WEEKEND_NEXT = "Jan 8\u201310, 2027: Winter Championship C-only (Lebanon), Battle at the Creek (Noblesville), USSSA Winter Hitfest (Columbus, sold out) and The Big Chill (Fort Wayne)"

def this_weekend_body():
    by_name = {e["name"]: e for e in TOURNAMENTS}
    evs = [by_name[n] for n in THIS_WEEKEND if n in by_name]
    cards = []
    for e in evs:
        note = '<p class="note">' + html.escape(e["note"]) + '</p>' if e.get("note") else ""
        closed = ("Entry closed" in e.get("note", "") or "Entry deadline was" in e.get("note", ""))
        cards.append(
            '<article class="card"><h3>' + html.escape(e["name"]) + '</h3>' +
            '<p class="meta">' + html.escape(e["dates"]) + ' &middot; ' + html.escape(e["city"]) + ' &middot; ' + html.escape(e["facility"]) + '</p>' +
            '<p class="note">' + html.escape(e["org"]) + ' &middot; Divisions: ' + html.escape(e["ages"]) + '</p>' + note +
            '<div class="cardfoot"><span class="fee">' + html.escape(e["fee"]) + '</span>' +
            '<a class="afflink" href="' + html.escape(e["link"], quote=True) + '" target="_blank" rel="noopener">' + html.escape("Check with director \u2192" if closed else e.get("link_label", "Register \u2192")) + '</a></div>' +
            '<p class="note">Run this event? <a href="list-tournament.html">Claim or correct this listing</a> &mdash; free.</p></article>')
    return """<section class="page active" data-page="tournaments">
        <div class="crumb">Directory</div>
        <h1 class="pagetitle">This Weekend in Indiana Softball</h1>
        <p class="lede">Happy New Year &mdash; it is Friday Jan 1 and the January indoor season starts today: four Indiana tournaments &mdash; %s, in Noblesville, Lafayette, Fort Wayne, and Lebanon. Every card has dates, city, fields, divisions, fee, and a registration link. Entry-closed and spots-left flags are as in the calendar notes, checked Dec 14-21, 2026 &mdash; confirm on the registration page before you enter.</p>
        %s
        <div class="callout"><strong>One January door already closed.</strong> USFA&rsquo;s Ring in the Swing (Jan 2&ndash;3, Lebanon, 8U&ndash;18U, four-game guarantee) closed registration Wednesday Dec 30 &mdash; deadline rechecked Dec 30, $300 team gate fee due at check-in. That leaves the other three Jan 1&ndash;3 cards below &mdash; check each card&rsquo;s entry flag before you plan the drive. Columbus is the warning: three Circle K Fieldhouse weekends are now listed sold out &mdash; the Jan 8&ndash;10 USSSA Winter Hitfest, the Jan 15&ndash;17 Freeze Out (checked Dec 21), and the Jan 29 Winter Blast. If your team wants a January indoor weekend, pick it this week from the <a href="tournament-calendar.html">full calendar</a> &mdash; our <a href="article-indiana-winter-indoor-tournaments.html">January indoor guide</a> walks through which weekends fit which teams.</div>
        <div style="height:16px"></div>
        <div class="callout"><strong>New glove under the tree? Start the break-in today.</strong> A glove that came out of the box December 25 still has time to break in before the January indoor weekends &mdash; our <a href="article-breaking-in-fastpitch-glove.html">glove break-in guide</a> walks through sizing and the winter routine. Planning further out this weekend? The 12th annual PGF Top 50 Showcase runs June 11&ndash;13, 2027 at Notre Dame (camp June 10, $275) &mdash; only 100 teams total across 14U/16U/18U, 5 games guaranteed, $820 for 12U and $1,499 for 14U&ndash;18U with the team gate included, and a spot is not secure until fees are paid. Our <a href="exposure.html">exposure guide</a> covers who it fits, what it costs per player, and which Indiana events college coaches actually attend.</div>
        <div style="height:16px"></div>
        <div class="grid">%s</div>
        <p class="note" style="margin-top:10px;">The weekend after this one is %s, on the <a href="tournament-calendar.html">full calendar</a>. Running an Indiana tournament that is not listed? <a href="list-tournament.html">List your tournament</a> &mdash; free, verified within 48 hours. Every event on this page comes from the same verified list as the <a href="tournaments.html">tournaments page</a> and the <a href="tournament-calendar.html">calendar</a>, so the three never drift apart.</p>
        %s%s
      </section>""" % (THIS_WEEKEND_LABEL, next_strip([("tournament-calendar.html", "Full tournament calendar", "All 180 upcoming Indiana events, month by month."), ("packing-list.html", "Tournament packing list", "The night-before checklist, so nothing gets left at home.")], label="Plan the weekend", primary="tournament-calendar.html") , "".join(cards), THIS_WEEKEND_NEXT, STAYS_BLOCK,
                        next_block("Between tournaments",
                                   "The season is more than the bracket. Keep her swing alive, sort the gear, and know where the next roster spot is.",
                                   YOUTH_BETWEEN_ITEMS))

# --- rec leagues: 85 verified Indiana youth softball rec leagues -----------
# Sources: research/rec-leagues-north.md, rec-leagues-central.md,
# rec-leagues-south.md (researched Dec 2, 2026). Every link was fetched and
# confirmed to load and mention softball/girls fastpitch. Ages are as
# published by the league; where unpublished the entry says
# "Check the registration page". No fees, no invented facts.
# Dropped after link checks (see research files): Fulton Rec (wrong state),
# Miami County Girls Softball (domain dead), Elmhurst, Middlebury, Wheatfield,
# Warsaw, South Haven, State Park, Portage Parks (no softball evidence on the
# league's own site), Southport (Marion), New Albany (registration page says
# baseball + TeeBall only). Lowell is one league in Lowell, Lake County.
REC_LEAGUES = [
    # North (36)
    dict(name="Northeast Little League Softball (NELLS)", city="Fort Wayne", county="Allen", org="Little League", ages="4\u201316", region="North", link="https://nellsb.org/spring-registration/"),
    dict(name="Huntertown Lions Baseball and Softball", city="Huntertown", county="Allen", org="Independent", ages="5\u201318", region="North", link="https://www.huntertownlions.com/Default.aspx?tabid=1256114"),
    dict(name="Leo-Grabill Softball League", city="Leo / Grabill", county="Allen", org="Independent", ages="4\u201314", region="North", link="https://lgsports.org/softball/"),
    dict(name="Don Ayres Little League", city="Fort Wayne", county="Allen", org="Little League", ages="4\u201316", region="North", link="https://www.donayreslittleleague.com/Default.aspx?tabid=966786"),
    dict(name="Wallen Complex Baseball & Softball (Renegades)", city="Fort Wayne", county="Allen", org="Independent", ages="4\u201318", region="North", link="https://tshq.bluesombrero.com/Default.aspx?tabid=2043727"),
    dict(name="Fowler Girls Softball League", city="Fowler", county="Benton", org="Independent", ages="Check the registration page", region="North", link="https://www.fowlergirlssoftball.org/registration-form"),
    dict(name="Auburn Girls Softball League (AGSL)", city="Auburn", county="DeKalb", org="Independent", ages="5\u201316", region="North", link="https://leagues.bluesombrero.com/auburngirlssoftball"),
    dict(name="Elkhart FOP 52 Little League", city="Elkhart", county="Elkhart", org="Little League", ages="Check the registration page", region="North", link="https://leagues.bluesombrero.com/foplittleleague"),
    dict(name="Osolo Little League", city="Elkhart", county="Elkhart", org="Little League", ages="4\u201316", region="North", link="https://osolo.org/player-registration/"),
    dict(name="Goshen Little League", city="Goshen", county="Elkhart", org="Little League", ages="Check the registration page", region="North", link="https://clubs.bluesombrero.com/Default.aspx?tabid=928922"),
    dict(name="Fairfield Youth League", city="New Paris", county="Elkhart", org="Independent", ages="Pre-K\u20136th grade", region="North", link="https://fairfieldyouthleague.org/"),
    dict(name="Rochester Girls Softball League", city="Rochester", county="Fulton", org="Independent", ages="T-ball\u201312U", region="North", link="https://www.rgsleague.com/"),
    dict(name="Huntington County Little League", city="Huntington", county="Huntington", org="Little League", ages="4\u201316", region="North", link="https://leagues.bluesombrero.com/huntingtoncountyll"),
    dict(name="Leesburg Little League", city="Leesburg", county="Kosciusko", org="Little League", ages="Girls 6\u201317", region="North", link="https://leesburglittleleague.squadfusion.com/welcome"),
    dict(name="Crown Point Athletics Girls Softball", city="Crown Point", county="Lake", org="Independent", ages="3\u201318", region="North", link="https://www.crownpoint.in.gov/376/Softball"),
    dict(name="Lowell Little League", city="Lowell", county="Lake", org="Little League", ages="3\u201316", region="North", link="https://leagues.bluesombrero.com/Default.aspx?tabid=1751484"),
    dict(name="Cedar Lake Girls Softball", city="Cedar Lake", county="Lake", org="Independent", ages="Check the registration page", region="North", link="https://www.sportsengine.com/org/cedar-lake-girls-softball"),
    dict(name="Highland Girls Softball", city="Highland", county="Lake", org="Independent", ages="5\u201318", region="North", link="https://www.highlandgirlssoftball.org/"),
    dict(name="Hobart Girls Softball", city="Hobart", county="Lake", org="Independent", ages="3\u201316", region="North", link="https://www.hobartgirlssoftball.org/"),
    dict(name="La Porte Parks & Rec Girls Softball", city="La Porte", county="LaPorte", org="Independent", ages="7\u201317", region="North", link="https://laporteparkandrec.com/programs/girls-fastpitch-softball"),
    dict(name="Michigan City Parks & Recreation Girls Youth Softball", city="Michigan City", county="LaPorte", org="Independent", ages="Check the registration page", region="North", link="https://parks.michigancityin.gov/programs/"),
    dict(name="Bremen Softball & T-Ball League", city="Bremen", county="Marshall", org="Independent", ages="Check the registration page", region="North", link="https://www.bremensoftball.com/"),
    dict(name="Newton County Recreation Association", city="Newton County", county="Newton", org="Little League", ages="4\u201314", region="North", link="https://tshq.bluesombrero.com/Default.aspx?tabid=1759071"),
    dict(name="Kendallville Girls Softball League", city="Kendallville", county="Noble", org="Independent", ages="Grades K\u20138", region="North", link="https://www.kendallvillegirlssoftball.com/"),
    dict(name="Hebron Little League and Softball", city="Hebron", county="Porter", org="Little League", ages="4\u201316", region="North", link="https://tshq.bluesombrero.com/Default.aspx?tabid=1261713"),
    dict(name="Liberty Rec Babe Ruth League", city="Chesterton", county="Porter", org="Babe Ruth", ages="4\u201316", region="North", link="https://libertyrecbaberuthleague.sportngin.com/"),
    dict(name="Pulaski Girls Softball Organization", city="Winamac", county="Pulaski", org="Independent", ages="4K\u201312th grade", region="North", link="https://www.pulaskigirlssoftball.com/about/about-our-organization/127861"),
    dict(name="North Judson Youth Baseball and Softball Program", city="North Judson", county="Starke", org="Independent", ages="Check the registration page", region="North", link="https://northjudsonyouthba.wixsite.com/my-site-1"),
    dict(name="Chet Waggoner Little League", city="South Bend", county="St. Joseph", org="Little League", ages="6\u201316", region="North", link="https://chetwaggoner.org/"),
    dict(name="Southside Little League", city="South Bend", county="St. Joseph", org="Little League", ages="4\u201316", region="North", link="https://sports.bluesombrero.com/Default.aspx?tabid=1035109"),
    dict(name="South Bend Southeast Little League", city="South Bend", county="St. Joseph", org="Little League", ages="4\u201316", region="North", link="https://www.selittleleague.org/"),
    dict(name="Warren Township Little League", city="South Bend", county="St. Joseph", org="Little League", ages="Check the registration page", region="North", link="https://www.warrenll.org/registration"),
    dict(name="East Side Youth Baseball Softball", city="South Bend", county="St. Joseph", org="Independent", ages="4\u201318", region="North", link="https://www.eastsidebaseballsoftball.org/softball-leagues"),
    dict(name="Angola Kids League", city="Angola", county="Steuben", org="Babe Ruth", ages="5\u201315", region="North", link="https://clubs.bluesombrero.com/angolakidsleague"),
    dict(name="Wabash County Youth Baseball & Softball", city="Wabash County", county="Wabash", org="Little League", ages="4\u201316", region="North", link="https://www.mtclittleleague.com/"),
    dict(name="Columbia City Parks & Rec Baseball & Softball", city="Columbia City", county="Whitley", org="Independent", ages="Girls 4\u201314", region="North", link="https://columbiacityparksandrec.com/baseballsoftball"),
    # Central (37)
    dict(name="Anderson Youth Baseball & Softball", city="Anderson", county="Madison", org="Little League", ages="4\u201316", region="Central", link="https://www.andersonbbsb.com/Default.aspx?tabid=2542018"),
    dict(name="Anderson Fastpitch Softball Association", city="Anderson", county="Madison", org="Independent", ages="4\u201312", region="Central", link="https://www.andersonfastpitch.com/"),
    dict(name="Frankton Girls Softball", city="Frankton", county="Madison", org="Independent", ages="3\u201317", region="Central", link="https://leagues.teamlinkt.com/httpsfranktonsoftballcom"),
    dict(name="Ben Davis Little League", city="Indianapolis", county="Marion", org="Little League", ages="4\u201316", region="Central", link="https://www.bendavislittleleague.org/"),
    dict(name="Broad Ripple Haverford Little League", city="Indianapolis", county="Marion", org="Little League", ages="5\u201314", region="Central", link="https://www.brhll.com/Default.aspx?tabid=1732297"),
    dict(name="Douglass Little League", city="Indianapolis", county="Marion", org="Little League", ages="Check the registration page", region="Central", link="https://sports.bluesombrero.com/Default.aspx?tabid=435997"),
    dict(name="Eagle Creek Little League", city="Indianapolis", county="Marion", org="Little League", ages="4\u201316", region="Central", link="http://eaglecreekll.com/"),
    dict(name="Eagledale Little League", city="Indianapolis", county="Marion", org="Little League", ages="4\u201316", region="Central", link="https://www.eagledalelittleleague.org/registration"),
    dict(name="Indiana Central Little League", city="Indianapolis", county="Marion", org="Little League", ages="4\u201316", region="Central", link="https://www.icll.info/Default.aspx?tabid=2741074"),
    dict(name="Speedway Little League", city="Speedway", county="Marion", org="Little League", ages="4\u201316", region="Central", link="https://leagues.bluesombrero.com/sjbs"),
    dict(name="Washington Township Little League", city="Indianapolis", county="Marion", org="Little League", ages="4\u201316", region="Central", link="https://www.gowtll.org/"),
    dict(name="Allisonville Youth Baseball-Softball", city="Indianapolis", county="Marion", org="Independent", ages="4\u201316", region="Central", link="https://www.aybsindy.com/"),
    dict(name="Oaklandon Youth Organization", city="Indianapolis", county="Marion", org="Independent", ages="4\u201316", region="Central", link="https://oyoball.org/register/"),
    dict(name="Skiles Test Baseball and Softball", city="Indianapolis", county="Marion", org="Independent", ages="Check the registration page", region="Central", link="https://skilestestbaseballsoftball.leagueapps.com/"),
    dict(name="Beech Grove Girls Softball Affiliation (BGGSA)", city="Beech Grove", county="Marion", org="Independent", ages="4\u201316", region="Central", link="https://www.bggsa.com/"),
    dict(name="Franklin Little League", city="Franklin", county="Johnson", org="Little League", ages="4\u201316", region="Central", link="https://www.franklinlittleleague.com/Default.aspx?tabid=1842649"),
    dict(name="Lebanon Little League", city="Lebanon", county="Boone", org="Little League", ages="4\u201316", region="Central", link="https://www.lebanonll.org/"),
    dict(name="Zionsville Little League", city="Zionsville", county="Boone", org="Little League", ages="4\u201316", region="Central", link="https://zionsvillelittleleague.org/"),
    dict(name="Avon Youth Sports (AJAA)", city="Avon", county="Hendricks", org="Little League", ages="6\u201318", region="Central", link="https://www.ajaaonline.org/"),
    dict(name="Brownsburg Girls Softball Little League (BGSL)", city="Brownsburg", county="Hendricks", org="Little League", ages="6\u201316", region="Central", link="https://bgsl.org/"),
    dict(name="Mudsock Youth Softball", city="Fishers", county="Hamilton", org="Little League", ages="5\u201318", region="Central", link="https://softball.myathletics.com/"),
    dict(name="Carmel Dads' Club \u2014 Rec Softball", city="Carmel", county="Hamilton", org="Independent", ages="Check the registration page", region="Central", link="https://www.carmeldadsclub.org/rec-softball"),
    dict(name="Noblesville Girls Softball Association (NGSA)", city="Noblesville", county="Hamilton", org="Independent", ages="4\u201318", region="Central", link="https://www.noblesvillesoftball.com/"),
    dict(name="Westfield Youth Sports (WYSI) \u2014 Softball", city="Westfield", county="Hamilton", org="Independent", ages="4\u201318", region="Central", link="https://westfieldyouthsports.org/programs/softball/in-house/"),
    dict(name="New Palestine Youth League", city="New Palestine", county="Hancock", org="Independent", ages="4\u201312", region="Central", link="https://www.npyl.com/"),
    dict(name="Greenfield Fastpitch Softball Association (GFSA)", city="Greenfield", county="Hancock", org="Independent", ages="6\u201314", region="Central", link="https://www.greenfieldsoftball.org/"),
    dict(name="Shelby County Girls Softball", city="Shelbyville", county="Shelby", org="Independent", ages="4\u201314", region="Central", link="https://shelbyville.in.gov/shelbycountygirlssoftball"),
    dict(name="Ross Center Little League", city="Muncie", county="Delaware", org="Little League", ages="7\u201316", region="Central", link="https://leagues.bluesombrero.com/Default.aspx?tabid=2245414"),
    dict(name="Delta Girls Softball Association (DGSA)", city="Muncie", county="Delaware", org="Independent", ages="6\u201316", region="Central", link="https://www.deltagirlssoftball.com/"),
    dict(name="Yorktown JAA", city="Yorktown", county="Delaware", org="Independent", ages="Check the registration page", region="Central", link="https://yorktownjuniorathleticassociation.teamsnapsites.com/"),
    dict(name="New Castle Little League", city="New Castle", county="Henry", org="Little League", ages="4\u201316", region="Central", link="https://www.newcastlelittleleague.com/Default.aspx?tabid=2774809"),
    dict(name="Smithville Diamonds Little League", city="Bloomington", county="Monroe", org="Little League", ages="4\u201316", region="Central", link="https://www.smithvillediamonds.com/Default.aspx?tabid=1003972"),
    dict(name="Kokomo United Baseball & Softball (KUBS)", city="Kokomo", county="Howard", org="Independent", ages="6\u201314", region="Central", link="https://kokomounited.leagueapps.com/"),
    dict(name="Howard County Youth Program (HCYP)", city="Kokomo", county="Howard", org="Independent", ages="5\u201318", region="Central", link="https://hcyp.teamsnapsites.com/softball-registration/"),
    dict(name="Greentown Girls Softball League (GGSL)", city="Greentown", county="Howard", org="Independent", ages="6\u201312", region="Central", link="https://www.greentownsoftball.com/"),
    dict(name="Mintonye-Southwestern Summer Rec", city="Lafayette", county="Tippecanoe", org="Independent", ages="4\u201314", region="Central", link="https://mintonyesouthwesternrec.weebly.com/registration-divisions-and-rules.html"),
    dict(name="Lafayette Girls Softball League", city="Lafayette", county="Tippecanoe", org="Independent", ages="5\u201315", region="Central", link="https://lafayettesoftball.org/"),
    # South (12)
    dict(name="Charlestown Little League", city="Charlestown", county="Clark", org="Little League", ages="4\u201316", region="South", link="https://www.charlestownlittleleague.com/"),
    dict(name="Jeff/GRC Little League", city="Jeffersonville", county="Clark", org="Little League", ages="6\u201312", region="South", link="https://tshq.bluesombrero.com/Default.aspx?tabid=2480544"),
    dict(name="Silver Creek Little League", city="Sellersburg", county="Clark", org="Little League", ages="4\u201316", region="South", link="https://www.silvercreeklittleleague.com/Default.aspx?tabid=1974379&mid=2028298&newskeyid=HN1&newsid=553577&ctl=newsdetail"),
    dict(name="Chuck Harmon Little League", city="Washington", county="Daviess", org="Little League", ages="4\u201316", region="South", link="https://www.chuckharmonlittleleague.com/"),
    dict(name="South Knox Youth Little League", city="Monroe City", county="Knox", org="Little League", ages="4\u201314", region="South", link="https://www.southknoxyouthbaseball.com/Default.aspx?tabid=1390140"),
    dict(name="Vincennes Girls Softball League", city="Vincennes", county="Knox", org="Independent", ages="8\u201315", region="South", link="https://vincennesgirlssoftballleague.sportngin.com/"),
    dict(name="West Terre Haute Little League", city="West Terre Haute", county="Vigo", org="Little League", ages="4\u201316", region="South", link="https://www.wthll.com/"),
    dict(name="Clinton Little League", city="Clinton", county="Vermillion", org="Little League", ages="4\u201314", region="South", link="https://clintonarealittleleague.org/"),
    dict(name="Jasper Youth Softball League", city="Jasper", county="Dubois", org="Independent", ages="6U\u201318U", region="South", link="https://www.jasperindiana.gov/topic/subtopic.php?topicid%3D27"),
    dict(name="Newburgh Girls Softball", city="Newburgh", county="Warrick", org="Independent", ages="4\u201318", region="South", link="https://www.newburghgirlssoftball.com/"),
    dict(name="Seymour Youth League", city="Seymour", county="Jackson", org="Independent", ages="4\u201314", region="South", link="https://www.seymouryouthleague.com/"),
    dict(name="Evansville Angels Softball", city="Evansville", county="Vanderburgh", org="Independent", ages="5\u201314", region="South", link="https://clubs.bluesombrero.com/evansvilleangelssoftball"),
]

# --- travel teams: West Central Indiana travel softball, by county ---------
# Source: Sports Training Complex LOI research, Dec 9, 2026 (Putnam/Fountain/
# S. Tippecanoe + Parke/Vermillion/Clay/Clinton files), plus Montgomery County
# research Dec 9, 2026. Links verified Dec 9 from each org's own Facebook
# page or website — never guessed. No emails or phone numbers on the page.
# Rows with link=None have no public team page; the team is still listed
# because the org, coach, and home town are verified. Groove softball is
# 11U-B (not 13U — the seed's 13U mention was not supported by the org's
# own July 2026 flyer). WCI Fusion's site (wcifusion.us) does not load, so
# it is listed without a link. Indiana Thunder is baseball-only and is not
# on this page. Static list only: no tryout dates, no roster openings, no
# player search (Player Pool overlap screen).
TRAVEL_TEAMS = [
    dict(county="Boone", name="Lebanon Select 12U", ages="12U",
         town="Lebanon", coach="Gene Gosewehr",
         link=None, link_label=None),
    dict(county="Boone", name="Boone County Badgers Pink", ages="15U",
         town="Lebanon \u2014 Abner Longley Park", coach="Not published",
         link=None, link_label=None),
    dict(county="Clay", name="Clay City 14U Softball (C level)", ages="14U",
         town="Clay City \u2014 Harrison Township Park", coach="Kristie Oliver",
         link=None, link_label=None),
    dict(county="Clinton", name="Groove Softball 11U-B (formerly Midwest Crush 10U-B)", ages="11U",
         town="Frankfort \u2014 256 N Columbia St", coach="Ronnie Steward",
         link="https://facebook.com/people/Groove-Athletics/100086466953670/", link_label="Facebook"),
    dict(county="Fountain", name="Sweet Heat Softball", ages="8U, 9U",
         town="Covington", coach="Alexis Marlene Bridgham",
         link=None, link_label=None),
    dict(county="Fountain", name="Illiana Thunder Softball", ages="16U",
         town="Covington \u2014 Trojan Complex Softball Field", coach="Travis Mitchell",
         link="https://facebook.com/people/Illiana-Thunder-Softball/61591907814903/", link_label="Facebook"),
    # INDIANA SMOKE staleness note (Dec 9, 2026, Supervisor: keep listed):
    # listed on a Jul 2025 flyer + a Feb 2025 Grand Park bracket appearance.
    # Both USSSA team pages show tournament history 2019-2020 only, so these
    # rows claim nothing beyond team/ages/town (coach Not published, no team
    # page). MAY 1, 2027 REFRESH: check Smoke FIRST — look for a current team
    # page, a current coach, and current USSSA activity; pull the rows if the
    # org looks defunct.
    dict(county="Hendricks", name="Indiana Smoke 13U", ages="13U",
         town="Coatesville", coach="Not published",
         link=None, link_label=None),
    dict(county="Montgomery", name="Indiana Revival Softball 12U", ages="12U",
         town="Crawfordsville", coach="Kirstie Warner McClamroch",
         link="https://www.facebook.com/IndianaRevival09", link_label="Facebook"),
    dict(county="Montgomery", name="Indiana Revival Softball 14U B", ages="14U",
         town="Crawfordsville", coach="Not published",
         link="https://www.facebook.com/IndianaRevival09", link_label="Facebook"),
    dict(county="Montgomery", name="Indiana Revival Softball 16U", ages="16U",
         town="Crawfordsville", coach="Not published",
         link="https://www.facebook.com/IndianaRevival09", link_label="Facebook"),
    dict(county="Parke", name="Indiana Force 12U", ages="12U",
         town="Montezuma \u2014 1318 Jackson St", coach="Kayla Benson",
         link="https://www.facebook.com/profile.php?id=61592734015596", link_label="Facebook"),
    dict(county="Parke", name="Indiana Force 14U", ages="14U",
         town="Montezuma \u2014 1318 Jackson St", coach="Jared Salmon",
         link=None, link_label=None),
    dict(county="Parke", name="WCI Fusion 16U", ages="16U",
         town="Rockville \u2014 Parke Heritage HS", coach="Ty Cheuvront",
         link=None, link_label=None),
    dict(county="Putnam", name="Lady Vipers 10U", ages="10U",
         town="Greencastle \u2014 Big Walnut Sports Park", coach="Derrik Patterson",
         link="https://facebook.com/people/Lady-Vipers-Softball/61589768397524/", link_label="Facebook"),
    dict(county="Putnam", name="Lady Vipers 12U", ages="12U",
         town="Greencastle \u2014 Big Walnut Sports Park", coach="Zac Remsburg",
         link="https://facebook.com/people/Lady-Vipers-Softball/61589768397524/", link_label="Facebook"),
    dict(county="Putnam", name="Bombers Premier 2012\u2013Doolin", ages="12U (2012 birth year)",
         town="Greencastle", coach="Destiny Doolin",
         link="https://play.bullpentournaments.com/public/team/details/d6255129-255e-4e50-91bb-4c428eb22e76", link_label="Team profile"),
    dict(county="Putnam", name="Indiana Smoke 16U", ages="16U",
         town="Greencastle", coach="Not published",
         link=None, link_label=None),
    dict(county="Tippecanoe", name="Indiana Magic 9U", ages="9U",
         town="Lafayette \u2014 Mar Len Park", coach="Tony Schnepp",
         link="https://www.facebook.com/indianamagic", link_label="Facebook"),
    dict(county="Tippecanoe", name="Indiana Magic 10U", ages="10U",
         town="Lafayette \u2014 Mar Len Park", coach="Beth Hess",
         link="https://www.facebook.com/indianamagic", link_label="Facebook"),
    dict(county="Tippecanoe", name="Indiana Shockwaves Ivey 11U", ages="11U",
         town="Lafayette \u2014 Shadeland Park", coach="Scott Ivey",
         link="https://theindianashockwaves.com", link_label="Website"),
    dict(county="Tippecanoe", name="Indiana Magic 16U", ages="16U",
         town="Lafayette", coach="Blair Mathis",
         link="https://www.facebook.com/indianamagic", link_label="Facebook"),
    dict(county="Tippecanoe", name="Indiana Magic (8U, 12U, 18U)", ages="8U, 12U, 18U",
         town="Lafayette", coach="Melissa Forrester (org); 8U Amber Antczak; 12U Corey Forrester; 18U Jerry Lewellen, Corey Forrester, Bill Cummings",
         link="https://www.facebook.com/indianamagic", link_label="Facebook"),
    dict(county="Tippecanoe", name="Tippy Explosion", ages="10U, 12U, 14U, 16U, 18U",
         town="Lafayette", coach="Dustin Floyd (10U manager)",
         link="https://www.facebook.com/TippyExplosion", link_label="Facebook"),
]

def travel_teams_body():
    import html as _html
    counties = ["Boone", "Clay", "Clinton", "Fountain", "Hendricks", "Montgomery", "Parke", "Putnam", "Tippecanoe", "Vermillion"]
    sections = ""
    for county in counties:
        teams = [t for t in TRAVEL_TEAMS if t["county"] == county]
        if not teams:
            sections += ('<section class="block"><h2>%s County</h2>'
                         '<p class="sub">No travel softball teams found in %s County yet. Know one? <a href="contact.html">Tell us</a>.</p></section>\n'
                         % (county, county))
            continue
        rows = ""
        for t in teams:
            if t["link"]:
                contact = ('<a href="%s" target="_blank" rel="noopener">%s &rarr;</a>'
                           % (_html.escape(t["link"], quote=True), t["link_label"]))
            else:
                contact = "No team page found"
            rows += ('<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>\n'
                     % (_html.escape(t["name"]), _html.escape(t["ages"]),
                        _html.escape(t["town"]), _html.escape(t["coach"]), contact))
        sections += ('<section class="block"><h2>%s County</h2>'
                     '<table class="costs"><thead><tr><th>Team</th><th>Ages</th><th>Home</th><th>Coach</th><th>Contact</th></tr></thead>'
                     '<tbody>%s</tbody></table></section>\n' % (county, rows))
    return """<section class="page active" data-page="travel-teams">
        <div class="crumb">Parent guide</div>
        <h1 class="pagetitle">West Central Indiana Travel Softball Teams</h1>
        <p class="lede">Travel fastpitch teams based in west-central Indiana &mdash; Boone, Clay, Clinton, Fountain, Hendricks, Montgomery, Parke, Putnam, Tippecanoe, and Vermillion counties. Find a team near you, then follow its own page for the details.</p>
        <nav class="nextstrip" aria-label="Start here"><a class="nextcard primary" href="best-bat.html"><img class="cardimg" src="photo-bat-swing-768.webp" alt="A fastpitch batter mid-swing at home plate" loading="lazy" /><span class="t">Pick her tryout bat &rarr;</span><span class="d">Six fastpitch bats by age and budget, prices checked &mdash; the right length and drop for a private tryout.</span></a><a class="nextcard" href="tryouts.html"><span class="t">Open roster spots &rarr;</span><span class="d">Private tryouts and interest forms open right now, verified on the team&rsquo;s own page.</span></a><a class="nextcard" href="cages.html"><img class="cardimg" src="photo-batter-contact-768.webp" alt="A fastpitch batter making contact at home plate" loading="lazy" /><span class="t">Winter swings near you &rarr;</span><span class="d">Indoor cages and training facilities across Indiana to get tryout-ready before spring.</span></a></nav>
        <p class="note"><strong>Last updated Dec 9, 2026 &mdash; %d teams in %d counties.</strong> This is a static list of teams &mdash; no tryout dates or open roster spots are listed here. Coverage is partial: a team may have formed since this list was checked, and coaches change. A link goes to the team&rsquo;s own Facebook page or website; where a team has no public page, that is stated rather than guessed. If a link is wrong or a team is missing, <a href="contact.html">tell us</a> and it gets checked and added.</p>
%s
        <section class="block">
          <h2>Is your team missing from this list?</h2>
          <p class="sub"><a href="contact.html">Add your team and contact info to our directory! &rarr;</a></p>
        </section>
        <section class="block">
          <h2>More from the directory</h2>
          <p class="sub">Playing a tournament weekend instead? See the <a href="tournament-calendar.html">2027 tournament calendar</a> and the <a href="cages.html">batting cages near you</a>.</p>
        </section>
      </section>""" % (len(TRAVEL_TEAMS), len({t["county"] for t in TRAVEL_TEAMS}), sections)

def rec_leagues_body():
    import html as _html
    counties = sorted({l["county"] for l in REC_LEAGUES})
    n = len(REC_LEAGUES)
    copts = "".join('<option value="%s">%s County</option>' % (c, c) for c in counties)
    rows = ""
    for l in REC_LEAGUES:
        rows += ('<tr data-region="%s" data-county="%s" data-org="%s">'
                 '<td><strong>%s</strong></td><td>%s</td><td>%s</td><td>%s</td><td>%s</td>'
                 '<td><a href="%s" target="_blank" rel="noopener">Register &rarr;</a></td></tr>\n'
                 % (l["region"], _html.escape(l["county"]), _html.escape(l["org"]),
                    _html.escape(l["name"]), _html.escape(l["city"]),
                    _html.escape(l["county"]), _html.escape(l["org"]),
                    _html.escape(l["ages"]), _html.escape(l["link"], quote=True)))
    sel = 'style="border:1px solid var(--line);border-radius:8px;padding:9px 12px;background:var(--bg);color:var(--ink);font:inherit;min-height:40px;"'
    return """<section class="page active" data-page="rec-leagues">
        <div class="crumb">Parent guide</div>
        <h1 class="pagetitle">Indiana Youth Softball Rec Leagues: Find One Near You</h1>
        <p class="lede">Rec softball is where most Indiana girls start &mdash; local games, volunteer coaches, everyone plays. Search the list below by town or county, or filter by region, to find a league near you.</p>
        <div style="height:16px"></div>
        <p class="note"><strong>%d leagues in %d counties, checked Dec 2, 2026.</strong> Most rec leagues open registration in January and close in mid-March, so a link may show next season&rsquo;s dates or last season&rsquo;s page &mdash; it still takes you to the league&rsquo;s own registration page. Coverage is partial &mdash; Indiana has 92 counties and this list does not have a verified league for all of them yet. If your town is not listed, check the official finders at the bottom of this page.</p>
        <section class="block">
          <h2>Find a rec league near you</h2>
          <p class="sub">Type a town, league name or county &mdash; or pick a county or region from the list. The table filters as you type. No account, no email, nothing leaves your browser.</p>
          <div class="searchbar">
            <input type="search" id="rsearch" placeholder="Search by league, town or county&hellip;" aria-label="Search leagues" />
            <select id="rcounty" aria-label="Filter by county" %s>
              <option value="">All counties</option>
              %s
            </select>
            <select id="rregion" aria-label="Filter by region" %s>
              <option value="all">All regions</option>
              <option value="North">Northern Indiana</option>
              <option value="Central">Central Indiana</option>
              <option value="South">Southern Indiana</option>
            </select>
            <select id="rorg" aria-label="Filter by organization" %s>
              <option value="all">All organizations</option>
              <option value="Little League">Little League</option>
              <option value="Babe Ruth">Babe Ruth</option>
              <option value="Independent">Independent</option>
            </select>
            <button class="btn ghost" type="button" id="rclear">Clear filters</button>
          </div>
          <p class="resultcount" id="rcount"></p>
          <table class="costs">
            <thead><tr><th>League</th><th>City</th><th>County</th><th>Organization</th><th>Ages</th><th>Sign up</th></tr></thead>
            <tbody id="rbody">
%s
            </tbody>
          </table>
          <div class="empty" id="rempty" style="display:none;margin-top:12px;">No leagues match that search yet &mdash; that search is exactly the kind of league this site adds next. Try the official finders below.</div>
        </section>
        <section class="block">
          <h2>Official league finders</h2>
          <p class="sub">If your town is not on this list yet, the national finders are the next stop. Little League and Babe Ruth both keep a finder by zip code.</p>
          <p><a href="https://www.littleleague.org/play-little-league/league-finder/" target="_blank" rel="noopener">Little League league finder &rarr;</a></p>
          <p><a href="https://www.baberuthleague.org/" target="_blank" rel="noopener">Babe Ruth League &rarr;</a></p>
          <p class="note">Know a league we missed, or a link that broke? <a href="contact.html">Tell us</a> and it gets checked and added.</p>
        </section>
      </section>
    <script>
      var rrows = document.querySelectorAll("#rbody tr");
      function rrender() {
        var q = (document.getElementById("rsearch").value || "").trim().toLowerCase();
        var c = document.getElementById("rcounty").value;
        var r = document.getElementById("rregion").value;
        var o = document.getElementById("rorg").value;
        var n = 0;
        rrows.forEach(function (tr) {
          var hay = tr.textContent.toLowerCase();
          var ok = (!q || hay.indexOf(q) !== -1)
            && (!c || tr.getAttribute("data-county") === c)
            && (r === "all" || tr.getAttribute("data-region") === r)
            && (o === "all" || tr.getAttribute("data-org") === o);
          tr.style.display = ok ? "" : "none";
          if (ok) n++;
        });
        document.getElementById("rcount").textContent = n + (n === 1 ? " league" : " leagues") + " listed";
        document.getElementById("rempty").style.display = n ? "none" : "";
      }
      document.getElementById("rsearch").addEventListener("input", rrender);
      document.getElementById("rcounty").addEventListener("change", rrender);
      document.getElementById("rregion").addEventListener("change", rrender);
      document.getElementById("rorg").addEventListener("change", rrender);
      document.getElementById("rclear").addEventListener("click", function () {
        document.getElementById("rsearch").value = "";
        document.getElementById("rcounty").value = "";
        document.getElementById("rregion").value = "all";
        document.getElementById("rorg").value = "all";
        rrender();
      });
      rrender();
    </script>""" % (n, len(counties), sel, copts, sel, sel, rows)


# --- tryouts: verified open roster spots + programs to watch --------------
# Sources: three regional research runs, Dec 2, 2026 (North, Central,
# South + statewide). The 2027 tryout season is mostly over (rosters set
# Jul-Oct 2026), so the open list is short on purpose: only private-tryout
# and interest-form routes verified live on the team's own page/form.
# Excluded: the unattributed Dec 5/12/19 Google Form (no org, city, or
# location named); the Cyclones form (no location/contact/org base);
# Shockwaves South as an open listing (form is from the 2026 cycle — it is
# in the watch list with a "contact to confirm" note instead).
TRYOUTS = [
    dict(name="Fusion Jones", ages="14U / 16U",
         positions="All positions considered; pitching and catching a plus",
         when="Private tryouts, ongoing",
         where="Tecumseh High School Softball Fields (Evansville area, Warrick County)",
         contact="(812) 608-0720 \u00b7 fusionjones2011@gmail.com",
         link="https://docs.google.com/forms/d/e/1FAIpQLSe_bC6HDdTPAjKiTZoddUSxaCIekdefAUMX1BTPE8qDdZcYyQ/viewform",
         note="Costs as listed on the form: tournament fees $1,000\u2013$1,250; uniforms $300\u2013$500."),
    dict(name="Panther Fastpitch", ages="10U / 12U / 13U / 16U",
         positions="Not stated \u2014 the form asks for a primary and secondary position",
         when="Private tryouts by inquiry \u2014 no dated tryout published",
         where="Griffith, Lake County (org base; tryout location set when arranged)",
         contact="panthersfastpitch219@gmail.com",
         link="https://docs.google.com/forms/d/e/1FAIpQLSeabHWBgzZQMQGNiY8UtsOyItVeZiNnjd0V2mqCAtyrFn8HVA/viewform?usp=embed_facebook",
         note=""),
    dict(name="Indiana Shockwaves", ages="10U\u201318U",
         positions="No specific opening stated",
         when="No scheduled tryout \u2014 submit the interest form; roster spots open occasionally",
         where="Statewide (Regional and National teams)",
         contact="shockwavesinfo@gmail.com",
         link="https://docs.google.com/forms/d/e/1FAIpQLSdOzKAnvxytFosbIoA6eeVirJrGdA8e4br8ykpvP07Bjkjiuw/viewform?usp=send_form",
         note=""),
]

# Programs whose tryout page was verified to exist (loaded Dec 2, 2026),
# even though no tryout is open right now. Watch these for the 2028 cycle.
TRYOUT_WATCH = [
    dict(name="Carmel Dads' Club \u2014 Lady Pups", city="Carmel",
         watch="Tryouts announced in May each year; ages 8U\u201313U",
         link="https://www.carmeldadsclub.org/travel-softball"),
    dict(name="Westfield Youth Sports (WYSI) Travel Softball", city="Westfield",
         watch="Tryout page exists (9U\u201316U); dates shown are 2025\u201326 \u2014 watch for the 2026\u201327 update",
         link="https://sports.bluesombrero.com/Default.aspx?tabid=492700"),
    dict(name="Indiana Shockwaves", city="Statewide",
         watch="Interest form open now; tryout schedules posted when set",
         link="https://theindianashockwaves.com/committed-players"),
    dict(name="Franklin Township Softball \u2014 Flashes All-Stars / Indy Lightning", city="Indianapolis",
         watch="All-star tryouts late May / early June; 8U/10U/12U; rec-league players only",
         link="https://ftsoftball.com/content/pages/6949"),
    dict(name="Oaklandon Youth Org \u2014 Red Storm", city="Indianapolis",
         watch="All-star teams form Oct / early Nov; 2027 travel teams set \u2014 watch for the 2028 cycle",
         link="https://oyoball.org/2027-all-star-tryouts-start-soon/"),
    dict(name="US Athletic / The Strike Zone", city="Noblesville",
         watch="Tryout page exists (10U / 13U softball); content shown is 2025 \u2014 watch for an update",
         link="https://www.thestrikezonellc.com/blank-1"),
    dict(name="Foundry Fastpitch", city="Hebron",
         watch="2027 window ran mid-Aug through late Oct 2026 \u2014 expect a similar window for 2028",
         link="https://www.foundryfastpitch.com/tryouts"),
    dict(name="Mad Apple Softball", city="Fort Wayne",
         watch="Team-application page (not a dated tryout page); travel teams 10U\u201318U",
         link="https://www.madapplesoftball.com/sign-up"),
    dict(name="Shockwaves South", city="Washington",
         watch="Tryout inquiry form exists; contact Coach Peyton Shoultz (812-582-4872) to confirm current availability \u2014 the form on file is from the 2026 cycle",
         link="https://docs.google.com/forms/d/e/1FAIpQLSfbqg2aNdSb-x3hPOS4eDqTvlskc91jFQcAdUFp4-n6VOwiig/viewform"),
    dict(name="Indiana Magic Gold", city="Statewide",
         watch="NOT a tryout \u2014 interest only, evaluated through player profiles and film; ages 9U\u201318U",
         link="https://indianamagicgold.com/portal"),
]

def tryouts_body():
    import html as _html
    cards = ""
    for t in TRYOUTS:
        note = f'<p class="note">{_html.escape(t["note"])}</p>' if t["note"] else ""
        cards += ('<article class="card"><h3>%s</h3>'
                  '<p class="meta">%s &middot; %s</p>'
                  '<p>Positions: %s</p>'
                  '<p>%s</p>'
                  '<p>Contact: %s</p>%s'
                  '<p><a class="afflink" href="%s" target="_blank" rel="noopener">Tryout form &rarr;</a></p></article>\n'
                  % (_html.escape(t["name"]), _html.escape(t["ages"]),
                     _html.escape(t["where"]), _html.escape(t["positions"]),
                     _html.escape(t["when"]), _html.escape(t["contact"]), note,
                     _html.escape(t["link"], quote=True)))
    rows = ""
    for w in TRYOUT_WATCH:
        rows += ('<tr><td><strong>%s</strong></td><td>%s</td><td>%s</td>'
                 '<td><a href="%s" target="_blank" rel="noopener">Tryout page &rarr;</a></td></tr>\n'
                 % (_html.escape(w["name"]), _html.escape(w["city"]),
                    _html.escape(w["watch"]), _html.escape(w["link"], quote=True)))
    return """<section class="page active" data-page="tryouts">
        <div class="crumb">Directory</div>
        <h1 class="pagetitle">Indiana Fastpitch Softball Tryouts &amp; Open Roster Spots</h1>
        <p class="lede">Travel teams looking for players right now &mdash; and the programs to watch for the next tryout cycle. Every listing below was verified on the team&rsquo;s own page or form.</p>
        <nav class="nextstrip" aria-label="Start here"><a class="nextcard primary" href="league-age-calculator.html"><img class="cardimg" src="photo-league-age-768.webp" alt="A youth softball team in a huddle with gloves up" loading="lazy" /><span class="t">Which division is she? &rarr;</span><span class="d">Her league age and division from one birthdate, before you contact a team.</span></a><a class="nextcard" href="travel-teams.html"><img class="cardimg" src="photo-rec-leagues-768.webp" alt="Youth softball players in a game on a dirt infield" loading="lazy" /><span class="t">Travel teams by county &rarr;</span><span class="d">Every west-central Indiana team, not just the open spots below.</span></a><a class="nextcard" href="best-bat.html"><img class="cardimg" src="photo-bat-swing-768.webp" alt="A fastpitch batter mid-swing at home plate" loading="lazy" /><span class="t">Pick her tryout bat &rarr;</span><span class="d">Six fastpitch bats by age and budget, prices checked &mdash; the right length and drop for a private tryout.</span></a></nav>
        <p class="note"><strong>Checked Dec 2, 2026.</strong> The 2027 tryout season is mostly over &mdash; most Indiana travel teams held tryouts July through October 2026 and rosters are set. What is open right now is private tryouts and interest forms, and that is all that is listed here. Tryouts move fast &mdash; confirm on the team&rsquo;s own page before you drive. For the full list of west-central Indiana travel teams &mdash; every team by county, not just open spots &mdash; see <a href="travel-teams.html">West Central Indiana Travel Softball Teams</a>. New to the game? Start with a <a href="rec-leagues.html">rec league</a> &mdash; most girls play a season or two of rec before travel. Not sure which division she belongs in? The <a href="league-age-calculator.html">league age calculator</a> gives it from her birthdate.</p>
        <section class="block">
          <h2>Open now</h2>
          <p class="sub">Verified open routes as of Dec 2, 2026. Private tryouts and interest forms &mdash; no dated group tryout is currently open anywhere in Indiana that we could verify.</p>
          <div class="grid">
%s
          </div>
        </section>
        <section class="block">
          <h2>Programs to watch for 2028 tryouts</h2>
          <p class="sub">These programs&rsquo; tryout pages were verified to exist on Dec 2, 2026, even though no tryout is open right now. Most Indiana travel tryouts land July through October &mdash; check back in summer 2027.</p>
          <table class="costs">
            <thead><tr><th>Program</th><th>City</th><th>What to watch for</th><th>Tryout page</th></tr></thead>
            <tbody>
%s
            </tbody>
          </table>
          <p class="note" style="margin-top:10px;">Know a team with an open spot, or a link that broke? <a href="contact.html">Tell us</a> and it gets checked and added.</p>
        </section>
      </section>""" % (cards, rows)


# --- gear pages ---------------------------------------------------------------
# Source: research/gear.md (verified Nov 30, 2026 at Dick's / manufacturer pages).
BATS = [
    dict(name="2027 Easton Ghost OG", drops="-10 / -11 (balanced); -9 / -8 (end-loaded)",
         price="$449.99", tag="New flagship",
         why="Released June 2026 as the new Ghost flagship. Double Barrel construction, bigger sweet spot, less break-in sting than past Ghosts. BatReviews&rsquo; #1 2027 fastpitch bat (9.4/10). 4.9 stars / 49 reviews at Dick&rsquo;s.",
         best="Power hitters; the most-hyped bat of the 2027 season. 12U/14U in -10/-11.",
         link="https://www.dickssportinggoods.com/p/easton-ghost-og-fastpitch-bat-2027-11-26easwsofttwllu8qcemy/26easwsofttwllu8qcemy"),
    dict(name="2026 Easton Ghost Advanced", drops="-11 / -10 (balanced); -9 / -8 (end-loaded)",
         price="$449.99 at most retailers Dec 15 (was $399.98 Nov 30; $499.99 MSRP)", tag="Best overall",
         why="Third-generation Double Barrel 3 + Sonic Comp Max composite; the exit-velocity benchmark in travel ball, high school, and NCAA dugouts. JustBats&rsquo; #1 overall for 2026&ndash;27. BatReviews 9.3/10.",
         best="The default recommendation for serious travel players. 12U/14U in -10/-11; stronger hitters move to -9/-8.",
         link="https://easton.rawlings.com/s/rawlings-consolidated/product/E00711884.html",
         amazon="https://www.amazon.com/dp/B0CS12QSXZ?tag=hoosierdiamon-20"),
    dict(name="2027 Louisville Slugger LXT", drops="-11 / -10 / -9",
         price="$399.99", tag="Best balanced",
         why="Revamped PBF-X single-wall composite barrel, balanced swing weight, two-piece construction. Louisville&rsquo;s volume workhorse &mdash; forgiving, fast through the zone, big sweet spot. JustBats ranks it with the Ghost Advanced as best overall.",
         best="Contact hitters and all-around players who want pop without sacrificing bat speed. 10U/12U/14U &mdash; the safest pick across all three age groups.",
         link="https://www.dickssportinggoods.com/p/louisville-slugger-lxt-fastpitch-bat-2027-11-26louwsoft9izb1i6fsfu/26louwsoft9izb1i6fsfu"),
    dict(name="2026 Louisville Slugger Kryo", drops="-11 / -10 / -9 / -8",
         price="$349.99 (sale; $449.99 was)", tag="Slappers&rsquo; favorite",
         why="GO-EX1 gapped-wall barrel + VTX connection + XPND end cap &mdash; Louisville&rsquo;s largest fastpitch sweet spot. Bat Digest&rsquo;s #1 of 70 bats at -11. 4.9 stars / 28 reviews at Dick&rsquo;s (-11); 4.8 stars / 55 reviews (-10).",
         best="Slappers and contact hitters in -11; power hitters in -9/-8. 10U/12U in -11 is its sweet spot.",
         link="https://www.dickssportinggoods.com/p/louisville-slugger-kryo-fastpitch-bat-2026-11-25louwsoftkryfp112eti/25louwsoftkryfp112eti?recid=DS_PDP_YMAL_1"),
    dict(name="2026 DeMarini CF", drops="-11 / -10 / -9 / -8",
         price="$399.99", tag="Most consistent",
         why="Paraflex Plus composite barrel, balanced swing, the most consistent feel in the lineup year after year. DeMarini describes the -11 as &ldquo;preferred by young contact hitters and slappers.&rdquo; Note: the 2025 CF is a closeout at ~$125 in some shops &mdash; same feel, much cheaper.",
         best="Contact hitters, slappers, players who value barrel control. 12U/14U staple in -10/-11.",
         link="https://www.dickssportinggoods.com/p/demarini-cf-fastpitch-bat-2026-11-25demwsoftcf112026bee/25demwsoftcf112026bee",
         amazon="https://www.amazon.com/dp/B0FJJNQK5Z?tag=hoosierdiamon-20"),
    dict(name="2026 Rawlings Mantra", drops="-11 / -10 / -9",
         price="$399.99 list (street deals $180&ndash;$230)", tag="Best value flagship",
         why="Two-piece composite with a big sweet spot and strong gap power at a street price well under the other flagships. Bat Digest grade A- at -11.",
         best="Families who want flagship feel without flagship price. 10U/12U in -11; 14U in -10.",
         link="https://www.dickssportinggoods.com/p/rawlings-mantra-fastpitch-bat-2026-10-25rawwsoftmntr10fpiuy/25rawwsoftmntr10fpiuy",
         amazon="https://www.amazon.com/dp/B0FFNY3GFG?tag=hoosierdiamon-20"),
]

# Purchase-link pattern (baseball directory, Dec 1, 2026): Quick Picks table,
# navy buy button with the price inside, award tag, 2 reason bullets, one
# honest "Keep in mind", a "Bottom line" — all drawn from the page's existing
# copy. Prices checked Dec 25, 2026 at Dick's and Nov 30, 2026 on Amazon; the Friday link-refresh moves dates
# forward only after re-checking.
_BAT_PATTERN = {
    "2027 Easton Ghost OG": dict(
        qp="Power hitters",
        bullets=["Double Barrel construction with a bigger sweet spot and less break-in sting than past Ghosts",
                 "BatReviews&rsquo; #1 2027 fastpitch bat (9.4/10); 4.9 stars from 49 reviews at Dick&rsquo;s"],
        keep="Like every composite, it needs some break-in before it feels its best.",
        bottom="The most-hyped bat of the 2027 season \u2014 for power hitters who want the new flagship.",
        btn_price="$449.99",
        pricenote="Price checked Dec 25, 2026."),
    "2026 Easton Ghost Advanced": dict(
        qp="Serious travel players",
        bullets=["Third-generation Double Barrel 3 + Sonic Comp Max composite",
                 "JustBats&rsquo; #1 overall for 2026\u201327 and the exit-velocity benchmark in travel ball, high school, and NCAA dugouts"],
        keep="Composite bats need break-in before they feel their best, and this one is priced like a flagship.",
        bottom="The default recommendation for serious travel players.",
        btn_price="$449.99",
        pricenote="$499.99 MSRP; Amazon price checked Nov 30, 2026 ($399.98 then), most retailers $449.99 Dec 15, 2026 — check the link for today&rsquo;s price. Also at <a href=\"https://easton.rawlings.com/s/rawlings-consolidated/product/E00711884.html\" target=\"_blank\" rel=\"noopener\">Easton &rarr;</a>"),
    "2027 Louisville Slugger LXT": dict(
        qp="Contact hitters, all-around players",
        bullets=["Revamped PBF-X single-wall composite barrel with a balanced swing weight",
                 "Forgiving and fast through the zone with a big sweet spot \u2014 JustBats ranks it with the Ghost Advanced as best overall"],
        keep="Balanced bats trade a little power for bat speed \u2014 if she wants max pop, an end-loaded bat hits harder.",
        bottom="The safest pick across all three age groups.",
        btn_price="$399.99",
        pricenote="Price checked Dec 25, 2026."),
    "2026 Louisville Slugger Kryo": dict(
        qp="Slappers and contact hitters",
        bullets=["GO-EX1 gapped-wall barrel \u2014 Louisville&rsquo;s largest fastpitch sweet spot",
                 "Bat Digest&rsquo;s #1 of 70 bats at -11; 4.9 stars from 28 reviews at Dick&rsquo;s (-11)"],
        keep="Its sweet spot is the -11 \u2014 power hitters should look at the -9/-8 instead.",
        bottom="Slappers&rsquo; favorite \u2014 and the best -11 in the lineup.",
        btn_price="$349.99",
        pricenote="Sale price; $449.99 was. Price checked Dec 25, 2026."),
    "2026 DeMarini CF": dict(
        qp="Contact hitters and slappers",
        bullets=["Paraflex Plus composite barrel with the most consistent feel in the lineup year after year",
                 "DeMarini calls the -11 \u201cpreferred by young contact hitters and slappers\u201d"],
        keep="The 2025 CF is a closeout at ~$125 in some shops \u2014 same feel, much cheaper, so check that before paying full price for the 2026.",
        bottom="The 12U/14U staple for contact hitters and slappers.",
        btn_price="$399.99",
        pricenote="Price checked Nov 30, 2026. Also at <a href=\"https://www.dickssportinggoods.com/p/demarini-cf-fastpitch-bat-2026-11-25demwsoftcf112026bee/25demwsoftcf112026bee\" target=\"_blank\" rel=\"noopener\">Dick&rsquo;s &rarr;</a>"),
    "2026 Rawlings Mantra": dict(
        qp="Families who want flagship feel",
        bullets=["Two-piece composite with a big sweet spot and strong gap power",
                 "Bat Digest grade A- at -11 \u2014 at a street price well under the other flagships"],
        keep="The $399.99 list price is rarely what anyone pays \u2014 street deals run $180\u2013$230, so shop around.",
        bottom="Flagship feel without flagship price.",
        btn_price="$399.99",
        pricenote="List price; street deals run $180\u2013$230. Price checked Nov 30, 2026. Also at <a href=\"https://www.dickssportinggoods.com/p/rawlings-mantra-fastpitch-bat-2026-10-25rawwsoftmntr10fpiuy/25rawwsoftmntr10fpiuy\" target=\"_blank\" rel=\"noopener\">Dick&rsquo;s &rarr;</a>"),
}

# --- gear pages: gloves ------------------------------------------------------
# Source: research Dec 1, 2026 — prices checked Dec 1, 2026 on the linked
# retailer pages (Dick's, Wilson, SPC Sports) and Amazon via DealNews live
# checks; ASINs verified against the product name before linking.
# Non-Amazon prices re-checked Dec 10, 2026 — all four unchanged; Amazon
# blocks automated checks, so the two Amazon-only prices stay at Dec 1.
GLOVES = [
    dict(name="Rawlings Liberty Advanced 12\"",
         sizes="11.75\"–13.25\" (12\" shown)",
         price="$229.99", tag="Best overall",
         best="Travel and high school infielders; the most popular fastpitch glove. 12U/14U in 12\".",
         link="https://www.dickssportinggoods.com/p/rawlings-12-liberty-advanced-color-sync-series-fastpitch-glove-26rawwbase0m3lhqjxbb0/26rawwbase0m3lhqjxbb0?color=White/Berry/Gold",
         amazon="https://www.amazon.com/dp/B0DP7GKWKL?tag=hoosierdiamon-20",
         btn_label="Check Price at Dick&rsquo;s"),
    dict(name="Wilson A2000 Fastpitch 12\"",
         sizes="12\" (infield)",
         price="$329.95", tag="Best premium",
         best="College-bound varsity infielders. 14U and high school in 12\".",
         link="https://www.wilson.com/en-us/products/2027-a2000-fphgss-12-infield-fastpitch-glove-wbg071?variant=54116766351674",
         amazon="https://www.amazon.com/dp/B0GNDB5K36?tag=hoosierdiamon-20",
         btn_label="Check Price at Wilson"),
    dict(name="Wilson A1000 IF12 12\"",
         sizes="12\" (infield)",
         price="$139.87 (sale; $199.95 list)", tag="Best value leather",
         best="High school infielders and utility players; JV moving up to varsity. 12U/14U in 12\".",
         link="https://spcsports.com/collections/wilson-baseball-fastpitch-softball-gloves/products/2025-wilson-a1000-12-if12-fastpitch-softball-glove-wbw10259112",
         btn_label="Check Price at SPC Sports"),
    dict(name="Mizuno MVP Prime 12.5\"",
         sizes="11.5\"–13\" (12.5\" shown)",
         price="$99.99 (list $130)", tag="Best budget leather",
         best="Outfielders and utility players who want real leather without the premium bill. 12U and up in 12.5\".",
         amazon="https://www.amazon.com/dp/B097F9SQWH?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Rawlings Heart of the Hide R2G 12.5\"",
         sizes="11.75\"–12.75\" (12.5\" shown)",
         price="$329.99", tag="Best pro leather",
         best="Varsity players who want pro-grade leather that holds its shape for years. 14U and high school in 12.5\".",
         link="https://www.dickssportinggoods.com/p/rawlings-12-5-heart-of-the-hide-r2g-fastpitch-glove-26rawwbasefogye1cbtta/26rawwbasefogye1cbtta",
         amazon="https://www.amazon.com/dp/B0FKB2ZBQT?tag=hoosierdiamon-20",
         btn_label="Check Price at Dick&rsquo;s"),
    dict(name="Rawlings Sure Catch Youth Softball 11.5\"",
         sizes="10\"–11.5\" (11.5\" shown)",
         price="About $42", tag="Best first glove",
         best="First-season 8U/10U players, ages 9–10. 11.5\" fits most 10U hands.",
         amazon="https://www.amazon.com/dp/B0FHYLSNVY?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
]

# Purchase-link pattern (baseball directory, Dec 1, 2026): Quick Picks table,
# navy buy button with the price inside, award tag, 2 reason bullets, one
# honest "Keep in mind", a "Bottom line" — all drawn from the research above.
# Prices checked Dec 1, 2026; non-Amazon prices re-checked Dec 10, 2026
# (all unchanged); the Friday link-refresh moves dates forward only
# after re-checking.
_GLOVE_PATTERN = {
    "Rawlings Liberty Advanced 12\"": dict(
        qp="Most travel players",
        bullets=["Full-grain leather with Poron XRD palm padding, built for female athletes&rsquo; hands",
                 "70% factory break-in &mdash; game-ready in days, not weeks"],
        keep="At $229.99 it is real money for a glove she will outgrow &mdash; buy the size she needs now, not next year.",
        bottom="The default fastpitch glove &mdash; if you only buy one, buy this.",
        btn_price="$229.99",
        pricenote="Price checked Dec 10, 2026. Also on <a href=\"https://www.amazon.com/dp/B0DP7GKWKL?tag=hoosierdiamon-20\" target=\"_blank\" rel=\"noopener sponsored\">Amazon &rarr;</a>"),
    "Wilson A2000 Fastpitch 12\"": dict(
        qp="College-bound varsity players",
        bullets=["Pro Stock leather with a SuperSkin shell &mdash; lighter than full leather without giving up structure",
                 "Dual Welting and an H-web built for quick transfers at second, short, and third"],
        keep="Stiff out of the box &mdash; plan a real off-season break-in, and at $329.95 it is the most expensive glove on this page.",
        bottom="The flagship &mdash; buy it when her position and hand size are settled.",
        btn_price="$329.95",
        pricenote="2027 list price at Wilson. Price checked Dec 10, 2026. Also on <a href=\"https://www.amazon.com/dp/B0GNDB5K36?tag=hoosierdiamon-20\" target=\"_blank\" rel=\"noopener sponsored\">Amazon &rarr;</a>"),
    "Wilson A1000 IF12 12\"": dict(
        qp="High school infielders",
        bullets=["Full-grain leather made in Wilson&rsquo;s A2000 factory, at roughly half the A2000&rsquo;s price",
                 "Mavtrax&rsquo;s #1 overall high school glove &mdash; a 12-inch infield pattern that covers second, third, and utility"],
        keep="Needs a real break-in, and the white in the colorway means it is a fielder&rsquo;s glove, not a pitcher&rsquo;s.",
        bottom="Most of the A2000&rsquo;s glove for about half the money.",
        btn_price="$139.87",
        pricenote="2025 model, $199.95 list. Price checked Dec 10, 2026 at SPC Sports."),
    "Mizuno MVP Prime 12.5\"": dict(
        qp="Outfielders on a budget",
        bullets=["Bio Soft leather with a Center Pocket design &mdash; game-ready fast, no long wrestling match",
                 "12.5 inches gives outfielders the reach for fly balls in the gap"],
        keep="It will not last as many seasons as a Heart of the Hide &mdash; but at $100, it does not have to.",
        bottom="The best leather-for-the-dollar in fastpitch.",
        btn_price="$99.99",
        pricenote="$130 list. Price checked Dec 1, 2026 (DealNews live Amazon check)."),
    "Rawlings Heart of the Hide R2G 12.5\"": dict(
        qp="Varsity players who want pro leather",
        bullets=["Full-grain steerhide with Poron XRD padding &mdash; the leather that molds to her hand and holds its shape for years",
                 "R2G (Ready-2-Go) break-in gets it game-ready faster than the classic Heart of the Hide"],
        keep="Still stiff at first &mdash; plan an off-season break-in &mdash; and $329.99 is the top of this page.",
        bottom="The glove that lasts through graduation.",
        btn_price="$329.99",
        pricenote="Price checked Dec 10, 2026. Also on <a href=\"https://www.amazon.com/dp/B0FKB2ZBQT?tag=hoosierdiamon-20\" target=\"_blank\" rel=\"noopener sponsored\">Amazon &rarr;</a>"),
    "Rawlings Sure Catch Youth Softball 11.5\"": dict(
        qp="First-season 8U/10U players",
        bullets=["Heel cutout and cushioned finger linings &mdash; closes easily for small hands",
                 "Game-ready out of the box; made for ages 4 to 10"],
        keep="A youth glove &mdash; she will outgrow it in a season or two, and that is the point.",
        bottom="The right first glove &mdash; cheap, soft, and closes easily.",
        btn_price="About $42",
        pricenote="Prices vary by size and color. Price checked Dec 1, 2026."),
}

# --- gear pages: catcher's gear ---------------------------------------------
# Source: research Dec 3, 2026 — prices checked Dec 3, 2026 on the linked
# retailer pages (SPC Sports, Between the Lines AZ) and Amazon via
# DealNews/Mavtrax/DugoutEdge live sale trackers; ASIN verified against the
# product name before linking.
CATCHERS = [
    dict(name="Easton Jen Schro The Very Best Fastpitch Catcher's Set",
         sizes="S / M / L — chest 14\" / 16\" / 17\"",
         price="$349.99", tag="Best overall",
         best="Travel and high school catchers who catch every inning. 12U in Small, 14U in Medium, high school in Large.",
         link="https://spcsports.com/collections/spc-sports-shop-by-brand-easton/products/easton-jen-schro-the-very-best-fastpitch-catchers-gear-box-set-jstvbkitm",
         btn_label="Check Price at SPC Sports"),
    dict(name="Easton Jen Schro The Fundamental Fastpitch Catcher's Set",
         sizes="S / M / L — chest 14\" / 16\" / 17\"",
         price="$319.99", tag="Best value fastpitch fit",
         best="12U and 14U catchers who want the female-catcher fit without the top price. Small for 12U, Medium for 14U.",
         link="https://spcsports.com/products/easton-jen-schro-the-fundamental-fastpitch-catcher-s-gear-box-set?variant=42044311011370",
         btn_label="Check Price at SPC Sports"),
    dict(name="Mizuno Samurai Women's Boxed Catcher's Set 14\"/15\"",
         sizes="Chest 14\" / 15\"; leg guards 16\"; helmet 6\u00bd\u20137\u00bc",
         price="$349.95", tag="Best premium durability",
         best="Committed catchers who will wear the same set for years — and families with younger siblings who will inherit it.",
         link="https://spcsports.com/collections/spc-sports-fastpitch-catchers-gear/products/mizuno-women-s-samurai-softball-catcher-s-gear-box-set",
         btn_label="Check Price at SPC Sports"),
    dict(name="Rawlings Velo 2.0 Fastpitch Catcher's Set",
         sizes="S / M / L — chest 14\" / 16\" / 17\"",
         price="$379.99", tag="Best fit range",
         best="Growing catchers between sizes — the only set here that publishes a real size for every piece.",
         link="https://www.betweenthelinesaz.com/products/rawlings-velo-2-0-series-softball-catcher-s-gear-set-white-sliver",
         btn_label="Check Price at Between the Lines"),
    dict(name="All-Star Future Star Fastpitch Youth Catcher's Set",
         sizes="Ages 6\u20139 / 9\u201312",
         price="$179.99", tag="Best first set",
         best="First-season 8U/10U catchers, ages 6 to 12. Ages 6\u20139 for the smallest, 9\u201312 for most 10U.",
         link="https://spcsports.com/products/all-star-future-star-fastpitch-softball-catchers-set-ckw-fs2",
         btn_label="Check Price at SPC Sports"),
    dict(name="Easton Black Magic 3.0 Youth Catcher's Set, Large (Ages 9\u201312)",
         sizes="Medium ages 6\u20139; Large ages 9\u201312",
         price="About $138", tag="Best budget youth set",
         best="Rec-league 10U/12U catchers and first-year catchers on a budget.",
         amazon="https://www.amazon.com/dp/B0FPRNGYJ2?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
]

# Purchase-link pattern (baseball directory, Dec 1, 2026): Quick Picks table,
# navy buy button with the price inside, award tag, 2 reason bullets, one
# honest "Keep in mind", a "Bottom line" — all drawn from the research above.
# Prices checked Dec 3, 2026; the Friday link-refresh moves dates forward
# only after re-checking.
_CATCHER_PATTERN = {
    "Easton Jen Schro The Very Best Fastpitch Catcher's Set": dict(
        qp="Most travel catchers",
        bullets=["Co-designed with catching coach Jen Schroeder &mdash; the only set here built around a female catcher from helmet to shin",
                 "Two-piece chest protector with a female silhouette, silicone-grip abs, and inner-knee padding for throwing from the knees"],
        keep="List is $499.99 &mdash; the $349.99 price is a closeout, and when the closeout stock is gone it goes back up.",
        bottom="The best fastpitch set on the market &mdash; buy it while the closeout lasts.",
        btn_price="$349.99",
        pricenote="Price checked Dec 3, 2026. Closeout deals near $299.99 at some shops (Direct Sports&rsquo; 2027 guide)."),
    "Easton Jen Schro The Fundamental Fastpitch Catcher's Set": dict(
        qp="12U/14U catchers",
        bullets=["Same female-catcher platform as The Very Best, with a streamlined helmet and a best-in-class chest silhouette",
                 "Helmet is NOCSAE ND024 certified; three sizes cover 12U through high school"],
        keep="On closeout at some shops for $249.99 &mdash; if you find that price, it is the best value on this page.",
        bottom="The entry rung of the best fastpitch line &mdash; the set most 12U/14U catchers should buy.",
        btn_price="$319.99",
        pricenote="Price checked Dec 3, 2026. Closeout $249.99 at some shops (Direct Sports&rsquo; 2027 guide)."),
    "Mizuno Samurai Women's Boxed Catcher's Set 14\"/15\"": dict(
        qp="Catchers who wear gear out",
        bullets=["Low-rebound foam chest protector keeps blocked balls close instead of bouncing away",
                 "K-Pad and triple-knee-cup shin guards &mdash; the set with the best reputation for lasting season after season"],
        keep="Mizuno sizes by inches, not age &mdash; measure her chest and shins against the chart before ordering.",
        bottom="The durability pick &mdash; buy it once, hand it down.",
        btn_price="$349.95",
        pricenote="Price checked Dec 3, 2026."),
    "Rawlings Velo 2.0 Fastpitch Catcher's Set": dict(
        qp="Catchers between sizes",
        bullets=["Publishes chest, leg-guard, and helmet sizes for all three sizes &mdash; measure once and order right the first time",
                 "Arc Reactor Core chest protector meets the NOCSAE commotio cordis standard"],
        keep="Prices run $340 to $400 depending on the shop &mdash; check the size you need before you buy.",
        bottom="The best-fitting set under $400, for a growing catcher.",
        btn_price="$379.99",
        pricenote="Price checked Dec 3, 2026. Direct Sports&rsquo; 2027 guide lists $339.95&ndash;$359.95 by size."),
    "All-Star Future Star Fastpitch Youth Catcher's Set": dict(
        qp="First-season catchers",
        bullets=["Hockey-style helmet, pull-strap chest protector, and double-knee leg guards &mdash; a complete set a young catcher can put on herself",
                 "StinkStop antimicrobial padding and a detachable throat guard included"],
        keep="A youth set &mdash; she will outgrow it in a season or two, and that is the point.",
        bottom="The right first set for a first-season catcher.",
        btn_price="$179.99",
        pricenote="Price checked Dec 3, 2026."),
    "Easton Black Magic 3.0 Youth Catcher's Set, Large (Ages 9\u201312)": dict(
        qp="Budget first sets",
        bullets=["NOCSAE-certified helmet with a steel mask, and a chest protector cut not to bunch when she squats",
                 "List is $169.99 &mdash; sale prices ran $131&ndash;$138 in late-November checks"],
        keep="Entry-level padding and single-knee guards &mdash; fine for rec ball, not the set for a travel catcher playing every weekend.",
        bottom="The budget answer for a first season or a rec-league catcher.",
        btn_price="About $138",
        pricenote="List $169.99; sale prices $131&ndash;$138 in late-November checks. Price checked Dec 3, 2026."),
}

# --- gear pages: batting gloves ----------------------------------------------
# Source: research Dec 4, 2026 — Mavtrax's softball batting glove guide
# (updated Oct 28, 2026) for the Amazon-priced picks; SPC Sports and Dick's
# product pages for the retailer-priced picks; Custom Batting Gloves
# (checked Nov 15, 2026) and easytopten (Dec 2, 2026) as corroboration.
# Amazon refused AI-agent access Dec 4, so Amazon prices are the guide's
# "about" prices, stated as such — never a live Amazon price. ASINs verified
# against the product name before linking.
BATTING_GLOVES = [
    dict(name="Franklin Youth Grow to Pro Batting Gloves",
         sizes="Youth XXS\u2013XL",
         price="About $20", tag="Best overall youth",
         best="Most 6U to 12U players, especially anyone between sizes or growing fast.",
         amazon="https://www.amazon.com/dp/B0CP6HYN4X?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Under Armour Glyde Softball Batting Gloves",
         sizes="Girls' youth S\u2013L; women's S\u2013L",
         price="$24.95", tag="Best girls' fit",
         best="8U to 14U girls who want a glove cut for their hands, not a scaled-down adult glove.",
         link="https://spcsports.com/products/under-armour-glyde-womens-softball-batting-gloves-1385425?variant=43079108493354",
         btn_label="Check Price at SPC Sports"),
    dict(name="Easton Ghost Ethos Fastpitch Batting Gloves",
         sizes="Youth S\u2013XL; women's S\u2013XL",
         price="$39.95", tag="Best premium fastpitch",
         best="High school and committed travel players who hit every day \u2014 and gift buyers.",
         link="https://spcsports.com/collections/spc-sports-fastpitch-gloves/products/easton-ghost-softball-batting-gloves-sherbet-rocket-pop-pink-lemonade",
         btn_label="Check Price at SPC Sports"),
    dict(name="Franklin CFX Pro Batting Gloves",
         sizes="Youth S\u2013XL; adult S\u2013XXL",
         price="$34.39", tag="Best travel pick",
         best="12U through high school players stepping up from a youth glove \u2014 Franklin's top glove.",
         link="https://fanatics.93n6tx.net/oNYQbn",  # Impact sub-ID hoosier-softball (Dec 8, 2026) — replaces L07ZvL so Impact attributes clicks to softball
         btn_label="Check Price at Fanatics"),
    dict(name="Mizuno Finch Women's Padded Softball Batting Glove",
         sizes="Women's XS\u2013L; youth version too",
         price="About $25", tag="Best padded",
         best="Players who feel sting on mishits, especially in early-season cold.",
         amazon="https://www.amazon.com/dp/B0GFPT7CR9?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Easton Fundamental 2.0 Fastpitch Batting Gloves (Women's)",
         sizes="Women's S\u2013L; youth girls' S\u2013L",
         price="About $26", tag="Best value fastpitch",
         best="High school and adult players who want a fastpitch glove without paying premium.",
         amazon="https://www.amazon.com/dp/B0FMV8KYCN?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
]

# Purchase-link pattern (baseball directory, Dec 1, 2026): Quick Picks table,
# navy buy button with the price inside, award tag, 2 reason bullets, one
# honest "Keep in mind", a "Bottom line" — all drawn from the research above.
# Prices checked Dec 4, 2026; the Friday link-refresh moves dates forward
# only after re-checking.
_BATTING_GLOVE_PATTERN = {
    "Franklin Youth Grow to Pro Batting Gloves": dict(
        qp="Most youth players",
        bullets=["Flexible \u201cgrow zone\u201d at the base of the palm keeps working as her hands grow \u2014 one pair can cover more than one season",
                 "Grippy palm and a hook closure a young player can work herself"],
        keep="A forgiving fit feels less precise than an exact size \u2014 if she is between sizes and wants a snug game-day feel, size down or try the Glyde.",
        bottom="The safe default first pair \u2014 buy it and stop shopping.",
        btn_price="About $20",
        pricenote="About $20 on Amazon (Mavtrax's softball batting glove guide, updated Oct 28, 2026). Prices vary by size and color \u2014 check the listing."),
    "Under Armour Glyde Softball Batting Gloves": dict(
        qp="Girls who hate baggy gloves",
        bullets=["Cut for girls' hands \u2014 snug through the fingers and palm without bunching, where unisex youth gloves go baggy",
                 "HeatGear fabric with 4-way stretch and a perforated, breathable back"],
        keep="She will outgrow it like any youth glove \u2014 and the women's version at SPC runs $24.95, while the youth version is about $18 on Amazon.",
        bottom="The best-fitting youth glove for girls \u2014 worth it if unisex gloves have felt baggy.",
        btn_price="$24.95",
        pricenote="Price checked Dec 4, 2026 at SPC Sports (women's sizes). The youth (girls') version is about $18 on Amazon (Mavtrax, Oct 28, 2026)."),
    "Easton Ghost Ethos Fastpitch Batting Gloves": dict(
        qp="Travel and high school hitters",
        bullets=["One-piece tackified goatskin leather palm \u2014 the grippiest palm on this page",
                 "Female-specific fit in youth and women's sizes, with an extended neoprene cuff that wraps up the thumb"],
        keep="The most expensive pair here \u2014 and the bright colorways (Sherbet, Rocket Pop, Pink Lemonade) sell out and rotate; the OG version lists at $44.99.",
        bottom="The premium fastpitch glove \u2014 the one serious travel players ask for by name.",
        btn_price="$39.95",
        pricenote="Price checked Dec 4, 2026 at SPC Sports (Sherbet / Rocket Pop / Pink Lemonade). OG version $44.99 at Easton and Smash It Sports."),
    "Franklin CFX Pro Batting Gloves": dict(
        qp="Travel players stepping up",
        bullets=["Seamless one-piece Digital Cabretta leather palm \u2014 no stitched ridge between hand and bat",
                 "Tri-Curve shaping and Tectonic Fit inserts keep the glove flexible without bulk"],
        keep="This is the baseball-cut CFX Pro \u2014 the women's fastpitch-cut version (CFX FP) is the same glove shaped for girls' and women's hands, about $31\u2013$35 on Amazon.",
        bottom="Franklin's top glove at a mid-premium price \u2014 the natural next pair after a youth glove.",
        btn_price="$34.39",
        pricenote="Price checked Dec 8, 2026 at Fanatics ($34.39, was $39.99; regular $42.99). CFX FP (fastpitch cut) about $31 on Amazon (Mavtrax, Oct 28, 2026)."),
    "Mizuno Finch Women's Padded Softball Batting Glove": dict(
        qp="Players who feel the sting",
        bullets=["Padded ShockPalm under the heel of the hand soaks up vibration from mishits and cold-weather stingers",
                 "Nonslip synthetic palm, FlexMesh back, and a QuikAdjust wrist strap"],
        keep="Padding adds a little bulk and dulls bat feel \u2014 hitters who read feedback through their hands may prefer the unpadded Ethos or CFX.",
        bottom="The padded pick \u2014 buy it if mishits make her flinch.",
        btn_price="About $25",
        pricenote="About $25 on Amazon (Mavtrax, Oct 28, 2026); $25.49 in a Dec 2, 2026 check. Prices vary by size and color \u2014 check the listing."),
    "Easton Fundamental 2.0 Fastpitch Batting Gloves (Women's)": dict(
        qp="High school value",
        bullets=["One-piece embossed synthetic palm \u2014 light, flexible, and a direct feel on the bat",
                 "Fastpitch cut in women's and youth girls' sizes, with a soft neoprene cuff for wrist support"],
        keep="Synthetic, not leather \u2014 a different feel from the leather gloves above, and no palm padding, so vibration-sensitive hitters should look at the Finch.",
        bottom="A real fastpitch glove from a major brand for about the price of a youth glove.",
        btn_price="About $26",
        pricenote="About $26 on Amazon (Mavtrax, Oct 28, 2026); $27.99 at Easton (checked Nov 15, 2026). Prices vary by size and color \u2014 check the listing."),
}

_GLOVE_IMG = {
    'Rawlings Liberty Advanced 12"': "rawlings-liberty-advanced-12.jpg",
    'Wilson A2000 Fastpitch 12"': "wilson-a2000-fastpitch-12.jpg",
    'Wilson A1000 IF12 12"': "wilson-a1000-if12.jpg",
    'Mizuno MVP Prime 12.5"': "mizuno-mvp-prime-125.jpg",
    'Rawlings Heart of the Hide R2G 12.5"': "rawlings-hoh-r2g-125.jpg",
    'Rawlings Sure Catch Youth Softball 11.5"': "rawlings-sure-catch-115.jpg",
}

def best_glove_body():
    cards = ""
    rows = ""
    for g in GLOVES:
        p = _GLOVE_PATTERN[g["name"]]
        if "amazon" in g and g.get("btn_label") == "Check Price on Amazon":
            btn_url = g["amazon"]
        else:
            btn_url = g["link"]
        rows += f"""            <tr><td>{p["qp"]}</td><td>{g["name"]}</td><td><a href="{btn_url}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{g["tag"]}</span></div>
          <img class="pickimg" src="products/{_GLOVE_IMG[g["name"]]}" alt="{g["name"]} fastpitch glove" loading="lazy" />
          <h3>{g["name"]}</h3>
          <p class="meta">Best for: {g["best"]}</p>
          <p class="note">Sizes: {g["sizes"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{btn_url}" target="_blank" rel="noopener sponsored">{g["btn_label"]} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-glove">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Fastpitch Softball Glove (2026&ndash;27)</h1>
        <p class="lede">Six fastpitch gloves, from a $42 first glove to the $330 flagship. Prices re-checked Dec 10, 2026 at Dick&rsquo;s, Wilson and SPC Sports; the two Amazon-only prices were last checked Dec 1, 2026 &mdash; they move, so check the link before you buy.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
                {next_strip([
            ("glove-sizing.html", "Check the size first",
             "Inches by age and position, and how a glove should fit her hand."),
            ("article-breaking-in-fastpitch-glove.html", "Break it in right",
             "Size and break in a new glove before the January indoor weekends."),
            ("best-catcher.html", "Catchers need a mitt",
             "Sets by age for the player behind the plate."),
            ("best-bat.html", "Best fastpitch bats",
             "Six picks by division, swing, and budget &mdash; start with the Bat Finder."),
        ], label="After the glove")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>What size glove by age and position</h2>
          <table class="costs"><thead><tr><th>Age / division</th><th>Glove size</th><th>Notes</th></tr></thead><tbody>
          <tr><td>8U (ages 7&ndash;8)</td><td>10.5&ndash;11.5&Prime;</td><td class="amt">Coach pitch and first kid pitch; light and easy to close matters more than leather.</td></tr>
          <tr><td>10U (ages 9&ndash;10)</td><td>11&ndash;12&Prime;</td><td class="amt">11.5&Prime; fits most hands; 11&Prime; ball.</td></tr>
          <tr><td>12U (ages 11&ndash;12)</td><td>11.5&ndash;12.5&Prime;</td><td class="amt">Most play 12&Prime;; 12&Prime; ball, 40-foot distance.</td></tr>
          <tr><td>14U (ages 13&ndash;14)</td><td>12&ndash;12.5&Prime;</td><td class="amt">Adult patterns start here; 43-foot distance.</td></tr>
          <tr><td>High school &mdash; SS / 2B</td><td>11.5&ndash;12&Prime;</td><td class="amt">Smaller glove, faster transfers; open web to see the ball in.</td></tr>
          <tr><td>High school &mdash; 3B</td><td>12&ndash;12.5&Prime;</td><td class="amt">Closed web and a deeper pocket for hard-hit balls.</td></tr>
          <tr><td>High school &mdash; pitcher</td><td>12&ndash;12.5&Prime;</td><td class="amt">Closed web in a dark color &mdash; most rulebooks ban white, gray, and optic yellow on a pitcher&rsquo;s glove.</td></tr>
          <tr><td>High school &mdash; outfield</td><td>12.5&ndash;13&Prime;</td><td class="amt">Longest gloves on the field; reach beats transfer speed out there.</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Sizes by age from the site&rsquo;s <a href="first-season.html">first-season guide</a>; high school sizes by position from Mavtrax&rsquo;s 2026 high school glove guide (updated Nov 27, 2026). Not sure which size fits her hand? The <a href="glove-sizing.html">glove sizing guide</a> covers measuring and fit checks before you buy.</p>
        </section>
        <section class="block">
          <h2>What to buy by age</h2>
          <p class="sub"><strong>8U/10U:</strong> Sure Catch 11.5&Prime; for a first season, MVP Prime 11.5&Prime; once she plays travel. <strong>12U:</strong> Liberty Advanced 12&Prime; or A1000 IF12 12&Prime; &mdash; both are real leather that lasts more than one season. <strong>14U/high school:</strong> Liberty Advanced for most players, A1000 for value, A2000 or Heart of the Hide when her position and hand size are settled; outfielders go MVP Prime 12.5&Prime; or 13&Prime;. When between two sizes, go smaller &mdash; a glove she can close beats a glove she has to fight. Catchers and first basemen need mitts, not fielding gloves &mdash; the <a href="best-catcher.html">catcher&rsquo;s gear guide</a> has the sets by age.</p>
        </section>
      </section>"""

def best_catcher_body():
    cards = ""
    rows = ""
    for g in CATCHERS:
        p = _CATCHER_PATTERN[g["name"]]
        if "amazon" in g and g.get("btn_label") == "Check Price on Amazon":
            btn_url = g["amazon"]
        else:
            btn_url = g["link"]
        rows += f"""            <tr><td>{p["qp"]}</td><td>{g["name"]}</td><td><a href="{btn_url}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{g["tag"]}</span></div>
          <h3>{g["name"]}</h3>
          <p class="meta">Best for: {g["best"]}</p>
          <p class="note">Sizes: {g["sizes"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{btn_url}" target="_blank" rel="noopener sponsored">{g["btn_label"]} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-catcher">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Fastpitch Catcher&rsquo;s Gear (2026&ndash;27)</h1>
        <p class="lede">Six complete fastpitch catcher&rsquo;s sets, from a $138 first set to the $380 premium. Every price was checked Dec 3, 2026 &mdash; they move, so check the link before you buy.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>. A set is the helmet, chest protector, and leg guards &mdash; the mitt is separate, and so is the throat guard on some sets.</p>
        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
                {next_strip([
            ("best-glove.html", "The mitt is separate",
             "Glove picks by age and position &mdash; budget for it alongside the set."),
            ("best-helmets.html", "Batting helmets",
             "Face guard included, fit explained &mdash; a different helmet from the catcher&rsquo;s."),
            ("best-bat.html", "Best fastpitch bats",
             "Six picks by division, swing, and budget."),
            ("packing-list.html", "Tournament packing list",
             "The night-before checklist, catcher&rsquo;s bag included."),
            ("tournaments.html", "Indiana tournaments",
             "Dates, fees, and divisions across the state."),
        ], label="After the gear")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>How to size catcher&rsquo;s gear</h2>
          <table class="costs"><thead><tr><th>Piece</th><th>How to measure</th><th>Typical sizes</th></tr></thead><tbody>
          <tr><td>Chest protector</td><td class="amt">Base of the collarbone to the top of the waist, standing upright.</td><td class="amt">Youth 10&ndash;13&Prime;; high school 14&ndash;15&Prime;; adult 15&ndash;17&Prime;.</td></tr>
          <tr><td>Leg guards</td><td class="amt">Top of the kneecap to the top of the ankle bone, in a slight catching crouch.</td><td class="amt">Youth 12&ndash;14&Prime;; high school 14&ndash;16&Prime;; adult 16&ndash;17&Prime;.</td></tr>
          <tr><td>Helmet</td><td class="amt">Hat size, or around the head just above the eyebrows.</td><td class="amt">Youth 6&frac14;&ndash;7; adult 7&frac18;&ndash;7&frac12;.</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Measuring guidance from SPC Sports&rsquo; catcher&rsquo;s gear FAQ. A protector should cover the sternum and ribs without restricting her throw; leg guards should reach the ankle without dragging on the ground.</p>
        </section>
        <section class="block">
          <h2>What to buy by age</h2>
          <p class="sub"><strong>8U/10U:</strong> All-Star Future Star (ages 6&ndash;9) for the smallest, Black Magic 3.0 Large (ages 9&ndash;12) for most 10U &mdash; or the Champro Optimus Pro Fastpitch Kit, ages 9&ndash;12, about $206 on Amazon, which Mavtrax rates its #1 pick for 10U. <strong>12U:</strong> Jen Schro Fundamental in Small; tall 12s go Medium. <strong>14U:</strong> Fundamental in Medium, or The Very Best in Medium if she catches every inning. <strong>High school:</strong> The Very Best in Large or the Mizuno Samurai Women&rsquo;s set &mdash; and check the label: NFHS has required a NOCSAE-certified chest protector since 2025, so confirm the mark is on the protector before buying for school ball. <strong>The mitt is separate:</strong> most 10U&ndash;12U fastpitch catchers use a 31.5&ndash;32.5&Prime; mitt; 14U and up go 33&ndash;34&Prime;. Budget about $70&ndash;$150 for it.</p>
        </section>
      </section>"""

def best_batting_gloves_body():
    cards = ""
    rows = ""
    for g in BATTING_GLOVES:
        p = _BATTING_GLOVE_PATTERN[g["name"]]
        if "amazon" in g and g.get("btn_label") == "Check Price on Amazon":
            btn_url = g["amazon"]
        else:
            btn_url = g["link"]
        rows += f"""            <tr><td>{p["qp"]}</td><td>{g["name"]}</td><td><a href="{btn_url}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{g["tag"]}</span></div>
          <h3>{g["name"]}</h3>
          <p class="meta">Best for: {g["best"]}</p>
          <p class="note">Sizes: {g["sizes"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{btn_url}" target="_blank" rel="noopener sponsored">{g["btn_label"]} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-batting-gloves">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Fastpitch Batting Gloves (2026&ndash;27)</h1>
        <p class="lede">Six fastpitch batting gloves, from about $20 to $40. Batting gloves are not required &mdash; but they are the cheapest upgrade in the bag: grip on cold mornings and sweaty afternoons, fewer blisters, and a hitter who feels locked in. Prices checked Dec 4, 2026; the Franklin CFX Pro was re-checked Dec 8, 2026. They move, so check the link before you buy.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
                {next_strip([
            ("best-bat.html", "Best fastpitch bats",
             "Six picks by division, swing, and budget &mdash; start with the Bat Finder."),
            ("bat-sizing.html", "Check the length first",
             "Length and drop by age and height, before you spend."),
            ("best-helmets.html", "Best batting helmets",
             "Face guard included, fit explained."),
            ("best-glove.html", "Best fastpitch glove",
             "Picks by age and position."),
            ("cages.html", "Cages near you",
             "Indoor lanes across Indiana, with hours and prices."),
        ], label="Complete the at-bat")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>How to size batting gloves</h2>
          <p class="sub">Measure from the crease at the base of her palm to the tip of her middle finger, then match that length to the brand&rsquo;s own size chart on the listing. Some brands also use hand width (around the palm just below the knuckles). A youth Medium in one brand is not always a youth Medium in another &mdash; always check the chart on the specific listing.</p>
          <table class="costs"><thead><tr><th>Age / division</th><th>Usual size lane</th><th>Picks on this page</th></tr></thead><tbody>
          <tr><td>Tee-ball (ages 4&ndash;6)</td><td class="amt">Tee-ball or youth XS</td><td class="amt">Franklin Youth Flex (about $13) &mdash; the cheapest known-brand first glove.</td></tr>
          <tr><td>8U&ndash;10U (ages 7&ndash;10)</td><td class="amt">Youth S&ndash;M</td><td class="amt">Grow to Pro, Glyde.</td></tr>
          <tr><td>10U&ndash;14U (ages 9&ndash;14)</td><td class="amt">Youth M&ndash;XL</td><td class="amt">Glyde, Finch youth, Ghost Ethos youth.</td></tr>
          <tr><td>High school and adult</td><td class="amt">Women&rsquo;s S&ndash;L</td><td class="amt">CFX Pro, Fundamental 2.0, Finch, Ghost Ethos.</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Size lanes and the measuring method from Mavtrax&rsquo;s softball batting glove guide (updated Oct 28, 2026). The age lanes are a starting point only &mdash; hands grow on their own schedule; the tape measure and the brand chart decide.</p>
        </section>
        <section class="block">
          <h2>How they should fit</h2>
          <p class="sub">Snug everywhere, with no empty space at the fingertips, and a closure that pulls firm without cutting in. Have her put them on and grip a bat: the palm should not bunch or fold, and the fingertips should reach the end of the glove fingers. A glove that is too big bunches in the palm and hurts grip, which defeats the point. One that is slightly snug breaks in and stays put. Between sizes, go snug for grip &mdash; or pick a forgiving fit like the Grow to Pro.</p>
          <p class="sub"><strong>Fastpitch-cut vs unisex:</strong> fastpitch gloves are cut narrower through the palm and fingers for girls&rsquo; and women&rsquo;s hands; unisex baseball gloves are cut wider. A girl in a boys&rsquo; or unisex glove often gets the length right and ends up with a baggy palm, or gets the palm right and finds the fingers too long. Young players with small hands often fit unisex youth gloves fine (the Grow to Pro is unisex); from about 12U up, a fastpitch cut usually fits noticeably better. <strong>Leather vs synthetic:</strong> leather palms grip better and last longer but cost more; synthetic palms are cheaper and easier to wash &mdash; usually the better trade for a fast-growing young player. Spend up on leather when she is older, hits every day, or is hard on gear.</p>
        </section>
        <section class="block">
          <h2>What to buy by age</h2>
          <p class="sub"><strong>Tee-ball / 6U:</strong> Franklin Youth Flex, about $13 &mdash; the cheapest known-brand first glove; &ldquo;good enough and inexpensive&rdquo; is the right call at this age. <strong>8U/10U:</strong> Grow to Pro for most players; Glyde if unisex gloves feel baggy through the fingers. <strong>12U:</strong> Glyde or Finch youth for most; Ghost Ethos youth once she plays travel. <strong>14U/high school:</strong> Ghost Ethos or CFX Pro for everyday hitters, Fundamental 2.0 for value, Finch if she feels sting on mishits. <strong>Backup pair:</strong> keep a cheap second pair in the bag for when the main set is in the wash &mdash; the HANDLANDY pair (about $12) or a Franklin Flex costs less than a tournament lunch. <strong>Making a pair last:</strong> air-dry after every game and never bake them on a heater, in a hot car, or in a dryer &mdash; heat stiffens the palm faster than swings do. Synthetic palms can usually be hand-washed and air-dried per the label.</p>
        </section>
      </section>"""

HELMETS = [
    dict(name="Easton ALPHA Fastpitch Batting Helmet with Facemask",
         sizes="M/L (6 5/8\u20137 1/4); T-Ball/Small sold separately",
         price="~$44", tag="Best overall",
         best="Most fastpitch players, 12U through high school, who want one helmet that just works.",
         amazon="https://www.amazon.com/dp/B089ND6JHJ?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Rawlings COOLFLO Highlighter Helmet with Face Guard",
         sizes="One size fits most (6 1/2\u20137 1/2)",
         price="~$30", tag="Best value",
         best="Families who want a proven helmet and face guard without overspending \u2014 10U through high school.",
         amazon="https://www.amazon.com/dp/B0BDGCF3QK?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Easton ALPHA Fastpitch Helmet with Facemask (T-Ball/Small)",
         sizes="T-Ball/Small (6 1/4\u20136 7/8)",
         price="~$40", tag="Best for little kids",
         best="Tee-ball and 6U to 8U players whose heads do not fit a standard youth helmet yet.",
         amazon="https://www.amazon.com/dp/B089ND6JHJ?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Rawlings MACH Hi-Viz Fastpitch Batting Helmet (Junior)",
         sizes="Junior (6 3/8\u20137 1/8); Senior sold separately",
         price="~$85", tag="Premium pick",
         best="Competitive travel and high school players who want the best-fitting shell and bat 300 times a year.",
         amazon="https://www.amazon.com/dp/B0CJ9ZH9F3?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
]

# Purchase-link pattern (baseball directory, Dec 1, 2026): Quick Picks table,
# navy buy button with the price inside, award tag, 2 reason bullets, one
# honest "Keep in mind", a "Bottom line" — all drawn from the research above.
# Prices checked Dec 4, 2026; the Friday link-refresh moves dates forward
# only after re-checking. Sources: Mavtrax's fastpitch helmet guide (updated
# Sep 29, 2026), Direct Sports' 2027 batting helmet buying guide, Rawlings'
# own listing for the MACH Hi-Viz ($84.99), and Dec 2, 2026 price checks.
_HELMET_PATTERN = {
    "Easton ALPHA Fastpitch Batting Helmet with Facemask": dict(
        qp="Most players",
        bullets=["Helmet and matched facemask in one box \u2014 no aftermarket cage to bolt on, so nothing rattles or sits crooked",
                 "Comfortable, vented shell; the mask mounts cleanly and stays aligned"],
        keep="Sizing is specific \u2014 measure her head and match the chart. The M/L here fits most 12U through high school heads; smaller players need the T-Ball/Small below.",
        bottom="The helmet most fastpitch parents end up buying.",
        btn_price="~$44",
        pricenote="About $44 on Amazon (Mavtrax, Sep 29, 2026). Prices vary by size and color \u2014 some colors list lower; check the listing."),
    "Rawlings COOLFLO Highlighter Helmet with Face Guard": dict(
        qp="Best value",
        bullets=["Face guard included \u2014 plate-ready out of the box, no second purchase",
                 "COOLFLO venting and a comfortable fit; one size covers most players, 6 1/2 to 7 1/2"],
        keep="One-size shells fit less precisely than sized shells, and the mask hardware can need occasional tightening.",
        bottom="The cheapest league-ready helmet and face guard on this page.",
        btn_price="~$30",
        pricenote="About $30 on Amazon (Mavtrax, Sep 29, 2026); $30.16 in a Dec 2, 2026 check. The Matte White colorway is the cheapest; other colors cost more for the same shell and guard."),
    "Easton ALPHA Fastpitch Helmet with Facemask (T-Ball/Small)": dict(
        qp="Youngest players",
        bullets=["Proper small-shell fit for tee-ball and 6U to 8U heads \u2014 an oversized helmet that rocks around does a fraction of its job",
                 "Matched helmet and mask, light for first-timers"],
        keep="Outgrown in a season or two \u2014 when the shell no longer sits level one finger above her eyebrows, move up to the Medium/Large ALPHA or the COOLFLO.",
        bottom="The right first helmet for the smallest players.",
        btn_price="~$40",
        pricenote="About $40 on Amazon (Mavtrax, Sep 29, 2026); $39.97 in a Dec 2, 2026 check. Same listing as the M/L ALPHA above \u2014 pick the T-Ball/Small size on the listing."),
    "Rawlings MACH Hi-Viz Fastpitch Batting Helmet (Junior)": dict(
        qp="Premium fit",
        bullets=["Rawlings' premium line \u2014 Hi-Viz stainless cage with a 30% larger viewing window than traditional helmet-and-mask combos (Rawlings)",
                 "Sized junior shell (6 3/8 to 7 1/8) for a precise fit, with 360 Heat Exchange venting"],
        keep="The most expensive helmet here \u2014 for a rec player, the COOLFLO does the job. Junior shell only in this listing; bigger heads need the Senior.",
        bottom="The best-fitting shell on this page \u2014 worth it for a travel player who bats 300 times a year.",
        btn_price="~$85",
        pricenote="$84.99 at Rawlings (checked Dec 4, 2026); about $85 on Amazon (Mavtrax, Sep 29, 2026)."),
}

def best_helmets_body():
    cards = ""
    rows = ""
    for g in HELMETS:
        p = _HELMET_PATTERN[g["name"]]
        if "amazon" in g and g.get("btn_label") == "Check Price on Amazon":
            btn_url = g["amazon"]
        else:
            btn_url = g["link"]
        rows += f"""            <tr><td>{p["qp"]}</td><td>{g["name"]}</td><td><a href="{btn_url}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{g["tag"]}</span></div>
          <h3>{g["name"]}</h3>
          <p class="meta">Best for: {g["best"]}</p>
          <p class="note">Sizes: {g["sizes"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{btn_url}" target="_blank" rel="noopener sponsored">{g["btn_label"]} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-helmets">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Fastpitch Softball Helmet (2026&ndash;27)</h1>
        <p class="lede">Four fastpitch batting helmets with the face guard included, from about $30 to $85. Every helmet here ships with the guard attached, so none of them needs a second purchase to be plate-legal. Prices checked Dec 4, 2026 &mdash; they move, so check the link before you buy.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>. If your daughter catches too, that is a different helmet entirely &mdash; see the <a href="best-catcher.html">catcher&rsquo;s gear guide</a>.</p>
        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
                {next_strip([
            ("best-batting-gloves.html", "Best batting gloves",
             "Grip without the blisters, sized by hand."),
            ("best-bat.html", "Best fastpitch bats",
             "Six picks by division, swing, and budget."),
            ("best-catcher.html", "Catcher&rsquo;s gear guide",
             "What a catcher actually needs, and what the team provides."),
            ("first-season.html", "First-season guide",
             "Everything a new softball family needs, in order."),
            ("tournaments.html", "Indiana tournaments",
             "Dates, fees, and divisions across the state."),
        ], label="Complete the at-bat")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>Does fastpitch require a helmet with a face mask?</h2>
          <p class="sub">Yes, at nearly every youth and high school level: fastpitch leagues require batters and base runners to wear a batting helmet with a face guard. A hitter has a fraction of a second to react to an inside rise ball, and a runner can take a throw to the face. The specifics vary by sanctioning body (USA Softball, USSSA, NSA, and NFHS for high school) and change over time, so confirm your league&rsquo;s current rulebook &mdash; but plan on needing the guard. Buy the helmet with the face guard included, as every pick above has: a matched guard mounts cleanly and keeps the certification intact, while an unapproved aftermarket cage can void it. The helmet and face guard are certified as a combination, so look for the NOCSAE mark on the helmet.</p>
        </section>
        <section class="block">
          <h2>How to size a fastpitch helmet</h2>
          <p class="sub">Measure head circumference with a tape just above the ears, then match it to the brand&rsquo;s own size chart on the listing &mdash; hat sizes below are the usual translation, and the tape measure decides. The shell should sit level, one finger above the eyebrows, and not rock when she shakes her head.</p>
          <table class="costs"><thead><tr><th>Hat size</th><th>Usual age lane</th><th>Picks on this page</th></tr></thead><tbody>
          <tr><td>6 1/4&ndash;6 7/8</td><td class="amt">Tee-ball, 6U&ndash;8U</td><td class="amt">Easton ALPHA T-Ball/Small (about $40).</td></tr>
          <tr><td>6 3/8&ndash;7 1/8</td><td class="amt">8U&ndash;14U</td><td class="amt">Rawlings MACH Hi-Viz Junior (about $85); COOLFLO Highlighter covers this range too.</td></tr>
          <tr><td>6 1/2&ndash;7 1/2</td><td class="amt">10U through high school</td><td class="amt">Rawlings COOLFLO Highlighter, one size (about $30).</td></tr>
          <tr><td>6 5/8&ndash;7 1/4</td><td class="amt">12U through high school</td><td class="amt">Easton ALPHA M/L (about $44).</td></tr>
          <tr><td>7&ndash;7 5/8</td><td class="amt">High school and adult</td><td class="amt">Easton Z50 with softball mask (about $70) &mdash; see below.</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Size ranges from the manufacturers&rsquo; listings via Mavtrax&rsquo;s fastpitch helmet guide (updated Sep 29, 2026) and Direct Sports&rsquo; 2027 buying guide. The measuring method &mdash; tape above the ears, shell level one finger above the eyebrows &mdash; is from Mavtrax.</p>
        </section>
        <section class="block">
          <h2>How it should fit</h2>
          <p class="sub">Snug all around with no rocking, the shell level and one finger above the eyebrows. The chin should sit inside the bottom of the cage, and the bars should not touch her nose or cheeks when she swings. A ponytail channel helps if she wears her hair up. Helmets are impact gear: replace after any significant hit, a crack, crushed padding, or a bent cage &mdash; even if it still looks fine from the outside.</p>
        </section>
        <section class="block">
          <h2>What to buy by age</h2>
          <p class="sub"><strong>Tee-ball / 6U&ndash;8U:</strong> Easton ALPHA T-Ball/Small, about $40 &mdash; the smallest proper fit with a matched cage. <strong>8U/10U:</strong> Rawlings COOLFLO Highlighter, about $30 &mdash; the cheapest league-ready helmet and guard, and the one most rec dugouts already own. <strong>12U:</strong> Easton ALPHA M/L, about $44, for most players; the MACH Hi-Viz Junior if she plays travel and wants the sized fit. <strong>14U/high school:</strong> ALPHA M/L or MACH Hi-Viz Junior for most heads; bigger heads (7 to 7 5/8) need the Easton Z50 with softball mask, about $70. <strong>Also worth a look:</strong> the Easton Ghost with mask (about $80, Direct Sports&rsquo; fastpitch pick) and the Mizuno F6 (about $70, a fastpitch-first shell) and the Champro HX Rise Pro (about $60, two-tone team colors) &mdash; all with the face guard attached; we have not verified their current listings yet, so they are named here without a buy link. <strong>Team orders:</strong> the Champro HX Rise Pro is the one travel programs order in bulk for matching colors.</p>
        </section>
      </section>"""

PRACTICE_SOFTBALLS = [
    dict(name="Champro 12\" Recreational Fastpitch Softballs, Durahide Cover (12 Pack)",
         sizes="12-inch, Durahide cover, dozen",
         price="~$74", tag="Best value (dozen)",
         best="Most teams, 12U and up, who need to fill a practice bucket without overpaying.",
         amazon="https://www.amazon.com/dp/B01HQIVXZE?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Rawlings Official Dream Seam 12\" Fastpitch Softballs (Synthetic, 12 Count)",
         sizes="12-inch, synthetic cover, USA Softball (ASA), dozen",
         price="~$100", tag="Game-spec practice",
         best="Travel and high school teams that want practice reps with a real game ball.",
         amazon="https://www.amazon.com/dp/B0FKK19VTT?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Rawlings Official USA Pro Leather Dream Seam 12\" Softballs (12 Count)",
         sizes="12-inch, pro leather cover, USA Softball (ASA), dozen",
         price="~$82", tag="Best leather feel",
         best="Pitchers, catchers, and teams that want practice to feel exactly like games.",
         amazon="https://www.amazon.com/dp/B0FQKW3D4L?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Champion Sports 12\" Syntex Softballs (Poly Core, NFHS, Pack of 12)",
         sizes="12-inch, synthetic cover, poly core, dozen",
         price="~$71", tag="Wet-weather pick",
         best="School and rec programs that practice outdoors in any weather.",
         amazon="https://www.amazon.com/dp/B002MI8LYU?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Champion Sports 11\" Synthetic Softballs (Cork Core, Pack of 12)",
         sizes="11-inch, synthetic cover, cork core, dozen",
         price="~$44", tag="Best for 10U",
         best="10U and younger teams and players who practice at home.",
         amazon="https://www.amazon.com/dp/B002MI8LYU?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Franklin Sports Official 12\" Fastpitch Practice Softballs (4-Pack)",
         sizes="12-inch, synthetic cover, cork core, 4 balls",
         price="~$16", tag="Budget 4-pack",
         best="Families playing catch at home and players who need a few balls, not a bucket.",
         amazon="https://www.amazon.com/dp/B0BHFBJRGS?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
    dict(name="Baden Ballistic 12\" Leather Pitching Machine Softballs (Dozen)",
         sizes="12-inch, leather cover, Kevlar seams, dozen",
         price="~$76", tag="Pitching machines",
         best="Teams and families running a pitching machine.",
         amazon="https://www.amazon.com/dp/B00W9JSG7E?tag=hoosierdiamon-20",
         btn_label="Check Price on Amazon"),
]

_PRACTICE_SOFTBALL_PATTERN = {
    "Champro 12\" Recreational Fastpitch Softballs, Durahide Cover (12 Pack)": dict(
        qp="Most teams",
        bullets=["Full dozen at a fair price \u2014 about $6 a ball",
                 "Durahide cover built for outdoor practice: BP, soft toss, tee work, and fielding"],
        keep="Recreational grade, not a game ball \u2014 and not for pitching machines; the wheels chew up regular covers.",
        bottom="The bucket-filler most Indiana teams should start with.",
        btn_price="~$74",
        pricenote="About $74 on Amazon (Mavtrax, Sep 29, 2026)."),
    "Rawlings Official Dream Seam 12\" Fastpitch Softballs (Synthetic, 12 Count)": dict(
        qp="Game-spec practice",
        bullets=["The official fastpitch ball (C12RYSA) with a synthetic cover \u2014 practice feels like game day",
                 "Synthetic cover holds up to damp grass better than leather, at about three quarters of the leather price"],
        keep="Pricier than practice-grade balls, and too nice to beat up in a machine \u2014 keep it out of the wheels.",
        bottom="The game-spec practice ball for travel and high school teams.",
        btn_price="~$100",
        pricenote="About $100 on Amazon (Mavtrax, Sep 29, 2026); $99.99 in ToolsNova\u2019s Dec 1, 2026 price check."),
    "Rawlings Official USA Pro Leather Dream Seam 12\" Softballs (12 Count)": dict(
        qp="Best leather feel",
        bullets=["Genuine leather game-ball feel \u2014 the truest feel in the hand and off the bat (C12RYLA)",
                 "USA Softball approved, .47 COR / 375 lb compression \u2014 doubles as game balls"],
        keep="Leather hates moisture and machines \u2014 keep it dry and never run it through a pitching machine.",
        bottom="The leather dozen for pitchers and live BP.",
        btn_price="~$82",
        pricenote="About $82 on Amazon (Mavtrax, Sep 29, 2026)."),
    "Champion Sports 12\" Syntex Softballs (Poly Core, NFHS, Pack of 12)": dict(
        qp="Wet fields",
        bullets=["Synthetic cover and poly core, NFHS approved per the listing \u2014 built for outdoor practice in any weather",
                 "The cover shrugs off damp grass, dew, and the rain delay that would swell a leather ball"],
        keep="Synthetic never quite matches leather in the hand \u2014 the trade for weather-proofing \u2014 and it costs more than the Champro dozen.",
        bottom="The wet-field dozen for school and rec programs.",
        btn_price="~$71",
        pricenote="About $71 on Amazon (Mavtrax, Sep 29, 2026). Choose the 12-inch Syntex (poly core) style on the listing."),
    "Champion Sports 11\" Synthetic Softballs (Cork Core, Pack of 12)": dict(
        qp="10U and younger",
        bullets=["11-inch, the size 10U and younger actually play with \u2014 a 12-inch bucket does not help a 9-year-old learn to grip and throw",
                 "Full dozen, synthetic cover, cork core, NFHS approved per the listing"],
        keep="Wrong size once she reaches 12U \u2014 the 12-inch dozen above takes over.",
        bottom="The right-size dozen for 10U and younger.",
        btn_price="~$44",
        pricenote="About $44 on Amazon (Mavtrax, Sep 29, 2026). Choose the 11-inch synthetic (cork core) style on the listing."),
    "Franklin Sports Official 12\" Fastpitch Practice Softballs (4-Pack)": dict(
        qp="Backyard catch",
        bullets=["Four official-size-and-weight 12-inch balls for about $16 \u2014 the cheapest way into 12-inch fastpitch balls",
                 "Cork core, synthetic cover, flat seams \u2014 good for catch and light tee work"],
        keep="Only four balls \u2014 once she does real tee work, move to a dozen; four balls means walking to the net after every fourth swing.",
        bottom="The right buy for backyard catch, not for a team bucket.",
        btn_price="~$16",
        pricenote="$16.23 in ToolsNova\u2019s Dec 1, 2026 price check; about $19 in Mavtrax\u2019s Sep 29, 2026 guide. Choose the 4-pack on the listing."),
    "Baden Ballistic 12\" Leather Pitching Machine Softballs (Dozen)": dict(
        qp="Pitching machines",
        bullets=["12-inch leather machine ball with reinforced Kevlar seams \u2014 built to cycle through a machine far longer than a regular practice ball",
                 "Consistent balls give consistent pitches, and it is cheaper than replacing torn practice balls"],
        keep="The most expensive dozen here \u2014 overkill without a machine \u2014 and never run your game balls through a machine either.",
        bottom="If you own a machine, buy balls made for it.",
        btn_price="~$76",
        pricenote="About $76 on Amazon (Mavtrax, Sep 29, 2026)."),
}

def best_practice_softballs_body():
    cards = ""
    rows = ""
    for g in PRACTICE_SOFTBALLS:
        p = _PRACTICE_SOFTBALL_PATTERN[g["name"]]
        btn_url = g["amazon"]
        rows += f"""            <tr><td>{p["qp"]}</td><td>{g["name"]}</td><td><a href="{btn_url}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{g["tag"]}</span></div>
          <h3>{g["name"]}</h3>
          <p class="meta">Best for: {g["best"]}</p>
          <p class="note">Sizes: {g["sizes"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{btn_url}" target="_blank" rel="noopener sponsored">{g["btn_label"]} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-practice-softballs">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Practice Softballs (2026&ndash;27)</h1>
        <p class="lede">Seven practice softballs, from a $16 four-pack for the backyard to a $100 game-spec dozen for travel teams. Match the ball to the job &mdash; buckets and BP, game-like reps, or machine work &mdash; and buy at least a dozen so practice never stops while someone chases balls. Prices checked Dec 5, 2026 &mdash; they move, so check the link before you buy.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>. Prices are from Mavtrax&rsquo;s practice softballs guide (Sep 29, 2026) and ToolsNova&rsquo;s Dec 1, 2026 price check, as noted under each pick.</p>
        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
                {next_strip([
            ("cages.html", "Cages near you",
             "Indoor lanes across Indiana, with hours and prices."),
            ("article-winter-cages-training.html", "Winter cage training",
             "Keep her swing alive between tournaments."),
            ("best-bat.html", "Best fastpitch bats",
             "Six picks by division, swing, and budget."),
            ("best-glove.html", "Best fastpitch glove",
             "Picks by age and position."),
            ("packing-list.html", "Tournament packing list",
             "The night-before checklist, so nothing gets left at home."),
        ], label="Put them to work")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>What size softball by age: 11-inch vs 12-inch</h2>
          <p class="sub">12U and up use a 12-inch fastpitch ball; 10U and younger usually use an 11-inch ball. The size step lets younger players grip, throw, and field a ball scaled to their hands. Divisions and local rules vary &mdash; some 6U and 8U programs use softer or smaller balls &mdash; so confirm with your league before you order a dozen.</p>
          <table class="costs"><thead><tr><th>Age division</th><th>Typical ball</th><th>Our pick</th></tr></thead><tbody>
          <tr><td>8U and younger</td><td class="amt">11&Prime;</td><td class="amt">Champion 11&Prime; dozen (about $44).</td></tr>
          <tr><td>10U</td><td class="amt">11&Prime;</td><td class="amt">Champion 11&Prime; dozen (about $44).</td></tr>
          <tr><td>12U and up</td><td class="amt">12&Prime;</td><td class="amt">Champro dozen (about $74) or Rawlings Dream Seam (about $82&ndash;$100).</td></tr>
          <tr><td>High school and college</td><td class="amt">12&Prime;</td><td class="amt">Rawlings Dream Seam (about $82&ndash;$100) or Champion Syntex (about $71).</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Size chart from Mavtrax&rsquo;s softball sizes guide (rules checked Nov 30, 2026 against USA Softball and USSSA rulebooks).</p>
        </section>
        <section class="block">
          <h2>Practice vs game vs pitching-machine balls</h2>
          <p class="sub">Use practice balls for buckets and BP, save game balls for games, and use machine balls in a pitching machine. Practice balls are about durability and quantity. Game balls are the nicer, consistent balls you keep fresh. A machine needs balls built to survive its wheels. The most common expensive mistake is feeding leather game balls into a machine.</p>
          <table class="costs"><thead><tr><th>Ball type</th><th>Use it for</th><th>Avoid</th></tr></thead><tbody>
          <tr><td>Practice</td><td class="amt">Buckets, BP, soft toss, tee, fielding</td><td class="amt">Game day</td></tr>
          <tr><td>Game</td><td class="amt">Games, live BP with pitchers</td><td class="amt">Pitching machines, wet storage</td></tr>
          <tr><td>Machine</td><td class="amt">Pitching machines only</td><td class="amt">Everything else &mdash; it is built for wheels, not gloves</td></tr>
          </tbody></table>
        </section>
        <section class="block">
          <h2>How many practice softballs do you need?</h2>
          <p class="sub">A dozen is the practical minimum for a team bucket. Two dozen across two buckets means BP and a fielding station can run at the same time. For a single player at home, a 4-pack covers catch and tee work; a dozen covers a full winter of cage sessions. Count on losing a few every season to fences, roofs, and the neighbor&rsquo;s yard &mdash; that is what the bucket is for.</p>
        </section>
        <section class="block">
          <h2>Leather vs synthetic covers</h2>
          <p class="sub">Leather feels best and costs most; synthetic covers shrug off wet grass; cheap practice balls are bucket ammo. Keep balls dry and indoors &mdash; a wet, swollen ball loses its shape. A synthetic dozen is the right call for a shed or a garage that is not climate-controlled; a leather dozen belongs in a dry bag, off the floor.</p>
        </section>
        <section class="block">
          <h2>What do .47 COR and 375 compression mean?</h2>
          <p class="sub">The numbers stamped on a 12-inch fastpitch game ball: .47 COR is the bounciness (coefficient of restitution) and 375 lb compression is how hard the ball is. A practice ball does not need the stamp &mdash; but matching it means practice feels like the game. If your league plays a .47/375 ball, the Rawlings Dream Seam dozen above is that ball.</p>
        </section>
        <section class="block">
          <h2>What to buy by age</h2>
          <p class="sub"><strong>8U/10U:</strong> Champion 11-inch dozen, about $44 &mdash; the right size for hands that are still growing. <strong>12U:</strong> Champro dozen, about $74, for most teams; the Dream Seam synthetic, about $100, once travel starts. <strong>14U/high school:</strong> Dream Seam synthetic or leather, about $82&ndash;$100, for game-like reps; Champion Syntex, about $71, for wet fields. <strong>Own a machine:</strong> Baden Ballistic, about $76, and nothing else goes through the wheels. <strong>Backyard only:</strong> Franklin 4-pack, about $16. Need a bucket to put them in? The <a href="packing-list.html">tournament packing list</a> covers what else goes in the bag, and the <a href="cages.html">cages page</a> has the winter training spots near you.</p>
        </section>
      </section>"""

def best_bat_body():
    # Bat Finder (Dec 11, 2026, Eric-approved): four-question finder at the
    # top of the page, lead story first, quiz underneath. Static JS only,
    # same pattern as the calculators. Results point only to the six picks
    # below, with their existing price links — the finder data is generated
    # from BATS + _BAT_PATTERN so prices/links can never drift from the
    # cards. Quick Picks + cards stay underneath as the static fallback.
    # 14-day success/kill test Dec 11-25, 2026: best-bat.html visitors up
    # and per-route bounce down vs the prior 14 days, Amazon clicks as a
    # directional check; flat after 14 days = no second quiz.
    _FINDER_SLUGS = {
        "2027 Easton Ghost OG": "ghost-og",
        "2026 Easton Ghost Advanced": "ghost-advanced",
        "2027 Louisville Slugger LXT": "lxt",
        "2026 Louisville Slugger Kryo": "kryo",
        "2026 DeMarini CF": "cf",
        "2026 Rawlings Mantra": "mantra",
    }
    _FINDER_WHY = {
        "ghost-og": "The new flagship, and the most-hyped bat of the 2027 season. For a power hitter at 12U or 14U with no budget cap, this is the one &mdash; Double Barrel construction, a bigger sweet spot, and less break-in sting than past Ghosts.",
        "ghost-advanced": "The exit-velocity benchmark in travel ball, high school, and NCAA dugouts, and JustBats&rsquo; #1 overall for 2026&ndash;27. The default recommendation for serious travel players.",
        "lxt": "The safest pick across 10U, 12U, and 14U &mdash; balanced, forgiving, and fast through the zone. For contact hitters and all-around players who want pop without giving up bat speed.",
        "kryo": "Louisville&rsquo;s largest fastpitch sweet spot, and Bat Digest&rsquo;s #1 of 70 bats at -11. Built for slappers and contact hitters who live on barrel control.",
        "cf": "The most consistent feel in the lineup, year after year. DeMarini calls the -11 preferred by young contact hitters and slappers, and at 12U and 14U it is a staple.",
        "mantra": "Flagship feel without the flagship price &mdash; a two-piece composite with a big sweet spot and strong gap power. The list price is $399.99, but street deals run $180&ndash;$230, so shop around before you buy.",
    }
    _PICK_IMG = {
        "ghost-og": "easton-ghost-og-2027.jpg",
        "ghost-advanced": "easton-ghost-advanced-2026.jpg",
        "lxt": "louisville-lxt-2027.jpg",
        "kryo": "louisville-kryo-2026.jpg",
        "cf": "demarini-cf-2026.jpg",
        "mantra": "rawlings-mantra-2026.jpg",
    }
    finder_data = {}
    cards = ""
    rows = ""
    for b in BATS:
        p = _BAT_PATTERN[b["name"]]
        if "amazon" in b:
            btn_url, btn_label = b["amazon"], "Check Price on Amazon"
        else:
            btn_url, btn_label = b["link"], "Check Price at Dick&rsquo;s"
        slug = _FINDER_SLUGS[b["name"]]
        finder_data[slug] = dict(
            name=b["name"], best=b["best"], drops=b["drops"],
            url=btn_url, label=btn_label, price=p["btn_price"],
            note=p["pricenote"], why=_FINDER_WHY[slug])
        rows += f"""            <tr><td>{p["qp"]}</td><td>{b["name"]}</td><td><a href="{btn_url}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{b["tag"]}</span></div>
          <img class="pickimg" src="products/{_PICK_IMG[slug]}" alt="{b["name"]} fastpitch bat" loading="lazy" />
          <h3>{b["name"]}</h3>
          <p class="meta">Best for: {b["best"]}</p>
          <p class="note">Drops: {b["drops"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{btn_url}" target="_blank" rel="noopener sponsored">{btn_label} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    finder_html = """        <h2>Which bat should she swing?</h2>
        <p>Ask around the fence and you&rsquo;ll get a brand name: Ghost, Kryo, CF. But the right bat isn&rsquo;t a brand &mdash; it&rsquo;s her division, how she hits, and what you want to spend. A 12U power hitter and a 12U slapper should not be swinging the same bat, and neither should a family spending under $250 and a family spending $450.</p>
        <p>Answer four questions and the finder matches her to one of the six bats on this page &mdash; the same picks, prices, and links below, sorted for her instead of for everybody. Then check the length before you buy: a $450 bat in the wrong length is worse than a cheaper bat that fits.</p>
        <style>
          .batfinder { background:var(--surface); border:1px solid var(--line); border-radius:12px; padding:18px; margin-bottom:18px; }
          .batfinder fieldset { border:0; margin:0 0 14px; padding:0; }
          .batfinder legend { font-weight:800; margin-bottom:8px; padding:0; }
          .batfinder label { display:inline-block; border:1px solid var(--line); border-radius:999px; padding:9px 14px; margin:0 6px 8px 0; cursor:pointer; background:#fff; }
          .batfinder label:has(input:checked) { background:var(--navy); color:#f3efe3; border-color:var(--navy); }
          .batfinder input { accent-color:var(--navy); margin-right:6px; }
          #bf-btn { background:var(--navy); color:#f3efe3; border:0; border-radius:999px; padding:12px 24px; font-weight:800; font-size:1rem; cursor:pointer; }
        </style>
        <form id="batfinder" class="batfinder" onsubmit="return false;">
          <fieldset>
            <legend>1. What division does she play?</legend>
            <label><input type="radio" name="bf-div" value="8U" />8U</label>
            <label><input type="radio" name="bf-div" value="10U" />10U</label>
            <label><input type="radio" name="bf-div" value="11U" />11U</label>
            <label><input type="radio" name="bf-div" value="12U" />12U</label>
            <label><input type="radio" name="bf-div" value="14U" />14U+</label>
          </fieldset>
          <fieldset>
            <legend>2. How does she hit?</legend>
            <label><input type="radio" name="bf-style" value="power" />Power &mdash; drives it deep</label>
            <label><input type="radio" name="bf-style" value="contact" />Contact &mdash; gap to gap</label>
            <label><input type="radio" name="bf-style" value="slapper" />Slapper</label>
          </fieldset>
          <fieldset>
            <legend>3. What&rsquo;s the budget?</legend>
            <label><input type="radio" name="bf-budget" value="under250" />Under $250</label>
            <label><input type="radio" name="bf-budget" value="under400" />Under $400</label>
            <label><input type="radio" name="bf-budget" value="any" />Whatever it takes</label>
          </fieldset>
          <fieldset>
            <legend>4. What matters most?</legend>
            <label><input type="radio" name="bf-priority" value="pop" />Max pop</label>
            <label><input type="radio" name="bf-priority" value="speed" />Bat speed and control</label>
            <label><input type="radio" name="bf-priority" value="value" />Value for the money</label>
          </fieldset>
          <button type="button" id="bf-btn">Find her bat</button>
          <p id="bf-error" style="display:none;margin-top:10px;font-weight:800;">Answer all four questions and the finder will match her to a bat.</p>
        </form>
        <div id="bf-result" style="display:none;background:var(--surface);border:2px solid var(--navy);border-radius:12px;padding:18px;margin-bottom:18px;"></div>
        <script>
        /* Bat Finder — results are the six picks on this page, generated
           from the same data as the cards below. */
        (function () {
          var PICKS = __FINDER_DATA__;
          function pickBat(div, style, budget, priority) {
            if (budget === 'under250') return 'mantra';
            if (div === '8U') return style === 'power' ? 'lxt' : 'kryo';
            if (style === 'slapper') return div === '14U' ? 'cf' : 'kryo';
            if (priority === 'value') return style === 'power' ? 'mantra' : 'kryo';
            if (style === 'power') {
              if (div === '10U') return 'lxt';
              if (div === '11U') return 'ghost-advanced';
              return budget === 'any' ? 'ghost-og' : 'ghost-advanced';
            }
            if (div === '14U') return priority === 'pop' ? 'ghost-advanced' : 'cf';
            if (priority === 'pop' && div === '12U') return 'ghost-advanced';
            return 'lxt';
          }
          function chosen(name) {
            var el = document.querySelector('input[name="' + name + '"]:checked');
            return el ? el.value : null;
          }
          var btn = document.getElementById('bf-btn');
          if (!btn) return;
          btn.addEventListener('click', function () {
            var div = chosen('bf-div'), style = chosen('bf-style'),
                budget = chosen('bf-budget'), priority = chosen('bf-priority');
            var err = document.getElementById('bf-error');
            var box = document.getElementById('bf-result');
            if (!div || !style || !budget || !priority) {
              err.style.display = 'block';
              box.style.display = 'none';
              return;
            }
            err.style.display = 'none';
            var p = PICKS[pickBat(div, style, budget, priority)];
            var note = '';
            if (div === '8U') {
              note = '<p><strong>One honest note:</strong> at 8U, don&rsquo;t buy the big bat yet. Start lighter &mdash; the younger-hitters picks below (Aura -12, Prism+) fit an 8U swing better. The bat above is the one to grow into when she moves to 10U travel.</p>';
            } else if (div === '11U') {
              note = '<p>11U is the -11 to -10 transition year &mdash; our <a href="best-bat-11u.html">best bat for 11U guide</a> walks through it.</p>';
            }
            box.innerHTML =
              '<div class="crumb">Her match</div>' +
              '<h3 style="margin-top:4px;">' + p.name + '</h3>' +
              '<p class="meta">Best for: ' + p.best + '</p>' +
              '<p class="note">Drops: ' + p.drops + '</p>' +
              '<p>' + p.why + '</p>' + note +
              '<a class="buybtn" href="' + p.url + '" target="_blank" rel="noopener sponsored">' + p.label + ' &mdash; <span class="pr">' + p.price + '</span></a>' +
              '<p class="pricenote">' + p.note + '</p>' +
              '<p style="margin-top:12px;">Check the length before you buy &mdash; a bat she can swing fast beats a bigger bat she can&rsquo;t. <a href="bat-sizing.html">Bat sizing guide &rarr;</a></p>' +
              '<p style="margin-top:8px;">Next: the <a href="best-glove.html">best fastpitch glove guide</a> for the other half of her bag, and the <a href="tournaments.html">Indiana tournament calendar</a> to see where she&rsquo;ll swing it.</p>';
            box.style.display = 'block';
            box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
          });
        })();
        </script>
""".replace("__FINDER_DATA__", json.dumps(finder_data, ensure_ascii=False))
    return f"""<section class="page active" data-page="best-bat">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Fastpitch Softball Bat (2026&ndash;27)</h1>
        <p class="lede">Six bats, all 2 1/4-inch barrel two-piece composites with USA Softball and USSSA fastpitch stamps. Prices checked Dec 25, 2026 at Dick&rsquo;s; Amazon prices checked Nov 30, 2026 &mdash; they move, so check the link before you buy.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
{finder_html}        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
        {next_strip([
            ("bat-sizing.html", "Check the length first",
             "Length and drop by age and height, before you spend."),
            ("best-glove.html", "Best fastpitch glove",
             "Picks by age and position, sized right the first time."),
            ("best-catcher.html", "Catcher&rsquo;s gear guide",
             "What a catcher actually needs, and what the team provides."),
            ("tournaments.html", "See where she&rsquo;ll swing it",
             "180 Indiana tournaments, with registration links."),
        ], label="After the bat")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>Younger or smaller hitters</h2>
          <p class="sub">If she is 8U&ndash;10U or still building swing speed, start lighter: the 2026 DeMarini Prism+ (-11, $399.99 list, 2025 closeouts ~$180) is the best first composite for 8U&ndash;12U; the 2027 Louisville Slugger Aura (-12, $249.95) is the best youth pick under $250; the 2026 DeMarini Zenith (-13) is the lightest drop in the line for the youngest players; and the 2026 Rawlings Eclipse (-12) is a one-piece alloy starter for a first season. New for 2027 and worth a look once prices settle: Rawlings Halo ($399.99), DeMarini Future ($449), Louisville Slugger Kryo 2, and Marucci Asura Lux/Rise ($380&ndash;$399). Wondering what Indiana travel-ball parents are actually buying for 2027 &mdash; and where the money gets wasted? Read <a href="article-2027-fastpitch-bats.html">the 2027 fastpitch bats parents are buying</a>.</p>
        </section>
        <section class="block">
          <h2>What to buy by age</h2>
          <p class="sub"><strong>10U:</strong> Prism+ (-11), Aura (-12), Ghost Advanced -11, Kryo -11 &mdash; most play a 30&quot; at -11 or -12. <strong>11U:</strong> see the dedicated <a href="best-bat-11u.html">best bat for 11U</a> guide &mdash; the -11 to -10 transition year. <strong>12U:</strong> Ghost Advanced -10/-11, Kryo -11, LXT -10/-11, CF -11/-10, Mantra -11. <strong>14U:</strong> Ghost OG -10, Ghost Advanced -10, LXT -10, CF -10, Mantra -10, Kryo -10/-9. When between two lengths, go shorter &mdash; control beats reach. Full chart on the <a href="bat-sizing.html">bat sizing guide</a>.</p>
        </section>
        {next_block("Complete the bag",
                    "A bat is one piece of the kit. The rest of the gear guides, sized and priced the same way.",
                    [("best-glove.html", "Best fastpitch glove", "Picks by age and position."),
                     ("glove-sizing.html", "Glove sizing guide", "The right inches for her hand and position."),
                     ("best-helmets.html", "Best batting helmets", "Faceguard included, fit explained."),
                     ("best-batting-gloves.html", "Best batting gloves", "Grip without the blisters."),
                     ("best-practice-softballs.html", "Best practice softballs", "Buckets for tee work and soft toss.")])}
      </section>"""

def best_bat_11u_body():
    # Mirror of the baseball directory's best-bat-11u.html (Dec 6, 2026):
    # the -11 to -10 transition year, ages 10-11, 29-31 inches.
    # Prices reuse the Dec 9, 2026 Dick's checks and Nov 30, 2026 Amazon checks from best-bat.html; the Aura was
    # verified Dec 6, 2026 via Meta Catalog (Dick's $249.99).
    picks = [
        dict(name="2026 Easton Ghost Advanced", drops="-11 (balanced); -10 for strong hitters",
             tag="Best overall",
             best="Most 11U travel players &mdash; the default recommendation, in the drop she swings now.",
             bullets=["Third-generation Double Barrel 3 + Sonic Comp Max composite",
                      "JustBats&rsquo; #1 overall for 2026&ndash;27 and the exit-velocity benchmark in travel ball, high school, and NCAA dugouts"],
             keep="Composite bats need break-in before they feel their best, and this one is priced like a flagship.",
             bottom="The default answer for a reason &mdash; and at 11U, most players should stay -11 one more year.",
             btn_url="https://www.amazon.com/dp/B0CS12QSXZ?tag=hoosierdiamon-20", btn_label="Check Price on Amazon",
             btn_price="$449.99",
             pricenote="$499.99 MSRP; Amazon price checked Nov 30, 2026 ($399.98 then), most retailers $449.99 Dec 15, 2026 — check the link for today&rsquo;s price. Also at <a href=\"https://easton.rawlings.com/s/rawlings-consolidated/product/E00711884.html\" target=\"_blank\" rel=\"noopener\">Easton &rarr;</a>"),
        dict(name="2027 Louisville Slugger LXT", drops="-11 / -10",
             tag="Best balanced",
             best="Contact hitters and all-around players who want pop without losing bat speed.",
             bullets=["Revamped PBF-X single-wall composite barrel with a balanced swing weight",
                      "Forgiving and fast through the zone with a big sweet spot &mdash; JustBats ranks it with the Ghost Advanced as best overall"],
             keep="Balanced bats trade a little power for bat speed &mdash; if she wants max pop, an end-loaded bat hits harder.",
             bottom="The safest pick across all three age groups &mdash; and the easiest -11 to -10 step up.",
             btn_url="https://www.dickssportinggoods.com/p/louisville-slugger-lxt-fastpitch-bat-2027-11-26louwsoft9izb1i6fsfu/26louwsoft9izb1i6fsfu", btn_label="Check Price at Dick&rsquo;s",
             btn_price="$399.99",
             pricenote="Price checked Dec 9, 2026."),
        dict(name="2026 Louisville Slugger Kryo", drops="-11 / -10",
             tag="Best -11",
             best="Slappers and contact hitters &mdash; Bat Digest&rsquo;s #1 of 70 bats at -11.",
             bullets=["GO-EX1 gapped-wall barrel &mdash; Louisville&rsquo;s largest fastpitch sweet spot",
                      "Bat Digest&rsquo;s #1 of 70 bats at -11; 4.9 stars from 28 reviews at Dick&rsquo;s (-11)"],
             keep="Its sweet spot is the -11 &mdash; power hitters should look at the -9/-8 instead.",
             bottom="The best -11 in the lineup &mdash; buy it in -11 now, and the -10 is the same swing next year.",
             btn_url="https://www.dickssportinggoods.com/p/louisville-slugger-kryo-fastpitch-bat-2026-11-25louwsoftkryfp112eti/25louwsoftkryfp112eti?recid=DS_PDP_YMAL_1", btn_label="Check Price at Dick&rsquo;s",
             btn_price="$349.99",
             pricenote="Sale price; $449.99 was. Price checked Dec 9, 2026."),
        dict(name="2026 DeMarini CF", drops="-11 / -10",
             tag="Most consistent",
             best="Contact hitters and slappers who value barrel control.",
             bullets=["Paraflex Plus composite barrel with the most consistent feel in the lineup year after year",
                      "DeMarini calls the -11 &ldquo;preferred by young contact hitters and slappers&rdquo;"],
             keep="The 2025 CF is a closeout at ~$125 in some shops &mdash; same feel, much cheaper, so check that before paying full price for the 2026.",
             bottom="The 12U staple for contact hitters and slappers &mdash; buying it at 11U means no re-learning the swing next year.",
             btn_url="https://www.amazon.com/dp/B0FJJNQK5Z?tag=hoosierdiamon-20", btn_label="Check Price on Amazon",
             btn_price="$399.99",
             pricenote="Price checked Nov 30, 2026. Also at <a href=\"https://www.dickssportinggoods.com/p/demarini-cf-fastpitch-bat-2026-11-25demwsoftcf112026bee/25demwsoftcf112026bee\" target=\"_blank\" rel=\"noopener\">Dick&rsquo;s &rarr;</a>"),
        dict(name="2026 Rawlings Mantra", drops="-11 / -10",
             tag="Best value flagship",
             best="Families who want flagship feel &mdash; street deals run $180&ndash;$230.",
             bullets=["Two-piece composite with a big sweet spot and strong gap power",
                      "Bat Digest grade A- at -11 &mdash; at a street price well under the other flagships"],
             keep="The $399.99 list price is rarely what anyone pays &mdash; street deals run $180&ndash;$230, so shop around.",
             bottom="Flagship feel without flagship price &mdash; the smart money for most 11U families.",
             btn_url="https://www.amazon.com/dp/B0FFNY3GFG?tag=hoosierdiamon-20", btn_label="Check Price on Amazon",
             btn_price="$399.99",
             pricenote="List price; street deals run $180&ndash;$230. Price checked Nov 30, 2026. Also at <a href=\"https://www.dickssportinggoods.com/p/rawlings-mantra-fastpitch-bat-2026-10-25rawwsoftmntr10fpiuy/25rawwsoftmntr10fpiuy\" target=\"_blank\" rel=\"noopener\">Dick&rsquo;s &rarr;</a>"),
        dict(name="2027 Louisville Slugger Aura", drops="-12",
             tag="Best under $250",
             best="Smaller 11-year-olds and first-composite buyers &mdash; the lightest drop in the lineup.",
             bullets=["One-piece composite at -12 &mdash; the easiest full-size swing a smaller 11-year-old will take",
                      "The best youth pick under $250, and light enough that bat speed stays ahead of the pitch"],
             keep="At -12 it is a one-season bridge for a growing hitter &mdash; plan on the -11 next year, not the year after.",
             bottom="Buy it when -11 is still too much bat &mdash; bat speed now beats mass she cannot control.",
             btn_url="https://www.dickssportinggoods.com/p/louisville-slugger-aura-fastpitch-bat-2027-12-26louwsoftwizdn63em9c/26louwsoftwizdn63em9c", btn_label="Check Price at Dick&rsquo;s",
             btn_price="$249.99",
             pricenote="Price checked Dec 6, 2026."),
    ]
    rows = ""
    cards = ""
    for p in picks:
        rows += f"""            <tr><td>{p["tag"]}</td><td>{p["name"]} ({p["drops"].split(" ")[0]})</td><td><a href="{p["btn_url"]}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{p["tag"]}</span></div>
          <h3>{p["name"]}</h3>
          <p class="meta">Best for: {p["best"]}</p>
          <p class="note">Drops: {p["drops"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{p["btn_url"]}" target="_blank" rel="noopener sponsored">{p["btn_label"]} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-bat-11u">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Fastpitch Bat for 11U (2026&ndash;27)</h1>
        <p class="lede">Eleven is the transition year. Most 11-year-olds swing <strong>29&ndash;31 inches at drop -11</strong> &mdash; and the strong ones are ready for <strong>drop -10</strong>, the drop most 12U players settle on. Buy the -10 now and it covers 11U and 12U; buy another -11 and you&rsquo;re shopping again next spring. Before you spend a dollar, answer one question: <strong>what stamp does your league require?</strong> Indiana travel ball runs USA Softball and USSSA fastpitch stamps &mdash; a baseball bat is not legal in softball. <a href="bat-sizing.html">Bat sizing guide</a> &middot; <a href="sanctions.html">Sanctioning guide</a></p>
        <p class="note"><strong>The short answer:</strong> for most 11-year-olds, stay on the Easton Ghost Advanced -11 (2026 model on closeout) &mdash; the bat that tops the main list. If she handles -11 easily, buy the Ghost Advanced -10 in the same model instead: the -10 is the drop most 12U players swing, so it covers this season and the next. Don&rsquo;t buy -8 yet &mdash; that&rsquo;s a 14U and high-school drop, too heavy at 11U.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Prices checked Dec 9, 2026 at Dick&rsquo;s and Nov 30, 2026 on Amazon (Aura Dec 6, 2026) &mdash; they move, especially on last-year models now on closeout. Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
                {next_strip([
            ("bat-sizing.html", "Check the length first",
             "Length and drop by age and height, before you spend."),
            ("best-bat.html", "The main best-bat guide",
             "The full age ladder, 8U through high school."),
            ("best-glove.html", "Best fastpitch glove",
             "Picks by age and position."),
            ("league-age-calculator.html", "Which division is she?",
             "Her league age and division from one birthdate."),
            ("tournaments.html", "Indiana tournaments",
             "Dates, fees, and divisions across the state."),
        ], label="After the bat")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>When to move to -10</h2>
          <p class="sub">She is ready for -10 when she can take ten full swings at game speed with the -11 and the barrel never drags through the zone &mdash; and when her coach says her timing is early, not late. If she is late on the pitch or the bat head drops on the follow-through, she is not ready yet, and a heavier bat will only slow her down. The -10 she buys now is the -10 she swings at 12U, so the jump pays for itself if she is genuinely ready; if she is not, it costs a season of bat speed.</p>
        </section>
        <section class="block">
          <h2>What size at 11U</h2>
          <p class="sub"><strong>Most 11-year-olds:</strong> 30&Prime; at -11 (29&Prime; if she is under 4&prime;8&Prime;, 31&Prime; if she is over 5&prime;2&Prime; and strong). <strong>Strong hitters:</strong> 30&Prime;&ndash;31&Prime; at -10. <strong>Smaller hitters:</strong> 29&Prime;&ndash;30&Prime; at -12. When between two lengths, go shorter &mdash; control beats reach. Full chart on the <a href="bat-sizing.html">bat sizing guide</a>. The rest of the age ladder is on the <a href="best-bat.html">main best-bat guide</a>.</p>
        </section>
        <p class="note">Written by a youth softball coach in Indiana &mdash; these are the bats Indiana 11U travel families actually buy, matched to the stamp their league requires and the drop rules coming next season. Sources: Bat Digest&rsquo;s 2026&ndash;27 fastpitch rankings, JustBats&rsquo; 2026&ndash;27 fastpitch guides, and Dick&rsquo;s Sporting Goods product pages. Prices checked Dec 9, 2026 at Dick&rsquo;s and Nov 30, 2026 on Amazon (Aura Dec 6, 2026).</p>
      </section>"""

def best_slowpitch_bats_body():
    # Supervisor-approved Dec 9, 2026: the next page after the league-age
    # calculator. Prices checked Dec 9, 2026 on the linked retailer pages
    # (Dick's product pages read directly; Uprising at Lifestyles Sports).
    # Dick's links are plain shop links — the shared CJ application is
    # still pending, so they earn nothing yet. No Amazon links on this page:
    # no ASIN was verified for these slowpitch models. COMBAT Cookie Jar
    # Cookie Monster was dropped — Dick's showed no price and the secondary
    # retailers disagreed ($299.99 vs $319.99, sold out). Worth Bedlam,
    # Easton Tantrum, and Miken KP23 were not listed at Dick's.
    picks = [
        dict(name="2026 Miken Freak 13.5\" Maxload 2-Piece USSSA",
             specs="USSSA / ISA / NSA · 2-piece composite · 13.5\" V2 FLEX barrel · 0.5 oz Maxload · 34\"",
             tag="Best USSSA power",
             best="USSSA tournament players who want max distance — the power pick for Indiana's USSSA slowpitch events.",
             bullets=["V2 FLEX barrel with a responsive sweet spot that rewards clean contact",
                      "Half-ounce Maxload adds momentum through the zone; MID FLEX handle and A1 knob keep the swing controlled"],
             keep="USSSA only — not legal in a USA Softball league. Like every composite it needs break-in hits before it peaks, and composites should stay out of cold weather.",
             bottom="The USSSA tournament bat to buy if your league runs the 240 stamp.",
             btn_url="https://www.dickssportinggoods.com/p/miken-freak-13-5-maxload-2-piece-usssa-slowpitch-bat-2026-26mikasoftztivc4mvyic/26mikasoftztivc4mvyic", btn_label="Check Price at Dick&rsquo;s",
             btn_price="$219.99",
             pricenote="Sale price; $299.99 list. Price checked Dec 9, 2026 at Dick&rsquo;s."),
        dict(name="2026 Miken Freak 13.5\" Maxload 2-Piece USA",
             specs="USA / ASA · 2-piece composite · 13.5\" MAX FLEX barrel · 0.5 oz Maxload · 34\"",
             tag="Best USA/ASA power",
             best="USA Softball league players who want the same Freak platform, tuned for the ASA stamp.",
             bullets=["MAX FLEX barrel built for the USA/ASA standard, with the responsive, explosive sweet spot Miken is known for",
                      "MID FLEX handle and A1 knob give a balanced mix of whip and stability through the swing"],
             keep="USA/ASA only — not legal in USSSA. Same break-in and cold-weather rules as every composite.",
             bottom="The same bat as the USSSA pick above, built for the stamp most Indiana rec leagues require.",
             btn_url="https://www.dickssportinggoods.com/p/miken-freak-13-5-maxload-2-piece-usa-slowpitch-bat-2026-26mikasoftn85d8qpc27w/26mikasoftn85d8qpc27w", btn_label="Check Price at Dick&rsquo;s",
             btn_price="$219.99",
             pricenote="Sale price; $299.99 list. Price checked Dec 9, 2026 at Dick&rsquo;s."),
        dict(name="Axe Dabacle Endloaded USA/USSSA",
             specs="USA + USSSA · 2-piece composite · 13\" Hyperflex barrel · Endloaded · Flared handle · 26/27 oz · 34\"",
             tag="Best dual-stamp",
             best="Players who play in both a USSSA tournament team and a USA rec league and want one bat for both.",
             bullets=["One bat legal in both USSSA and USA/ASA leagues — no second bat for the other night's league",
                      "13-inch Hyperflex barrel with a broad, responsive sweet spot; the flared handle locks your hands in for leverage"],
             keep="The priciest bat on this list, and the end-loaded swing is heavier through the zone — try 26 oz first if you are unsure.",
             bottom="Buy it if you play both stamps and would rather own one bat than two.",
             btn_url="https://www.dickssportinggoods.com/p/axe-dabacle-endloaded-usa-usssa-slowpitch-bat-25axeasoft2026dbclohw/25axeasoft2026dbclohw", btn_label="Check Price at Dick&rsquo;s",
             btn_price="$319.99",
             pricenote="Price checked Dec 9, 2026 at Dick&rsquo;s."),
        dict(name="DeMarini Corndog Wood Composite USA/USSSA",
             specs="USA + USSSA · Maple barrel, ParaFlex composite handle · End-loaded feel · 34\"",
             tag="Best for wood-only leagues",
             best="Wood-only leagues — the bat to buy when the rulebook says wood and nothing else.",
             bullets=["Pro Maple barrel with a composite handle — real wood feel, legal where composites are banned",
                      "End-loaded through the zone with a continuous taper"],
             keep="A wood-only bat is a niche buy — do not buy it for a normal USSSA or USA league, where a composite hits farther for the same money.",
             bottom="The answer when your league says wood only.",
             btn_url="https://www.dickssportinggoods.com/p/demarini-corndog-wood-composite-usa-usssa-slowpitch-bat-26demasoftcrndgwdccws/26demasoftcrndgwdccws", btn_label="Check Price at Dick&rsquo;s",
             btn_price="$249.99",
             pricenote="Price checked Dec 9, 2026 at Dick&rsquo;s."),
        dict(name="2027 DeMarini Uprising Slowpitch",
             specs="USSSA / USA / NSA / ISA · 1-piece DX1 alloy · Single-wall · Slightly end-loaded · 34\" / 26–28 oz",
             tag="Best budget",
             best="First bats, backup bags, and team spares — the $110 bat that plays anywhere.",
             bullets=["Single-wall alloy — legal in the broadest range of leagues, including single-wall-only rec leagues, and hot out of the wrapper with no break-in",
                      "All-association stamps mean one bat covers USSSA nights and USA league nights"],
             keep="Alloy will not match a broken-in composite for pop — this is the durable, do-everything bat, not the distance king.",
             bottom="The sensible buy for a first bat, a cold-night backup, or the team bag.",
             btn_url="https://lifestylessports.com/products/demarini-27-uprising-slowpitch-bat.html", btn_label="Check Price at Lifestyles Sports",
             btn_price="$109.99",
             pricenote="Price checked Dec 9, 2026 at Lifestyles Sports."),
    ]
    rows = ""
    cards = ""
    for p in picks:
        rows += f"""            <tr><td>{p["tag"]}</td><td>{p["name"]}</td><td><a href="{p["btn_url"]}" target="_blank" rel="noopener sponsored">{p["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in p["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{p["tag"]}</span></div>
          <h3>{p["name"]}</h3>
          <p class="meta">Best for: {p["best"]}</p>
          <p class="note">{p["specs"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {p["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {p["bottom"]}</p>
          <a class="buybtn" href="{p["btn_url"]}" target="_blank" rel="noopener sponsored">{p["btn_label"]} &mdash; <span class="pr">{p["btn_price"]}</span></a>
          <p class="pricenote">{p["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-slowpitch-bats">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Slowpitch Softball Bats 2027</h1>
        <p class="lede">Slowpitch is the adult game &mdash; 34-inch bats, 25 to 28 ounces, no drop weight to figure out. The one decision that matters before anything else is the <strong>stamp your league takes</strong>: a USSSA bat is not legal in a USA Softball league, and a USA/ASA bat is not legal in USSSA. Check the stamp first, then pick the swing weight. Prices checked Dec 9, 2026 &mdash; they move, so check the link before you buy.</p>
        <p class="note"><strong>The short answer:</strong> if your league runs USSSA tournaments, buy the Miken Freak USSSA 2-piece at $219.99 on sale. If it runs USA Softball, buy the same Freak in the USA version for the same price. If you play both, the Axe Dabacle ($319.99) is the one bat legal in both. On a budget or in a single-wall league, the DeMarini Uprising ($109.99) plays anywhere. Playing in Indiana? The <a href="slowpitch-calendar.html">slowpitch calendar</a> has the 2027 adult tournaments, and the <a href="tournaments-adult.html">adult tournaments page</a> has the events by division.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Dick&rsquo;s links are plain shop links for now while the site&rsquo;s CJ application is pending &mdash; they earn the site nothing yet. See our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
        <h2>Quick picks</h2>
        <table class="costs">
          <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
          <tbody>
{rows}          </tbody>
        </table>
                {next_strip([
            ("slowpitch-calendar.html", "2027 slowpitch calendar",
             "Every Indiana adult slowpitch date, month by month."),
            ("tournaments-adult.html", "Adult tournaments",
             "Events by division across Indiana."),
            ("sanctions.html", "Which stamp counts?",
             "USSSA vs USA Softball, explained before you buy."),
            ("best-batting-gloves.html", "Best batting gloves",
             "Grip without the blisters."),
            ("packing-list.html", "Tournament packing list",
             "The night-before checklist, so nothing gets left at home."),
        ], label="After the bat")}
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>What makes a slowpitch bat different</h2>
          <p class="sub">A fastpitch bat is sized by drop weight (&minus;10, &minus;11) for a growing player. A slowpitch bat is not: it is 34 inches long and 25 to 28 ounces, full stop, and the choice is swing weight, not length. <strong>End-loaded</strong> bats (the Freak Maxload, the Dabacle, the Corndog) put about half an ounce toward the barrel for distance &mdash; more pop, a heavier feel through the zone. <strong>Balanced</strong> bats swing faster and suit contact hitters. Barrels run 12 to 14 inches, longer than a fastpitch barrel, which is why the sweet spot feels enormous. <strong>One-piece</strong> bats are stiff and direct; <strong>two-piece</strong> bats flex at the connection and sting less on mishits. Composites need roughly 150&ndash;200 break-in hits before they peak, and they should stay out of cold weather &mdash; alloy and wood bats are hot out of the wrapper and do not care about the temperature. Senior leagues use a separate SSUSA 1.21 BPF stamp; none of the bats above carries it, so check your league before buying for a senior division. The full stamp guide is on the <a href="sanctions.html">sanctioning page</a>.</p>
        </section>
        <section class="block">
          <h2>What size and weight</h2>
          <p class="sub"><strong>Length:</strong> 34 inches is the standard for adult slowpitch &mdash; every bat above is 34 inches, and there is no reason to buy shorter. <strong>Weight:</strong> 26 oz is the common starting point. Go 25 oz if you want quicker hands and bat speed, 27&ndash;28 oz if you are strong and can control the barrel. <strong>The hold test:</strong> hold the bat by the handle with your bottom hand only, arm straight out to the side at shoulder height. If the barrel starts dipping before about 30 seconds, it is too heavy &mdash; drop an ounce. When between two weights, go lighter: bat speed beats barrel mass, and a bat you can whip through the zone is a bat you will hit with. The youth version of this test is on the <a href="bat-sizing.html">bat sizing guide</a>.</p>
        </section>
        <section class="block">
          <h2>Which stamp does your league take?</h2>
          <p class="sub">Indiana adult slowpitch runs both: USSSA tournaments (the bulk of the <a href="slowpitch-calendar.html">2027 slowpitch calendar</a>) and USA Softball rec leagues, plus church and park leagues that ban composites or multi-wall bats outright. The stamp is printed on the taper of the bat &mdash; check it before you buy, and if you are not sure, ask your league director. A dual-stamp or all-association bat (Dabacle, Uprising) is the safe buy when you play in more than one league. Never assume: a USSSA bat in a USA league is an illegal bat, and an illegal bat is an out.</p>
        </section>
        <p class="note">Sources: Dick&rsquo;s Sporting Goods product pages (Miken Freak USSSA and USA, Axe Dabacle, DeMarini Corndog) and Lifestyles Sports (DeMarini Uprising), all read Dec 9, 2026. Stamp and construction details come from the manufacturers&rsquo; own listings on those pages.</p>
      </section>"""

def bat_size_calculator_body():
    # Lead-directory play (Dec 8, 2026): mirrors the baseball directory's
    # bat-size-calculator.html, re-tabled for fastpitch. All numbers match
    # bat-sizing.html on this site; drop/stamp bands cross-checked Dec 8,
    # 2026 against Dugout Edge, Gear Size Chart, and DeMarini/Easton via
    # FindSportsUSA (see sources note at the bottom of the page).
    return """<section class="page active" data-page="bat-size-calculator">
        <div class="crumb">Tool &middot; Gear guide</div>
        <h1 class="pagetitle">Fastpitch Bat Size Calculator: What Size Bat Does She Need?</h1>
        <p class="lede">Three answers decide the bat &mdash; <strong>age, height, and league</strong>. Put them in below and the calculator gives you the length, the drop weight, and the stamp your player&rsquo;s league actually requires, plus the guide that matches her age. Same numbers as our <a href="bat-sizing.html">Fastpitch Bat Sizing Guide</a> &mdash; this just does the looking-up for you.</p>
        <div style="height:16px"></div>
        <h2>Find your player&rsquo;s bat size</h2>
        <form id="calc" onsubmit="return false;" style="background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px;margin-bottom:18px;">
          <p style="margin-bottom:12px;"><label for="age" style="font-weight:800;">Player&rsquo;s age</label><br />
          <select id="age" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;min-width:220px;">
            <option value="5">5</option><option value="6">6</option><option value="7">7</option>
            <option value="8">8</option><option value="9">9</option>
            <option value="10" selected>10</option><option value="11">11</option><option value="12">12</option>
            <option value="13">13</option><option value="14">14</option><option value="15">15</option>
            <option value="16">16</option><option value="17">17+</option>
          </select></p>
          <p style="margin-bottom:12px;"><label style="font-weight:800;">Player&rsquo;s height</label><br />
          <select id="hft" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;">
            <option value="3">3 ft</option><option value="4" selected>4 ft</option><option value="5">5 ft</option><option value="6">6 ft</option>
          </select>
          <select id="hin" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;">
            <option value="0">0 in</option><option value="1">1 in</option><option value="2">2 in</option><option value="3">3 in</option>
            <option value="4">4 in</option><option value="5">5 in</option><option value="6" selected>6 in</option><option value="7">7 in</option>
            <option value="8">8 in</option><option value="9">9 in</option><option value="10">10 in</option><option value="11">11 in</option>
          </select></p>
          <p style="margin-bottom:14px;"><label for="league" style="font-weight:800;">League this season</label><br />
          <select id="league" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;min-width:220px;">
            <option value="rec">Rec league (Little League / USA Softball rec)</option>
            <option value="travel" selected>Travel ball (USSSA / USA Softball / PGF)</option>
            <option value="school">School ball, 14U and up</option>
            <option value="unsure">Not sure yet</option>
          </select></p>
          <button type="button" id="calcbtn" style="background:var(--navy);color:#f3efe3;border:0;border-radius:999px;padding:10px 22px;font-weight:800;cursor:pointer;">Get her bat size</button>
        </form>
        <div id="result" style="display:none;background:var(--surface);border:2px solid var(--navy);border-radius:12px;padding:18px;margin-bottom:18px;"></div>
        <h2>What the numbers mean</h2>
        <p><strong>Length</strong> comes from height &mdash; the better guide than age, because a 10-year-old can be anywhere from 4-foot-2 to 5-foot-2. <strong>Drop</strong> is length minus weight in ounces: a 30-inch bat that weighs 19 ounces is a &minus;11, and a bigger drop means a lighter bat for its length. Fastpitch drops stay lighter, for longer, than baseball: a 14-year-old baseball player might swing a &minus;5, while a 14-year-old fastpitch player is often still in a &minus;10. <strong>Stamp</strong> is the certification on the barrel &mdash; get it wrong and the bat is illegal in her league, whatever it cost. A baseball bat is not legal in softball and a softball bat is not legal in baseball. Default to &minus;11 for anyone under 12, and go &minus;12 or &minus;13 for a smaller or younger player without a second thought.</p>
        <h2>Length by height</h2>
        <table class="costs">
          <thead><tr><th>Player height</th><th>Bat length</th></tr></thead>
          <tbody>
            <tr><td>3&prime;5&Prime; and under</td><td class="amt">26&Prime;</td></tr>
            <tr><td>3&prime;6&Prime;&ndash;3&prime;8&Prime;</td><td class="amt">27&Prime;</td></tr>
            <tr><td>3&prime;9&Prime;&ndash;4&prime;0&Prime;</td><td class="amt">28&Prime;</td></tr>
            <tr><td>4&prime;1&Prime;&ndash;4&prime;4&Prime;</td><td class="amt">29&Prime;</td></tr>
            <tr><td>4&prime;5&Prime;&ndash;4&prime;8&Prime;</td><td class="amt">30&Prime;</td></tr>
            <tr><td>4&prime;9&Prime;&ndash;5&prime;0&Prime;</td><td class="amt">31&Prime;</td></tr>
            <tr><td>5&prime;1&Prime;&ndash;5&prime;4&Prime;</td><td class="amt">32&Prime;</td></tr>
            <tr><td>5&prime;5&Prime; and over</td><td class="amt">32&Prime; (consider 33&Prime;)</td></tr>
          </tbody>
        </table>
        <h2>Drop &amp; stamp by age</h2>
        <table class="costs">
          <thead><tr><th>Age</th><th>Typical length</th><th>Drop</th><th>Stamp</th></tr></thead>
          <tbody>
            <tr><td>5&ndash;7</td><td class="amt">24&Prime;&ndash;28&Prime;</td><td class="amt">&minus;13 to &minus;11</td><td>USA Softball</td></tr>
            <tr><td>8&ndash;9</td><td class="amt">26&Prime;&ndash;28&Prime;</td><td class="amt">&minus;12 to &minus;10</td><td>USA Softball / USSSA fastpitch</td></tr>
            <tr><td>10</td><td class="amt">28&Prime;&ndash;29&Prime;</td><td class="amt">&minus;11 to &minus;12</td><td>USA Softball / USSSA fastpitch</td></tr>
            <tr><td>11</td><td class="amt">29&Prime;&ndash;31&Prime;</td><td class="amt">&minus;11 to &minus;10</td><td>USA Softball / USSSA fastpitch</td></tr>
            <tr><td>12</td><td class="amt">29&Prime;&ndash;31&Prime;</td><td class="amt">&minus;10 to &minus;11</td><td>USA Softball / USSSA fastpitch</td></tr>
            <tr><td>13&ndash;14</td><td class="amt">30&Prime;&ndash;32&Prime;</td><td class="amt">&minus;9 to &minus;10</td><td>USA Softball / USSSA fastpitch</td></tr>
            <tr><td>15&ndash;16</td><td class="amt">32&Prime;&ndash;33&Prime;</td><td class="amt">&minus;10 to &minus;8</td><td>USA Softball / USSSA fastpitch</td></tr>
            <tr><td>17+</td><td class="amt">33&Prime;&ndash;34&Prime;</td><td class="amt">&minus;10 to &minus;8</td><td>USA Softball / USSSA fastpitch</td></tr>
          </tbody>
        </table>
        <h2>Two fit tests, at home</h2>
        <p><strong>The hold test.</strong> Player holds the bat by the handle with the bottom hand only, arm straight out to the side at shoulder height. If the barrel starts dipping before about 30&ndash;45 seconds, it&rsquo;s too heavy. <strong>The hip test.</strong> Rest the bat on the ground, barrel down, alongside her leg. The knob should land between the top of the hip bone and the middle of the thigh &mdash; if it climbs toward her belt, the bat is too long. Bat speed beats barrel size at every youth age &mdash; when in doubt, go lighter and shorter, and don&rsquo;t buy to &ldquo;grow into.&rdquo;</p>
        <p class="note">Written by a youth softball coach in Indiana. Tables match our <a href="bat-sizing.html">Fastpitch Bat Sizing Guide</a>, which is the full version of this page &mdash; stamp rules by sanction, the 11U transition, and bats to shop by size. Little League softball limits: 33&Prime; max (Minors/Majors), 34&Prime; (Junior/Senior), 2 1/4&Prime; barrel, BPF 1.20 mark on non-wood bats. Table sources: <a href="https://www.dugoutedge.com/articles/softball-bat-size-chart-by-age-height-weight" target="_blank" rel="noopener">Dugout Edge softball bat size chart</a>, <a href="https://gearsizechart.com/softball-bat-size-chart/" target="_blank" rel="noopener">Gear Size Chart fastpitch chart</a>, and <a href="https://findsportsusa.com/tools/softball-bat-size-chart/" target="_blank" rel="noopener">DeMarini / Easton fastpitch charts via FindSportsUSA</a> (checked Dec 8, 2026).</p>
        <p><a href="bat-sizing.html">Full bat sizing guide &rarr;</a> &middot; <a href="best-bat.html">Best fastpitch bats &rarr;</a> &middot; <a href="best-bat-11u.html">Best bat for 11U &rarr;</a> &middot; <a href="sanctions.html">Sanctioning guide &rarr;</a></p>
      </section>
      <script>
      /* Fastpitch bat size calculator — tables match bat-sizing.html */
      (function () {
        var btn = document.getElementById('calcbtn');
        if (!btn) return;
        function lengthByHeight(ft, inch) {
          var total = ft * 12 + inch;
          if (total <= 41) return 26;
          if (total <= 44) return 27;
          if (total <= 48) return 28;
          if (total <= 52) return 29;
          if (total <= 56) return 30;
          if (total <= 60) return 31;
          if (total <= 64) return 32;
          return 32;
        }
        function ageRow(age) {
          if (age <= 7)  return { len: '24&Prime;&ndash;28&Prime;', drop: '&minus;13 to &minus;11', stamp: 'USA Softball', guide: 'best-bat.html', gname: 'Best fastpitch bats' };
          if (age <= 9)  return { len: '26&Prime;&ndash;28&Prime;', drop: '&minus;12 to &minus;10', stamp: 'USA Softball / USSSA fastpitch', guide: 'best-bat.html', gname: 'Best fastpitch bats' };
          if (age === 10) return { len: '28&Prime;&ndash;29&Prime;', drop: '&minus;11 to &minus;12', stamp: 'USA Softball / USSSA fastpitch', guide: 'best-bat.html', gname: 'Best fastpitch bats' };
          if (age === 11) return { len: '29&Prime;&ndash;31&Prime;', drop: '&minus;11 to &minus;10', stamp: 'USA Softball / USSSA fastpitch', guide: 'best-bat-11u.html', gname: 'Best bat for 11U' };
          if (age === 12) return { len: '29&Prime;&ndash;31&Prime;', drop: '&minus;10 to &minus;11', stamp: 'USA Softball / USSSA fastpitch', guide: 'best-bat.html', gname: 'Best fastpitch bats' };
          if (age <= 14) return { len: '30&Prime;&ndash;32&Prime;', drop: '&minus;9 to &minus;10', stamp: 'USA Softball / USSSA fastpitch', guide: 'best-bat.html', gname: 'Best fastpitch bats' };
          if (age <= 16) return { len: '32&Prime;&ndash;33&Prime;', drop: '&minus;10 to &minus;8', stamp: 'USA Softball / USSSA fastpitch', guide: 'best-bat.html', gname: 'Best fastpitch bats' };
          return { len: '33&Prime;&ndash;34&Prime;', drop: '&minus;10 to &minus;8', stamp: 'USA Softball / USSSA fastpitch', guide: 'best-bat.html', gname: 'Best fastpitch bats' };
        }
        btn.addEventListener('click', function () {
          var age = parseInt(document.getElementById('age').value, 10);
          var ft = parseInt(document.getElementById('hft').value, 10);
          var inch = parseInt(document.getElementById('hin').value, 10);
          var league = document.getElementById('league').value;
          var len = lengthByHeight(ft, inch);
          var row = ageRow(age);
          var stamp = row.stamp;
          if (league === 'rec' && age <= 12) stamp = 'USA Softball (Little League: BPF 1.20)';
          if (league === 'travel') stamp = 'USA Softball or USSSA fastpitch (1.20 BPF)';
          if (league === 'school' || age >= 15) stamp = 'USA Softball / USSSA fastpitch &mdash; high school plays &minus;10 to &minus;8';
          if (league === 'unsure') stamp = 'Buy a bat carrying BOTH the USA Softball and USSSA marks';
          var tallNote = '';
          if (ft * 12 + inch >= 65) tallNote = ' At 5&prime;5&Prime; and over, try a 33&Prime; too &mdash; if the hold test passes at 33&Prime;, take the longer bat.';
          var box = document.getElementById('result');
          box.style.display = 'block';
          box.innerHTML = '<h3 style="margin:0 0 8px;">Your player&rsquo;s bat size</h3>'
            + '<p style="font-size:1.15rem;"><strong>' + len + '&Prime; long</strong> &middot; drop <strong>' + row.drop + '</strong> &middot; <strong>' + stamp + '</strong> stamp</p>'
            + '<p>Height says ' + len + '&Prime;; age ' + age + ' usually swings ' + row.len + '. If those two disagree by more than an inch, trust height &mdash; and when in doubt, go shorter and lighter.' + tallNote + '</p>'
            + '<p>Before you buy, do the <strong>hold test</strong>: bottom hand only, arm straight out &mdash; if the barrel dips before 30 seconds, it&rsquo;s too heavy.</p>'
            + '<p><a href="' + row.guide + '">' + row.gname + ' &rarr;</a> &middot; <a href="bat-sizing.html">Full sizing guide &rarr;</a></p>';
          box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        });
      })();
      </script>"""

def _fee_number(fee):
    # First dollar amount in a fee string, or 0 for "No entry fee",
    # or None when no fee is published. Ranges and multi-division fees
    # use the first (lowest) amount.
    import re as _re
    if fee.startswith("No entry fee"):
        return 0
    m = _re.search(r"\$([\d,]+)", fee)
    return int(m.group(1).replace(",", "")) if m else None

def tournament_cost_calculator_body():
    # Tournament weekend cost calculator — softball's own tool page
    # (Dec 8, 2026): entry fees come straight from TOURNAMENTS and
    # ADULT_TOURNAMENTS, so the dropdown can never drift from the
    # calendars. Hotel rate, miles, and food are the family's own
    # numbers; driving defaults to the IRS 2026 standard rate (72.5c).
    import html as _html
    def options(events, label):
        out = ['<optgroup label="%s">' % label]
        for e in events:
            n = _fee_number(e["fee"])
            val = "" if n is None else str(n)
            out.append('<option value="%s">%s &mdash; %s (%s)</option>'
                       % (val, _html.escape(e["name"]), _html.escape(e["dates"]), _html.escape(e["city"])))
        out.append('</optgroup>')
        return "\n            ".join(out)
    opts = (options(TOURNAMENTS, "Youth fastpitch \u2014 2027") + "\n            "
            + options(ADULT_TOURNAMENTS, "Adult slowpitch \u2014 2027"))
    first_fee = _fee_number(TOURNAMENTS[0]["fee"])
    body = """<section class="page active" data-page="tournaments">
        <div class="crumb">Tool &middot; Planning</div>
        <h1 class="pagetitle">Tournament Weekend Cost Calculator: What Does a Softball Weekend Really Cost?</h1>
        <p class="lede">Entry fee, hotel, driving, and food &mdash; the four numbers that decide a tournament weekend. Pick the tournament and the calculator fills in its real entry fee from our lists; the rest is your trip. Same fees as the <a href="tournament-calendar.html">fastpitch calendar</a> and <a href="slowpitch-calendar.html">slowpitch calendar</a> &mdash; this pulls from the same verified lists, so it can never drift from them.</p>
        <div style="height:16px"></div>
        <h2>Add up your weekend</h2>
        <form id="calc" onsubmit="return false;" style="background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px;margin-bottom:18px;">
          <p style="margin-bottom:12px;"><label for="tourney" style="font-weight:800;">Tournament</label><br />
          <select id="tourney" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;min-width:220px;max-width:100%;">
            __OPTIONS__
            <option value="">A different tournament &mdash; I&rsquo;ll enter the fee myself</option>
          </select><br /><span id="feehint" style="font-size:0.9rem;"></span></p>
          <p style="margin-bottom:12px;"><label for="fee" style="font-weight:800;">Entry fee ($)</label><br />
          <input id="fee" type="number" min="0" step="1" value="__FIRST_FEE__" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;width:140px;" /></p>
          <p style="margin-bottom:12px;"><label for="nights" style="font-weight:800;">Nights away</label><br />
          <input id="nights" type="number" min="0" step="1" value="2" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;width:100px;" /></p>
          <p style="margin-bottom:12px;"><label for="rooms" style="font-weight:800;">Hotel rooms</label><br />
          <input id="rooms" type="number" min="1" step="1" value="1" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;width:100px;" /></p>
          <p style="margin-bottom:12px;"><label for="rate" style="font-weight:800;">Nightly hotel rate ($)</label><br />
          <input id="rate" type="number" min="0" step="1" value="150" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;width:140px;" />
          <br /><span style="font-size:0.9rem;">Change it to the rate you booked &mdash; starting rates for all 27 hotels are on our <a href="hotels.html">hotels page</a>.</span></p>
          <p style="margin-bottom:12px;"><label for="miles" style="font-weight:800;">Round-trip miles</label><br />
          <input id="miles" type="number" min="0" step="1" placeholder="e.g. 180" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;width:140px;" /></p>
          <p style="margin-bottom:12px;"><label for="permile" style="font-weight:800;">Driving rate ($ per mile)</label><br />
          <input id="permile" type="number" min="0" step="0.005" value="0.725" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;width:100px;" />
          <br /><span style="font-size:0.9rem;">Defaults to the IRS 2026 standard rate of 72.5&cent;/mile &mdash; change it if your car costs more or less.</span></p>
          <p style="margin-bottom:14px;"><label for="food" style="font-weight:800;">Food per day ($)</label><br />
          <input id="food" type="number" min="0" step="1" value="60" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;width:140px;" />
          <br /><span style="font-size:0.9rem;">Counted for nights + 1 days &mdash; the travel day home still needs lunch.</span></p>
          <button type="button" id="calcbtn" style="background:var(--navy);color:#f3efe3;border:0;border-radius:999px;padding:10px 22px;font-weight:800;cursor:pointer;">Add up my weekend</button>
        </form>
        <div id="result" style="display:none;background:var(--surface);border:2px solid var(--navy);border-radius:12px;padding:18px;margin-bottom:18px;"></div>
        <h2>Where the numbers come from</h2>
        <p><strong>Entry fee</strong> is the tournament&rsquo;s own published fee, from the same verified lists behind our <a href="tournaments.html">tournaments page</a> and both calendars. Where a fee is listed as a range, the calculator uses the low end; where fees differ by age group, it uses the lowest division&rsquo;s fee; where no fee is published, the field stays blank for you to fill in from the registration page. <strong>Hotel rate</strong> is yours &mdash; we don&rsquo;t guess your booking. <strong>Driving</strong> defaults to the IRS 2026 standard mileage rate of 72.5&cent; per mile (IRS Notice 2026-10); the 2027 rate posts in December, so treat it as an estimate until then. <strong>Food</strong> is your daily number, counted for every day of the trip including the travel day home.</p>
        <h2>What it doesn&rsquo;t count</h2>
        <p>Gate fees at the park, team fees, gear, and the concession stand &mdash; the four things that always cost more than you planned. If you&rsquo;re driving an RV instead of booking rooms, the <a href="article-rv-tournament-weekend.html">RV guide</a> walks through that weekend instead, and the <a href="packing-list.html">packing list</a> covers what to bring either way.</p>
        <p class="note">Fees verified on host and organizer pages November 30, 2026, except the Little League Central Regional, verified against Little League&rsquo;s own announcement December 7, 2026; fees and dates change &mdash; confirm on the registration link before you enter.</p>
        <p><a href="tournament-calendar.html">Fastpitch calendar &rarr;</a> &middot; <a href="slowpitch-calendar.html">Slowpitch calendar &rarr;</a> &middot; <a href="hotels.html">Hotels near the fields &rarr;</a> &middot; <a href="packing-list.html">Packing list &rarr;</a></p>
      </section>
      <script>
      /* Tournament weekend cost calculator — fees from TOURNAMENTS + ADULT_TOURNAMENTS */
      (function () {
        var btn = document.getElementById('calcbtn');
        if (!btn) return;
        var sel = document.getElementById('tourney');
        var feeEl = document.getElementById('fee');
        var hint = document.getElementById('feehint');
        function syncFee() {
          var v = sel.value;
          if (v === '') { feeEl.value = ''; hint.textContent = 'Fee not published for this event — check the registration page and enter it here.'; }
          else { feeEl.value = v; hint.textContent = ''; }
        }
        sel.addEventListener('change', syncFee);
        function num(id) { var v = parseFloat(document.getElementById(id).value); return isNaN(v) ? 0 : v; }
        function money(n) { return '$' + Math.round(n).toLocaleString('en-US'); }
        btn.addEventListener('click', function () {
          var fee = num('fee');
          var nights = Math.max(0, num('nights'));
          var rooms = Math.max(1, num('rooms'));
          var rate = num('rate');
          var miles = num('miles');
          var permile = num('permile');
          var food = num('food');
          var days = nights + 1;
          var hotel = nights * rooms * rate;
          var drive = miles * permile;
          var meals = food * days;
          var total = fee + hotel + drive + meals;
          var box = document.getElementById('result');
          box.style.display = 'block';
          box.innerHTML = '<h3 style="margin:0 0 8px;">Your tournament weekend: ' + money(total) + '</h3>'
            + '<p>Entry fee ' + money(fee) + ' &middot; Hotel ' + money(hotel) + ' (' + nights + ' nights &times; ' + rooms + ' room' + (rooms > 1 ? 's' : '') + ' &times; ' + money(rate) + '/night) &middot; Driving ' + money(drive) + ' (' + miles + ' miles &times; $' + permile.toFixed(3) + '/mile) &middot; Food ' + money(meals) + ' ($' + food + ' a day &times; ' + days + ' days)</p>'
            + (rate === 0 ? '<p><strong>Add your hotel rate</strong> &mdash; the total above counts $0 for the hotel. Starting rates for all 27 hotels are on our <a href="hotels.html">hotels page</a>.</p>' : '')
            + '<p>Not in this total: gate fees at the park, team fees, and gear. <a href="packing-list.html">Packing list &rarr;</a> &middot; <a href="tournament-calendar.html">Fastpitch calendar &rarr;</a> &middot; <a href="slowpitch-calendar.html">Slowpitch calendar &rarr;</a></p>';
          box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        });
      })();
      </script>"""
    return body.replace("__OPTIONS__", opts).replace("__FIRST_FEE__", str(first_fee))

def league_age_calculator_body():
    # Supervisor-approved competitive move (Dec 8, 2026): a parent enters a
    # birthdate and gets the 2027 league age + division. Rules verified Dec 8,
    # 2026 from the organizations' own pages: USSSA fastpitch and USA Softball
    # BOTH use the player's age on August 31, 2026 for the 2027 season
    # (USA Softball changed from Dec 31 to Sept 1 for 2027). Little League
    # Softball still uses Dec 31, 2026 — noted on the page, not calculated.
    return """<section class="page active" data-page="league-age-calculator">
        <div class="crumb">Tool &middot; Parents</div>
        <h1 class="pagetitle">League Age Calculator: What Division Is My Daughter in 2027?</h1>
        <p class="lede">One birthdate, one answer. Put in her date of birth and the calculator gives you her league age and her division for the 2027 season &mdash; the same answer under USSSA fastpitch and USA Softball, because both now use her age on <strong>August 31, 2026</strong>.</p>
        <div style="height:16px"></div>
        <h2>Find her division</h2>
        <form id="calc" onsubmit="return false;" style="background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px;margin-bottom:18px;">
          <p style="margin-bottom:14px;"><label for="dob" style="font-weight:800;">Player&rsquo;s date of birth</label><br />
          <input type="date" id="dob" style="font:inherit;padding:8px 10px;border-radius:8px;border:1px solid var(--line);background:#fff;min-width:220px;" /></p>
          <button type="button" id="calcbtn" style="background:var(--navy);color:#f3efe3;border:0;border-radius:999px;padding:10px 22px;font-weight:800;cursor:pointer;">What division is she?</button>
        </form>
        <div id="result" style="display:none;background:var(--surface);border:2px solid var(--navy);border-radius:12px;padding:18px;margin-bottom:18px;"></div>
        <h2>The rule, plainly</h2>
        <p>For the 2027 season, <strong>USSSA fastpitch and USA Softball use the same date: her age on August 31, 2026.</strong> That age is her league age for the whole season, fall 2026 through summer 2027, even if she has a birthday in June. The season runs September 1, 2026 to August 31, 2027. Players may play up an age division, never down.</p>
        <p>USA Softball changed the rule for 2027: the cutoff used to be December 31, and it is now September 1 &mdash; which is why older charts still say December 31 and are wrong for this season. A few programs are letting 11U&ndash;18U players use either cutoff for this one transition season, so if your daughter&rsquo;s birthday falls between September 1 and December 31, ask your league which one it follows before you register.</p>
        <p><strong>Don&rsquo;t mix this up with Little League Softball.</strong> Little League still uses her age on December 31, 2026 for the 2027 season &mdash; a different date, and a girl with a fall birthday can be a different age in Little League than she is in USSSA or USA Softball. This calculator is for USSSA and USA Softball travel ball.</p>
        <h2>2027 divisions by birthdate</h2>
        <table class="costs">
          <thead><tr><th>Division</th><th>League age</th><th>Born between</th></tr></thead>
          <tbody>
            <tr><td>18U</td><td class="amt">17&ndash;18</td><td class="amt">Sept 1, 2007 &ndash; Aug 31, 2009</td></tr>
            <tr><td>16U</td><td class="amt">15&ndash;16</td><td class="amt">Sept 1, 2009 &ndash; Aug 31, 2011</td></tr>
            <tr><td>14U</td><td class="amt">13&ndash;14</td><td class="amt">Sept 1, 2011 &ndash; Aug 31, 2013</td></tr>
            <tr><td>12U</td><td class="amt">11&ndash;12</td><td class="amt">Sept 1, 2013 &ndash; Aug 31, 2015</td></tr>
            <tr><td>10U</td><td class="amt">9&ndash;10</td><td class="amt">Sept 1, 2015 &ndash; Aug 31, 2017</td></tr>
            <tr><td>8U</td><td class="amt">8 and under</td><td class="amt">Sept 1, 2017 and later</td></tr>
          </tbody>
        </table>
        <p>USSSA also offers single-year divisions (9U, 11U, 13U, 15U, 17U) at some events &mdash; same league age, just a narrower bracket. And USSSA runs a 6U division for the youngest players.</p>
        <h2>One day can change the division</h2>
        <p>A girl born <strong>August 31, 2013</strong> is 13 on August 31, 2026, so she plays <strong>14U</strong>. A girl born one day later, <strong>September 1, 2013</strong>, is still 12 on August 31, 2026, so she plays <strong>12U</strong>. Same school grade, often the same classroom &mdash; different division. That is why the exact birthdate matters, and why guessing from the birth year alone gets it wrong.</p>
        <p class="note">Rules checked Dec 8, 2026: <a href="https://orfastpitch.usssa.com/2027-season-age-chart/" target="_blank" rel="noopener">USSSA 2027 season age eligibility</a> (cutoff Sept 1, 2026; age on August 31 decides) and the <a href="https://www.usssa.com/fastpitch/ageCalculator" target="_blank" rel="noopener">USSSA age calculator</a>; <a href="https://drive.google.com/file/d/1hSygnHBP3uePvYSbxoCa9HNGmNCETu6d/view" target="_blank" rel="noopener">USA Softball 2027 age chart</a> (Sept 1, 2026 &ndash; Aug 31, 2027) and <a href="http://moundsview.softballsystems.com/page/show/6071798-2027-registration" target="_blank" rel="noopener">Minnesota Softball (USA Softball affiliate) on the cutoff change from December 31 to September 1</a>. Cutoffs change between seasons &mdash; always confirm with your league before you register.</p>
        <p><a href="tournaments-10u.html">10U tournaments &rarr;</a> &middot; <a href="tournaments-12u.html">12U tournaments &rarr;</a> &middot; <a href="tournaments-14u.html">14U tournaments &rarr;</a> &middot; <a href="tournaments.html">All tournaments &rarr;</a> &middot; <a href="tryouts.html">Tryouts &rarr;</a> &middot; <a href="sanctions.html">Sanctioning guide &rarr;</a></p>
      </section>
      <script>
      /* League age calculator — USSSA + USA Softball, 2027 season.
         League age = age on August 31, 2026. Division is the even-U cap. */
      (function () {
        var btn = document.getElementById('calcbtn');
        if (!btn) return;
        function leagueAge(dob) {
          var cutoff = new Date(2026, 7, 31);
          var age = cutoff.getFullYear() - dob.getFullYear();
          var m = cutoff.getMonth() - dob.getMonth();
          if (m < 0 || (m === 0 && cutoff.getDate() < dob.getDate())) age--;
          return age;
        }
        function divisionFor(age) {
          if (age >= 19) return null;
          if (age >= 17) return { div: '18U', link: 'tournaments.html', lname: 'All Indiana tournaments' };
          if (age >= 15) return { div: '16U', link: 'tournaments.html', lname: 'All Indiana tournaments' };
          if (age >= 13) return { div: '14U', link: 'tournaments-14u.html', lname: '14U tournaments' };
          if (age >= 11) return { div: '12U', link: 'tournaments-12u.html', lname: '12U tournaments' };
          if (age >= 9) return { div: '10U', link: 'tournaments-10u.html', lname: '10U tournaments' };
          return { div: '8U', link: 'rec-leagues.html', lname: 'Rec leagues near you' };
        }
        btn.addEventListener('click', function () {
          var v = document.getElementById('dob').value;
          var box = document.getElementById('result');
          box.style.display = 'block';
          if (!v) {
            box.innerHTML = '<h3 style="margin:0 0 8px;">Enter her birthdate first</h3><p>Pick the date from the calendar above, then press the button &mdash; the answer needs the exact day, not just the year.</p>';
            box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            return;
          }
          var dob = new Date(v + 'T12:00:00');
          if (isNaN(dob.getTime())) {
            box.innerHTML = '<h3 style="margin:0 0 8px;">That date didn&rsquo;t come through</h3><p>Try picking it from the calendar again.</p>';
            box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            return;
          }
          var cutoff = new Date(2026, 7, 31);
          if (dob > cutoff) {
            box.innerHTML = '<h3 style="margin:0 0 8px;">Not yet in a 2027 division</h3><p>She was born after August 31, 2026, so she has no league age for the 2027 season yet &mdash; check back next season, or ask your local league about its youngest (6U) teams.</p>';
            box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            return;
          }
          var age = leagueAge(dob);
          var d = divisionFor(age);
          if (!d) {
            box.innerHTML = '<h3 style="margin:0 0 8px;">She has aged out of youth divisions</h3><p>Her league age for 2027 is ' + age + ' &mdash; 18U tops out at players who are 18 on August 31, 2026. High school ball and <a href="tournaments-adult.html">adult slowpitch</a> are the next step.</p>';
            box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
            return;
          }
          var note = '';
          if (age <= 8) note = ' USSSA also runs a 6U division for the youngest players &mdash; ask your league.';
          if (dob.getMonth() === 8 && dob.getDate() === 1) note = ' A September 1 birthday puts her on the young side of her division &mdash; she is one of the youngest in ' + d.div + '.';
          if (dob.getMonth() === 7 && dob.getDate() === 31) note = ' An August 31 birthday puts her on the old side of her division &mdash; she is one of the oldest in ' + d.div + '.';
          box.innerHTML = '<h3 style="margin:0 0 8px;">She plays ' + d.div + ' in 2027</h3>'
            + '<p style="font-size:1.15rem;">League age <strong>' + age + '</strong> (her age on August 31, 2026) &middot; Division <strong>' + d.div + '</strong></p>'
            + '<p>The same answer under USSSA fastpitch and USA Softball &mdash; both use August 31, 2026 for the 2027 season. She can play up a division, never down.' + note + '</p>'
            + '<p><a href="' + d.link + '">' + d.lname + ' &rarr;</a> &middot; <a href="tryouts.html">Tryouts &rarr;</a> &middot; <a href="bat-size-calculator.html">Bat size calculator &rarr;</a></p>';
          box.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
        });
      })();
      </script>"""

def bat_sizing_body():
    return """<section class="page active" data-page="bat-sizing">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Fastpitch Bat Sizing Guide</h1>
        <p class="lede">Length by age and height, drop weight by age and strength, and how softball sizing differs from baseball. Get length from height first, then drop from age and strength &mdash; and when between two lengths, go shorter.</p>
        <p class="note" style="margin-top:10px;">Short on time? The <a href="bat-size-calculator.html">fastpitch bat size calculator</a> does the looking-up for you &mdash; age, height, and league in, length, drop, and stamp out.</p>
        <div style="height:16px"></div>
        <div class="agegrid">
          <div class="agecard"><span class="age">8U</span><span class="level">Ages 7&ndash;8</span><dl><div><dt>Length</dt><dd>26&ndash;28&Prime;</dd></div><div><dt>Drop</dt><dd>-11 to -13</dd></div></dl><p class="tip">Coach pitch and first kid pitch. Keep it light so she can swing fast and learn good mechanics.</p></div>
          <div class="agecard"><span class="age">10U</span><span class="level">Ages 9&ndash;10</span><dl><div><dt>Length</dt><dd>28&ndash;29&Prime;</dd></div><div><dt>Drop</dt><dd>-11 to -12</dd></div></dl><p class="tip">First real kid-pitch division, 35-foot distance, 11-inch ball. Taller, stronger 10-year-olds sometimes handle a 30&Prime;, but start with her height &mdash; when between lengths, go shorter.</p></div>
          <div class="agecard"><span class="age">12U</span><span class="level">Ages 11&ndash;12</span><dl><div><dt>Length</dt><dd>29&ndash;31&Prime;</dd></div><div><dt>Drop</dt><dd>-10 to -11</dd></div></dl><p class="tip">Most play 30&Prime; at -11; stronger 12-year-olds move to -10. 40-foot pitching distance, 12-inch ball.</p></div>
          <div class="agecard"><span class="age">14U</span><span class="level">Ages 13&ndash;14</span><dl><div><dt>Length</dt><dd>30&ndash;32&Prime;</dd></div><div><dt>Drop</dt><dd>-9 to -10</dd></div></dl><p class="tip">The transition years, 43-foot distance. Most stay -10 (smaller hitters -11); -9 is for strong 14-year-olds who keep their bat speed.</p></div>
        </div>
        <section class="block">
          <h2>Buying for an 11U player?</h2>
          <p class="sub">11U is the transition year: most players move from drop -11 to drop -10 during the season, and the right bat depends on whether she is ready for the heavier drop yet. Our <a href="best-bat-11u.html">best bat for 11U</a> guide has the six picks by drop &mdash; 29&Prime;&ndash;31&Prime;, -11 and -10 &mdash; and when to make the jump.</p>
        </section>
        <section class="block">
          <h2>Length and drop at a glance</h2>
          <table class="costs"><thead><tr><th>Age / division</th><th>Typical height</th><th>Bat length</th><th>Drop</th></tr></thead><tbody>
          <tr><td>5&ndash;7 (coach pitch)</td><td>3&prime;5&Prime;&ndash;4&prime;4&Prime;</td><td>24&Prime;&ndash;28&Prime;</td><td class="amt">-13 to -11</td></tr>
          <tr><td>8&ndash;9 (8U)</td><td>4&prime;0&Prime;&ndash;4&prime;9&Prime;</td><td>27&Prime;&ndash;30&Prime;</td><td class="amt">-12 to -10</td></tr>
          <tr><td>10&ndash;12 (10U/12U)</td><td>4&prime;6&Prime;&ndash;5&prime;3&Prime;</td><td>28&Prime;&ndash;31&Prime;</td><td class="amt">-12 to -9</td></tr>
          <tr><td>13&ndash;14 (14U)</td><td>5&prime;0&Prime;&ndash;5&prime;8&Prime;+</td><td>30&Prime;&ndash;33&Prime;</td><td class="amt">-11 to -9</td></tr>
          <tr><td>15+ (high school)</td><td>5&prime;2&Prime;&ndash;5&prime;10&Prime;+</td><td>32&Prime;&ndash;34&Prime;</td><td class="amt">-10 to -8</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Drop = length in inches minus weight in ounces (a 30&Prime; bat at 19 oz is a -11). Bigger number = lighter bat. Age bands re-checked December 31, 2026 against the DeMarini and Louisville Slugger fastpitch sizing charts (8&ndash;9: 26&ndash;28&Prime;; 10: 28&ndash;29&Prime;; 11&ndash;12: 30&ndash;31&Prime;; 13&ndash;14: 31&ndash;32&Prime;; drop -12 ages 8&ndash;12, -11 ages 8&ndash;13, -10 from 12, -9 from 14) &mdash; height still beats age when the two disagree.</p>
        </section>
        <section class="block">
          <h2>Two quick fit checks</h2>
          <p class="sub"><strong>Hip test:</strong> rest the bat on the ground, barrel down, alongside her leg. The knob should land between the top of the hip bone and the middle of the thigh. If it climbs toward her belt, the bat is too long. <strong>Reach test:</strong> hold the knob against the middle of her chest and point the barrel straight out to the side. If she can stretch out and just grab the end cap, the length works.</p>
        </section>
        <section class="block">
          <h2>How softball sizing differs from baseball</h2>
          <p class="sub">Drops run lighter, for longer. A 14-year-old baseball player might swing a -5; a 14-year-old fastpitch player is often still in a -10. Fastpitch swings are faster and more rotational, and the pitch comes in on a rise-and-drop plane that rewards bat speed over mass. Softballs are 11&Prime; (10U) and 12&Prime; (12U+) against baseball&rsquo;s 9&Prime; &mdash; the bat is built to drive a larger, heavier ball, which is part of why the lighter drop works. And the stamps are separate: a baseball bat is not legal in softball and a softball bat is not legal in baseball. Fastpitch bats carry USA Softball (formerly ASA), USSSA fastpitch, NSA, or ISA stamps; baseball uses USA Baseball, USSSA 1.15 BPF, and BBCOR. Always match the stamp to the league rulebook &mdash; many travel players own more than one bat for different sanctions. Same barrel diameter (2 1/4&Prime;) as youth baseball; the difference is weight distribution and certification, not barrel size. And don&rsquo;t buy to &ldquo;grow into&rdquo; &mdash; the biggest parent mistake is sizing up early. A bat that&rsquo;s too much right now slows the swing and teaches bad habits. Buy for the hitter today and re-check every season.</p>
        </section>
      </section>"""

# --- glove sizing guide -------------------------------------------------------
# Sources (checked Dec 2, 2026): Rawlings glove sizing chart (manufacturer
# PDF) for youth/adult fastpitch bands by position; Wilson fastpitch chart
# (ages 8-11: 11-12" infield, 11.5-12" outfield/pitcher; 12+: 11.5-12"
# infield, 12-12.5" pitcher, 12-13" outfield) as documented at SizeMaven;
# Mavtrax softball glove size chart (updated Nov 27, 2026) for age bands and
# the USSSA 14-inch rule; Rawlings break-in method via The Mommy Team.
# Prices below were re-checked Dec 10, 2026 on the linked retailer pages
# (Dick's, SPC Sports). Amazon-only picks are NOT repriced here — see the
# best-glove page; non-Amazon prices re-checked Dec 10, 2026 (Liberty
# Advanced back in stock at Dick's).
_GLOVE_SIZING_PICKS = [
    dict(name="Rawlings Liberty Advanced 12\"",
         tag="Best overall",
         best="Travel and high school infielders; the most popular fastpitch glove. 12U/14U in 12\".",
         sizes="11.75\"–13.25\" (12\" shown)",
         bullets=["Full-grain leather with Poron XRD palm padding, built for female athletes&rsquo; hands",
                  "70% factory break-in &mdash; game-ready in days, not weeks"],
         keep="At $229.99 it is real money for a glove she will outgrow &mdash; buy the size she needs now, not next year.",
         bottom="The default fastpitch glove &mdash; if you only buy one, buy this.",
         btn_url="https://www.dickssportinggoods.com/p/rawlings-12-liberty-advanced-color-sync-series-fastpitch-glove-26rawwbase0m3lhqjxbb0/26rawwbase0m3lhqjxbb0?color=White/Berry/Gold",
         btn_label="Check Price at Dick&rsquo;s",
         btn_price="$229.99",
         pricenote="Price checked Dec 10, 2026. In stock at Dick&rsquo;s &mdash; also on <a href=\"https://www.amazon.com/dp/B0DP7GKWKL?tag=hoosierdiamon-20\" target=\"_blank\" rel=\"noopener sponsored\">Amazon &rarr;</a>"),
    dict(name="Wilson A1000 IF12 12\"",
         tag="Best value leather",
         best="High school infielders and utility players; JV moving up to varsity. 12U/14U in 12\".",
         sizes="12\" (infield)",
         bullets=["Full-grain leather made in Wilson&rsquo;s A2000 factory, at roughly half the A2000&rsquo;s price",
                 "Mavtrax&rsquo;s #1 overall high school glove &mdash; a 12-inch infield pattern that covers second, third, and utility"],
         keep="Needs a real break-in, and the white in the colorway means it is a fielder&rsquo;s glove, not a pitcher&rsquo;s.",
         bottom="Most of the A2000&rsquo;s glove for about half the money.",
         btn_url="https://spcsports.com/collections/wilson-baseball-fastpitch-softball-gloves/products/2025-wilson-a1000-12-if12-fastpitch-softball-glove-wbw10259112",
         btn_label="Check Price at SPC Sports",
         btn_price="$139.87",
         pricenote="2025 model, $199.95 list. Price checked Dec 10, 2026 at SPC Sports."),
    dict(name="Rawlings Heart of the Hide R2G 12.5\"",
         tag="Best pro leather",
         best="Varsity players who want pro-grade leather that holds its shape for years. 14U and high school in 12.5\".",
         sizes="11.75\"–12.75\" (12.5\" shown)",
         bullets=["Full-grain steerhide with Poron XRD padding &mdash; the leather that molds to her hand and holds its shape for years",
                  "R2G (Ready-2-Go) break-in gets it game-ready faster than the classic Heart of the Hide"],
         keep="Still stiff at first &mdash; plan an off-season break-in &mdash; and $329.99 is the top of this page.",
         bottom="The glove that lasts through graduation.",
         btn_url="https://www.dickssportinggoods.com/p/rawlings-12-5-heart-of-the-hide-r2g-fastpitch-glove-26rawwbasefogye1cbtta/26rawwbasefogye1cbtta",
         btn_label="Check Price at Dick&rsquo;s",
         btn_price="$329.99",
         pricenote="Price checked Dec 10, 2026. Also on <a href=\"https://www.amazon.com/dp/B0FKB2ZBQT?tag=hoosierdiamon-20\" target=\"_blank\" rel=\"noopener sponsored\">Amazon &rarr;</a>"),
]

def glove_sizing_body():
    cards = ""
    rows = ""
    for g in _GLOVE_SIZING_PICKS:
        rows += f"""            <tr><td>{g["tag"]}</td><td>{g["name"]}</td><td><a href="{g["btn_url"]}" target="_blank" rel="noopener sponsored">{g["btn_price"]}</a></td></tr>
"""
        bullets = "".join(f"            <li>{x}</li>\n" for x in g["bullets"])
        cards += f"""<article class="card pick">
          <div><span class="tag red">{g["tag"]}</span></div>
          <h3>{g["name"]}</h3>
          <p class="meta">Best for: {g["best"]}</p>
          <p class="note">Sizes: {g["sizes"]}</p>
          <ul class="why">
{bullets}          </ul>
          <p class="keep"><strong>Keep in mind:</strong> {g["keep"]}</p>
          <p class="bottomline"><strong>Bottom line:</strong> {g["bottom"]}</p>
          <a class="buybtn" href="{g["btn_url"]}" target="_blank" rel="noopener sponsored">{g["btn_label"]} &mdash; <span class="pr">{g["btn_price"]}</span></a>
          <p class="pricenote">{g["pricenote"]}</p>
        </article>
"""
    return f"""<section class="page active" data-page="glove-sizing">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Fastpitch Glove Sizing Guide</h1>
        <p class="lede">Size by age first, then by position &mdash; and when between two sizes, go smaller. A glove she can close beats a glove she has to fight. Sizes below come from Rawlings&rsquo; and Wilson&rsquo;s published fastpitch charts, not from a guess.</p>
        <p style="font-size:.9rem; margin-bottom:12px;">Prices checked Dec 10, 2026. Links earn us a small commission at no extra cost to you &mdash; see our <a href="disclosure.html">Affiliate Disclosure</a>.</p>
        {next_strip([("best-glove.html", "Best fastpitch gloves", "Six picks matched to these sizes, with prices checked."), ("bat-sizing.html", "Bat sizing guide", "Length and drop weight by age, height, and division."), ("first-season.html", "First season guide", "Rec vs travel, gear, and costs for a new fastpitch family.")], label="Your next step", primary="best-glove.html")}
        <div class="agegrid">
          <div class="agecard"><span class="age">8U</span><span class="level">Ages 7&ndash;8</span><dl><div><dt>Glove</dt><dd>10.5&ndash;11.5&Prime;</dd></div><div><dt>Ball</dt><dd>11&Prime;</dd></div></dl><p class="tip">Coach pitch and first kid pitch. Light and easy to close matters more than leather &mdash; most play an 11&Prime; glove.</p></div>
          <div class="agecard"><span class="age">10U</span><span class="level">Ages 9&ndash;10</span><dl><div><dt>Glove</dt><dd>11&ndash;12&Prime;</dd></div><div><dt>Ball</dt><dd>11&Prime;</dd></div></dl><p class="tip">11.5&Prime; fits most hands. First real kid-pitch division, 35-foot distance. Positions still rotate, so one all-purpose glove does it.</p></div>
          <div class="agecard"><span class="age">12U</span><span class="level">Ages 11&ndash;12</span><dl><div><dt>Glove</dt><dd>11.5&ndash;12.5&Prime;</dd></div><div><dt>Ball</dt><dd>12&Prime;</dd></div></dl><p class="tip">Most play 12&Prime;. 40-foot pitching distance, 12-inch ball. Adult patterns start to fit here.</p></div>
          <div class="agecard"><span class="age">14U</span><span class="level">Ages 13&ndash;14</span><dl><div><dt>Glove</dt><dd>11.75&ndash;13&Prime;</dd></div><div><dt>Ball</dt><dd>12&Prime;</dd></div></dl><p class="tip">The transition years. 43-foot distance. From here on, position decides the size &mdash; see the chart below.</p></div>
          <div class="agecard"><span class="age">HS</span><span class="level">Ages 15+</span><dl><div><dt>Glove</dt><dd>11.5&ndash;13&Prime;</dd></div><div><dt>Ball</dt><dd>12&Prime;</dd></div></dl><p class="tip">Sized by position, not age. Middle infield stays near 11.5&ndash;12&Prime;; outfield stretches to 12.5&ndash;13&Prime;.</p></div>
        </div>
        <section class="block">
          <h2>Size by age at a glance</h2>
          <table class="costs"><thead><tr><th>Age / division</th><th>Glove size</th><th>Typical pick</th></tr></thead><tbody>
          <tr><td>7&ndash;8 (8U)</td><td>10.5&ndash;11.5&Prime;</td><td class="amt">11&Prime; youth glove</td></tr>
          <tr><td>9&ndash;10 (10U)</td><td>11&ndash;12&Prime;</td><td class="amt">11.5&Prime; youth glove</td></tr>
          <tr><td>11&ndash;12 (12U)</td><td>11.5&ndash;12.5&Prime;</td><td class="amt">12&Prime; adult pattern</td></tr>
          <tr><td>13&ndash;14 (14U)</td><td>11.75&ndash;13&Prime;</td><td class="amt">By position (below)</td></tr>
          <tr><td>15+ (high school)</td><td>11.5&ndash;13&Prime;</td><td class="amt">By position (below)</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Age bands from Rawlings&rsquo; and Wilson&rsquo;s fastpitch charts and Mavtrax&rsquo;s 2026 glove size chart (updated Nov 27, 2026). Brands differ at the edges &mdash; always check the size chart on the product page before you buy.</p>
        </section>
        <section class="block">
          <h2>Size by position</h2>
          <table class="costs"><thead><tr><th>Position</th><th>Youth fastpitch</th><th>Adult fastpitch</th></tr></thead><tbody>
          <tr><td>Middle infield (SS / 2B)</td><td>10.5&ndash;11&Prime;</td><td class="amt">11.5&ndash;12&Prime;</td></tr>
          <tr><td>Third base</td><td>10.5&ndash;11.5&Prime;</td><td class="amt">12&ndash;12.5&Prime;</td></tr>
          <tr><td>Pitcher</td><td>10.5&ndash;11.5&Prime;</td><td class="amt">12&ndash;12.5&Prime;</td></tr>
          <tr><td>Outfield</td><td>11&ndash;11.5&Prime;</td><td class="amt">12&ndash;13&Prime;</td></tr>
          <tr><td>First base (mitt)</td><td>11.5&ndash;12&Prime;</td><td class="amt">12&ndash;13&Prime;</td></tr>
          <tr><td>Catcher (mitt)</td><td>30&ndash;32&Prime; around</td><td class="amt">32&ndash;33&Prime; around</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Youth and adult fastpitch bands are Rawlings&rsquo; published sizing; Wilson&rsquo;s chart agrees within a half inch (ages 8&ndash;11: 11&ndash;12&Prime; infield, 11.5&ndash;12&Prime; outfield and pitcher; 12 and up: 11.5&ndash;12&Prime; infield, 12&ndash;12.5&Prime; pitcher, 12&ndash;13&Prime; outfield). Infield gloves run shorter for a quick transfer to the throwing hand; outfield gloves run longer for reach and a deeper pocket. Pitchers want a closed web in a dark color &mdash; most rulebooks ban white, gray, and optic yellow on a pitcher&rsquo;s glove. Catcher&rsquo;s mitts are measured around the outside of the mitt, not fingertip to heel, which is why the number looks so big.</p>
        </section>
        <section class="block">
          <h2>How to measure a glove &mdash; and check the fit</h2>
          <p class="sub"><strong>How gloves are measured:</strong> glove size is the length in inches from the tip of the index finger, down along the glove, to the center of the heel. Most gloves have the size stamped in the leather on the thumb or pinky &mdash; look there first. To measure a glove with no size, lay it flat with a soft tape measure, start at the top of the index finger, and run the tape down along the pocket to the center of the heel, letting the tape follow the curve. Read to the nearest quarter inch. Catcher&rsquo;s mitts are the one exception: measure around the outside of the mitt.</p>
          <p class="sub"><strong>Three fit checks on her hand:</strong> (1) <strong>Squeeze test</strong> &mdash; if she can squeeze the glove closed easily with one hand, the size is right; if closing it is a struggle, try smaller. (2) <strong>Stay-on test</strong> &mdash; with her arm hanging at her side, the glove should not feel like it will slide off; if it does, the glove or its hand opening is too big. (3) <strong>Finger check</strong> &mdash; her fingers should reach near the ends of the finger stalls without jamming. A fastpitch glove has narrower hand openings and smaller finger stalls than a men&rsquo;s slowpitch glove, so a women&rsquo;s or girls&rsquo; pattern fits better than a unisex one in the same size.</p>
        </section>
        <section class="block">
          <h2>Youth vs adult patterns</h2>
          <p class="sub">Youth gloves are built for smaller hands: narrower openings, smaller finger stalls, softer leather, and a shorter break-in &mdash; most come 80 to 90 percent game-ready and need a few days of catch, not a full break-in. Adult (pro-pattern) gloves use stiffer full-grain leather that holds its shape for years but needs real work to break in &mdash; budget two to three weeks of daily catch for a stiff pro-grade glove. Fastpitch-specific patterns (like the Liberty Advanced line) are built for female athletes&rsquo; hands, with a narrower fit and pocket shaped for the 11- or 12-inch ball. A baseball glove is not a substitute: softball gloves run larger at every position with a bigger, deeper pocket for the bigger ball.</p>
        </section>
        <section class="block">
          <h2>Break-in basics</h2>
          <p class="sub">Rawlings&rsquo; own method is the gentlest of the big brands and the default for a kid&rsquo;s glove: work the padding at the heel with both hands, rub in a light coat of glove conditioner (never saturate it), put a ball in the pocket, fold the glove closed, and wrap it with rubber bands for a day or so &mdash; then play catch, a lot. Rawlings&rsquo; own words: &ldquo;The best way to get your glove in playing shape is to play with it.&rdquo; Wilson&rsquo;s method differs &mdash; it starts with warm (not boiling) water in the palm and uses a mallet to form the pocket &mdash; so follow the maker of the glove you own. Shape the fold for her position: thumb to ring finger for infielders (shallow pocket, fast transfer), thumb to pinky for outfielders and first basemen (deep pocket). Store it with a ball in the pocket, in a cool, dry place, and check the laces every six months. Never use an oven, a microwave, or more than a little conditioner &mdash; Rawlings warns heat &ldquo;can damage your glove and impact your warranty.&rdquo; And skip the shortcuts: shaving cream, petroleum jelly, and cooking oils do nothing good to leather.</p>
        </section>
        <section class="block">
          <h2>Common sizing mistakes</h2>
          <p class="sub"><strong>Buying to &ldquo;grow into.&rdquo;</strong> The biggest parent mistake. A glove that&rsquo;s too big right now can&rsquo;t be closed, teaches bad habits, and costs more than buying the right size twice. Buy for the hand today and re-check every season. <strong>Using a baseball glove.</strong> Same position, smaller pocket &mdash; the 12-inch ball won&rsquo;t sit right. <strong>Buying a mitt for a fielder.</strong> Catcher&rsquo;s and first base mitts are separate tools; a regular fielder needs a fielding glove, not a mitt. <strong>Ignoring the web.</strong> Pitchers need a closed web to hide the grip; middle infielders want an open web (I-web or H-web) to see the ball in and get it out fast. <strong>Buying white for a pitcher.</strong> Most rulebooks ban white, gray, and optic yellow on a pitcher&rsquo;s glove. <strong>Going too big in the outfield.</strong> Reach helps, but a glove she can&rsquo;t close drops fly balls &mdash; 12.5&Prime; is the sweet spot for most high school outfielders, not 13&Prime;.</p>
        </section>
        <section class="block">
          <h2>Rules worth knowing</h2>
          <p class="sub">Under the USSSA Fastpitch Rule Book, the legal ceiling is 14 inches tall and 8 inches across the palm for every fielder except the catcher &mdash; no legal fastpitch glove is anywhere near that big, so it rarely comes up, but it is the rule. Pitcher glove colors are the rule that does come up: Little League and NFHS both bar ball-colored or optic markings on the pitcher&rsquo;s glove, and most travel sanctions follow suit. When in doubt, a dark glove with a closed web is never wrong for a pitcher.</p>
        </section>
        <section class="block">
          <h2>Gloves that fit these sizes</h2>
          <p class="sub">Three picks from our <a href="best-glove.html">best fastpitch gloves</a> page, matched to the sizes above. Prices re-checked Dec 10, 2026.</p>
          <h2>Quick picks</h2>
          <table class="costs">
            <thead><tr><th>Best for</th><th>Product</th><th>Price</th></tr></thead>
            <tbody>
{rows}            </tbody>
          </table>
          <div style="height:16px"></div>
          <div class="grid">
{cards}          </div>
          <p class="sub" style="margin-top:12px;">For a first-season 8U/10U player, start with the Rawlings Sure Catch Youth 11.5&Prime; (about $42) &mdash; and for an outfielder on a budget, the Mizuno MVP Prime 12.5&Prime; ($99.99 list $130). Both are on the <a href="best-glove.html">best fastpitch gloves</a> page, with prices and check dates shown there.</p>
        </section>
        {next_block("Complete the bag", "Glove sorted? The rest of the gear, sized the same honest way.", [("bat-sizing.html", "Bat sizing guide", "Length and drop weight by age, height, and division."), ("best-bat.html", "Best bats &amp; Bat Finder", "Six verified picks by division, swing, and budget."), ("first-season.html", "First season guide", "Rec vs travel, gear, and costs for a new fastpitch family.")], primary="bat-sizing.html")}
        <section class="block">
          <h2>Sources</h2>
          <p class="sub">Size bands: <a href="https://images.recreationid.com/rawlings/info/pdf/size-chart.pdf" target="_blank" rel="noopener">Rawlings glove sizing chart (PDF)</a> &mdash; youth fastpitch infield 10.5&ndash;11&Prime;, outfield 11&ndash;11.5&Prime;; adult fastpitch infield 11.5&ndash;12&Prime;, outfield and first base 12&ndash;13&Prime;. Wilson fastpitch chart (ages 8&ndash;11 and 12+) as documented at <a href="http://sizemaven.com/baseball-glove-size/softball" target="_blank" rel="noopener">SizeMaven&rsquo;s softball glove size chart</a>. Age bands and the USSSA 14-inch rule: <a href="https://mavtrax.com/blog/softball-glove-size-chart" target="_blank" rel="noopener">Mavtrax softball glove size chart</a> (updated Nov 27, 2026). Measuring and fit checks: <a href="https://www.uplaay.com/how-to-measure-glove-size/" target="_blank" rel="noopener">Uplaay: How to measure glove size</a> and <a href="https://thealliancefastpitch.com/blog/2026/04/22/fastpitch-softball-glove-sizing-guide/" target="_blank" rel="noopener">The Alliance Fastpitch glove guide</a>. Break-in: Rawlings&rsquo; five-step method as summarized at <a href="https://Themommyteam.com/posts/how-to-break-in-a-baseball-glove/" target="_blank" rel="noopener">The Mommy Team: How to break in a baseball glove</a>. Prices: Dick&rsquo;s Sporting Goods and SPC Sports product pages, checked Dec 2&ndash;10, 2026.</p>
        </section>
      </section>"""

# --- adult tournaments: 17 verified 2027 Indiana slowpitch events -------------
# Source: research/adult-tournaments.md (verified Nov 30, 2026 on host/org pages).
# The 12 USSSA dates come from the USSSA Indiana slowpitch calendar, which
# publishes dates, city, and fee only — no event names, facilities, or
# division splits. Those fields say so plainly until the director confirms them.
_USSSA_CAL = "https://inslowpitch.usssa.com/event-details/upcoming-events/"
_USSSA_NOTE = "USSSA Indiana slowpitch calendar publishes dates, city, and fee only \u2014 event name, facility, and divisions are not published there yet."
ADULT_TOURNAMENTS = [
    dict(name="Ice Breaker NIT", dates="Mar 5\u20137, 2027", month="March",
         city="Indianapolis", facility="Indy Sports Park, 6701 S. Harding Street",
         ages="Divisions not published on the event page yet",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$420",
         link="https://inslowpitch.usssa.com/event/ice-breaker-nit/", note="Director: Richard Foltz. Name and facility published and verified Dec 18, 2026."),
    dict(name="Title on the Turf USSSA/GSL Winter Nationals (1-day)", dates="Mar 20, 2027", month="March",
         city="Indianapolis", facility="Indy Sports Park, 6701 S. Harding Street",
         ages="Men\u2019s D, Men\u2019s E, Mixed C, Mixed D, Mixed E",
         org="USSSA Slowpitch / GSL (USSSA Indiana)", fee="$420",
         link="https://inslowpitch.usssa.com/event/title-on-the-turf-usssa-gsl-winter-nationals-2/", note="Director: Richard Foltz. Name, facility, and divisions published and verified Dec 18, 2026."),
    dict(name="USSSA Indiana Slowpitch \u2014 Bloomington", dates="Apr 2\u20134, 2027", month="April",
         city="Bloomington", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA Indiana Slowpitch \u2014 Kokomo", dates="Apr 10\u201311, 2027", month="April",
         city="Kokomo", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA Indiana Slowpitch \u2014 Columbus", dates="Apr 23\u201325, 2027", month="April",
         city="Columbus", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$473",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA Indiana Slowpitch \u2014 Bloomington", dates="May 7\u20139, 2027", month="May",
         city="Bloomington", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA Indiana Slowpitch \u2014 Bloomington", dates="May 14\u201316, 2027", month="May",
         city="Bloomington", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA Indiana Slowpitch \u2014 Kokomo", dates="May 22\u201323, 2027", month="May",
         city="Kokomo", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="Blue Berry Festival NIT", dates="Jun 12\u201313, 2027", month="June",
         city="Fort Wayne", facility="Kreager Park, 7225 N River Rd",
         ages="Men\u2019s B, Men\u2019s C, Men\u2019s D, Men\u2019s E",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$420",
         link="https://inslowpitch.usssa.com/event/blue-berry-festival-nit/",
         note="Director: Richard Foltz. Added and verified Dec 18, 2026."),
    dict(name="USSSA Indiana Slowpitch \u2014 Kokomo", dates="Jun 18\u201320, 2027", month="June",
         city="Kokomo", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA Indiana Slowpitch \u2014 Bloomington", dates="Jun 25\u201327, 2027", month="June",
         city="Bloomington", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA Indiana Slowpitch (1-day) \u2014 Kokomo", dates="Jul 3, 2027", month="July",
         city="Kokomo", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="ISA Senior Men\u2019s World Championships", dates="Jul 15\u201318, 2027", month="July",
         city="Columbus & Shelbyville",
         facility="Blue River Memorial Park (Shelbyville) & Lincoln Park (Columbus)",
         ages="Men\u2019s senior 50, 55, 60, 65, 70, 75, 80",
         org="ISA (Independent Sports Association); SSUSA Tournament of Champions qualifier", fee="$625",
         link="https://seniorsoftball.com/event/2364",
         note="Men\u2019s 65/70/75/80 play Thu\u2013Fri Jul 15\u201316; Men\u2019s 50/55/60 play Fri\u2013Sun Jul 16\u201318. No credit cards \u2014 Cash App, Venmo, PayPal, or check. Director: Mike Caldwell, 828-506-7610."),
    dict(name="USSSA Indiana Slowpitch \u2014 Bloomington", dates="Jul 16\u201318, 2027", month="July",
         city="Bloomington", facility="Facility not published on the calendar page",
         ages="Not published on the calendar page",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$447",
         link=_USSSA_CAL, note=_USSSA_NOTE),
    dict(name="USSSA D and Low E/Rec State", dates="Aug 14\u201315, 2027", month="August",
         city="Columbus", facility="Lincoln Park, 2501 Lincoln Park Dr",
         ages="Men\u2019s C, Men\u2019s E (D and Low E/Rec State)",
         org="USSSA Slowpitch (USSSA Indiana)", fee="$473",
         link="https://inslowpitch.usssa.com/event/usssa-d-and-low-e-rec-state/",
         note="Director: Richard Foltz. Added and verified Dec 18, 2026."),
    dict(name="Pocket City Dual Major (Conference USSSA)", dates="Aug 12\u201315, 2027", month="August",
         city="Evansville", facility="Deaconess Sports Park, 4300 Heckel Rd",
         ages="Men\u2019s & Women\u2019s Conference Major Dual I & II",
         org="USSSA Slowpitch / Conference USSSA", fee="Not confirmed for 2027",
         link="https://conferenceusssa.com/category/tournament-previews/",
         note="2027 fee not published yet \u2014 do not use the $375\u2013$420 figure from the stale usssa.com record."),
    dict(name="ISSA Southside Indy USA Championships (Senior)", dates="Sept 1\u20135, 2027", month="September",
         city="Indianapolis", facility="Indy Sports Park, 6701 S. Harding St (other venues if needed)",
         ages="Senior men\u2019s & women\u2019s by ISSA rating",
         org="ISSA (International Senior Softball Association)", fee="$575",
         link="https://mail.seniorsoftball.net/issa-southside-indy-usa-championships.pdf",
         note="70/75/80/85 play Wed\u2013Fri Sept 1\u20133; all other divisions Fri\u2013Sun Sept 3\u20135. Entry deadline July 22, 2027. Director: Greg Thomas, 571-220-0158."),
]

# --- hotels: 28 mid-range hotels near the tournament hubs --------------------
# Source: research/adult-tournaments.md (verified Nov 30, 2026). Prices are
# starting figures from the named source, never invented; "not published"
# where no source showed one. Links are plain (non-affiliate) for now.
HOTEL_HUBS = [
    dict(id="indianapolis-westfield", vrbo="https://vrbo.com/affiliate/O22kCOa", name="Indianapolis / Westfield",
         intro="Two clusters about 30 miles apart: Grand Park in Westfield, and Indy Sports Park on the south side. Westfield rooms for Grand Park weekends tend to fill first.",
         hotels=[
            dict(name="Holiday Inn Express & Suites Westfield \u2013 Indianapolis",
                 area="Westfield, near Grand Park", address="18975 Sunny Dr, Westfield, IN 46074",
                 dist="~1.1 miles to Grand Park",
                 amenities="Heated indoor pool, free hot breakfast, suites sleeping 6.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/1RGVmP9",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="SpringHill Suites by Marriott Indianapolis Westfield",
                 area="Westfield, near Grand Park", address="19317 Westmore Ln, Westfield, IN",
                 dist="~1.2 miles to Grand Park",
                 amenities="Suites, free breakfast, indoor pool.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/GTu6oRW",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Hampton Inn Westfield Indianapolis",
                 area="Westfield, near Grand Park", address="17400 Wheeler Rd, Westfield, IN",
                 dist="~1.3 miles to Grand Park",
                 amenities="Free breakfast, indoor pool.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/WSNpmz2",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Wyndham Westfield",
                 area="Westfield, near Grand Park", address="18592 Carousel Ln, Westfield, IN",
                 dist="Steps from Grand Park",
                 amenities="Heated indoor pool, on-site restaurant.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/o4KSt5L",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Holiday Inn Express Indianapolis South",
                 area="South side, near Indy Sports Park", address="5151 S East St, Indianapolis, IN 46227",
                 dist="~7 min / 3.8 miles to Indy Sports Park",
                 amenities="Free hot breakfast, indoor pool.",
                 price="Typically $81\u2013$98/night (Google Hotels); from $71/night (KAYAK) \u2014 rates vary sharply by date",
                 link="https://expedia.com/affiliate/qQg1hpX",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Comfort Suites Southport",
                 area="Southport / south side, near Indy Sports Park", address="4125 Kildeer Dr, Indianapolis, IN 46237",
                 dist="~11 min / 5.3 miles to Indy Sports Park",
                 amenities="All suites, free hot breakfast, indoor heated pool.",
                 price="$86/night (Travelocity, Dec 3\u20134 dates)",
                 link="https://expedia.com/affiliate/inWNoP5",
                 link_label="Check rates on Expedia \u2192"),
         ]),
    dict(id="fort-wayne", vrbo="https://vrbo.com/affiliate/TuVmAs3", name="Fort Wayne",
         intro="The Plex South is at 5702 Engle Rd in southwest Fort Wayne. The closest hotels are the W Jefferson Blvd / I-69 corridor, 2\u20133.5 miles away. The north-side cluster is ~12 miles out \u2014 not listed.",
         hotels=[
            dict(name="SpringHill Suites Fort Wayne Southwest",
                 area="Southwest Fort Wayne, near The Plex South", address="7777 W Jefferson Blvd",
                 dist="~2.15 miles / 4-min drive to The Plex South",
                 amenities="Free breakfast, pool, suites.",
                 price="From $149/night (Hotels4Teams)",
                 link="https://expedia.com/affiliate/ZifZfZZ",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Fairfield Inn & Suites Fort Wayne Southwest",
                 area="Southwest Fort Wayne, near The Plex South", address="7737 W Jefferson Blvd",
                 dist="~2.19 miles to The Plex South",
                 amenities="Free breakfast, pool.",
                 price="From $148/night (Hotels4Teams)",
                 link="https://expedia.com/affiliate/FmxG9ec",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Hampton Inn Ft. Wayne\u2013Southwest",
                 area="Southwest Fort Wayne, near The Plex South", address="8219 W Jefferson Blvd",
                 dist="~2 miles to The Plex South",
                 amenities="TripAdvisor\u2019s #1 Best Value near The Plex South, free breakfast, pool.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/sLe6Epi",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Holiday Inn Express & Suites Fort Wayne",
                 area="Southwest Fort Wayne, near The Plex South", address="5915 Ellison Rd",
                 dist="~2.2 miles to The Plex South",
                 amenities="Free breakfast, pool.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/7aQiLWV",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Residence Inn by Marriott Fort Wayne Southwest",
                 area="Southwest Fort Wayne, near The Plex South", address="7811 W Jefferson Blvd, Fort Wayne, IN",
                 dist="~2.37 miles to The Plex South",
                 amenities="Suites with kitchens, free breakfast, pool.",
                 price="From $152/night (Hotels4Teams)",
                 link="https://expedia.com/affiliate/5pc6B7L",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Hilton Garden Inn Fort Wayne",
                 area="Southwest Fort Wayne, near The Plex South", address="8615 US 24 West",
                 dist="~3.5 miles to The Plex South",
                 amenities="On-site restaurant, pool.",
                 price="From $155/night (Hotels4Teams)",
                 link="https://expedia.com/affiliate/REmkU1i",
                 link_label="Check rates on Expedia \u2192"),
         ]),
    dict(id="evansville", vrbo="https://vrbo.com/affiliate/hCzHS57", name="Evansville",
         intro="Deaconess Sports Park is on the north side (4300 Heckel Rd). No hotel cluster sits at the park \u2014 the practical base is the east-side I-69 cluster, about a 15-minute drive.",
         hotels=[
            dict(name="Hampton Inn Evansville",
                 area="East side, near Deaconess Sports Park", address="8000 Eagle Crest Blvd, Evansville, IN 47715",
                 dist="~14 min / 6.8 miles to the park",
                 amenities="Free hot breakfast, heated indoor pool.",
                 price="Roughly $75\u2013$120/night starting range (sources vary by date)",
                 link="https://expedia.com/affiliate/HTFm9Re",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Fairfield Inn Evansville East",
                 area="East side, near Deaconess Sports Park", address="7879 Eagle Crest Blvd, Evansville, IN 47715",
                 dist="~14 min / 6.7 miles to the park",
                 amenities="Free breakfast, seasonal outdoor pool.",
                 price="From $100/night",
                 link="https://expedia.com/affiliate/K0ZbZlj",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Drury Inn & Suites Evansville East",
                 area="East side, near Deaconess Sports Park", address="100 N Cross Pointe Blvd, Evansville, IN",
                 dist="~15 min to the park",
                 amenities="Free hot breakfast plus free evening Kickback dinner/drinks, indoor pool and hot tub \u2014 strong family value.",
                 price="From $108/night",
                 link="https://expedia.com/affiliate/Bq19XOR",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Hilton Garden Inn Evansville",
                 area="East side, near Deaconess Sports Park", address="220 Eagle Crest Dr, Evansville, IN 47715",
                 dist="~15 min / 6.8 miles to the park",
                 amenities="On-site restaurant, indoor pool.",
                 price="From $130/night",
                 link="https://expedia.com/affiliate/y2TIAy2",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Courtyard by Marriott Evansville East",
                 area="East side, near Deaconess Sports Park", address="8105 E Walnut St, Evansville, IN",
                 dist="~15 min to the park",
                 amenities="On-site restaurant, pool.",
                 price="From $103/night",
                 link="https://expedia.com/affiliate/V8WOwuD",
                 link_label="Check rates on Expedia \u2192"),
         ]),
    dict(id="south-bend", vrbo="https://vrbo.com/affiliate/yc1INVM", name="South Bend",
         intro="Maurice Matthys Ball Park is on the south side with no hotel cluster beside it. The practical bases are the Notre Dame area and Mishawaka\u2013Granger, both a 15\u201325 minute drive.",
         hotels=[
            dict(name="Holiday Inn Express & Suites South Bend \u2013 Notre Dame Univ.",
                 area="Notre Dame area, north South Bend", address="120 N Dixie Way, South Bend, IN",
                 dist="~15\u201320 min drive to Matthys Park",
                 amenities="Indoor pool and hot tub, free breakfast.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/RWPePlH",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Fairfield Inn & Suites South Bend at Notre Dame",
                 area="Notre Dame area, north South Bend", address="1220 E Angela Blvd, South Bend, IN 46617",
                 dist="~15\u201320 min drive to Matthys Park",
                 amenities="Across from Notre Dame, free breakfast.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/zSe5WlP",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Embassy Suites by Hilton South Bend at Notre Dame",
                 area="Notre Dame area, north South Bend", address="1140 E Angela Blvd, South Bend, IN 46617",
                 dist="~15\u201320 min drive to Matthys Park",
                 amenities="All-suite hotel (good for families), at Eddy Street Commons.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/7pyzcEC",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="DoubleTree by Hilton South Bend",
                 area="Downtown South Bend", address="123 N Dr Martin Luther King Jr Blvd, South Bend, IN",
                 dist="~15 min drive to Matthys Park",
                 amenities="Heated indoor pool, on-site restaurant, skywalk to Century Center.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/pghhvy6",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Hampton Inn & Suites Mishawaka/South Bend at Heritage Square",
                 area="Mishawaka/Granger, east of South Bend", address="7347 Heritage Square Dr, Granger, IN 46530",
                 dist="~20\u201325 min drive to Matthys Park",
                 amenities="Free hot breakfast, heated indoor pool, walkable shops/restaurants.",
                 price="From $147/night (Trip.com)",
                 link="https://expedia.com/affiliate/okFbrXs",
                 link_label="Check rates on Expedia \u2192"),
         ]),
    dict(id="columbus", vrbo="https://vrbo.com/affiliate/xYpDge5", name="Columbus",
         intro="Ceraland Sports Complex is southeast of town and Dunn Stadium is near downtown. The practical base is the I-65 / Jonathan Moore Pike cluster on the west side, a short drive to both.",
         hotels=[
            dict(name="Holiday Inn Columbus",
                 area="West side / I-65, near Ceraland & Dunn Stadium", address="2485 W Jonathan Moore Pike, Columbus, IN",
                 dist="Near both venues",
                 amenities="Outdoor heated pool, restaurant; the hotel names Dunn Stadium and Ceraland as nearby.",
                 price="From $139/night (Budget Your Trip)",
                 link="https://expedia.com/affiliate/uJtKav7",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Fairfield Inn & Suites Columbus, IN",
                 area="West side / I-65, near Ceraland & Dunn Stadium", address="2820 Merchants Mile, Columbus, IN 47201",
                 dist="Near both venues",
                 amenities="Free breakfast, indoor pool.",
                 price="From $115/night (KAYAK)",
                 link="https://expedia.com/affiliate/uV9N6Rc",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Residence Inn by Marriott Columbus",
                 area="West side / State Rd 46, near Ceraland & Dunn Stadium", address="4525 W State Rd 46, Columbus, IN",
                 dist="Near both venues",
                 amenities="Suites with kitchens, free breakfast.",
                 price="From $175/night (Budget Your Trip)",
                 link="https://expedia.com/affiliate/aKHDd7g",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="La Quinta Inn & Suites Columbus \u2013 Edinburgh",
                 area="West side / I-65, near Ceraland & Dunn Stadium", address="101 Carrie Ln, Columbus, IN",
                 dist="Near both venues",
                 amenities="Free breakfast, pool.",
                 price="Price not published in sources checked",
                 link="https://expedia.com/affiliate/cTFmlE7",
                 link_label="Check rates on Expedia \u2192"),
            dict(name="Hotel Indigo Columbus Architectural Center",
                 area="Downtown Columbus, near Dunn Stadium", address="400 Brown St, Columbus, IN",
                 dist="Closest option to Dunn Stadium",
                 amenities="Heated indoor pool, on-site restaurant; boutique/upscale-leaning for this list.",
                 price="From $156/night (Budget Your Trip)",
                 link="https://expedia.com/affiliate/43ifxpI",
                 link_label="Check rates on Expedia \u2192"),
         ]),
]

def hotels_body():
    sections = ""
    for hub in HOTEL_HUBS:
        cards = ""
        for h in hub["hotels"]:
            addr = f"<p class=\"meta\">{h['address']}</p>" if h["address"] else ""
            label = h.get("link_label", "View hotel \u2192")
            cards += f"""<article class="card pick">
          <h3>{h["name"]}</h3>
          <p class="meta">{h["area"]} &middot; {h["dist"]}</p>
{addr}          <p class="why">{h["amenities"]}</p>
          <div class="cardfoot"><span class="price">{h["price"]}</span><a class="afflink" href="{h["link"]}" target="_blank" rel="noopener sponsored">{label}</a></div>
        </article>
"""
        sections += f"""<section class="block" id="{hub["id"]}">
          <h2>{hub["name"]}</h2>
          <p class="sub">{hub["intro"]}</p>
          <div class="grid">
{cards}          </div>
          <p class="sub">Prefer a whole home? <a href="{hub["vrbo"]}" target="_blank" rel="noopener sponsored">Browse Vrbo rentals near {hub["name"]} &rarr;</a></p>
        </section>
"""
    # Dec 30, 2026 (Eric hotel CTA): dated Jan 1-3 stay cards first screen,
    # same date-matched Expedia links as this-weekend cards.
    _by_name = {e["name"]: e for e in TOURNAMENTS}
    _notes = {
        "Ring in the Swing (USFA)": "Registration closed Dec 30. Search opens on Brownsburg, the nearest hotel cluster to Lebanon.",
        "8th Annual Holiday Classic": "Search opens on Westfield, next to Noblesville, for Dec 31&ndash;Jan 3.",
    }
    dated_cards = ""
    for _name in THIS_WEEKEND:
        _e = _by_name.get(_name)
        if not _e:
            continue
        _href, _label, _attrs = hotel_card_link(_e)
        dated_cards += f"""<article class="card pick">
          <h3>{_e["name"]}</h3>
          <p class="meta">{_e["dates"]} &middot; {_e["city"]} &middot; {_e["facility"]}</p>
          <p class="why">{_notes.get(_name, "Date-matched search for this event&rsquo;s weekend &mdash; change the dates on Expedia if you&rsquo;re staying fewer nights.")}</p>
          <div class="cardfoot"><span class="price">Jan 1&ndash;3, 2027 weekend</span><a class="afflink" href="{_href}"{_attrs}>{_label}</a></div>
        </article>
"""
    return f"""<section class="page active" data-page="hotels">
        <div class="crumb">Tournament travel</div>
        <h1 class="pagetitle">Hotels for Indiana Softball Tournaments</h1>
        <p class="lede">Where to stay for an Indiana softball tournament weekend &mdash; mid-range hotels near the fields in Indianapolis/Westfield, Fort Wayne, Evansville, South Bend, and Columbus. Prices are starting figures from the named source, not guaranteed tournament-weekend rates &mdash; tournament weekends run higher, especially in Westfield and on Notre Dame football weekends in South Bend.</p>
        <p class="note">Paid links: the hotel and Vrbo links on this page are tracked Expedia Group links &mdash; if you book through one, Expedia pays the site a small commission at no extra cost to you. See the <a href="disclosure.html">Affiliate Disclosure</a>. Check your event&rsquo;s housing rules first &mdash; some tournaments are stay-to-play and require their approved hotels.</p>
        <div style="height:16px"></div>
        {next_strip([("this-weekend.html", "This weekend", "The Indiana tournaments playing this Friday to Sunday."), ("tournament-calendar.html", "Full tournament calendar", "All 180 upcoming Indiana events, month by month."), ("#jan1-3-stays", "Jan 1&ndash;3 stays", "Date-matched searches for Noblesville, Lafayette, Fort Wayne, and Lebanon, if you need a room. Check stay-to-play rules first.")], label="Plan the weekend", primary="this-weekend.html")}
        <section class="block" id="jan1-3-stays" style="scroll-margin-top:140px">
          <h2>Jan 1&ndash;3 tournaments: stays by town</h2>
          <p class="sub">Four Indiana indoor tournaments open the year &mdash; Noblesville, Lafayette, Fort Wayne, and Lebanon. Each hotel link below opens an Expedia search already set to that event&rsquo;s dates, so you land on bookable rooms instead of a generic city page. Prefer a whole home for the team? The Vrbo links under each hub below cover the same towns.</p>
          <div class="grid">
{dated_cards}          </div>
        </section>
        <div style="height:16px"></div>
        <section class="block">
          <h2>Staying in an RV?</h2>
          <p class="sub">Some families rent an RV for tournament weekends instead of booking hotel rooms &mdash; one rig sleeps the whole family, the kitchen saves on eating out, and there&rsquo;s no 11 AM checkout on game day. RV rentals in Indiana average $171 a night on RVShare (checked December 6, 2026). Our <a href="article-rv-tournament-weekend.html">RV tournament weekend guide</a> walks through how it works. Planning the trip around more than softball? Five 2027 weekends pair a tournament with a town festival in the same place &mdash; see <a href="festivals.html">Tournaments &amp; Town Festivals 2027</a> before you decide where to stay. <a href="https://www.tkqlhce.com/click-101952818-15734916?url=https%3A%2F%2Frvshare.com%2Frv-rental%2Findiana" target="_blank" rel="noopener sponsored">Browse RV rentals in Indiana on RVShare &rarr;</a> You still need a site to park it &mdash; most complexes don&rsquo;t allow overnight parking at the fields, so reserve a campground near the fields: <a href="https://www.awin1.com/cread.php?awinmid=22326&amp;awinaffid=3172017&amp;clickref=softball-hotels" target="_blank" rel="noopener sponsored">find campgrounds on Campspot &rarr;</a> Peak summer weekends there are often reserved 60&ndash;90 days out.</p>
        </section>
        <div style="height:16px"></div>
{sections}        {next_block("Plan the rest of the weekend", "Line up the rest of the trip.", [("packing-list.html", "Tournament packing list", "The night-before checklist, so nothing gets left at home."), ("tournament-cost-calculator.html", "What the weekend costs", "Entry fee, hotel, driving, and food, added up honestly."), ("article-rv-tournament-weekend.html", "RV instead of a hotel?", "Renting a rig for the weekend, worked through honestly."), ("festivals.html", "Tournaments &amp; town festivals", "Five 2027 weekends where a festival lands on a tournament.")], primary="packing-list.html")}
      </section>"""


# --- festivals + tournaments pairings ---------------------------------------
# Source: festival dates verified Dec 2, 2026 on each festival's official site
# (or the county Extension office for the 4-H fairs); tournament dates from
# research/tournaments.md (verified Nov 30, 2026 on host/organizer pages).
# Only pairings where BOTH dates are verified and overlap made the cut.
FESTIVALS = [
    dict(city="Seymour", tag="MAY 14\u201316",
         title="Seymour \u2014 Renaissance Faire weekend",
         festival="Southern Indiana Renaissance Faire",
         festival_dates="May 15\u201316, 2027 \u2014 Wizards & Wands weekend (season runs May 1\u201330)",
         festival_desc="Five themed weekends of knights, pageantry, live music, and an artisan marketplace at Swifty Farms, run by a nonprofit that funds local scholarships.",
         festival_link="https://renaissancefaireindiana.com/",
         festival_place="Swifty Farms, 351 US-31, Seymour",
         tourney="16th Annual Thunder Classic",
         tourney_dates="May 14\u201316, 2027",
         tourney_desc="USSSA qualifier, 8U\u201314U, at Freeman Field Complex, Kasting Park, and Kessler Park.",
         overlap="The faire\u2019s Wizards & Wands weekend falls right inside the Thunder Classic \u2014 same town, same weekend. Games by day, faire in the evening.",
         hotels=[
            dict(name="Holiday Inn Express & Suites Seymour", address="249 N Sandy Creek Dr",
                 note="Free breakfast, indoor saline pool.",
                 link="https://www.ihg.com/holidayinnexpress/hotels/us/en/seymour/serex/hoteldetail"),
            dict(name="Hampton Inn Seymour", address="247 N Sandy Creek Dr",
                 note="Free breakfast.",
                 link="https://www.hilton.com/en/hotels/clusmhx-hampton-seymour/?SEO_id=GMB-AMER-HX-CLUSMHX"),
            dict(name="Fairfield Inn & Suites Seymour", address="327 N Sandy Creek Dr",
                 note="Indoor heated pool, free hot breakfast.",
                 link="https://www.marriott.com/en-us/hotels/indse-fairfield-inn-and-suites-seymour/overview"),
         ]),
    dict(city="South Bend", tag="JULY 9\u201311",
         title="South Bend \u2014 County fair weekend",
         festival="St. Joseph County 4-H Fair",
         festival_dates="July 2\u201310, 2027",
         festival_desc="Nine days of 4-H exhibits, carnival rides, fair food, and live entertainment at the fairgrounds on Ironwood Road.",
         festival_link="https://www.4hfair.com/",
         festival_place="St. Joseph County Fairgrounds, 5117 S Ironwood Rd, South Bend",
         tourney="Shamrock Invitational",
         tourney_dates="July 9\u201311, 2027",
         tourney_desc="USSSA qualifier, 10U\u201318U, at Maurice Matthys Ball Park. 4 games guaranteed.",
         overlap="The fair runs July 2\u201310 and the tournament July 9\u201311, so Friday and Saturday of tournament weekend are fair days too. Also that weekend: the <a href=\"https://www.visitsouthbend.com/events/annual-events/\" target=\"_blank\" rel=\"noopener\">Concours d\u2019Elegance at Copshaholm</a>, July 10.",
         hotels=[
            dict(name="Holiday Inn Express & Suites South Bend \u2013 Notre Dame Univ.", address="120 N Dixie Way, South Bend",
                 note="Indoor pool and hot tub, free breakfast.",
                 link="https://www.ihg.com/holidayinnexpress/hotels/us/en/south-bend/sbnrs/hoteldetail"),
            dict(name="Fairfield Inn & Suites South Bend at Notre Dame", address="1220 E Angela Blvd, South Bend",
                 note="Across from Notre Dame, free breakfast.",
                 link="https://www.gameday.irish/travel/travel.html"),
            dict(name="DoubleTree by Hilton South Bend", address="123 N Dr Martin Luther King Jr Blvd, South Bend",
                 note="Heated indoor pool, on-site restaurant.",
                 link="https://www.hilton.com/en/hotels/sbnsbdt-doubletree-south-bend/"),
         ]),
    dict(city="Noblesville", tag="JULY 15\u201319",
         title="Noblesville \u2014 County fair meets the national championship",
         festival="Hamilton County 4-H Fair",
         festival_dates="July 15\u201319, 2027",
         festival_desc="Contests, special events, public activities, animals, displays, and food at the Hamilton County Fairgrounds.",
         festival_link="https://Extension.Purdue.edu/county/hamilton/hamilton-county-fair/4-h-fair.html",
         festival_place="Hamilton County Fairgrounds, 2003 Pleasant St, Noblesville",
         tourney="Alliance Fastpitch Championship Series (AFCS)",
         tourney_dates="July 12\u201319, 2027 (10U\u201312U) and July 18\u201325 (16U/18U)",
         tourney_desc="The Alliance national championship, at Grand Park in Westfield, Championship Park in Kokomo, and Noblesville Park. Qualification required. 14U dates were not pinned down when we checked \u2014 confirm on the AFCS page.",
         overlap="The fair sits inside the AFCS 10U\u201312U week and overlaps the start of the 16U/18U week \u2014 Noblesville Park is an AFCS venue, and the fairgrounds are in the same town.",
         hotels=[
            dict(name="Holiday Inn Express & Suites Westfield \u2013 Indianapolis", address="18975 Sunny Dr, Westfield",
                 note="Heated indoor pool, free hot breakfast, suites sleeping 6. Westfield\u2019s hotel cluster, a short drive from Noblesville Park.",
                 link="https://www.ihg.com/holidayinnexpress/hotels/us/en/westfield/indwf/hoteldetail"),
            dict(name="SpringHill Suites by Marriott Indianapolis Westfield", address="19317 Westmore Ln, Westfield",
                 note="Suites, free breakfast, indoor pool.",
                 link="https://www.marriott.com/en-us/hotels/indsw-springhill-suites-indianapolis-westfield/overview/?scid=f2ae0541-1279-4f24-b197-a979c79310b0"),
            dict(name="Hampton Inn Westfield Indianapolis", address="17400 Wheeler Rd, Westfield",
                 note="Free breakfast, indoor pool.",
                 link="https://www.hilton.com/en/hotels/indwehx-hampton-westfield-indianapolis/?SEO_id=GMB-AMER-HX-INDWEHX"),
         ]),
    dict(city="Greentown / Kokomo", tag="JULY 12\u201317",
         title="Greentown / Kokomo \u2014 County fair meets the national championship",
         festival="Howard County 4-H Fair",
         festival_dates="July 12\u201317, 2027",
         festival_desc="4-H exhibits, demonstrations, food vendors, carnival rides, live entertainment, music, and a queen pageant at the Howard County Fairgrounds.",
         festival_link="https://howardcofair.com/",
         festival_place="Howard County Fairgrounds, 610 E Payton St, Greentown",
         tourney="Alliance Fastpitch Championship Series (AFCS)",
         tourney_dates="July 12\u201319, 2027 (10U\u201312U) and July 18\u201325 (16U/18U)",
         tourney_desc="The Alliance national championship, at Grand Park in Westfield, Championship Park in Kokomo, and Noblesville Park. Qualification required. 14U dates were not pinned down when we checked \u2014 confirm on the AFCS page.",
         overlap="The fair runs the same week as the AFCS 10U\u201312U games, and Championship Park in Kokomo is an AFCS venue. Greentown has no hotels of its own \u2014 base in Kokomo, a short drive west.",
         hotels=[
            dict(name="Hampton Inn & Suites Kokomo", address="2920 S Reed Rd, Kokomo",
                 note="Free breakfast.",
                 link="https://www.hilton.com/en/hotels/kokmohx-hampton-suites-kokomo/?SEO_id=GMB-AMER-HX-KOKMOHX"),
            dict(name="Courtyard by Marriott Kokomo", address="411 Kentucky Dr, Kokomo",
                 note="Free Wi-Fi.",
                 link="https://www.marriott.com/en-us/hotels/okkcy-courtyard-kokomo/overview/?scid=f2ae0541-1279-4f24-b197-a979c79310b0"),
         ]),
    dict(city="Northwest Indiana", tag="JULY 13\u201318",
         title="Northwest Indiana \u2014 Lakeside festival meets the World Series",
         festival="Festival of the Lakes",
         festival_dates="July 14\u201318, 2027",
         festival_desc="Hammond\u2019s flagship summer festival at Wolf Lake Memorial Park \u2014 free admission, free concerts (VIP upgrades available), carnival, free boat rides, a free train-station shuttle, and food vendors along the waterfront.",
         festival_link="https://www.festivalofthelakes.com/",
         festival_place="Wolf Lake Memorial Park, Hammond",
         tourney="NSA Northern World Series",
         tourney_dates="July 13\u201318, 2027",
         tourney_desc="NSA World Series, 8U\u201318U, centered on Crown Point Sportsplex (kickoff and most divisions), with games also in Dyer, LaPorte, and Schererville. About 150 teams expected.",
         overlap="The festival runs July 14\u201318, right inside the World Series week. Festival in Hammond, tournament centered on Crown Point Sportsplex \u2014 both in Lake County.",
         hotels=[
            dict(name="Hampton Inn Crown Point", address="10850 Delaware Pkwy, Crown Point",
                 note="Near I-65, close to Crown Point Sportsplex.",
                 link="https://www.hilton.com/en/hotels/ordcphx-hampton-crown-point/?SEO_id=GMB-AMER-HX-ORDCPHX"),
            dict(name="TownePlace Suites by Marriott Crown Point", address="801 E 109th Ave, Crown Point",
                 note="All-suite hotel with kitchens, free breakfast, indoor pool.",
                 link="https://www.marriott.com/en-us/hotels/chicp-towneplace-suites-crown-point/overview/"),
         ]),
]

def festivals_body():
    cards = ""
    for f in FESTIVALS:
        hotels = ""
        for h in f["hotels"]:
            hotels += f"""<li><a href="{h["link"]}" target="_blank" rel="noopener">{h["name"]}</a> \u2014 {h["address"]}; {h["note"]}</li>
"""
        cards += f"""<article class="card pick">
          <span class="tag red">{f["tag"]}</span>
          <h3>{f["title"]}</h3>
          <p class="meta">{f["city"]} &middot; Festival {f["festival_dates"]} &middot; Tournament {f["tourney_dates"]}</p>
          <p><strong>Festival:</strong> {f["festival"]} \u2014 {f["festival_desc"]} <a href="{f["festival_link"]}" target="_blank" rel="noopener">Official site &rarr;</a></p>
          <p class="meta">{f["festival_place"]}</p>
          <p><strong>Tournament:</strong> {f["tourney"]} \u2014 {f["tourney_desc"]} <a href="tournaments.html">See it on the tournaments page &rarr;</a></p>
          <p class="bottomline">{f["overlap"]}</p>
          <p><strong>Where to stay</strong></p>
          <ul class="why">
{hotels}          </ul>
        </article>
"""
    return f"""<section class="page active" data-page="festivals">
        <div class="crumb">Tournament travel</div>
        <h1 class="pagetitle">Indiana Softball Tournaments &amp; Town Festivals (2027)</h1>
        <p class="lede">Five 2027 weekends where an Indiana youth softball tournament and a town festival land in the same place at the same time. Play ball by day, walk the fairgrounds or the festival grounds in the evening \u2014 and book one hotel for both.</p>
        <div style="height:16px"></div>
        <div class="grid">
{cards}        </div>
        <p class="note" style="margin-top:10px;">Hotel links are plain links, not affiliate links. Festival dates checked December 2, 2026 on each festival\u2019s official site (or the county Extension office for the 4-H fairs); tournament dates from the host and organizer pages behind our <a href="tournaments.html">tournaments page</a>. Dates can change \u2014 confirm on the official links before you book or enter. Full hotel lists are on the <a href="hotels.html">hotels page</a>.</p>
      </section>"""


# --- exposure & showcases: the Indiana events college coaches attend -------
# All facts verified Dec 2, 2026 on the organizer pages linked from each card.
EXPOSURE_EVENTS = [
    dict(tag="JUNE 11–13",
         title="PGF Top 50 Showcase — Notre Dame",
         meta="South Bend · 12U / 14U / 16U / 18U · 5 games guaranteed",
         body="The 12th annual PGF Top 50 at Notre Dame’s Melissa Cook Stadium, with games also at Byers Softball Complex, Edwardsburg, Newton Park, and St. Mary’s. Only 100 teams in 14U–18U combined (24 in 12U), power pools in pool play, and every 14U–18U championship game at Melissa Cook. Over 100 college coaches have attended across the past 10 years, with 20+ at the camp the day before.",
         facts="Entry: 12U $820 total ($595 + $225 team gate); 14U–18U $1,499 ($1,100 + $399 gate, gate included). Camp June 10, $275, 9a–3p at Byers Softball Complex, with an All-Star game that evening at Melissa Cook.",
         link="https://www.1after7events.com/copy-of-2026-top-50-showcase-i",
         link_label="Official event page →"),
    dict(tag="JULY 12–25",
         title="Alliance Fastpitch Championship Series (AFCS) — Westfield & Kokomo",
         meta="Grand Park, Championship Park & Noblesville Park · 10U–18U · Qualification required",
         body="The Alliance national championship, run NCAA-style: Regionals, Supers, an Elite 8, and a best-of-3 championship series. More than 40 turf fields within 30 miles of Westfield and Kokomo, and over 300 college coaches in attendance each year — the biggest coaching crowd of any Indiana event.",
         facts="10U–12U July 12–19, 2027; 16U/18U July 18–25, 2027. 14U dates were not pinned down when we checked. Teams earn berths at AFCS Qualifiers through Alliance member leagues.",
         link="https://thealliancefastpitch.com/afcs-2027/",
         link_label="Official AFCS page →"),
    dict(tag="JULY 5–10",
         title="USSSA Great Lakes Nationals — Evansville",
         meta="Deaconess Sports Park · 8U–18U & HS · 5 games guaranteed",
         body="USSSA’s Great Lakes national championship, a full week at Deaconess Sports Park. Pool play into a double-elimination bracket — it takes two losses to go home.",
         facts="Entry $720 per team. No gate fee. Entry closes June 23, 2027.",
         link="https://www.commitbound.com/softball/tournaments/event/cw30ygwpicxhvkkjq",
         link_label="Event details →"),
    dict(tag="JUNE 4–6",
         title="USSSA Indiana State Championships (8U–14U) — Columbus",
         meta="Ceraland, Clifty Park, Lincoln Park, Dunn Stadium & Decatur County · 3 games guaranteed",
         body="The Indiana USSSA state tournament, 4X points. The closest thing to a state championship most Indiana teams will play — and the one college coaches in the region already know.",
         facts="Entry $450 per team. No gate fee. Entry closes May 23, 2027.",
         link="https://infastpitch.usssa.com/event/indiana-usssa-state-championships-4/",
         link_label="Official USSSA event page →"),
    dict(tag="JULY 13–18",
         title="NSA Northern World Series — Crown Point",
         meta="Crown Point Sportsplex & more · 8U–18U · ~150 teams",
         body="NSA’s Northern World Series, centered on Crown Point Sportsplex with games also in Dyer, LaPorte, and Schererville. One of the biggest fields in the state — about 150 teams expected.",
         facts="Full listing on our tournaments page, with the registration link.",
         link="https://nsanorth.com/products/2027-nsa-northern-world-series-fastpitch-tournament",
         link_label="Official NSA North page →"),
]

EXPOSURE_CAMPS = [
    dict(name="Indiana State Winter Top Prospect Camp",
         school="Indiana State University — NCAA D1",
         dates="January 17, 2027", place="West Annex indoor facility, Terre Haute",
         price="$290", grades="Grades 8–12",
         note="10:00 AM–2:15 PM (check-in 9:30). Register by January 16, 2027.",
         link="https://idcampfinder.org/school/indiana-state-university-374/womens-softball"),
    dict(name="Indiana Wesleyan High School Prospect Camp",
         school="Indiana Wesleyan University — NAIA",
         dates="January 23, 2027", place="IWU Softball Field, Marion",
         price="$95–$215", grades="Grades 9–12",
         note="Fielding, hitting, and pitching/catching sessions, 1:00–6:15 PM. Register by January 22, 2027.",
         link="https://idcampfinder.org/camp/indiana-wesleyan-university-womens-softball-84f305901a2beef4f721d4da"),
    dict(name="IU Advanced Prospect Clinic",
         school="Indiana University Bloomington — NCAA D1, Big Ten",
         dates="January 30, 2027", place="Andy Mohr Field, Bloomington",
         price="$205.50", grades="Grades 8–11 (ages 13–17)",
         note="11:00 AM–3:00 PM. Register by January 29, 2027.",
         link="https://idcampfinder.org/school/indiana-university-bloomington-313/womens-softball"),
]

EXPOSURE_FAQ = [
    ("Which Indiana softball event draws the most college coaches?",
     "The Alliance Fastpitch Championship Series in Westfield and Kokomo, with over 300 college coaches in attendance each year. The PGF Top 50 Showcase at Notre Dame is the other big one — over 100 college coaches have attended across the past 10 years."),
    ("What does it cost to play an exposure event in Indiana?",
     "PGF Top 50: $820 for 12U and $1,499 for 14U–18U, gate included. USSSA Great Lakes Nationals: $720 per team, no gate fee. USSSA State Championships: $450. AFCS entry fees are set per berth — check the Alliance site. Winter prospect camps run $95–$290."),
    ("Does my daughter need to be 16U to get exposure?",
     "Mostly, yes, for team events: college coaches concentrate on 16U and 18U, though 14U teams play the same PGF Top 50 and AFCS events. Prospect camps start earlier — the Indiana camps on this page take grades 8–12."),
    ("How do teams qualify for the AFCS?",
     "Teams earn berths at AFCS Qualifiers through Alliance Fastpitch member leagues, then accept the berth, register, and pay. There is no at-large entry."),
    ("Is the PGF Top 50 Showcase worth it?",
     "It can be, if five checks line up. First, the calendar: in 2027 the NCAA Division I dead period runs June 1–11 and the contact period opens June 12, so Top 50's June 10 camp and Friday games fall in the dead period while Saturday–Sunday are contact days; Division II, III, NAIA and JUCO rules differ, and no Division I coach can contact a player before September 1 of her junior year. Second, she should be ready to be evaluated against power-pool competition. Third, do the per-player math: $1,499 a team is about $125 a player on a 12-player roster ($107 on 14), gate included, before travel, hotel and food; 12U at $820 is about $68 a player, and the camp is another $275. Fourth, ask the organizer which college coaches attended last year, by school and level. Fifth, she should email target coaches herself about 10–14 days before the event with her grad year, position, team, schedule, jersey number, field and a short video link. If she is not there yet, USSSA Great Lakes Nationals in Evansville (July 5–10, $720 a team, 8U–HS) is the broader-family alternative."),
]

def exposure_faq_jsonld():
    items = [{"@type": "Question", "name": q,
              "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in EXPOSURE_FAQ]
    data = {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": items}
    return '    <script type="application/ld+json">' + json.dumps(data, ensure_ascii=False) + '</script>\n'

def exposure_body():
    cards = ""
    for e in EXPOSURE_EVENTS:
        cards += f"""<article class="card pick">
          <span class="tag red">{e["tag"]}</span>
          <h3>{e["title"]}</h3>
          <p class="meta">{e["meta"]}</p>
          <p>{e["body"]}</p>
          <p class="keep"><strong>Fees &amp; details:</strong> {e["facts"]}</p>
          <p><a href="{e["link"]}" target="_blank" rel="noopener">{e["link_label"]}</a></p>
        </article>
"""
    camps = ""
    for c in EXPOSURE_CAMPS:
        camps += f"""<li><strong>{c["name"]}</strong> — {c["school"]}, {c["dates"]}, {c["place"]}. {c["price"]}, {c["grades"]}. {c["note"]} <a href="{c["link"]}" target="_blank" rel="noopener">Camp details &amp; registration →</a></li>
"""
    faq = ""
    for q, a in EXPOSURE_FAQ:
        faq += f"""<h3>{q}</h3>
          <p>{a}</p>
"""
    return f"""<section class="page active" data-page="exposure">
        <div class="crumb">Tournaments</div>
        <h1 class="pagetitle">College Exposure &amp; Showcase Events in Indiana (2027)</h1>
        <p class="lede">Indiana hosts two of the biggest college-exposure events in the country — the Alliance national championship in Westfield and Kokomo, and the PGF Top 50 at Notre Dame — plus a USSSA national championship in Evansville and winter prospect camps at Indiana colleges. These are the events coaches actually attend.</p>
        <div style="height:16px"></div>
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>Is Top 50 right for your daughter? Five checks before you pay</h2>
          <ol class="why">
            <li><strong>Read the calendar first.</strong> In 2027 the NCAA Division I dead period runs June 1–11 (it moves with the Women’s College World Series) and the contact period opens June 12. Top 50’s camp (Thu June 10) and Friday games fall in the dead period; Saturday–Sunday are contact days. Division II, III, NAIA and JUCO coaches work under different rules — but if Division I eyes are the goal, the weekend days are the ones that count, and no D1 coach can contact her before September 1 of her junior year either way.</li>
            <li><strong>Is she ready to be evaluated at this level?</strong> Power pools mean the strongest 14U–18U teams are grouped together on purpose. A showcase before she is ready is a first impression that is hard to change.</li>
            <li><strong>Do the per-player math.</strong> $1,499 a team is about $125 a player on a 12-player roster ($107 on 14), gate included — before travel, hotel and food. 12U at $820 is about $68 a player. The June 10 camp is another $275, decided separately.</li>
            <li><strong>Ask who actually came last year.</strong> Before paying, ask the organizer which college coaches attended, by school and level, and check that list against programs she could realistically play for.</li>
            <li><strong>Email coaches before, not after.</strong> About 10–14 days out, she (not a parent) sends a short email: grad year, position, team and event in the subject; game schedule, jersey number, field and a short video link in the body. Coaches plan their weekends from those emails.</li>
          </ol>
          <p class="sub">Not sure she is there yet? USSSA Great Lakes Nationals in Evansville (July 5–10, $720 a team, 8U–HS) is the broader-family week — same summer, lower stakes. Save this checklist and run it again when the schedule drops.</p>
          <nav class="nextstrip" aria-label="Top 50 date reminders"><a class="nextcard primary" href="top50-dates.ics" download><span class="t">Save the Top 50 dates to your phone calendar</span><span class="d">Four reminders, no email signup: the coach-email window opening May 28, 2027 (10–14 days out), the schedule-update follow-up June 8, camp day June 10, and the showcase June 11–13 at Notre Dame. Each one links back to this checklist, so the decision gets re-run when it matters — not just the weekend you first read about it.</span></a></nav>
        </section>
        <section class="block">
          <h2>Winter college prospect camps in Indiana</h2>
          <p class="sub">A camp at a specific school is the shortest path to being evaluated by that school’s staff. These three are verified for winter 2027 — dates, prices, and grades checked December 2, 2026. More Indiana camps are listed on <a href="https://idcampfinder.org/womens-softball-id-camps/indiana" target="_blank" rel="noopener">ID Camp Finder’s Indiana page</a>.</p>
          <ul class="why">
{camps}          </ul>
        </section>
        <section class="block">
          <h2>How exposure actually works</h2>
          <p class="sub">Division I coaches may evaluate at travel-ball events during the NCAA contact periods — for 2026–27, that includes June 12–July 31, 2027. That is why the June and July events above are the ones coaches attend. Invitation and qualifier events (PGF Top 50, AFCS) draw the most coaches because the fields are pre-selected. And exposure is not a shortcut: coaches watch 16U and 18U first. A 14U player gets seen at the same events, but the recruiting conversation starts later.</p>
        </section>
        <section class="block">
          <h2>Questions parents actually ask</h2>
{faq}        </section>
        <p class="note" style="margin-top:10px;">Event facts checked December 2, 2026 on the organizer pages linked from each card; camp facts checked the same day against each program’s own camp page (via ID Camp Finder). Dates, fees, and availability change — confirm on the official links before you register or book. Full youth tournament list: <a href="tournaments.html">Indiana Youth Softball Tournaments 2027</a>.</p>
      </section>"""

# --- sanctioning bodies: what USSSA / USA / NSA / PGF / Alliance actually are --
SANCTIONS_PROSE = """<h2>The quick answer</h2>
<p>USA Softball, USSSA, and NSA are true sanctioning bodies: membership organizations your team registers with. They provide insurance, run a structured championship pathway, and govern eligibility. PGF and Triple Crown work differently: they are premier tournament circuits your team enters — usually by qualifying or invitation — rather than a home membership you register with year-round. Most competitive travel teams are not choosing just one: a team often carries a base sanction with USA Softball or USSSA, then also plays PGF or Alliance events for the exposure.</p>
<h2>USA Softball</h2>
<p>The official national governing body for softball in the United States, recognized by the U.S. Olympic &amp; Paralympic Committee — the organization behind the USA Softball Women’s National Team and the Junior Olympic (JO) age-division structure most rec-to-travel teams grow up through. Team registration typically runs $65–$100 a year, among the cheapest options. Because of its Olympic ties and grassroots network, there is almost always a USA Softball league or qualifier within driving distance.</p>
<h2>USSSA</h2>
<p>The United States Specialty Sports Association is a large multi-sport organization running youth events across many sports. In fastpitch it is known for sheer volume: more tournaments, more locations, and tiers from recreational to elite under one umbrella. Team registration runs roughly $100–$150 a year. The tradeoff is that quality varies more than on a smaller circuit — a “USSSA event” can mean a small local tournament or a major national qualifier, so check the specific event. USSSA sorts teams into classes (A, B, and C) and runs a points system that feeds state and national seeding — you can see both on this directory’s own listings: C-only events, 3X-points state tournaments, 6X-points invitationals.</p>
<h2>NSA</h2>
<p>The National Softball Association works like USSSA: a membership-based sanctioning body running its own tournament series and national championship, with a smaller national footprint. Its presence is noticeably stronger in some regions than others — in Indiana, its flagship is the NSA Northern World Series in Crown Point. If NSA has an active, well-run circuit near you, it can be a solid, less-crowded alternative to USSSA.</p>
<h2>PGF</h2>
<p>Premier Girls Fastpitch is an elite, invitation- and qualifier-driven circuit, not an open-membership body. Teams do not simply register; they compete their way into PGF-sanctioned events. The flagship, PGF Nationals in Huntington Beach, California, draws one of the highest concentrations of Division I college coaches of any youth event in the country. PGF matters most for older, highly competitive teams (typically 14U and up) where college exposure is the goal. In Indiana, PGF runs four 2027 events \u2014 the Spring Showdown in Crown Point, the Top 50 Showcase at Notre Dame, and the Midwest Sparkler and Super 7 showcases in Evansville — see the <a href="exposure.html">exposure page</a>.</p>
<h2>Alliance Fastpitch</h2>
<p>The Alliance is a national organizing body for travel softball, formed in summer 2020, built around nine regional member leagues. Play starts in the member leagues and leads to national events, headlined by the Alliance Fastpitch Championship Series (AFCS) — now hosted in Westfield and Kokomo, Indiana. The AFCS format follows the NCAA postseason: Regionals, Supers, an Elite 8, and a best-of-3 championship series. Alliance age eligibility follows USA Softball’s rules: a player’s age as of August 31 determines her division. Alliance events accept USA Softball or USSSA-stamped bats.</p>
<h2>Triple Crown</h2>
<p>Triple Crown Sports, based in Fort Collins, Colorado, has run youth events for more than 40 years and operates over 100 fastpitch events nationally under the Triple Crown Fastpitch brand. Like PGF, it is a premier circuit rather than a year-round membership body. It has historically been strongest in the Mountain West and West, and no Triple Crown events appear in this directory’s 2027 Indiana listings — but if one lands on your team’s target list, it is there for the out-of-state competition and exposure.</p>
<h2>Perfect Game Softball — and why it is not PGF</h2>
<p>Perfect Game is the big youth baseball scouting and tournament name, and it also runs a softball division — but Perfect Game (PG) and Premier Girls Fastpitch (PGF) are two different organizations. That mix-up matters in Indiana: PGF runs four 2027 events in this state (above), while <strong>Perfect Game Softball lists no Indiana tournament or showcase in 2027</strong> — checked December 20, 2026 on Perfect Game's own softball schedule, Indiana filter, next 12 months and December 2027. The same check found no January&ndash;March 2027 Perfect Game softball events in Illinois, Ohio, Kentucky, Michigan, or Missouri either. If a coach says &ldquo;we're playing Perfect Game this winter,&rdquo; ask which one — and where.</p>
<p>The closest Perfect Game softball stops to Indiana this winter are its indoor series in <strong>Burlington, Iowa</strong> — a real road trip, not a day trip, so it only makes sense for a team deliberately chasing that field. Dates, divisions, and links below are from Perfect Game's official event pages, checked December 20, 2026; entry fees and availability were not listed there, so confirm on the event page before you plan around one.</p>
<table>
<tr><th>2027 Perfect Game softball event</th><th>Dates</th><th>Divisions listed</th><th>Where</th></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26166">Perfect Game Softball Turf Wars</a></td><td>Jan 16&ndash;17</td><td>14U, 18U</td><td>Burlington, IA</td></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26168">Perfect Game Burst the Bubble</a></td><td>Jan 22&ndash;24</td><td>16U, 18U</td><td>Burlington, IA</td></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26169">Perfect Game Softball Winter Warm Up</a></td><td>Jan 29&ndash;31</td><td>16U, 18U</td><td>Burlington, IA</td></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26170">Perfect Game Winter Blow-Out</a></td><td>Feb 5&ndash;7</td><td>16U, 18U</td><td>Burlington, IA</td></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26171">PG Softball Winter Indoor Elite Showcase</a></td><td>Feb 19&ndash;21</td><td>16U, 18U</td><td>Burlington, IA</td></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26172">Perfect Game Softball February Frenzy</a></td><td>Feb 26&ndash;28</td><td>14U, 18U</td><td>Burlington, IA</td></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26174">Perfect Game Softball March Madness</a></td><td>Mar 5&ndash;7</td><td>16U, 18U</td><td>Burlington, IA</td></tr>
<tr><td><a href="https://www.perfectgame.org/Schedule/GroupedEvents.aspx?gid=26175">Perfect Game Softball Shamrock Showdown</a></td><td>Mar 13&ndash;14</td><td>12U, 14U</td><td>Burlington, IA</td></tr>
</table>
<p>Parent read: this winter series is mostly 16U/18U. A 14U team has Turf Wars in January and February Frenzy; the only 12U division in the run is Shamrock Showdown in March. For most Indiana families, the January indoor weekends already on the <a href="tournament-calendar.html">tournament calendar</a> — Lebanon, Noblesville, Columbus, Fort Wayne — are the practical version of the same idea, without the Iowa drive. We will re-check Perfect Game's schedule; if an Indiana softball event appears, it will be listed here and on the calendar the same week.</p>
<h2>Which bat stamp does each one need?</h2>
<p>The stamp is printed on the taper, between the grip and the barrel. Many bats carry two or three. If your league’s mark is not there, the bat is not legal there, no matter what else it says.</p>
<table>
<tr><th>Where she plays</th><th>Bat needs</th></tr>
<tr><td>USA Softball (fastpitch)</td><td>USA Softball (or ASA 2000/2004) certification mark; not on USA Softball’s non-approved list. ASA 2013 is slowpitch only.</td></tr>
<tr><td>USSSA fastpitch</td><td>Permanent USSSA mark, 1.20 BPF, from a licensed manufacturer. A USA-only bat is not USSSA-legal, and vice versa.</td></tr>
<tr><td>NSA</td><td>NSA 2012 logo on a 1.20 BPF bat from an NSA-approved maker. A USA-only or USSSA-only bat is not legal in NSA play.</td></tr>
<tr><td>PGF</td><td>USA Softball stamp at national qualifiers and Nationals.</td></tr>
<tr><td>Alliance</td><td>USA Softball or USSSA stamp.</td></tr>
<tr><td>High school (NFHS)</td><td>ASA 2000, ASA 2004, or USA Softball mark; not on USA Softball’s non-approved list. A USSSA mark alone does not qualify.</td></tr>
<tr><td>NCAA college</td><td>USA Softball mark, and the exact model on the NCAA approved bat list.</td></tr>
<tr><td>Little League softball</td><td>BPF 1.20 printed on non-wood bats.</td></tr>
</table>
<p>The safe buy: a bat carrying both the USA Softball and USSSA marks, on neither organization’s banned list. That covers USA Softball, USSSA, high school, and most local leagues. Full detail on the <a href="best-bat.html">best bats page</a> and the <a href="bat-sizing.html">bat sizing guide</a>.</p>
<h2>Which one should your team choose?</h2>
<p>Usually this is not your decision to make alone — most teams are already committed to one or two bodies before you join, and switching mid-season is not realistic. The questions worth asking at tryouts: Which sanctioning body is our home league? Which additional circuits (PGF, Alliance) does the team play for exposure? Is that mix right for your daughter’s age and goals? For a younger or rec-level player, a USA Softball or USSSA home league is usually plenty. For an older player with real college aspirations, ask directly whether the schedule includes at least one PGF- or Alliance-caliber event.</p>
<p class="note">Facts checked December 2, 2026 against the sanctioning bodies’ own pages and rulebooks, EverySoftballGirl’s sanctioning guide, and bat-stamp guides from Direct Sports, MavTrax, and Diamond Deals. Registration prices are typical ranges, not quotes. Rules and banned lists change during the season — confirm with your league director before you buy a bat or enter a tournament.</p>"""


if __name__ == "__main__":
    main()
