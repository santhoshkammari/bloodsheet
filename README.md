<p align="center">
  <img src="linux/bloodsheet.svg" width="96" alt="Bloodsheet">
</p>

<h1 align="center">Bloodsheet</h1>

<p align="center">
  <a href="https://github.com/santhoshkammari/bloodsheet/stargazers"><img src="https://img.shields.io/github/stars/santhoshkammari/bloodsheet?style=flat" alt="Stars"></a>
  <a href="https://github.com/santhoshkammari/bloodsheet/forks"><img src="https://img.shields.io/github/forks/santhoshkammari/bloodsheet?style=flat" alt="Forks"></a>
  <a href="https://github.com/santhoshkammari/bloodsheet/actions/workflows/ci.yml"><img src="https://github.com/santhoshkammari/bloodsheet/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue?style=flat" alt="License: MIT"></a>
</p>

<p align="center">A native Linux spreadsheet in one small binary — no Electron, no toolkit, no GPU.</p>

![Time to ready and memory in use: Bloodsheet vs Gnumeric and LibreOffice on the same laptop](docs/bench.png)

<p align="center">
  <img src="docs/look-sheet.png" width="31%" alt="The sheet: ribbon, formula bar, live formulas">
  <img src="docs/look-formula.png" width="31%" alt="Editing a formula, referenced cells colour-coded">
  <img src="docs/look-suggest.png" width="31%" alt="Function suggestions while typing">
</p>

<p align="center">Also: 6 ms to an empty window · 8 ms to a 1,000,000-row CSV · a 10,000,000-row CSV edited and saved at 12 MB.</p>

**Install** — `sudo dpkg -i bloodsheet_0.2.0_amd64.deb` from [releases](https://github.com/santhoshkammari/bloodsheet/releases), or the tarball, or `git clone` + `./install.sh`. Opens xlsx, xlsb, xls, ods, csv, tsv, json, jsonl, parquet; saves xlsx, csv, tsv.