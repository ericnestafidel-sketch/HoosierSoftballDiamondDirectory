# Competitor Review — What Successful Softball Directories Do (Dec 2, 2026)

Research by a subagent (web search + live page reads, Dec 2, 2026) plus the
fishing directory's new patterns (ranked best-of page, find-a-spot filter page,
JSON-LD on every page, Plan Your Trip blocks).

## Sites compared

- USSSA Indiana finder (infastpitch.usssa.com) — per-event pages with date,
  fee, ages, format, gate fee, venue address, director, per-event hotel links.
- SoftballTourneys Indiana page — 236 upcoming events across 54 cities from
  10 orgs; filters by age/date/org; entry fee on every listing; "This Weekend"
  badges; month grouping; Popular Cities; Recently Completed archive.
- Fastpitch360 (per-age pages), TrueTourney (per-age + sanction, spots-left),
  TravelTourney, CageList (distance/entry-fee filters).
- SoftballConnected — cautionary tale: its Indiana page lists only 3 events.
  Even established aggregators under-cover Indiana.
- Alliance AFCS pages, PGF Top 50 (1after7events), ID Camp Finder (Indiana
  camps), EverySoftballGirl (sanctioning guide, recruiting guide),
  fastpitch.dev (rulebook directory), Diamond Deals (bat-stamp tables),
  NextAthletix / Forged Pitch Lab (practice plans).

## Implemented Dec 2, 2026 (commit: see git log)

1. **Tournament finder on the hub** — age (10U/12U/14U), region
   (Northern/Central/Southern Indiana), and sanction filters added to
   tournaments.html, on top of the existing text search + month filter.
   Built from the existing verified TOURNAMENTS data; region/sanction derived
   in build.py (CITY_REGION, sanction_of). Age pages and adult page unchanged.
   Functional-tested in node: all 26 events, 12U=22, 14U=22, North=8,
   Central=14, South=4, USSSA=19, NSA=1, 12U+July=4, USSSA+North=5.
2. **Exposure & showcase page** — exposure.html: PGF Top 50 Showcase
   (Notre Dame, June 11–13, 2027), AFCS (Westfield/Kokomo, July 12–25),
   USSSA Great Lakes Nationals (Evansville, July 5–10), USSSA State
   Championships (Columbus, June 4–6), NSA Northern World Series
   (Crown Point, July 13–18); plus winter college prospect camps at
   Indiana State ($290, Jan 17), Indiana Wesleyan ($95–$215, Jan 23),
   IU ($205.50, Jan 30); plus a "how exposure works" note (NCAA D1 contact
   period June 12–July 31, 2027) and a 4-question FAQ with FAQPage JSON-LD.
   All facts verified Dec 2 on organizer/school camp pages.
3. **Sanctioning-body guide** — sanctions.html: USA Softball vs USSSA vs NSA
   vs PGF vs Alliance (+ Triple Crown), with a bat-stamp table (USA, USSSA
   1.20 BPF, NSA 2012, PGF, Alliance, NFHS, NCAA, Little League) and
   "which one should your team choose" questions. Facts checked against
   EverySoftballGirl's guide, the Alliance rulebook page, and bat-stamp
   guides (Direct Sports, MavTrax, Diamond Deals).
4. **JSON-LD on every page** — WebPage schema (name, description, URL,
   isPartOf WebSite) added in build.py page(), so all 23 pages carry it.
   Exposure page also carries FAQPage schema.

## Deliberately NOT implemented

- **Live scores / schedules / brackets** (Tourney Machine, Exposure Events):
  needs live feeds; a static site would publish stale scores.
- **Team/player rankings, player profiles** (USSSA points, Alliance ratings,
  NCSA/CommitBound): needs logins/paid data and names individual youth
  players — against the no-naming-kids rule.
- **Accounts, saved searches, alerts, apps, registration/payments**: needs
  logins; we link out, we don't transact.
- **Live "spots left" counts**: decays daily; only state "sold out" when
  verified on the official page at refresh time.
- **Tryout board naming players / "looking for a team" posts**: tryouts live
  as short-lived Facebook flyers; near-weekly curation needed. The baseball
  directory shipped a tryouts page Dec 2 (commit 09a641c: 2 verified open
  roster spots + 7 programs to watch) — worth copying for softball when
  tryout season approaches (summer 2027), since most 2027 tryouts already
  happened by December.
- **Rec-league finder + age-eligibility chart**: real gap for first-season
  families, but needs per-city league verification (Little League finder,
  parks departments) — a spring 2027 job, one verification pass per league.
- **Drills / practice plans by age, recruiting timeline guide**: original
  writing, no live data — good weekly-article material, not a directory page.
- **Full coverage expansion (NSA/USA/Grand Slam/NCS events, 8U/16U/18U)**:
  the finder now handles any sanction, but the underlying list is still
  USSSA-heavy (19 of 26). Expanding the list needs a fresh verification pass
  over the other organizers' 2027 schedules plus a weekly refresh cadence.
- **Email capture / newsletter**: Eric chose SKIP Dec 2 (baseball chat) —
  no newsletter, Mailchimp, or Google Form for now.

## Gaps needing Eric's decision

- None blocking. The tryouts page and rec-league finder are the two
  follow-ups worth his call on timing (both are seasonal: tryouts summer,
  rec leagues spring).
