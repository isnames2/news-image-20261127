# Friday 27 November 2026, in one picture

[![make.fun · news-image-20261127](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![rank](https://make.fun/badge/news-image-20261127/isnames2/news-image-20261127/rank.svg)](https://make.fun/bounty/news-image-20261127/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)
[![reward](https://make.fun/badge/news-image-20261127/isnames2/news-image-20261127/reward.svg)](https://make.fun/bounty/news-image-20261127?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261127)

A single 1024×1024 image that sums up the world's news of Friday
27 November 2026, made for the make.fun daily news-image contest:

- a Thanksgiving nor'easter that cut power to nearly a million homes
  in the US and postponed the 100th Macy's parade for the first time
- EU leaders leaving Brussels with no budget deal and no final
  €45bn Ukraine loan
- two Italian technicians killed in a drone strike in Kuwait
- Congo's Ebola outbreak passing 12,000 cases
- a Houthi strike on Aramco's Jazan refinery pushing Brent to ~$97
- New Zealand's election ending in a hung parliament

How it is made: `main.py` is a self-contained Python 3 program using
only the standard library. It draws the front page with an embedded
5×7 bitmap font and encodes the PNG by hand (zlib + struct), so the
same command always writes the same bytes:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

Contest page: https://make.fun/bounty/news-image-20261127
