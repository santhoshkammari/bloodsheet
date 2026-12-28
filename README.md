# Bloodsheet <img src="linux/bloodsheet.svg" width="44" alt="Bloodsheet icon">

[![Stars](https://img.shields.io/github/stars/santhoshkammari/bloodsheet?style=flat)](https://github.com/santhoshkammari/bloodsheet/stargazers) [![Forks](https://img.shields.io/github/forks/santhoshkammari/bloodsheet?style=flat)](https://github.com/santhoshkammari/bloodsheet/forks) [![Watchers](https://img.shields.io/github/watchers/santhoshkammari/bloodsheet?style=flat)](https://github.com/santhoshkammari/bloodsheet/watchers) [![CI](https://github.com/santhoshkammari/bloodsheet/actions/workflows/ci.yml/badge.svg)](https://github.com/santhoshkammari/bloodsheet/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=flat)](LICENSE)

**Why** — a native Linux spreadsheet with no Electron, no toolkit and no GPU: one small binary speaking raw X11 and shared memory, written in [Blood](https://github.com/anomalyco/blood).
**Scores** — ~6 ms to an empty window, ~8 ms to a 1,000,000-row CSV, a 10,000,000-row (467 MB) CSV edited and saved in ~3 s at ~12 MB of memory; 142 functions, 23 unit tests and 6 window scenarios, MIT licensed.
**What** — opens xlsx, xlsm, xlsb, xls, ods, csv, tsv, json, jsonl and parquet; saves xlsx, csv and tsv; Excel keyboard, undo, filter, freeze, merge, find/replace; converts headless with `--convert`.
**Stack** — Blood 0.0.22 · X11 + MIT-SHM · zero runtime dependencies · Linux x86-64, glibc 2.34+.
**Install** — [releases](https://github.com/santhoshkammari/bloodsheet/releases) tarball, or `git clone` and `./install.sh`.

![Time to ready and memory in use, Bloodsheet vs Gnumeric and LibreOffice on the same laptop](docs/bench.png)

![Bloodsheet with a filter list open](docs/filter.png)