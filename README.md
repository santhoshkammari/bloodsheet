# Bloodsheet <img src="linux/bloodsheet.svg" width="44" alt="Bloodsheet icon">

[![Stars](https://img.shields.io/github/stars/santhoshkammari/bloodsheet?style=flat)](https://github.com/santhoshkammari/bloodsheet/stargazers) [![Forks](https://img.shields.io/github/forks/santhoshkammari/bloodsheet?style=flat)](https://github.com/santhoshkammari/bloodsheet/forks) [![Watchers](https://img.shields.io/github/watchers/santhoshkammari/bloodsheet?style=flat)](https://github.com/santhoshkammari/bloodsheet/watchers)

**Why** — a native Linux spreadsheet with no Electron, no toolkit and no GPU: one small binary speaking raw X11 and shared memory, written in [Blood](https://github.com/anomalyco/blood).
**Scores** — 5.8 ms to an empty window, 7.1 ms to a 1,000,000-row CSV, a 10,000,000-row CSV streamed in ~11 MB of memory; 142 functions, 23 unit tests and 6 window scenarios, MIT licensed.
**What** — opens xlsx, xlsm, xlsb, xls, ods, csv, tsv, json, jsonl and parquet; saves xlsx, csv and tsv; Excel keyboard, undo, filter, freeze, merge, find/replace; converts headless with `--convert`.
**Stack** — Blood 0.0.22 · X11 + MIT-SHM · zero runtime dependencies · Linux x86-64, glibc 2.34+.
**Install** — [releases](https://github.com/santhoshkammari/bloodsheet/releases) tarball, or `git clone` and `./install.sh`.

![Bloodsheet with a filter list open](docs/filter.png)