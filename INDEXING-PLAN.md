# Indexing plan — Hoosier Softball Diamond Directory

Goal: get indexed from day one. Search traffic is what converts; do not leave this for later.

## Once the site is live (Vercel deploy done)
1. Google Search Console: add the property `https://hoosier-softball-diamond-directory.vercel.app/` (URL-prefix), signed in as hoosierdiamonddirectory@gmail.com.
2. Take the HTML verification file Google gives, put it in the repo root, commit + push, then verify the property in Search Console. (Confirmed Nov 30, 2026: the softball property uses the SAME file as the baseball property — `googlee103a23f0f84c2b7.html`, contents `google-site-verification: googlee103a23f0f84c2b7.html` — the token is per Google account, not per property. File is in the repo root and pushed.)
3. Submit sitemap: `https://hoosier-softball-diamond-directory.vercel.app/sitemap.xml`.
4. Request indexing, PACED — start with the most important pages first.

## Indexing requests log
- Nov 30, 2026: sitemap submitted (14 pages discovered). Homepage indexing request hit "Quota Exceeded" — shared daily quota already used by the baseball directory property that day.
- Dec 1, 2026 ~9:30 AM EST: retry round 2. Signed in as hoosierdiamonddirectory@gmail.com, softball property only. Homepage URL Inspection: "URL is not on Google" / "URL is unknown to Google", last crawl N/A — request indexing returned "Quota Exceeded" ("Sorry--we couldn't process this request because you've exceeded your daily quota. Please try submitting this again tomorrow."). Tournaments page NOT attempted (stop rule on quota). No pages accepted Dec 1. Note: quota was already exhausted by 9:30 AM — the shared account quota appears to be consumed early each day, likely by the baseball property's requests; retry tomorrow and consider requesting before the baseball run if possible.
- Dec 2, 2026 ~9:31 AM EST: retry at Eric's ask — homepage hit "Quota Exceeded" again; tournaments.html and tournaments-10u.html NOT attempted (stop rule). Live-URL test passed — homepage is available to Google, just not indexed yet.
- Dec 3, 2026 ~5:00 PM EST: retry round 3. Signed in as hoosierdiamonddirectory@gmail.com, softball property only. Live-URL test passed at 5:04 PM — "URL is available to Google", "Page can be indexed" (still "not on Google / unknown to Google" in the index tab). Homepage indexing request hit "Quota Exceeded" again ("You've hit your daily limit... check back tomorrow"); tournaments.html and tournaments-10u.html NOT attempted (stop rule). No pages accepted Dec 3. Third straight quota refusal (Dec 1, Dec 2, Dec 3) — the shared account quota is spent before each softball attempt, including the afternoon slot after baseball's 4:00 PM run. No further retry scheduled on this run's authority.
- Dec 3, 2026 ~5:04 PM EST: round 3 result — live-URL test on homepage PASSED ("URL is available to Google" / "Page can be indexed"); homepage indexing request hit "Quota Exceeded" ("You've hit your daily limit... check back tomorrow"). /tournaments.html and /tournaments-10u.html NOT attempted (stop rule). Quota almost certainly spent by baseball's 4:00 PM run. Round 4 set for Dec 4 ~5:17 PM (cron softball-indexing-round4-dec4) — after the Dec 3 4:00 PM slots free up.
- Dec 4, 2026 ~5:17–5:20 PM EST: retry round 4. Signed in as hoosierdiamonddirectory@gmail.com, softball property only. Homepage URL Inspection: "URL is not on Google" / "Page is not indexed: URL is unknown to Google". Live-URL test PASSED again ("URL is available to Google" / "Page can be indexed"); homepage indexing request hit "Quota Exceeded" again — exact message: "Sorry--we couldn't process this request because you've exceeded your daily quota. Please try submitting this again tomorrow." /tournaments.html and /tournaments-10u.html NOT attempted (stop rule). No pages accepted Dec 4. FOURTH straight quota refusal (Dec 1, Dec 2, Dec 3, Dec 4) — the shared account quota is spent before every softball attempt, even in the afternoon slot after the Dec 3 slots should have freed. No further retry scheduled on this run's authority — per the round-4 body, do not schedule another retry on your own.
- Dec 7, 2026: PAUSE LIFTED in limited form (Eric-approved, via Directory Supervisor). SURGICAL Request Indexing only: homepage + one money page per week, once each, and only after a meaningful update. Never bulk, never repeat the same URL. First requests go out with the Friday Dec 11 run (homepage + best-bat.html — photos added Dec 7 = meaningful update). If a quota block hits even once on a surgical request, STOP that site's requests and report it to the Supervisor before retrying — do not bulk-retry. The old 1–2-pages-per-day pacing below is replaced by this surgical rule while it is in effect.

- Dec 11, 2026 (Friday link refresh): property available under hoosierdiamonddirectory@gmail.com. Homepage URL Inspection: "URL is on Google" / "Page is indexed" — homepage IS indexed. Surgical Request Indexing clicked once (homepage) -> "Quota Exceeded"; best-bat.html NOT attempted (stop rule), no retry. Overview: 0 clicks, indexing data processing. Reported to Directory Supervisor before any retry.

## Pacing (lesson from the baseball directory)
- Google discovered all 46 baseball pages from the sitemap but indexed only 1 at first.
- The daily indexing-request quota ran out after the homepage — the other 9 top pages got blocked.
- So: request 1–2 pages per day, in this order, and do not burn the quota on low-value pages:
  1. `/` (home)
  2. `/tournaments.html`
  3. `/tournaments-10u.html`
  4. `/tournaments-12u.html`
  5. `/tournaments-14u.html`
  6. `/tournaments-adult.html` (once live)
  7. `/best-bat.html`
  8. `/bat-sizing.html`
  9. `/cages.html`
  10. `/hotels.html` (once live)
  11. `/first-season.html`
  12. `/articles.html`
  13. `/article-2027-fastpitch-bats.html` (new articles join the queue after the core pages, 1–2 per day)
- Expect indexing to take weeks. Sitemap discovery does most of the work over time; manual requests just seed the top pages.

## Ongoing
- Keep `sitemap.xml` updated in build.py every time a page is added (it is generated from the BUILT set — verify the count after each build). Every new page goes in the sitemap the same day with an accurate lastmod.
- Every new page gets 2+ internal links from pages Google already crawls.
- Re-check indexing weekly (Fridays, alongside the baseball directory's weekly Search Console check): Indexing report (indexed vs not indexed), Performance (clicks/impressions), and any new coverage issues. Friday coverage triage stays read-only.
- Same-day Facebook/Pinterest posts for new pages.
- If a page is discovered but not indexed after 2–3 weeks, check it renders (real browser), check it is in the sitemap, and re-request it once.
