# SWARM — bug audit of bloodsheet

Framed before casting. One reviewer per question, four at a time, read-only, every claim
carries `file:line` + a repro recipe. Synthesis resolves contradictions; then experiments
reproduce the strongest claims; then confirmed bugs become GitHub issues.

## Seek questions

1. xlsx/xlsb/xls/ods readers: shared strings, styles, dates, formulas — where does a
   malformed or edge-case file crash, hang or silently corrupt data?
2. csv/tsv/json/jsonl/parquet readers + the idle CSV slice scanner: encoding, quoting,
   slice boundaries at EOF, mid-row cuts, big-file memory.
3. calc/formulas: operator precedence, error propagation, circular refs, argument handling,
   volatile and text functions.
4. editing: undo/redo correctness, row/col delete-insert shifting, merge, wrap, sort.
5. clipboard/paste: INCR transfers, BLOODSHEET_PASTE atom, paste alignment and types.
6. X11/input: key handling, focus, resize, WM properties, event-loop edge cases.
7. save path: xlsx writer (styles, formulas as formulas), csv/tsv quoting round-trip.
8. `--convert` headless and CLI arguments: missing files, bad flags, exit codes.
9. number/date formats: parsing edges, display vs stored value, locale-less assumptions.
10. filter/find/replace and the Alt+Down list: nulls, partial matches, stale results.
11. fonts/glyphs warm path and generated blobs: stale glyph data, ribbon changes, first-frame cost.
12. test coverage gaps: which of the above have no test that would catch a regression?

## Claim table

| # | claim | file:line | severity | verdict |
|---|-------|-----------|----------|---------|
| | | | | |

## Experiments

| claim | experiment | result |
|-------|-----------|--------|
| | | |