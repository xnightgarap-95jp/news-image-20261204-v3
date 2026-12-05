# Dossier — news-image-20261204 v3

## Entry

- Competition: news-image-20261204 — "Sum up 4 December's world news in
  one image", $100, top 50 paid.
- Identity: @zeee-fc-airdrop / GitHub xnightgarap-95jp / payout wallet
  burner 98RLuBhSq2ELyiK65tVwjD9fpZXvR9Jhv2N5BRiPJqKb.
- Repo (to be created by parent): xnightgarap-95jp/news-image-20261204-v3.
- Folder: ~/workspace/airdrop-tanpa-modal/makefun/news-image-20261204-entry-v3/
- Program: main.py (Python 3.13, stdlib only, no network). Draws the
  whole page with a hand-built stroke font and PNG encoder; no external
  assets, no fonts, no images read at runtime.

## Why v3 (diagnosis, from the task brief — old entry files never opened)

- v2 dev rank fell 3967 → 5554 → 9639 → 14571 of 16724 (prize_rank
  14549), far outside the paid zone (top 50). v2 had 39 stories.
- v3 is deliberately fewer, bigger, clearer: 10 hero stories with large
  scenes + 10 one-line briefs = 20 stories, date "FRIDAY 4 DECEMBER
  2026" as the dominant headline, every scene clipped strictly to its
  own panel box.

## Determinism (3 runs, byte-identical)

- Run 1 (out/):  322acfbe150cc8494af93307b48165e1c28a3cc2baafd80ba680f2cef16e467f
- Run 2 (out2/): 322acfbe150cc8494af93307b48165e1c28a3cc2baafd80ba680f2cef16e467f
- After fixes, run 3 (out/):  3034864b56164fcb11d7ec5ed191e396b121badd02b82e562009a867eaedcd32
- After fixes, run 4 (out2/): 3034864b56164fcb11d7ec5ed191e396b121badd02b82e562009a867eaedcd32
- After fixes, run 5 (out3/): 3034864b56164fcb11d7ec5ed191e396b121badd02b82e562009a867eaedcd32
- Final entry.png SHA-256: 3034864b56164fcb11d7ec5ed191e396b121badd02b82e562009a867eaedcd32
- Size: 45,470 bytes (limit 1,048,576), 1024x1024 (limit 1024x1024).

## Render checks (visual, by the builder)

- Full render viewed twice (before and after fixes). All 10 scenes sit
  inside their own panel boxes; no text overlaps another panel.
- Boundary crops checked with ffmpeg:
  - crop_rowA-B.png (y 400–460): row A footers end inside their cards;
    row B scenes start cleanly below. No bleed.
  - crop_rowB-C.png (y 630–690): same, clean.
  - crop_sydney.png: "41.7C" sits on pale sky above the skyline, clear
    of the thermometer; sun reads as a setting sun. OK.
  - crop_bottom.png: map pins separated after nudges; briefs legible;
    footer lines complete.
- Fixes made after first view: badge/source overlap in narrow cards
  (sources shortened to single-word attributions + truncation guard in
  hero_card); Sydney "41.7C" moved off the skyline band; sun rays
  removed; map pins nudged apart (Pyongyang/Seoul, Mumbai/Hormuz,
  Tunis/Rome) and shrunk to r=6.
- Secret grep: clean (no api key / secret / password / token / private
  key in the repo).

## Facts

- 20 stories, each verified against ≥2 independent sources; see
  STORIES.md. No invented numbers. The Hormuz tanker story is labelled
  CLAIM (unverified); Sarov is labelled REPORTED (Thu-evening event,
  first reported Friday).
- References studied: leaderboard top-10 entry images, downloaded to
  ~/workspace/airdrop-tanpa-modal/makefun/refs/news-image-20261204-top10/
  (rank1–rank10, via /api/submissions/{id}/artifact.webp). Standard
  matched: newspaper front page, big date, numbers strip, timeline,
  map, briefs list, source labels, date-check footer.

## Not done by the builder (parent's job)

- Kit check (`competition check`) and bundle — NOT run; parent runs
  them from the kit directory.
- GitHub repo creation + upload (browser, as xnightgarap-95jp) + submit
  via CLI — NOT done; parent does that.
- Nothing is pushed. Local git commit below is the only commit.

## Parent verification (independent, run 5 Des 19:10 WIB)

- Determinism re-run by parent: 2x `python3 main.py`, both
  3034864b56164fcb11d7ec5ed191e396b121badd02b82e562009a867eaedcd32
  (matches committed entry.png). After parent fix below, 2x re-run:
  7438639535d3ca31bc2e0939edaca27b36bc2e75dfd2625b72e107f3168dad7d.
- Full render viewed by parent: clean front page, 10 hero cards, all
  scenes inside their panels; no text overlap between panels.
- Boundary crops viewed by parent (row A/B, Sydney card, bottom):
  Sydney "41.7C" sits over the sun disc edge but stays legible;
  left as is (decorative overlap only, text not garbled).
- Parent fix: brief 17 read "SAROV BLAST KILLS 5, REPORTED FRI"
  truncated mid-word at the panel edge — parent shortened it to
  "SAROV BLAST KILLS 5, REPORTED" in main.py (one line, parent
  session), re-ran determinism 2x, re-checked bottom crop: fits.
- Facts spot-checked by parent against live sources: RBI 50bp hike
  to 6.00% from 5.50%, CPI 6.1%, FY27 growth 7.5% (BusinessLine,
  4 Dec 2026) — CONFIRMED; US Nov payrolls -6,000 vs +90,000
  expected, unemployment 4.0% (BLS via Reuters/AP/NPR, 4 Dec 2026)
  — CONFIRMED.
- README: 3 live badge lines + bounty link verified. Secret grep:
  clean (only DOSSIER's own mention of the grep). .gitignore covers
  out/, out2/, out3/. owner.json = burner 98RLu... HEAD:entry.png
  SHA matches committed file.
