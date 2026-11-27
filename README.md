[![make.fun](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/sholaah/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/sholaah/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127)

# THE WORLD TODAY — 27 November 2026

One image that sums up Friday 27 November 2026's world news, in the style of
an Economist cover: a full-bleed cream page, red masthead, huge date title,
and the day's lead story — the Gulf escalation, with a drone attack in Kuwait
killing two Italian technicians and a Houthi strike on the Aramco refinery at
Jazan — above a schematic world map, a UTC timeline of the day as reported,
and 39 dated stories across the Gulf, Europe, America, markets, tech and the
wider world, with a date-check footer. 42 stories in total, every one verified
against reporting dated 26–27 November 2026 (Reuters, WSJ, CNN, AP, AFP).

## How it is built

`build_image.py` renders the cover with PIL into `entry.png` (deterministic:
two runs are byte-identical). `main.py` (Python 3.13, standard library only)
copies that pre-rendered image to the output directory.

```sh
python3 build_image.py            # renders entry.png
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Entry

Competition: [news-image-20261127](https://make.fun/bounty/news-image-20261127)
on make.fun — sum up 27 November's world news in one image. $100 pot, 50
places paid. Entries close 29 November 2026, 07:00 WIB.
