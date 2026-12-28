# Working on Bloodsheet

A spreadsheet for Linux in [Blood](https://github.com/anomalyco/blood) 0.0.22 (pinned in `package.blood`). It speaks X11 over the socket and draws into shared memory: no toolkit, no GPU. Goal and pass rules: `goal.html`.

## Commands
- Build: `blood build --opt 3 -o bloodsheet`
- After a fresh clone, once: `blood pkg fetch` (the `.blood/` dependency store is git-ignored; `package.lock` pins it).
- Check and unit tests: `blood check`, `blood test` (23 tests, next to the code). Do not run a build at the same time as a check.
- Window tests: `python3 tests/ui.py ./bloodsheet [SHOTS_DIR]` (needs Xvfb, xdotool, xclip, ImageMagick, openpyxl). Runs six scenarios with a real mouse and keyboard on private displays.
- Start time: `python3 bench/start.py ./bloodsheet [FILE]`; add `-gap 0.15` for a CPU that has gone idle.
- Big CSV: `python3 bench/make.py ROWS OUT.csv`, then `python3 bench/big.py ./bloodsheet OUT.csv`.
- Memory beside other programs: `python3 bench/compare.py ./bloodsheet "" FILE...`

## Where things are
- `main`, `loop`: start and event loop. `x11`, `os`: window and system calls.
- `canvas`, `raster`, `font`, `pen`: drawing. `warm`, `glyphs`: glyphs drawn ahead of time.
- `chrome` (ribbon, bars), `grid`, `popup`, `box` (dialogs), `icon`: what is on screen.
- `cmd`: every command. `act`: what each does. `input`: keys and mouse. `edit`, `clip`, `seek`: editing, clipboard, find.
- `book`, `cell`, `sheets`, `style`, `look`, `numfmt`, `dates`: the workbook. `calc`, `fns`: formulas.
- `files` picks a reader by content: `csv`, `xlsx`, `xlsb`, `xls` + `ole`, `ods`, `json`, `parquet`, `xml`.

## Rules
- Generated, do not edit: `src/fontdata.blood` (`tools/embed_fonts.py`), `src/glyphs.blood` (`tools/embed_glyphs.py ./bloodsheet`), `src/wmicon.blood` (`tools/embed_wmicon.py`, the window icon; design lives in `tools/make_icons.py`). After changing fonts, icons or the ribbon: build, run `embed_glyphs.py`, build again. If it is stale the app still works, it only starts slower.
- Every button must do something. New command: add it to `Cmd`, handle it in `act`, place it in the ribbon.
- Start-up work is counted in microseconds. Run `bench/start.py` before and after touching `main`, `loop`, `x11`, `pen` or `chrome`.
- A CSV stays on disk. Never read all of it in one step; the loop scans it in slices while idle.
