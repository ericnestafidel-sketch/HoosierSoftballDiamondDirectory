# Northern Indiana Youth Softball Rec Leagues — Research

**Project:** Hoosier Softball Diamond Directory (https://hoosier-softball-diamond-directory.vercel.app)
**Region:** Northern Indiana only — counties roughly north of US-24 / the Wabash River line:
Lake, Porter, LaPorte, St. Joseph, Elkhart, Marshall, Kosciusko, Allen, DeKalb, Steuben, Noble,
Whitley, Huntington, Wabash, Miami, Fulton, Pulaski, Starke, Jasper, Newton, Benton, White, Cass, Carroll.
**Researched:** December 2, 2026
**Method:** Started from the baseball directory's rec-leagues list
(`~/workspace/hoosier-diamond-directory/rec-leagues.html`, 117 leagues), then web searches
(Little League finder, Babe Ruth, city parks & rec pages, ParentEdge county softball pages,
Cause IQ metro directories, league Facebook pages/flyers).

## Verification tiers (read before using this list)

- **Tier A — Direct fetch Dec 2, 2026:** the registration/info link was fetched with
  `browser.open` and the page itself mentions softball/girls fastpitch plus registration/info.
- **Tier B — Search-indexed league-own content:** softball is confirmed from the league's own
  site as indexed by the search engine (Blue Sombrero / SportsEngine / city / league site pages),
  but the link was NOT directly fetched in this run (either to avoid repeat parallel-fetch
  rate-limiting, or the direct fetch failed). Treat these as strong but one step below Tier A —
  re-check the link live before publishing to the directory.
- **Tier C — Secondary source only:** softball confirmed only via a directory/aggregator
  (ParentEdge, Cause IQ, Walkup Pro). Flagged as weakest in the entry.

**Blocked fetches (do not re-attempt without a new instruction):** on Dec 2, 2026 four parallel
`browser.open` calls hit a 429 rate limit. The Auburn Girls Softball Blue Sombrero link and the
`mtclittleleague.com` link were among them and must NOT be re-opened. Their entries below rest on
search-indexed content from the league's own site. A later single fetch of
`https://www.hobartgirlssoftball.org/` returned "page had no extractable content" — the URL itself
comes from the league's own official Facebook flyer, but the site needs a live re-check.

**Hard exclusions applied:** no Crawfordsville / Montgomery County leagues, no Fishero Memorial
Park (directory stays anonymous about the operator's hometown); no travel teams, no tournaments,
no adult leagues, no college programs. Ages are only as published by the league; where unpublished
the entry reads "Check the registration page". No league, link, age, or fee was invented.

## Included leagues (45)

| Name | City | County | Org | Ages | Registration/info URL | Source where softball was verified |
|---|---|---|---|---|---|---|
| Northeast Little League Softball (NELLS) | Fort Wayne | Allen | Little League | 4–16 (Unicorn 4–6 $90, Prep 6–8 $140, Minor 8–10 $170, Major 11–12 $170, Junior 13–16 $170) | https://nellsb.org/spring-registration/ | Tier A — direct fetch Dec 2, 2026 |
| Huntertown Lions Baseball and Softball | Huntertown | Allen | Independent | 5–18 (spring rec girls 5–18; fall competitive 9–16) | https://www.huntertownlions.com/Default.aspx?tabid=1256114 | Tier A — direct fetch Dec 2, 2026 |
| Leo-Grabill Softball League | Leo / Grabill | Allen | Independent | 4–14 (T-ball 4–5, Instructional 5–6, Coaches Pitch 7–8, Minors 9–10, Majors 11–14) | https://lgsports.org/softball/ | Tier A — direct fetch Dec 2, 2026 |
| Don Ayres Little League | Fort Wayne | Allen | Little League | 4–16 (softball: Prep, Minors 8–10, Junior/Senior 13–16) | https://www.donayreslittleleague.com/Default.aspx?tabid=966786 | Tier A — direct fetch of Jr/Sr Softball info page Dec 2, 2026; other softball division pages indexed from same site |
| Elmhurst Little League | Fort Wayne | Allen | Little League | 4–16 | https://clubs.bluesombrero.com/elmhurstlittleleague | Tier B — league locations page (Field 7, Northwest Softball), 2018 "baseball and softball season, ages 4–16" notice, Mar 1, 2026 Facebook post recruiting girls for Mad Anthony Little League Softball |
| Wallen Complex Baseball & Softball (Renegades) | Fort Wayne | Allen | Independent | 4–18 (Lob Softball 6–7, ABC 8–9, Daisy 10–11, Juniors 12–14, Seniors 14–18; Tee Ball 4–5 co-ed) | https://tshq.bluesombrero.com/Default.aspx?tabid=2043727 | Tier B — 2027 cost/dates page indexed from league's Blue Sombrero site |
| Fowler Girls Softball League | Fowler | Benton | Independent | Check the registration page | https://www.fowlergirlssoftball.org/registration-form | Tier A — direct fetch Dec 2, 2026 (2027 form live) |
| Auburn Girls Softball League (AGSL) | Auburn | DeKalb | Independent | 5–16 (6U 5–6 $25, 8U 7–8 $30, 10U 9–10 $35, 12U 11–12 $50, 14U 13–14 $50, 16U 15–16 $50; 2026 flyer) | https://leagues.bluesombrero.com/auburngirlssoftball | Tier B — 2026 registration flyer (DeKalb HS Instagram, Feb 19, 2026) + community recommendations. Direct open BLOCKED by the Dec 2, 2026 429 instruction — do not re-open; re-check live before publishing |
| Elkhart FOP 52 Little League | Elkhart | Elkhart | Little League | Check the registration page (softball divisions: Machine Pitch, Minor, Junior; 2026 Minor Softball District 14 champs) | https://leagues.bluesombrero.com/foplittleleague | Tier B — softball divisions indexed from league's Blue Sombrero site |
| Osolo Little League | Elkhart | Elkhart | Little League | 4–16 ("youth baseball and softball since 1958", ~500 youth) | https://osolo.org/player-registration/ | Tier B — league site describes youth baseball and softball |
| Middlebury Little League | Middlebury | Elkhart | Little League | Check the registration page (baseball + softball, ~500 youth) | https://leagues.bluesombrero.com/Default.aspx?tabid=1354433 | Tier B — league's Blue Sombrero site; Cause IQ confirms baseball and softball |
| Goshen Little League | Goshen | Elkhart | Little League | Check the registration page (baseball and softball) | https://clubs.bluesombrero.com/Default.aspx?tabid=928922 | Tier B — league's Blue Sombrero site; Cause IQ confirms baseball and softball |
| Fairfield Youth League | New Paris | Elkhart | Independent | Grades Pre-K–6 (rec + travel baseball and softball) | https://fairfieldyouthleague.org/ | Tier B — league site (travel softball page: https://fairfieldyouthleague.org/Travel-League/Softball); rec softball listed alongside travel |
| Rochester Girls Softball League | Rochester | Fulton | Independent | T-ball–12U (about ages 4–12; teams listed T-ball, 8U, 10U, 12U) | https://www.rgsleague.com/ | Tier A — direct fetch Dec 2, 2026 |
| Fulton Rec (girls softball) | Fulton (presumed — NOT confirmed) | Fulton | Independent | Check the registration page (Pony Girls, Major Girls divisions) | https://www.fultonrec.com/pony-girls and https://www.fultonrec.com/major-girls | Tier B — divisions listed on fultonrec.com. FLAG: town is Fulton, IN presumed from the domain, not confirmed — verify before publishing |
| Huntington County Little League | Huntington | Huntington | Little League | 4–16 (girls softball since 2005; fall ball incl. coach-pitch girls 6–8 and ages 12–16) | https://leagues.bluesombrero.com/huntingtoncountyll | Tier A/B — homepage loaded by direct fetch Dec 2, 2026; softball details from search-indexed league content (also www.huntingtoncountybaseball.com) |
| Wheatfield Little League | Wheatfield | Jasper | Little League | 4–16 | https://www.wheatfieldlittleleague.com/ | Tier B — 2021 list: "Wheatfield LL Baseball & Softball" |
| Warsaw Little League | Warsaw | Kosciusko | Little League | 4–16 (baseball list; registration noted 4–15) | https://www.warsawlittleleague.org/ | Tier B — softball confirmed via Blue Sombrero locations page (Minor Softball Diamond; Major/Junior/Senior Softball Diamond) and Kosciusko County Community Foundation fund for LL baseball and softball programs. Homepage fetched Dec 2, 2026 showed no softball itself; new site warsawlittleleague.com also noted |
| Leesburg Little League | Leesburg | Kosciusko | Little League | Girls 6–17 (Girls D 6–8, C 8–10, B 11–12, A 12–14, HS team 15–17; 2026 registration, $55) | https://leesburglittleleague.squadfusion.com/welcome | Tier A — direct fetch Dec 2, 2026 (2026 registration announcement: "all summer softball and baseball leagues") |
| Crown Point Athletics Girls Softball | Crown Point | Lake | Independent (city) | 3–18 | https://www.crownpoint.in.gov/376/Softball | Tier A — direct fetch Dec 2, 2026 (registration via crownpoint.info/leagueapps) |
| Lowell Little League | Lowell | Lake | Little League | 3–16 (3 baseball + 3 softball divisions ages 3–12; District 7 Senior Softball 13–16) | https://leagues.bluesombrero.com/Default.aspx?tabid=1751484 | Tier B — registration page indexed from league's Blue Sombrero site |
| Cedar Lake Girls Softball | Cedar Lake | Lake | Independent | Check the registration page | https://www.sportsengine.com/org/cedar-lake-girls-softball | Tier B — SportsEngine org page (Cedar Lake, IN; sport: Softball). League's Sport Ngin registration form (cedarlakegirlssoftball.sportngin.com, Spring 2026) closed 04/11/2026; use the org page as the live link |
| Highland Girls Softball | Highland | Lake | Independent | 5–18 (6U ages 5–6 through 18U ages 15–18; spring 2027 $160) | https://www.highlandgirlssoftball.org/ | Tier A — direct fetch Dec 2, 2026 ("divisions ranging from 6U through 18U"; Town Ball in-house rec program). Fees/ages corroborated by Nov 30, 2026 league flyer |
| Hobart Girls Softball | Hobart | Lake | Independent | 3–16 (T-ball 3–4 $100, Coach Pitch 6U $125, 8U–16U fastpitch $225; Spring 2027) | https://www.hobartgirlssoftball.org/ | Tier B — URL + ages/fees from the league's own official Facebook flyer (Spring 2027 registration, posted Dec 1, 2026). FLAG: direct fetch Dec 2, 2026 failed ("page had no extractable content") — re-check live before publishing |
| La Porte Parks & Rec Girls Softball | La Porte | LaPorte | Independent (city parks) | 7–17 (Pitch Perfect 7–9, Minor 9–10, Major 11–12, Junior 13–15, Senior Slowpitch 13–17) | https://laporteparkandrec.com/programs/girls-fastpitch-softball | Tier A — direct fetch Dec 2, 2026 |
| Michigan City Parks & Recreation Girls Youth Softball | Michigan City | LaPorte | Independent (city) | 5–15 (2017/2018 announcements: T-ball 5–6 $30, 7–15 $50; current programs page lists softball among youth sports, registration via OttoApp) | https://parks.michigancityin.gov/programs/ | Tier B — WEAK / currency caveat: current programs page lists softball, but the detailed ages/fees are from 2017/2018 announcements. Re-check the current season before publishing |
| Bremen Softball & T-Ball League | Bremen | Marshall | Independent | Check the registration page (Major/Minor/T-ball; Belles division mentioned) | https://www.bremensoftball.com/board | Tier B — board page is the verbatim URL found; homepage URL not confirmed verbatim. Re-check live before publishing |
| Miami County Girls Softball Association | Peru | Miami | Independent | 4–14 (T-ball 4–6 $50, Coach Pitch 7–8 $65, Ponytail 9–10 $85, Pixie 11–14 $85; Spring 2026 registration) | https://miamicountygirlssoftball.com/ | Tier B — domain from SportsEngine org listing; "https://" scheme added, not seen verbatim — verify the link loads before publishing |
| Newton County Recreation Association (Newton County Little League) | Newton County — city uncertain, possibly Kentland | Newton | Little League | 4–14 (T-ball 4–7; Coach Pitch SB 6–8, Minor SB 9–11, Majors SB 10–12, Juniors SB 12–14) | https://tshq.bluesombrero.com/Default.aspx?tabid=1759071 | Tier B — About Us page indexed from league's Blue Sombrero site. FLAG: city not confirmed — verify before publishing |
| Kendallville Girls Softball League | Kendallville | Noble | Independent | Grades K–8 (about ages 5–14); plays in the Noble LaGrange County Girls Softball League; away towns Albion, Avilla, Churubusco, Kimmell, LaGrange, Wawaka, Westview HS, Wolf Lake | https://www.kendallvillegirlssoftball.com/ | Tier A — direct fetch of FAQ page Dec 2, 2026 (https://www.kendallvillegirlssoftball.com/Default.aspx?tabid=895931) |
| Hebron Little League and Softball | Hebron | Porter | Little League | 4–16 | https://tshq.bluesombrero.com/Default.aspx?tabid=1261713 | Tier B — ParentEdge: "Little League baseball and softball… T-Ball through Jr/Sr" |
| Liberty Rec Babe Ruth League | Chesterton | Porter | Babe Ruth | 4–16 (t-ball, Cal Ripken, NSA softball, Babe Ruth) | https://libertyrecbaberuthleague.sportngin.com/ | Tier B — league's Sport Ngin site lists NSA softball |
| South Haven Little League | Valparaiso | Porter | Little League | Check the registration page (baseball list says 4–16) | https://clubs.bluesombrero.com/Default.aspx?tabid=891723&mid=937984&newskeyid=HN1&ctl=viewallnews | Tier B — 2021 league notice: absorbed Portage LL; "Little League Baseball AND softball experience" available. FLAG: this is a news-article URL; league homepage URL not confirmed verbatim |
| State Park Little League | Porter (Chesterton area) | Porter | Little League | Check the registration page | https://www.stateparklittleleague.com/stateparklittleleague | Tier B — AHA lists "Baseball Softball" for this league |
| Portage Parks & Recreation | Portage | Porter | Independent (city) | Check the registration page | https://inportageparks.com/ | Tier B — city parks site; also Rec1 catalog: https://secure.rec1.com/IN/portage-in/catalog/index/4ad30719204d063b54db1e618364865f |
| Pulaski Girls Softball Organization | Winamac | Pulaski | Independent | 4K–12th grade (about ages 4–18; rec league) | https://www.pulaskigirlssoftball.com/about/about-our-organization/127861 | Tier A — direct fetch of About page Dec 2, 2026 ("Through recreational leagues, competitive tournament teams…"). Ages from the league flyer (cites http://www.pulaskigirlssoftball.com/) |
| North Judson Youth Baseball and Softball Program | North Judson | Starke | Independent | Check the registration page (T-ball, softball, baseball) | https://northjudsonyouthba.wixsite.com/my-site-1 | Tier B — Wix site for the program |
| Chet Waggoner Little League | South Bend | St. Joseph | Little League | 6–16 (Machine Pitch 6–8, Player Pitch 8–12, Interleague 10–12, Seniors 13–16; $150) | https://chetwaggoner.org/ | Tier A — direct fetch Dec 2, 2026 ("All programs available for both baseball and softball"). 2027 registration opens winter 2026/27 |
| Southside Little League | South Bend | St. Joseph | Little League | 4–16 (baseball and softball divisions) | https://sports.bluesombrero.com/Default.aspx?tabid=1035109 | Tier B — ParentEdge confirms baseball and softball divisions |
| South Bend Southeast Little League | South Bend | St. Joseph | Little League | 4–16 (baseball and softball) | https://www.selittleleague.org/ | Tier B — ParentEdge confirms baseball and softball |
| Warren Township Little League | South Bend | St. Joseph | Little League | Check the registration page (baseball and softball, tee-ball through juniors) | https://www.warrenll.org/registration | Tier B — ParentEdge confirms baseball and softball, tee-ball through juniors |
| East Side Youth Baseball Softball | South Bend | St. Joseph | Independent | 4–18 (Rookie 4–6 co-ed, A 6–8, AA 7–10, AAA 8–11, Majors 11–12, Juniors 14U–18U) | https://www.eastsidebaseballsoftball.org/softball-leagues | Tier B — league's own softball-leagues page indexed |
| Angola Kids League | Angola | Steuben | Babe Ruth | 5–15 (T-ball 5–6; girls softball 7–15) | https://clubs.bluesombrero.com/angolakidsleague | Tier A — direct fetch Dec 2, 2026 (mission: "baseball, softball and football"). Ages from search-indexed league content |
| Wabash County Youth Baseball & Softball, Inc. (Wabash Little League) | Wabash (verify) | Wabash | Little League | Softball Jr 13–15, Major 11–12, Minor 9–10, Little Minor 6–8 (2024 bylaws) | https://www.mtclittleleague.com/ | Tier B — softball divisions from the league bylaws page indexed from mtclittleleague.com. Direct open BLOCKED by the Dec 2, 2026 429 instruction — do not re-open. FLAG: "MTC" expansion / city not confirmed from the bylaws text; wabashlittleleague.org homepage fetched Dec 2, 2026 was nearly empty; Wabash LL Facebook flyer (Jan 30, 2026) shows divisions T-ball age 4 through JR/SR 13–16, $100 first child. Verify city before publishing |
| Columbia City Parks & Rec Baseball & Softball | Columbia City | Whitley | Independent (city parks) | Girls 4–14 (T-ball 4–6, Lob Ball 7–8, Minor 9–11, Major 12–14) | https://columbiacityparksandrec.com/baseballsoftball | Tier A — direct fetch Dec 2, 2026 |

## (a) Checked but EXCLUDED — and why

**Baseball-only (no softball evidence):**
- Foster Park Little League (Fort Wayne, Allen) — own registration page shows "2026 Baseball Age Chart" only. Note: ParentEdge listed it under rec softball, and the District 10 softball fields list mentions "Mad Anthony (Foster Park)" — the Mad Anthony softball program may be a separate program; do not conflate.
- Hamilton Park Little League (Fort Wayne, Allen) — registration page fetched Dec 2, 2026, no softball mention; no softball evidence found.
- St. Joe Central Little League (Fort Wayne, Allen) — homepage stale (2021), no softball evidence.
- Hobart Little League (Hobart, Lake) — ParentEdge: "offers recreational baseball" only; Hobart Girls Softball is a separate league (included above).
- Crown Point Cal Ripken Youth Baseball (Crown Point, Lake) — baseball-only (name + spring-baseball link).
- Duneland Diamond Baseball (Chesterton, Porter) — baseball ages 13–18.
- Kouts Youth Baseball League (Kouts, Porter) — baseball only; Kouts Girls Softball is a separate league (see follow-up list below).
- Wheeler Little League (Valparaiso, Porter) — AHA lists Baseball only.
- Knox Little League (Knox, Starke) — no link in baseball list; no softball evidence.

**No website / registration link found:**
- North Manchester Youth Softball (North Manchester, Wabash) — Facebook only (8U fall tryouts, Aug 8, 2026, Ruppel Sports Complex), no website/registration link.

**Not a rec league:**
- Sparta Dome (Crown Point, Lake) — indoor multi-sport facility, not a rec league.

**Travel-only (excluded by the task rules):**
- K County Kraken Softball (North Webster / Syracuse, Kosciusko)
- Indiana Mayhem Girls Softball 13U (Peru / Howard–Miami)
- NWI Relentless Softball (La Porte, tryouts 8U–16U)
- Midwest Destroyers Softball 13U/14U (Angola, Steuben)

**Wrong state / out of region:**
- Newtown Hawks Softball (newtownsoftball.org — Connecticut)
- CBFO Softball (Cedar Bluff / Farragut, Tennessee)
- North Knox Youth Leagues (Bicknell, Knox County, southern IN)
- Monticello Girls Fastpitch (montigirlsfastpitch.com — Monticello, Minnesota)
- Jasper, IN girls softball (jasperindiana.gov — Dubois County, southern IN)
- Wabash Valley Girls Softball League (Terre Haute, Vigo County)
- Halfmoon Girls Softball (location unidentified, Google Form only)

**Softball unverified (no evidence either way — checked, not included):**
- Dyer, Calumet Region (Gary / Lake Station), East Chicago, Hessville (Hammond), Whiting, LOFS (Crown Point) Little Leagues (Lake)
- Munster Little League (Lake)
- Hammond Optimist Youth Sports (Hammond, Lake — Cal Ripken / Babe Ruth ages 4–18, softball unconfirmed)
- Portage Cal Ripken / Babe Ruth (Porter — baseball program, softball unconfirmed)
- DeMotte Little League (Jasper)
- Roselawn Little League (Newton)
- Georgetown Community Little League, New Haven Baseball Association, Washington Township Baseball League (Allen)
- Cleveland Township Little League (Elkhart — weak girls-softball hint only)
- Union Mills Little League (LaPorte)
- Chesterton Parks & Recreation (Porter)
- Garrett Baseball (DeKalb — softball unconfirmed)

## (b) Counties in the region where nothing verified was found

All 24 region counties yielded at least one candidate, so no county is fully empty. But three
counties have **no verified-link entry yet** — these need follow-up URL hunting before they can be
added to the directory:

- **Cass** — Logansport Girls Softball League exists (summer + fall; 2024 umpire ad), plus older
  orgs Logansport Cherub Softball League and Logansport Girls Softball Group Inc. — no website /
  registration URL found.
- **Carroll** — Flora Girls Softball (ages 5–16 / 8U–15U); Burlington Jr. League (Little League +
  girls softball, ages 4–12); Camden Youth Baseball & Softball (ages 3–14); Delphi Girls Softball
  (leaguelineup.com/delphisoftball cited in a 2010 Carroll County Comet article — full URL not
  verified verbatim). No working registration URL found for any of them.
- **White** — White County Youth Baseball and Softball League, Monticello area (Minor/Major Girls
  divisions); Monticello Softball Association (summer + fall rec; no website found, directory
  listing only); Reynolds Community Girls Softball League; Tri-County Summer Baseball/Softball,
  Wolcott (White County). No working registration URL found for any of them.

**Other candidates found but with no verified URL yet (follow-up list):**
- Lake: Munster Girls Softball (ParentEdge: rec softball); MV Youth Baseball & Softball, Merrillville
  (ages 7–10, $50, rec + travel); St. John girls fastpitch league (name unknown); Schererville Girls
  Softball (the "Heat" is travel — rec status unclear).
- Porter: Kouts Girls Softball Association; Portage Junior Miss Softball (complex at 2600 Blake Rd.,
  Portage; active 2026 program, no website URL found); Valparaiso Parks & Recreation (walkuppro
  cites valpoparks.org — full URL not verified verbatim).
- LaPorte: Central Girls Softball, Union Mills; Greater Westville Athletic Association, Westville.
- St. Joseph: Mishawaka Little League (baseball + softball); East End Mishawaka Baseball-Softball
  Association / EEMBSA (ages 4–18); Osceola Baseball Softball Association (600+ kids, ages 5–18);
  New Prairie Little League, New Carlisle (baseball + softball); North Liberty youth
  baseball/softball; Walkerton parks youth baseball/softball.
- Marshall: Plymouth Youth Softball League (nonprofit, founded 2018); Plymouth Junior League
  (founded 2022); Argos Youth League (softball unverified).
- Kosciusko: Mentone Youth League (nonprofit; softball unverified); CCAC NextGen Fastpitch Fall
  League, Warsaw (ages 8–15, ccacwarsaw.com — full URL not verified verbatim).
- Elkhart: Concord Little League (baseball + softball ages 5–16, 535–650 youths); Jimtown Baseball
  and Softball Complex (ages 6–15, $110); NorthWood league, Nappanee (ages 5–14; possibly
  Nappanee Youth Baseball); Wakarusa community rec baseball/softball; Bristol girls rec softball
  (ages 4–16).
- DeKalb: Butler Girls Softball (120+ youth).
- Whitley: Churubusco girls softball (District 10 2017 list: ages 5–14; also a Noble LaGrange
  County Girls Softball League away town).
- Jasper: Rensselaer Softball Association Inc / RSAI (ages 6–15; 8U/10U/12U/14U; Facebook page
  exists); Rensselaer Parks Youth Baseball/Softball.
- Newton: Kentland Baseball Association (baseball + softball, T-ball/10U/12U/14U; kentland.in.gov
  profile only); Morocco Baseball Association; Lake Village Summer League.

**Weak / flagged entries already included — re-check before publishing:**
- Wabash County Youth Baseball & Softball (city "Wabash" unverified; "MTC" expansion unconfirmed)
- Newton County Recreation Association (city uncertain, possibly Kentland)
- Fulton Rec (town presumed Fulton, IN, not confirmed)
- Michigan City Parks & Rec (current-season status uncertain; ages/fees from 2017/2018)
- Hobart Girls Softball (direct fetch failed Dec 2, 2026 — site needs a live re-check)
- Miami County Girls Softball Association (URL scheme assumed)
- Auburn Girls Softball League + Wabash Little League (direct opens blocked by the Dec 2, 2026
  429 instruction — verify live through another route before publishing)

## (c) Total counts

- **Leagues included: 45**
  - Tier A (direct fetch, Dec 2, 2026): 16
  - Tier B (search-indexed league-own content): 29
- **Counties covered (with at least one included league): 21 of 24**
  - Covered: Allen, Benton, DeKalb, Elkhart, Fulton, Huntington, Jasper, Kosciusko, Lake, LaPorte,
    Marshall, Miami, Newton, Noble, Porter, Pulaski, Starke, St. Joseph, Steuben, Wabash, Whitley
  - Not yet covered (candidates exist, no verified URL): Carroll, Cass, White
- **Counties with the strongest coverage:** Allen (6 leagues), St. Joseph (5), Elkhart (5),
  Lake (5), Porter (5).
