#!/usr/bin/env python3
"""Build the Hoosier Softball Diamond Directory static site.

Copies the proven Hoosier Diamond Directory template (inline CSS, sticky navy
header, light theme) and assembles softball pages. Run: python3 build.py
"""
import re, os

HDD = "/home/hatch/workspace/hoosier-diamond-directory"
OUT = os.path.dirname(os.path.abspath(__file__))
DOMAIN = "https://hoosier-softball-diamond-directory.vercel.app"
SITE = "Hoosier Softball Diamond Directory"
EMAIL = "hoosierdiamonddirectory@gmail.com"
TODAY = "2026-11-30"

def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()

# --- template parts extracted from the baseball directory -------------------
_hdd_index = read(os.path.join(HDD, "index.html"))
_si = _hdd_index.find("<style>")
_sj = _hdd_index.find("</style>") + len("</style>")
STYLE = _hdd_index[_si:_sj]
# softball ball: yellow instead of white
STYLE = STYLE.replace("background: #f7f3e8; position: relative;",
                      "background: #f5e942; position: relative;")

_ni = _hdd_index.find("/* mobile nav toggle")
_nj = _hdd_index.find("</script>", _ni)
NAVJS = _hdd_index[_ni:_nj]

NAV = [
    ("index.html", "Home"),
    ("tournaments.html", "Tournaments"),
    ("cages.html", "Cages Near Me"),
    ("best-bat.html", "Best Bats"),
    ("bat-sizing.html", "Bat Sizing"),
    ("first-season.html", "First Season"),
    ("how.html", "How It Works"),
]

# pages written by this build run; nav/search only link these
BUILT = {"index.html", "cages.html", "first-season.html", "how.html",
         "privacy.html", "disclosure.html", "tournaments.html",
         "tournaments-10u.html", "tournaments-12u.html",
         "tournaments-14u.html", "best-bat.html", "bat-sizing.html"}

