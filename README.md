[![BloodPkg](https://bloodpkg.org/badge/santhoshkammari/bloodsheet.svg)](https://bloodpkg.org/pkg/santhoshkammari/bloodsheet/)

<p align="center">
  <img src="linux/bloodsheet.svg" width="96" alt="Bloodsheet">
</p>

<h1 align="center">Bloodsheet</h1>

<p align="center">
  <a href="https://github.com/santhoshkammari/bloodsheet/stargazers"><img src="https://img.shields.io/github/stars/santhoshkammari/bloodsheet?style=flat" alt="Stars"></a>
  <a href="https://github.com/santhoshkammari/bloodsheet/forks"><img src="https://img.shields.io/github/forks/santhoshkammari/bloodsheet?style=flat" alt="Forks"></a>
  <a href="https://hits.sh/github.com/santhoshkammari/bloodsheet/"><img src="https://hits.sh/github.com/santhoshkammari/bloodsheet.svg?label=visits&color=dc1f3a" alt="Visits"></a>
  <a href="https://github.com/santhoshkammari/bloodsheet/actions/workflows/ci.yml"><img src="https://img.shields.io/github/actions/workflow/status/santhoshkammari/bloodsheet/ci.yml?label=CI" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=flat" alt="License: MIT"></a>
</p>

<p align="center">A native Linux spreadsheet in one small binary — no Electron, no toolkit, no GPU.</p>

**Why:** spreadsheets are everywhere, yet on Linux the fast options are gone or bloated — Excel is closed and cloud-tied, Calc drags hundreds of megabytes. Bloodsheet exists to be the one spreadsheet that opens on the scale of a text editor: a single ~2.4 MB binary drawing straight into X11 shared memory. The speed it hit: **6 ms to an empty window, 8 ms to a 1,000,000-row CSV** — and a 10,000,000-row file read in 0.7 s, edited and saved back in 2.4 s at 11 MB.

### Install

Latest release, one line (checksum-verified; installs system-wide with sudo when possible, otherwise into `~/.local`):

    curl -fsSL https://raw.githubusercontent.com/santhoshkammari/bloodsheet/main/curl-install.sh | sh

<details>
<summary><b>Other ways to install</b></summary>

<br>

Latest release (check the version in the filename — tags are `vX.Y.Z`):

    VERSION=$(curl -fsSL https://api.github.com/repos/santhoshkammari/bloodsheet/releases/latest | grep -oP '"tag_name":\s*"v\K[^"]+')
    curl -fsSLO "https://github.com/santhoshkammari/bloodsheet/releases/download/v${VERSION}/bloodsheet_${VERSION}_amd64.deb"
    sudo dpkg -i "bloodsheet_${VERSION}_amd64.deb"

Tarball:

    curl -fsSLO "https://github.com/santhoshkammari/bloodsheet/releases/download/v${VERSION}/bloodsheet-${VERSION}-linux-x86_64.tar.gz"
    tar xzf "bloodsheet-${VERSION}-linux-x86_64.tar.gz" && cd bloodsheet* && sudo ./install.sh

From source:

    git clone https://github.com/santhoshkammari/bloodsheet && cd bloodsheet && ./install.sh

</details>

All [releases](https://github.com/santhoshkammari/bloodsheet/releases). Opens xlsx, xlsb, xls, ods, csv, tsv, json, jsonl, parquet; saves xlsx, csv, tsv.

### Speed and memory

![Speed and memory: Bloodsheet vs Gnumeric and LibreOffice Calc on four workloads — empty window, 1,000-row xlsx, 100,000-row CSV, 1,000,000-row CSV — plus conversion and installed size](docs/bench.png)

Also: 6 ms to an empty window · 8 ms to a 1,000,000-row CSV · a 10,000,000-row CSV read in 0.7 s and saved in 2.4 s at 11 MB · converts a 1,000-row xlsx in 5 ms · installs at 2.4 MB. Full numbers and method: [docs/bench.md](docs/bench.md).

### Screens

<p align="center">
  <img src="docs/look-sheet.png" width="31%" alt="The sheet: ribbon, formula bar, live formulas">
  <img src="docs/look-formula.png" width="31%" alt="Editing a formula, referenced cells colour-coded">
  <img src="docs/look-suggest.png" width="31%" alt="Function suggestions while typing">
</p>

### Themes

Five built-in themes — pick from the **View** ribbon tab or use `SetTheme`. Your choice persists across restarts.

| White | Dark | Midnight | AMOLED | Grey |
|-------|------|----------|--------|------|
| ![White](docs/white.png) | ![Dark](docs/dark.png) | ![Midnight](docs/midnight.png) | ![AMOLED](docs/amoled.png) | ![Grey](docs/grey.png) |
| Today's colours, pixel-identical | Charcoal with green accent | Deep navy with blue accent | Pure black for OLED screens | Mid-grey, low-light friendly |

Switch via CLI: `echo dark > ~/.config/bloodsheet/theme` · or **View → Theme** in the ribbon.

---

<p align="center">If Bloodsheet saved you time, give it a <b>star</b> ⭐ — it helps others find it.</p>