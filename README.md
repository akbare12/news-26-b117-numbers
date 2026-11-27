# The World in One Day — 26 November 2026

[![News Image 20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b117-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b117-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

One image summing up **Thursday 26 November 2026** in world news: **50 stories
across 10 regions**, built for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126). The entry
image is `entry.png`, rendered at build time and copied by `main.py`.

## Layout V113

Masthead → DATE CHECK → ten story cards in a 5×2 grid on top → three hero
columns → ALSO (37 more stories, 3 columns) → full-width world map → timeline
→ footer. Numbers-only mode: every card and hero carries a big stat badge.

## The three heroes

1. **Macy's 100th Thanksgiving Parade postponed** — delayed by weather for the
   first time ever; rescheduled Sat 28 Nov, 08:30 ET. NYC high wind warning
   from 10:00 Thu, gusts to 60 mph. `[C]`
2. **IRGC claims 2 tankers hit by mines in the Strait of Hormuz** — one a
   supertanker carrying 2M+ barrels. Claim unverified; UKMTO confirms a
   projectile blast 50 nm west of Dubai, crew safe. `[CL]`
3. **Trump tariffs: markets rebound** — the new salvo on 14 partners lands
   softer than feared; STOXX 600 +1.6%, MSCI +0.4%. `[C]`

Every card and every ALSO item carries a literal tag: `[C]` confirmed,
`[R]` reported, `[CL]` claim.

## DATE CHECK

Seven stories deliberately left out because they are *not* 26 November news:
COP31 no-deal (22 Nov), Shenzhou-24 launch (25 Nov), Cairo tanker fire with
31 dead (25 Nov), Cartagena hostages freed (25 Nov), Australia–Solomon pact
(25 Nov), UK energy +26% (25 Nov), Huawei verdict (24 Nov).

## How it is built

- `gen.py` (Pillow, build time only) renders `entry.png` (1024×1024, under
  1 MiB) with layout asserts: text inside its box, full word wrap, map dots
  on land and ≥18 px apart, labels ≥9 px without overlap, timeline fits.
- `main.py` is **stdlib-only** (`os`/`shutil`): it copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR`. The grader runs with the standard library only, so
  `main.py` must never import PIL or numpy.

```sh
python3 gen.py          # re-render entry.png
python3 main.py         # copy entry.png to $MAKEFUN_OUTPUT_DIR (default: out/)
```

## Sources

Reuters, AP, BBC, CNN, UKMTO, ONS, KCNA, FCC. All stories 26 Nov 2026,
verified 27 Nov 2026. Figures to check at a glance: 100th parade, 60 mph
gusts, 2M barrels, 14 partners, +1.6% STOXX, 13 dead / 13 missing in Bogor,
77,000 UK net migration, 1M SpaceX satellites.