def header(current):
    links = "".join(
        '<a href="%s"%s>%s</a>' % (u, ' aria-current="page"' if u == current else "", label)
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
        <span>Contact: <a href="mailto:{EMAIL}">{EMAIL}</a> &middot; <a href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Diamond Directory (baseball)</a> &middot; <a href="privacy.html">Privacy Policy</a> &middot; <a href="disclosure.html">Affiliate Disclosure</a></span>
        <span>Listings &amp; prices are typical ranges unless a host fee is shown, verified before anything goes public.</span>
      </div>
    </footer>"""

def page(filename, title, description, body, extra_head=""):
    html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
    <meta name="color-scheme" content="light" />
    <link rel="icon" href="logo.webp" />
    <title>{title}</title>
    <meta name="description" content="{description}" />
    <link rel="canonical" href="{DOMAIN}/{filename}" />
    <meta property="og:title" content="{title}" />
    <meta property="og:description" content="{description}" />
    <meta property="og:type" content="website" />
    <meta property="og:url" content="{DOMAIN}/{filename}" />
    <meta property="og:image" content="{DOMAIN}/logo.webp" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,900&family=Public+Sans:wght@400;600;700;800&display=swap" rel="stylesheet" />
    <script defer src="/_vercel/insights/script.js"></script>
{extra_head}{STYLE}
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
    return section

# --- page bodies -------------------------------------------------------------
def home_body():
    return """<section class="page active" data-page="home">
        <div class="hero">
          <img src="hero-softball-sunset.webp" alt="Painted illustration of a small-town Indiana youth softball diamond at sunset, empty bleachers and chalked baselines, a yellow fastpitch softball by home plate" />
          <div class="overlay">
            <h1>Every youth softball answer in Indiana, in one place.</h1>
            <p>Tournaments worth the drive, cages worth the money, gear that fits the rules &mdash; written for parents, not marketers.</p>
        <div class="searchbar" role="search">
          <input type="search" id="homesearch" placeholder="Search the directory &mdash; try &ldquo;bats&rdquo;, &ldquo;cages&rdquo;, &ldquo;first season&rdquo;&hellip;" aria-label="Search the directory" />
          <button class="btn" id="homesearchbtn" type="button">Search</button>
        </div>
          </div>
        </div>

        <div class="quicklinks" aria-label="Popular searches">
          <span>Popular:</span>
          <a href="tournaments.html">Tournaments</a>
          <a href="best-bat.html">Best fastpitch bat</a>
          <a href="bat-sizing.html">Bat sizing</a>
          <a href="cages.html">Cages near me</a>
          <a href="first-season.html">First season</a>
        </div>
        <div id="searchresults"></div>

        <div class="feature" aria-label="Featured: sister site">
          <div>
            <h2>Coaching a baseball player too?</h2>
            <p><strong>Hoosier Diamond Directory</strong> is the sister site for Indiana youth baseball &mdash; 48 tournaments, 21 cages, bat and glove guides by age, rec leagues in 40 counties, and the same straight answers.</p>
          </div>
          <div class="cta">
            <a class="btn light" href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener" style="text-decoration:none; display:inline-flex; align-items:center;">Visit the baseball directory</a>
          </div>
        </div>

        <section class="block">
          <h2>Start here</h2>
          <p class="sub">The first pages of the softball directory &mdash; tournaments and gear guides are being added now, one verified page at a time.</p>
          <div class="tiles" id="hometiles"></div>
          <p class="golinks">More: <a href="tournaments.html">Tournaments</a> &middot; <a href="best-bat.html">Best Fastpitch Bat</a> &middot; <a href="bat-sizing.html">Bat Sizing</a> &middot; <a href="cages.html">Cages Near Me</a> &middot; <a href="first-season.html">First Season</a> &middot; <a href="how.html">How It Works</a></p>
        </section>

        <div class="stats" aria-label="Directory at a glance">
          <div><strong>26</strong><span>2027 tournaments</span></div>
          <div><strong>21</strong><span>cages &amp; facilities</span></div>
          <div><strong>3</strong><span>age groups (10U&ndash;14U)</span></div>
          <div><strong>6</strong><span>metro areas covered</span></div>
        </div>

      </section>"""

def home_script(pages):
    entries = ",\n        ".join(
        '{ id: "%s", url: "%s", label: "%s", title: "%s", blurb: "%s", keys: "%s" }'
        % (p["id"], p["url"], p["label"], p["title"], p["blurb"], p["keys"])
        for p in pages)
    featured = ["cages", "tournaments", "bat-sizing", "best-bat", "first-season", "how"]
    featured = [f for f in featured if any(p["id"] == f for p in pages)]
    fmeta = {
        "cages": ("Cages", "Indianapolis to Evansville \u00b7 Updated Nov 2026"),
        "tournaments": ("Tournaments", "2027 fastpitch \u00b7 Updated Nov 2026"),
        "bat-sizing": ("Sizing", "Ages 8\u201314 \u00b7 Updated Nov 2026"),
        "best-bat": ("Bats", "Fastpitch picks \u00b7 Updated Nov 2026"),
        "first-season": ("First Season", "Rec vs travel \u00b7 Updated Nov 2026"),
        "how": ("About", "How this site runs \u00b7 Updated Nov 2026"),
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

HOW_PROSE = """<h2>One boring niche</h2>
<p>Indiana youth softball &mdash; searched by parents every single day. A small directory that answers those searches a couple of pages at a time, and earns from the gear links on those pages.</p>
<h2>The loop</h2>
<p><strong>Pick the niche.</strong> One topic people search daily. Not &ldquo;sports&rdquo; &mdash; Indiana youth fastpitch softball: narrow enough to own, big enough to matter.</p>
<p><strong>Ship pages.</strong> Each page answers one real search &mdash; a tournament roundup, a bat-sizing guide, a cage list. Pages don&rsquo;t expire; they stack up like rent.</p>
<p><strong>Money from referrals.</strong> Gear picks carry shop links. The site is in Amazon Associates, so the Amazon links on the gear pages carry a tracking tag &mdash; a parent who buys a bat through a guide pays the same price; the retailer pays the site a cut. Dick&rsquo;s Sporting Goods via CJ Affiliate is still to come. See the <a href="disclosure.html">Affiliate Disclosure</a>.</p>
<h2>What it is not</h2>
<p>It is not a team, a league, or a store. It does not run tournaments, sell gear, or take a cut from any event. Listings are picked for parents, not for whoever pays &mdash; nobody currently pays for a featured spot.</p>
<p>This site is the sister of <a href="https://hoosier-diamond-directory.vercel.app/" target="_blank" rel="noopener">Hoosier Diamond Directory</a>, the Indiana youth baseball directory, run the same way.</p>"""

PRIVACY_PROSE = f"""<p>Last updated: November 30, 2026.</p>
<h2>Short version</h2>
<p>This site does not collect your personal information directly, and it does not sell or share anything for marketing.</p>
<h2>What this site collects</h2>
<p>Nothing directly. There are no accounts, no sign-up forms, and no forms on this site that store your name, email, address or phone number. The site does not set cookies of its own.</p>
<h2>If you email us</h2>
<p>Contact is by email at <a href="mailto:{EMAIL}">{EMAIL}</a>. If you write to us, we receive only what you send, and we use it only to reply to you. We do not add your address to a mailing list and we do not share it.</p>
<h2>Hosting and analytics</h2>
<p>The site is hosted on Vercel. The hosting provider may keep standard server logs (pages visited, approximate location, browser type) to keep the site running and secure. The site runs Vercel&rsquo;s privacy-friendly analytics, which count page visits without cookies and without identifying you.</p>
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
<p>As of November 30, 2026, this site uses the same affiliate accounts as our sister site, Hoosier Diamond Directory (baseball) — one Amazon Associates account, one CJ account, one Impact account, one Awin account — so purchases and commissions pool together under the same accounts. Product links on the gear pages that point to Amazon carry the shared Amazon tracking tag (hoosierdiamon-20), and if you buy through one, Amazon pays a small commission at no extra cost to you. Dick&rsquo;s Sporting Goods via the shared CJ account is still to come &mdash; applied on November 27, 2026 and awaiting Dick&rsquo;s manual review, so Dick&rsquo;s links are plain shop links for now and earn nothing. Rawlings (CJ) and JustBats (Refersion) are also pending on the same shared accounts, and hotel links will use the shared CJ accounts (Priceline, Booking.com) once those applications approve. This page will be updated when any of that changes.</p>
<h2>Featured listings and sponsorships</h2>
<p>No tournament, facility or business currently pays for a featured spot on this site. If one ever does, it will be labeled as featured or sponsored on the listing itself &mdash; a paid spot never reads as an earned recommendation.</p>
<h2>Questions</h2>
<p>Write to <a href="mailto:{EMAIL}">{EMAIL}</a>.</p>"""

FIRST_SEASON_PROSE = """<h2>Rec or travel?</h2>
<p>Most Indiana girls start in a rec league &mdash; Little League Softball, Babe Ruth Softball, or a town park league &mdash; and play one or two seasons there before anyone says the word &ldquo;travel.&rdquo; Rec is the right call for a first season: one or two practices a week, games close to home, every kid plays. Travel ball (usually called travel fastpitch) means weekend tournaments, a bigger time commitment, and tryouts. If your daughter is under 10 and still deciding whether she likes the game, rec is the answer. Travel can wait.</p>
<h2>What the age groups mean</h2>
<p>Fastpitch age groups are 8U, 10U, 12U, 14U, 16U and 18U, by the player&rsquo;s age on a cutoff date (usually January 1 or September 1, depending on the sanctioning body &mdash; check the tournament, not the rumor). 8U is coach pitch in most leagues; 10U is the first real kid-pitch division, with a 35-foot pitching distance; 12U moves to 40 feet; 14U and up play 43 feet with a 12-inch ball.</p>
<h2>What she actually needs</h2>
<ul>
<li><strong>Bat:</strong> fastpitch bats are drop -10 to -13 and lighter than baseball bats. For a first season, a -11 or -12 in the right length beats an expensive -10 she can&rsquo;t swing.</li>
<li><strong>Glove:</strong> 11 to 12 inches for most 8U&ndash;12U players; 12 to 12.5 for 14U. A fielder&rsquo;s glove, not a first-base mitt, unless she catches or plays first.</li>
<li><strong>Helmet:</strong> a batting helmet with a faceguard &mdash; required in youth fastpitch. Most leagues require the faceguard; buy the helmet with it attached.</li>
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
    {"id": "cages", "url": "cages.html", "label": "Cages Near Me",
     "title": "Batting Cages & Training Facilities for Fastpitch Near Me | Hoosier Softball Diamond Directory",
     "blurb": "Find a batting cage or training facility near you \u2014 Indianapolis, Fort Wayne, Evansville, South Bend and Goshen. Hours, prices, and what each one is good for.",
     "keys": "cages"},
    {"id": "best-bat", "url": "best-bat.html", "label": "Best Bats",
     "title": "Best Fastpitch Softball Bat (2026\u201327) | Hoosier Softball Diamond Directory",
     "blurb": "The best fastpitch softball bats by age: drop -10 and -11 picks, prices, and which bats to skip.",
     "keys": "best bat fastpitch"},
    {"id": "bat-sizing", "url": "bat-sizing.html", "label": "Bat Sizing",
     "title": "Fastpitch Bat Sizing Guide: Length, Drop & Weight by Age | Hoosier Softball Diamond Directory",
     "blurb": "Size a fastpitch bat by age and height, understand drop weight, and pick the right length the first time.",
     "keys": "bat sizing"},
    {"id": "first-season", "url": "first-season.html", "label": "First Season",
     "title": "Your Daughter's First Season: A Parent's Guide to Fastpitch | Hoosier Softball Diamond Directory",
     "blurb": "Rec vs travel, evaluations, and what she actually needs \u2014 a parent's guide to a first fastpitch season.",
     "keys": "first season"},
    {"id": "how", "url": "how.html", "label": "How It Works",
     "title": "How Hoosier Softball Diamond Directory Runs | Hoosier Softball Diamond Directory",
     "blurb": "How this Indiana youth softball directory runs \u2014 the pages, the affiliate model, and the sister baseball site.",
     "keys": "how"},
    {"id": "privacy", "url": "privacy.html", "label": "None",
     "title": "Privacy Policy | Hoosier Softball Diamond Directory",
     "blurb": "What Hoosier Softball Diamond Directory collects (nothing, directly) and how to reach us.",
     "keys": "privacy"},
    {"id": "disclosure", "url": "disclosure.html", "label": "None",
     "title": "Affiliate Disclosure | Hoosier Softball Diamond Directory",
     "blurb": "How Hoosier Softball Diamond Directory earns from gear links \u2014 and what it does not earn yet.",
     "keys": "disclosure"},
]

