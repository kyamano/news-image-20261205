# The World in One Day — Saturday 5 December 2026

[![news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/competitions/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/kyamano/news-image-20261205/rank.svg)](https://make.fun/competitions/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/kyamano/news-image-20261205/reward.svg)](https://make.fun/competitions/news-image-20261205)

A single 1024×1024 image summing up the world news of **Saturday 5 December 2026** — 27 stories, every one verified in two or more outlets.

## What happened that day

Ten lead stories anchor the page: Russia's overnight barrage across Ukraine, the end of the Reko Diq mine siege in Pakistan, the US military's first execution since 1961, China's Tianwen-2 sampling an asteroid, Gambia's presidential election, a $1.5 trillion US defence budget push, the MI6 chief's warning on AI, a Saudi–Houthi escalation, flooding in Gaza's displacement camps, and the UN chief's Hormuz proposal. Seventeen more briefs cover sport, politics and the unexpected — from a 4–4 thriller at Frosinone to a Welsh street sharing a £1 million lottery prize.

## How the image is made

`main.py` is pure Python 3.13 standard library: no third-party packages and no network access. The PNG is encoded by hand (`zlib` + `struct`) and every letter is drawn with an embedded 5×7 bitmap font, so the program runs anywhere Python 3.13 runs and produces byte-identical output on every run.

```sh
python3 main.py
```

That writes `entry.png` (1024×1024, under 1 MiB). The output location follows the usual priority: `$MAKEFUN_OUTPUT_DIR` when set, then `/output` when it exists, then the directory containing the script.

## Sources

Every story was checked against two or more outlets (Reuters, AP, Al Jazeera, BBC, AFP and others). Claims that could not be verified — such as Iran's report of five tankers hit in the Strait of Hormuz — are labelled as claims in the image. The full research notes, including the candidates dropped for failing the date check, are in `../news-image-20261205-notes.md`.

## License

MIT — see `LICENSE`.
