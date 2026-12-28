# Bloodsheet

![Bloodsheet icon](linux/bloodsheet.svg)

A spreadsheet for Linux that looks like Excel online, starts in milliseconds and opens a 10-million-row CSV in about 11 MB of memory. Written in [Blood](https://github.com/anomalyco/blood).

![Bloodsheet with a filter list open](docs/filter.png)

## Install

Download the archive from [Releases](https://github.com/santhoshkammari/bloodsheet/releases), then:

```sh
tar xf bloodsheet-0.1.0-linux-x86_64.tar.gz
cd bloodsheet-0.1.0
./bloodsheet file.xlsx     # run it from here
./install.sh               # or add it to ~/.local/bin and the app menu
```

Needs 64-bit Linux with glibc 2.34 or newer, and X11 (on Wayland it should run through XWayland; that is not tested). It uses no other libraries.

## What it does

- **Opens** xlsx, xlsm, xlsb, xls, ods, csv, tsv, txt, json, jsonl and parquet. **Saves** xlsx, csv and tsv.
- **Edits** with undo, 142 functions, number formats, fonts, colours, borders, merge, wrap, sort, filter, find and replace, freeze panes, and rows, columns and sheets.
- **Works like Excel** on the keyboard: Ctrl+C/V/Z/B/F, F2, F4, Ctrl+arrows, Alt+=, Ctrl+Shift+L.
- **Converts** without a window: `bloodsheet --convert in.parquet out.xlsx`.

A sheet holds 1,048,576 rows, as in Excel. A CSV or TSV can be larger, because the file stays on disk and only the rows on screen are read.

## Numbers

Measured on a laptop: i5-1135G7, Ubuntu 24.04, `powersave` governor, files already in the disk cache.

**Start**: from starting the process until the X server confirms the first full frame. Median of 50 runs on a private X server (Xvfb, 1366x768).

| Opening | Median | 95th percentile |
|---|---|---|
| Empty window | 5.8 ms | 7.4 ms |
| CSV, 1,000 rows | 7.3 ms | 8.1 ms |
| XLSX, 1,000 rows | 8.8 ms | 10.4 ms |
| CSV, 1,000,000 rows | 7.1 ms | 8.4 ms |
| CSV, 10,000,000 rows | 7.3 ms | 8.9 ms |

Two things make it slower in daily use:

- **A CPU that has gone idle.** With 0.15 s of rest before each start, an empty window takes 14.4 ms and the 1,000-row CSV 15.6 ms.
- **The window manager.** On a real GNOME desktop an empty window takes 19.6 ms (20 runs). About 10 ms of that is GNOME placing the window.

**Ready and memory**, beside other programs. Ready means the window is up and the program has stopped working, checked every 0.05 s. Memory is PSS. Small files are the median of 3 runs, the 1,000,000-row file is one run.

| | Bloodsheet | Gnumeric 1.12.56 | LibreOffice 24.2 |
|---|---|---|---|
| Empty | under 0.05 s, 8 MB | 0.25 s, 27 MB | 2.0 s, 164 MB |
| CSV, 1,000 rows | under 0.05 s, 9 MB | 0.32 s, 32 MB | 2.0 s, 218 MB |
| XLSX, 1,000 rows | under 0.05 s, 9 MB | 0.31 s, 30 MB | 2.1 s, 225 MB |
| CSV, 1,000,000 rows (46 MB) | under 0.05 s, 9 MB | 74 s, 787 MB | 15 s, 304 MB |
| CSV, 10,000,000 rows (468 MB) | 0.12 s, 11 MB | not run | over its row limit |

The comparison is not like for like on big CSVs: the others load every cell, Bloodsheet only notes where rows begin. Work on a whole column has to read it: on 10,000,000 rows a sum takes about 1.3 s, and a sort about 7.6 s and 86 MB.

**The 10,000,000-row CSV**: every row found in 0.12 s (0.42 s when the file is not in the disk cache), 2.4 ms of CPU per wheel step, 2.2 s to save after one edit.

**Correct**: every cell matched openpyxl in 97 real workbooks, and pyarrow in 10 kinds of Parquet file. After a save to xlsx and a round trip through LibreOffice, every value matched. In the 10,000,000-row file, 20 sampled rows matched, and editing one cell changed only that line.

`bench/` and `tests/` hold the scripts.

## Limits

- No charts, pivot tables, macros or conditional formatting. The app says what a save would leave out.
- From xls and xlsb files it reads the values, not the formulas.
- Blood is pre-alpha, and so is this. Keep a copy of files that matter.

## Build

Install Blood 0.0.22, then:

```sh
blood build --opt 3 -o bloodsheet
blood test
```

`AGENTS.md` has the layout of the code and the other checks.

## Thanks

To the Blood team at Anomaly for the language and its zip, snappy and lz4 packages, and to Łukasz Dziedzic for Carlito, the font inside.

## License

MIT. The Carlito font in `fonts/`, and the part of it built into the program, is under the [SIL Open Font License 1.1](fonts/OFL.txt).