def main():
    # home (search registry covers all planned pages; tiles only render existing ones)
    home = home_body()
    page("index.html",
         PAGES[0]["title"], PAGES[0]["blurb"], home,
         extra_head="")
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

    page("how.html",
         "How Hoosier Softball Diamond Directory Runs | Hoosier Softball Diamond Directory",
         "How this Indiana youth softball directory runs \u2014 the pages, the affiliate model, and the sister baseball site.",
         prose_page("Behind the curtain", "How this site runs",
                    "One boring niche \u2014 Indiana youth softball \u2014 searched by parents every single day. A small directory that answers those searches a couple of pages at a time, and earns from the gear and booking links on those pages. Here\u2019s the whole machine, including the part that never runs without you.",
                    HOW_PROSE))

    page("privacy.html",
         "Privacy Policy | Hoosier Softball Diamond Directory",
         "What Hoosier Softball Diamond Directory collects (nothing, directly) and how to reach us.",
         prose_page("Site info", "Privacy Policy",
                    "Last updated: November 30, 2026. Short version: this site does not collect your personal information directly, and it does not sell or share anything for marketing.",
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

    # robots + sitemap + readme
    write_raw("robots.txt",
              f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
    # tournament + gear pages
    hub = tournament_body(
        TOURNAMENTS,
        "Indiana Youth Softball Tournaments 2027",
        "2027 Indiana youth softball tournaments: Grand Park, USSSA and USA Softball events, PGF and NSA showcases and more \u2014 fees, ages, and formats. Search by town or month.",
        "26 tournaments listed now \u2014 January to October 2027, Fort Wayne to Evansville. Fees and dates change; confirm on the registration link before you enter.")
    page("tournaments.html",
         "Indiana Youth Softball Tournaments 2027 | Hoosier Softball Diamond Directory",
         "2027 Indiana youth softball tournaments: Grand Park, USSSA and USA Softball events and more \u2014 fees, ages, and formats.",
         hub)
    for age, label in [("10u", "10U"), ("12u", "12U"), ("14u", "14U")]:
        evs = [e for e in TOURNAMENTS if age in e["tags"]]
        body = tournament_body(
            evs,
            "Indiana %s Softball Tournaments 2027" % label,
            "2027 Indiana %s fastpitch softball tournaments \u2014 dates, fees, and how to pick one." % label,
            "%d %s tournaments listed now \u2014 verified on host and organizer pages Nov 30, 2026." % (len(evs), label))
        page("tournaments-%s.html" % age,
             "Indiana %s Softball Tournaments 2027 | Hoosier Softball Diamond Directory" % label,
             "2027 Indiana %s fastpitch softball tournaments: dates, fees, and how to pick one." % label,
             body)
    page("best-bat.html",
         "Best Fastpitch Softball Bat (2026\u201327) | Hoosier Softball Diamond Directory",
         "The best fastpitch softball bats by age: drop -10 and -11 picks, prices, and which bats to skip.",
         best_bat_body())
    page("bat-sizing.html",
         "Fastpitch Bat Sizing Guide: Length, Drop & Weight by Age | Hoosier Softball Diamond Directory",
         "Size a fastpitch bat by age and height, understand drop weight, and pick the right length the first time.",
         bat_sizing_body())

    urls = ["index.html", "tournaments.html", "tournaments-10u.html",
            "tournaments-12u.html", "tournaments-14u.html", "cages.html",
            "best-bat.html", "bat-sizing.html", "how.html", "privacy.html",
            "disclosure.html", "first-season.html"]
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
    dict(name="Confetti Classic", dates="Jan 2\u20133, 2027", month="January",
         city="Fort Wayne", facility="The Plex (Plex South)",
         ages="10U, 12U, 14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$575",
         link="https://www.commitbound.com/softball/tournaments/event/cw2myea3bamvk0ag3"),
    dict(name="The Big Chill", dates="Jan 8\u201310, 2027", month="January",
         city="Fort Wayne", facility="The Plex (Plex South)",
         ages="10U, 12U, 14U, 16U, 18U", tags=["10u", "12u", "14u"],
         org="USSSA", fee="$680",
         link="https://www.facebook.com/MadDogSportsLLC/posts/pfbid028nhGaym38WoP7cCDyg7FKBCc53gkYMmXkoV1mLyB4uoqqp4tw6zV24viywRFVKTpl",
         note="Flyer lists all six Plex winter events; registration via usssa.com."),
    dict(name="Ice Breaker Invitational", dates="Jan 22\u201324, 2027", month="January",
         city="Fort Wayne", facility="The Plex",
         ages="12U, 14U, 16U, 18U", tags=["12u", "14u"],
         org="USSSA (Qualifier)", fee="$680",
         link="https://www.commitbound.com/softball/tournaments/event/cw2myea8kwmedm963"),
    dict(name="7th Annual Early Bird", dates="Feb 27\u201328, 2027", month="February",
         city="Columbus / Greensburg", facility="Ceraland Sports Complex & Decatur County Youth Sports Complex",
         ages="8U\u2013HS", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/7th-annual-early-bird/",
         note="4 games guaranteed. Director: Jason Kleber."),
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
    dict(name="Go Bananas 4GG", dates="Apr 3\u20134, 2027", month="April",
         city="Evansville", facility="Deaconess Sports Park",
         ages="8U, 10U, 12U, 14U", tags=["10u", "12u", "14u"],
         org="USSSA", fee="$425",
         link="https://www.commitbound.com/softball/tournaments/event/cw5yyx3l3iauk6ieq"),
    dict(name="2nd Annual Wonder Woman Classic (NIT)", dates="Apr 16\u201318, 2027", month="April",
         city="Shelbyville", facility="Blue River Memorial Park & Sunrise Park",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="$415",
         link="https://infastpitch.usssa.com/event/2nd-annual-wonder-woman-classic-n-i-t/"),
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
    dict(name="USA Softball of Indiana Spring Starter", dates="Apr 24\u201325, 2027", month="April",
         city="Jasper", facility="Jasper Youth Sports Complex",
         ages="9U\u201314U", tags=["10u", "12u", "14u"],
         org="USA Softball", fee="$295\u2013$408",
         link="https://in.registerplay.com/pages/events",
         note="No gate fee. Teams must be sanctioned with USA Softball of Indiana."),
    dict(name="16th Annual Thunder Classic", dates="May 14\u201316, 2027", month="May",
         city="Seymour", facility="Freeman Field Complex, Kasting Park & Kessler Park",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$175\u2013$450",
         link="https://infastpitch.usssa.com/event/16th-annual-thunder-classic/",
         note="Director: Jason Kleber."),
    dict(name="USSSA Fastpitch Frenzy", dates="May 21\u201323, 2027", month="May",
         city="Shelbyville", facility="Shelbyville",
         ages="10U, 12U, 14U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="Check the registration page",
         link="https://www.commitbound.com/softball/tournaments/event/cw2myeccme2v0oq80",
         note="Pool play then single-elimination bracket."),
    dict(name="Indiana USSSA 8U\u201314U State Tournament (4X Points)", dates="June 4\u20136, 2027", month="June",
         city="Columbus / Greensburg", facility="Ceraland, Clifty Park, Lincoln Park, Dunn Stadium & Decatur County",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA (State Tournament)", fee="$450",
         link="https://infastpitch.usssa.com/event/indiana-usssa-state-championships-4/",
         note="Brackets seeded on points. Gate: weekend pass $25, daily $15, under 12 free."),
    dict(name="USSSA Marucci Softball Classic NIT 2X Points", dates="June 11\u201313, 2027", month="June",
         city="Shelbyville / Greenwood", facility="Blue River Memorial Park, Center Grove Lassie League, Sunrise Park & Shelbyville HS",
         ages="Check the registration page", tags=[],
         org="USSSA (NIT)", fee="$450",
         link="https://infastpitch.usssa.com/event/usssa-marucci-softball-classic/"),
    dict(name="PGF 12th Annual Top 50 Showcase", dates="June 11\u201313, 2027", month="June",
         city="South Bend", facility="South Bend (venue \u2014 confirm on the registration page)",
         ages="12U, 13U, 14U, 15U, 16U, 17U, 18U", tags=["12u", "14u"],
         org="PGF (Premier Girls Fastpitch)", fee="$820 per division",
         link="https://www.tourney-magic.com/softball/t/pgf-12th-annual-top-50-showcase-south-bend-in-2027-292c87f3"),
    dict(name="Northern Indiana C State (Friday Midday Start)", dates="June 18\u201320, 2027", month="June",
         city="Dyer", facility="Central Park & Heartland Sports Complex",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (State)", fee="$425",
         link="https://www.truetourney.com/event/northern-indiana-c-state-friday-midday-start-416090",
         note="3 games guaranteed. Director: Mark Feller."),
    dict(name="USA Softball Indiana Tri-State Region Championship", dates="June 19\u201320, 2027", month="June",
         city="Jasper", facility="Jasper",
         ages="Check the registration page", tags=[],
         org="USA Softball", fee="Check the registration page",
         link="https://in.registerplay.com/pages/events",
         note="2 pool to double elimination, 100 minutes for bracket play, 7-inning championship game."),
    dict(name="Bash Championships (BT Bash Tournaments)", dates="June 25\u201327, 2027", month="June",
         city="South Bend / Granger", facility="Multiple fields",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="BT Bash Tournaments (independent)", fee="$499",
         link="https://www.facebook.com/bashtournaments/posts/pfbid028u27DEbzJasMhPoyKFM9PTYWW7oWe9TKXGNiaZ9QDvJJzXC4YjGB51UgAb5ufiUxl",
         note="5-game guarantee, college camp and skills day June 24, two umpires per game, no pay at the plate."),
    dict(name="Shamrock Invitational (Friday Morning Start)", dates="July 9\u201311, 2027", month="July",
         city="South Bend", facility="Maurice Matthys Ball Park",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="USSSA (Qualifier)", fee="$475",
         link="https://www.truetourney.com/event/shamrock-invitational-friday-morning-start-416562",
         note="4 games guaranteed, pool to single elimination. Director: Mark Feller."),
    dict(name="Alliance Fastpitch Championship Series (AFCS)", dates="July 12\u201325, 2027", month="July",
         city="Westfield / Kokomo / Noblesville", facility="Grand Park, Championship Park & Noblesville Park",
         ages="10U\u201318U", tags=["10u", "12u", "14u"],
         org="Alliance Fastpitch", fee="$1,395\u2013$2,295",
         link="https://thealliancefastpitch.com/afcs-2027/",
         note="Qualification required \u2014 teams earn berths through Alliance league championships and qualifiers. 10U/11U/12U July 12\u201319; 16U/18U July 18\u201325; 14U dates not pinned down \u2014 confirm before you book. All athletes and coaches must be Alliance Fastpitch members."),
    dict(name="NSA Northern World Series", dates="July 13\u201318, 2027", month="July",
         city="Northwest Indiana", facility="Crown Point Sportsplex, Central Park (Dyer), Kesling Park (LaPorte), Rohrman Park (Schererville)",
         ages="8U\u201318U", tags=["10u", "12u", "14u"],
         org="NSA", fee="$900 ($600 entry + $300 deposit, includes gate)",
         link="https://nsanorth.com/products/2027-nsa-northern-world-series-fastpitch-tournament",
         note="~150+ teams expected. Entry deadline July 1, 2027. $100 early-payment discount if paid in full by Mar 10, 2027. All games Central Time."),
    dict(name="REC All Star State Championship", dates="July 23\u201325, 2027", month="July",
         city="Columbus", facility="Dunn Stadium",
         ages="8U\u201314U", tags=["10u", "12u", "14u"],
         org="USSSA", fee="$395",
         link="https://thetourneylist.com/tournaments/softball/rec-all-star-state-championship-027ee4f1b5",
         note="Director: John Reynolds."),
    dict(name="Great Lakes Premier Fall Showcase", dates="Oct 23\u201324, 2027", month="October",
         city="Westfield", facility="Grand Park, Greenwood Sports Park, Championship Park (Kokomo) & Monon Sports Complex",
         ages="12U\u201318U", tags=["12u", "14u"],
         org="Prep Fastpitch / D1 Fastpitch (showcase)", fee="12U $825; 14U $1,125; 16U\u201318U $1,195",
         link="https://www.prepfastpitchtournaments.com/page/show/9492246-great-lakes-fall-showcase",
         note="5 showcase games, 90-minute finish-the-inning, college coaches in attendance. Limited to ~140 teams."),
]

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "October"]

def _js_str(s):
    return s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")

def tournament_script(events):
    items = ",\n        ".join(
        '{ name: "%s", dates: "%s", month: "%s", city: "%s", facility: "%s", ages: "%s", org: "%s", fee: "%s", link: "%s", note: "%s" }'
        % (_js_str(e["name"]), _js_str(e["dates"]), e["month"], _js_str(e["city"]),
           _js_str(e["facility"]), _js_str(e["ages"]), _js_str(e["org"]),
           _js_str(e["fee"]), _js_str(e["link"]), _js_str(e.get("note", "")))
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
          '<p class="note">' + esc(e.org) + ' &middot; Ages: ' + esc(e.ages) + '</p>' + note +
          '<div class="cardfoot"><span class="fee">' + esc(e.fee) + '</span>' +
          '<a class="afflink" href="' + esc(e.link) + '" target="_blank" rel="noopener">Register &rarr;</a></div></article>';
      }
      function render() {
        var q = (document.getElementById("tsearch").value || "").trim().toLowerCase();
        var m = document.getElementById("tmonth").value;
        var hits = EVENTS.filter(function (e) {
          var hay = (e.name + " " + e.city + " " + e.facility + " " + e.org + " " + e.ages).toLowerCase();
          return (!q || hay.indexOf(q) !== -1) && (m === "all" || e.month === m);
        });
        document.getElementById("tgrid").innerHTML = hits.map(card).join("") ||
          '<div class="empty">No tournaments match that search yet &mdash; that search is exactly the kind of event this site adds next.</div>';
        document.getElementById("tcount").textContent = hits.length + (hits.length === 1 ? " tournament" : " tournaments") + " listed";
      }
      document.getElementById("tsearch").addEventListener("input", render);
      document.getElementById("tmonth").addEventListener("change", render);
      document.getElementById("tclear").addEventListener("click", function () {
        document.getElementById("tsearch").value = "";
        document.getElementById("tmonth").value = "all";
        render();
      });
      render();
    </script>""" % items

def tournament_body(events, title, lede, count_note):
    opts = "".join('<option value="%s">%s</option>' % (m, m) for m in MONTHS)
    return f"""<section class="page active" data-page="tournaments">
        <div class="crumb">Directory</div>
        <h1 class="pagetitle">{title}</h1>
        <p class="lede">{lede}</p>
        <div style="height:16px"></div>
        <div class="searchbar">
          <input type="search" id="tsearch" placeholder="Search by town or tournament &mdash; try &ldquo;Grand Park&rdquo;, &ldquo;USSSA&rdquo;, &ldquo;Evansville&rdquo;&hellip;" aria-label="Search tournaments" />
          <select id="tmonth" aria-label="Filter by month" style="border:1px solid var(--line);border-radius:8px;padding:9px 12px;background:var(--bg);color:var(--ink);font:inherit;min-height:40px;">
            <option value="all">All months</option>
            {opts}
          </select>
          <button class="btn ghost" type="button" id="tclear">Clear filters</button>
        </div>
        <p class="resultcount" id="tcount"></p>
        <div class="grid" id="tgrid"></div>
        <p class="note" style="margin-top:10px;">{count_note}</p>
        <section class="block">
          <h2>How to pick a tournament</h2>
          <p class="sub">Four questions before you enter: is it a qualifier or a state event (points matter for seeding), how many games are guaranteed, what does the gate cost a family for the weekend, and how far is the drive from your fields. A $450 entry with a $25 gate and a two-hour drive is a different weekend than a $450 entry with free gate ten minutes away.</p>
        </section>
      </section>""" + tournament_script(events)

# --- gear pages ---------------------------------------------------------------
# Source: research/gear.md (verified Nov 30, 2026 at Dick's / manufacturer pages).
BATS = [
    dict(name="2027 Easton Ghost OG", drops="-10 / -11 (balanced); -9 / -8 (end-loaded)",
         price="$449.99", tag="New flagship",
         why="Released June 2026 as the new Ghost flagship. Double Barrel construction, bigger sweet spot, less break-in sting than past Ghosts. BatReviews&rsquo; #1 2027 fastpitch bat (9.4/10). 4.9 stars / 38 reviews at Dick&rsquo;s.",
         best="Power hitters; the most-hyped bat of the 2027 season. 12U/14U in -10/-11.",
         link="https://www.dickssportinggoods.com/p/easton-ghost-og-fastpitch-bat-2027-11-26easwsofttwllu8qcemy/26easwsofttwllu8qcemy"),
    dict(name="2026 Easton Ghost Advanced", drops="-11 / -10 (balanced); -9 / -8 (end-loaded)",
         price="$399.98 (sale; $499.99 MSRP)", tag="Best overall",
         why="Third-generation Double Barrel 3 + Sonic Comp Max composite; the exit-velocity benchmark in travel ball, high school, and NCAA dugouts. JustBats&rsquo; #1 overall for 2026&ndash;27. BatReviews 9.3/10.",
         best="The default recommendation for serious travel players. 12U/14U in -10/-11; stronger hitters move to -9/-8.",
         link="https://easton.rawlings.com/s/rawlings-consolidated/product/E00711884.html"),
    dict(name="2027 Louisville Slugger LXT", drops="-11 / -10 / -9",
         price="$399.99", tag="Best balanced",
         why="Revamped PBF-X single-wall composite barrel, balanced swing weight, two-piece construction. Louisville&rsquo;s volume workhorse &mdash; forgiving, fast through the zone, big sweet spot. JustBats ranks it with the Ghost Advanced as best overall.",
         best="Contact hitters and all-around players who want pop without sacrificing bat speed. 10U/12U/14U &mdash; the safest pick across all three age groups.",
         link="https://www.dickssportinggoods.com/p/louisville-slugger-lxt-fastpitch-bat-2027-11-26louwsoft9izb1i6fsfu/26louwsoft9izb1i6fsfu"),
    dict(name="2026 Louisville Slugger Kryo", drops="-11 / -10 / -9 / -8",
         price="$349.99 (sale; $449.95 MSRP)", tag="Slappers&rsquo; favorite",
         why="GO-EX1 gapped-wall barrel + VTX connection + XPND end cap &mdash; Louisville&rsquo;s largest fastpitch sweet spot. Bat Digest&rsquo;s #1 of 70 bats at -11. 4.9 stars / 28 reviews at Dick&rsquo;s (-11); 4.8 stars / 55 reviews (-10).",
         best="Slappers and contact hitters in -11; power hitters in -9/-8. 10U/12U in -11 is its sweet spot.",
         link="https://www.dickssportinggoods.com/p/louisville-slugger-kryo-fastpitch-bat-2026-11-25louwsoftkryfp112eti/25louwsoftkryfp112eti?recid=DS_PDP_YMAL_1"),
    dict(name="2026 DeMarini CF", drops="-11 / -10 / -9 / -8",
         price="$399.99", tag="Most consistent",
         why="Paraflex Plus composite barrel, balanced swing, the most consistent feel in the lineup year after year. DeMarini describes the -11 as &ldquo;preferred by young contact hitters and slappers.&rdquo; Note: the 2025 CF is a closeout at ~$125 in some shops &mdash; same feel, much cheaper.",
         best="Contact hitters, slappers, players who value barrel control. 12U/14U staple in -10/-11.",
         link="https://www.dickssportinggoods.com/p/demarini-cf-fastpitch-bat-2026-11-25demwsoftcf112026bee/25demwsoftcf112026bee"),
    dict(name="2026 Rawlings Mantra", drops="-11 / -10 / -9",
         price="$399.99 list (street deals $180&ndash;$230)", tag="Best value flagship",
         why="Two-piece composite with a big sweet spot and strong gap power at a street price well under the other flagships. Bat Digest grade A- at -11.",
         best="Families who want flagship feel without flagship price. 10U/12U in -11; 14U in -10.",
         link="https://www.dickssportinggoods.com/p/rawlings-mantra-fastpitch-bat-2026-10-25rawwsoftmntr10fpiuy/25rawwsoftmntr10fpiuy"),
]

def best_bat_body():
    cards = ""
    for b in BATS:
        cards += f"""<article class="card pick">
          <div><span class="tag red">{b["tag"]}</span></div>
          <h3>{b["name"]}</h3>
          <p class="meta">Drops: {b["drops"]}</p>
          <p class="why">{b["why"]}</p>
          <p class="note"><strong>Best for:</strong> {b["best"]}</p>
          <div class="cardfoot"><span class="price">{b["price"]}</span><a class="afflink" href="{b["link"]}" target="_blank" rel="noopener">Check price &rarr;</a></div>
          <p class="affnote">Price as seen Nov 30, 2026; it changes. Dick&rsquo;s links are plain shop links for now &mdash; the site&rsquo;s Dick&rsquo;s affiliate application is pending (see <a href="disclosure.html">disclosure</a>).</p>
        </article>
"""
    return f"""<section class="page active" data-page="best-bat">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Best Fastpitch Softball Bat (2026&ndash;27)</h1>
        <p class="lede">Six bats, all 2 1/4-inch barrel two-piece composites with USA Softball and USSSA fastpitch stamps. Prices are what Dick&rsquo;s showed on Nov 30, 2026 &mdash; they move, so check the link before you buy.</p>
        <div style="height:16px"></div>
        <div class="grid">
{cards}        </div>
        <section class="block">
          <h2>Younger or smaller hitters</h2>
          <p class="sub">If she is 8U&ndash;10U or still building swing speed, start lighter: the 2026 DeMarini Prism+ (-11, $399.99 list, 2025 closeouts ~$180) is the best first composite for 8U&ndash;12U; the 2027 Louisville Slugger Aura (-12, $249.95) is the best youth pick under $250; the 2026 DeMarini Zenith (-13) is the lightest drop in the line for the youngest players; and the 2026 Rawlings Eclipse (-12) is a one-piece alloy starter for a first season. New for 2027 and worth a look once prices settle: Rawlings Halo ($399.99), DeMarini Future ($449), Louisville Slugger Kryo 2, and Marucci Asura Lux/Rise ($380&ndash;$399).</p>
        </section>
        <section class="block">
          <h2>What to buy by age</h2>
          <p class="sub"><strong>10U:</strong> Prism+ (-11), Aura (-12), Ghost Advanced -11, Kryo -11 &mdash; most play a 30&quot; at -11 or -12. <strong>12U:</strong> Ghost Advanced -10/-11, Kryo -11, LXT -10/-11, CF -11/-10, Mantra -11. <strong>14U:</strong> Ghost OG -10, Ghost Advanced -10, LXT -10, CF -10, Mantra -10, Kryo -10/-9. When between two lengths, go shorter &mdash; control beats reach. Full chart on the <a href="bat-sizing.html">bat sizing guide</a>.</p>
        </section>
      </section>"""

def bat_sizing_body():
    return """<section class="page active" data-page="bat-sizing">
        <div class="crumb">Gear guides</div>
        <h1 class="pagetitle">Fastpitch Bat Sizing Guide</h1>
        <p class="lede">Length by age and height, drop weight by age and strength, and how softball sizing differs from baseball. Get length from height first, then drop from age and strength &mdash; and when between two lengths, go shorter.</p>
        <div style="height:16px"></div>
        <div class="agegrid">
          <div class="agecard"><span class="age">8U</span><span class="level">Ages 7&ndash;8</span><dl><div><dt>Length</dt><dd>26&ndash;28&Prime;</dd></div><div><dt>Drop</dt><dd>-11 to -13</dd></div></dl><p class="tip">Coach pitch and first kid pitch. Keep it light so she can swing fast and learn good mechanics.</p></div>
          <div class="agecard"><span class="age">10U</span><span class="level">Ages 9&ndash;10</span><dl><div><dt>Length</dt><dd>28&ndash;29&Prime;</dd></div><div><dt>Drop</dt><dd>-11 to -12</dd></div></dl><p class="tip">Most popular size in the age band: 30&Prime; at -11 or -12. First real kid-pitch division, 35-foot distance.</p></div>
          <div class="agecard"><span class="age">12U</span><span class="level">Ages 11&ndash;12</span><dl><div><dt>Length</dt><dd>29&ndash;31&Prime;</dd></div><div><dt>Drop</dt><dd>-10 to -11</dd></div></dl><p class="tip">Most play 30&Prime; at -11 or -12. 40-foot pitching distance, 12-inch ball.</p></div>
          <div class="agecard"><span class="age">14U</span><span class="level">Ages 13&ndash;14</span><dl><div><dt>Length</dt><dd>30&ndash;32&Prime;</dd></div><div><dt>Drop</dt><dd>-9 to -10</dd></div></dl><p class="tip">The transition years. 43-foot distance. Stronger hitters move toward -9; most stay -10.</p></div>
        </div>
        <section class="block">
          <h2>Length and drop at a glance</h2>
          <table class="costs"><thead><tr><th>Age / division</th><th>Typical height</th><th>Bat length</th><th>Drop</th></tr></thead><tbody>
          <tr><td>5&ndash;7 (coach pitch)</td><td>3&prime;5&Prime;&ndash;4&prime;4&Prime;</td><td>24&Prime;&ndash;28&Prime;</td><td class="amt">-13 to -11</td></tr>
          <tr><td>8&ndash;9 (8U)</td><td>4&prime;0&Prime;&ndash;4&prime;9&Prime;</td><td>27&Prime;&ndash;30&Prime;</td><td class="amt">-12 to -10</td></tr>
          <tr><td>10&ndash;12 (10U/12U)</td><td>4&prime;6&Prime;&ndash;5&prime;3&Prime;</td><td>28&Prime;&ndash;31&Prime;</td><td class="amt">-12 to -9</td></tr>
          <tr><td>13&ndash;14 (14U)</td><td>5&prime;0&Prime;&ndash;5&prime;8&Prime;+</td><td>30&Prime;&ndash;33&Prime;</td><td class="amt">-11 to -9</td></tr>
          <tr><td>15+ (high school)</td><td>5&prime;2&Prime;&ndash;5&prime;10&Prime;+</td><td>32&Prime;&ndash;34&Prime;</td><td class="amt">-10 to -8</td></tr>
          </tbody></table>
          <p class="note" style="margin-top:10px;">Drop = length in inches minus weight in ounces (a 30&Prime; bat at 19 oz is a -11). Bigger number = lighter bat.</p>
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


if __name__ == "__main__":
    main()
