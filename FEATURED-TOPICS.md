# Featured-topic rotation — Hoosier Softball Diamond Directory

Every 10 days: take the NEXT topic, verify its page is current, feature it
on the home page above the tiles, post it to the Facebook Page. Never repeat
a topic within 8 weeks; after the list, use fresh angles.

## Rotation (in order)
1. Winter training at Indiana cages
2. 2027 tournament season preview
3. Bat sizing by age
4. Catcher's gear guide
5. Best glove guide
6. Tournament packing list
7. Spring season prep

## Log
- 2026-12-11 — #1 Winter training at Indiana cages
  (article-winter-cages-training.html). First run; no prior log existed.
  Spot-checked Dec 11: Upper Deck Fort Wayne hours 8am–10pm daily, Tanner
  Tee $99.99, SKLZ Quickster 7×7 net $169.99 — all still as published
  (prices as seen Dec 7, 2026 on the page); no stale fix needed. Featured
  block added to home page above the tiles (commit 124f318, verified live
  in rendered browser Dec 11). Facebook Page post Dec 11, 2026 (photo
  attached, fresh wording):
  https://facebook.com/61597019042883/posts/pfbid0B7oEiqhXayL7tkeAaY6cnvS9RoVKtkQbZHWD9izCkFjbXcCjKKcXGyGrgcBmYCGpl/
  No group share this run — same article already original-posted to
  Southern Indiana Softball Dec 7 (next there no earlier than Dec 22);
  other groups inside 15-day/decline windows.
  Next topic: #2 2027 tournament season preview.
- 2026-12-21 — #2 2027 tournament season preview
  (tournament-calendar.html). Spot-checked Dec 21: 8th Annual Holiday
  Classic Jan 1–3 Noblesville 8U–HS and Confetti Classic Jan 2–3 Fort
  Wayne 10U–18U confirmed on USSSA/CommitBound (fees $340–$590 / $575 as
  checked Dec 14). Stale fix: the four Dec 18–20 events had been played
  but still counted as upcoming — dropped them, count 178 → 174
  (January–October 2027) sitewide, expired the December deadline prose,
  and rolled This Weekend to Jan 1–3 (commits 71d08c8, b97be95; verified
  live in rendered browser Dec 21). Featured block on home page above
  the Start here tiles. Facebook Page post Dec 21, 2026 (photo attached,
  fresh wording, keyword first line):
  https://facebook.com/61597019042883/posts/pfbid05BntyjEryaopUyqQBBNJt2xd9BpvdqsYBcpkQ9Eow9Ectc2bgkynvE5j7FofBiLSl/
  No group share this run — Southern Indiana next eligible Dec 22,
  Indiana Fastpitch (1975116143044251) Jan 2, 266/125 originals still
  pending, newer groups reply-first only.
  Next topic: #3 Bat sizing by age.
- 2026-12-31 — #3 Bat sizing by age (bat-sizing.html).
  Re-verified Dec 31 against DeMarini/Louisville Slugger fastpitch
  sizing charts (8–9: 26–28", 10: 28–29", 11–12: 30–31", 13–14:
  31–32"; drop -12 ages 8–12, -11 ages 8–13, -10 from 12, -9 from 14)
  and USA Softball distances/balls (10U 35 ft/11", 12U 40 ft/12",
  14U 43 ft). Stale/contradictory tips fixed: 10U card no longer calls
  30" the most popular size, 12U tip now -11 (stronger 12s to -10),
  14U tip clarifies -9 is strong-14 only; checked-date source note
  added under the table. Featured block on home page above the Start
  here tiles replaced the 2027 tournament preview (commit 86bc250;
  verified live in rendered browser Dec 31, old block gone).
  Note: build.py is behind the live HTML (Daily Trivia nav/search
  registry missing), so a full rebuild regresses pages — edits were
  applied to build.py AND directly to index.html/bat-sizing.html;
  do not commit a full rebuild until build.py catches up.
  Facebook Page post Dec 31, 2026 (real batter photo, fresh wording,
  keyword first line):
  https://facebook.com/61597019042883/posts/pfbid02cArDehTbczRSeQK2jjLhffv6nmDnTJzWsgtKmha41d68oNCzLS6GxXEH6QwgVRY2l/
  No group share this run — bat-sizing already Page-posted Dec 29
  evening, so a group original two days later would read as a repeat
  angle; hold group use for a later topic.
  Next topic: #4 Catcher's gear guide.
