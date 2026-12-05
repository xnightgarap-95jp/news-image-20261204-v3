# Friday 4 December 2026 — The World in One Day

![news-image-20261204](https://make.fun/badge/news-image-20261204.svg)
![rank](https://make.fun/badge/news-image-20261204/xnightgarap-95jp/news-image-20261204-v3/rank.svg)
![reward](https://make.fun/badge/news-image-20261204/xnightgarap-95jp/news-image-20261204-v3/reward.svg)

Entry for the make.fun bounty [Sum up 4 December's world news in one image](https://make.fun/bounty/news-image-20261204).

`main.py` (Python 3.13, standard library only, no network) draws one
1024x1024 newspaper front page and writes it to `/output/entry.png`:
10 hero stories with drawn scenes, a numbers strip, a UTC timeline,
a world map with numbered pins, and 10 more briefs — 20 stories from
6 continents, every one of them dated Friday 4 December 2026 (happened,
or first reported, that day). See `STORIES.md` for the story list and
its sources.

## Run

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Two runs write byte-identical PNGs (see `DOSSIER.md`).

## Layout

- Header: `FRIDAY 4 DECEMBER 2026`, with the day's three biggest stories.
- Friday in numbers: 13 mourned in Kyiv · 6.00% India repo rate ·
  −6,000 US jobs · −5.0% KOSPI · 62 Papua dead · 41.7°C Sydney.
- 10 hero stories (Kyiv, India rate hike, Hormuz tankers, Kim's return,
  US payrolls, AI-stock rout, Tunisia boat, Italy strike, Sydney heat,
  Sara Duterte testifies) with a drawn scene inside each panel.
- Map with pins 1–10, and 10 more briefs (Bolton, Yoon, Mercosur, chess,
  Riyadh missile, Papua, Sarov, Chameleone, Hanukkah, Woolworths).
- Footer date check: every story happened, or was first reported,
  on Friday 4 December 2026. Labels: CONFIRMED (2+ outlets),
  OFFICIAL (government / court / agency), CLAIM (one side, unverified).
  Scenes are drawn illustrations, not photographs.
