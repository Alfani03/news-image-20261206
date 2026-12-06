# 46 stories, 7 regions, one front page and a map

[![News image 20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![Rank](https://make.fun/badge/news-image-20261206/Alfani03/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![Reward](https://make.fun/badge/news-image-20261206/Alfani03/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

A one-page newspaper front page summing up the world's news of
**Sunday 6 December 2026**: 46 stories across 7 regions, every story
verified in two or more reports dated 5-6 December 2026.

- 3 lead stories: the Fort Hood firing-squad execution, the Saudi-led
  coalition's response to Houthi threats on Riyadh, and the China
  expressway tunnel fire that killed 26.
- A simple world map with numbered region markers and a region tally.
- 43 briefs grouped by region: North America (9), Latin America (5),
  Europe (8), Middle East (8), Africa (5), Asia-Pacific (9), Oceania (2).

## How it works

`main.py` is pure Python standard library: it draws the 1024x1024 front
page into an RGB buffer with a small 5x7 bitmap font, then encodes the PNG
by hand with `zlib`. No network, no clock, no randomness — two runs write
the same bytes.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
# writes out/entry.png (1024x1024, well under 1 MiB)
```

Entry for the make.fun bounty
[news-image-20261206](https://make.fun/bounty/news-image-20261206).
