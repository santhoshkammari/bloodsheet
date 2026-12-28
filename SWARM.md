# SWARM — bug audit of bloodsheet

Framed before casting. One reviewer per question, four at a time, read-only, every claim
carries `file:line` + a repro recipe. Synthesis resolves contradictions; then experiments
reproduce the strongest claims; then confirmed bugs become GitHub issues.

Wave 1 (readers + calc + editing) done. Wave 2 cast: save writers, clipboard, X11/input,
filter/find + number formats. Claims below: verdict = how it was settled (code-read,
experiment with repro file, or dead).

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

## Claim table — wave 1

| # | claim | file:line | severity | verdict |
|---|-------|-----------|----------|---------|
| x1 | xlsb kind-7 SST index unvalidated -> Pool.get panic | src/xlsb.blood:138 | crash | code-read; issue #4 |
| x2 | xlsb kind5/9 load_u64 at offset 8 under len>=8 guard | src/xlsb.blood:134 | crash | code-read; issue #4 |
| x3 | xlsb kind3/4/10/11 p[8] under len>=8 guard | src/xlsb.blood:130 | crash | code-read; issue #4 |
| x4 | xls LABELSST empty-pool panic / silent last-string clamp | src/xls.blood:164 | crash | code-read; issue #4 |
| x5 | ods buf[0] on empty formula-string cell | src/ods.blood:237 | crash | EXPERIMENT trap 237; issue #1 |
| x6 | ods table-row/cell outside table | src/ods.blood:243 | crash | EXPERIMENT trap 243; issue #2 |
| x7 | xlsb kind-153 wb[c.from] unchecked | src/xlsb.blood:113 | crash | code-read; issue #4 |
| x8 | ods bad date-value -> serial 0 | src/ods.blood:136 | silent-wrong | EXPERIMENT renders 0; issue #3 |
| x9 | xlsx t="d" pre-1900 ISO date -> text | src/xlsx.blood:253 | silent-wrong | code-read; issue #5 |
| x10 | tint/ht/indent to_u8/u16/u32 wrap | src/xlsx.blood:57 | cosmetic | code-read; held (cosmetic) |
| c1 | deep operator chain stack overflow | src/calc.blood:655 | crash | EXPERIMENT DEAD: 4k terms ok, 8k+ blank, no crash; replaced by issue #6 |
| c2 | TEXTJOIN swallows separator error | src/fns.blood:509 | silent-wrong | EXPERIMENT a#DIV/0!b; issue #10 |
| c3 | arg() coerces error to -1 | src/fns.blood:625 | silent-wrong | EXPERIMENT VLOOKUP->10; issue #13 |
| c4 | to_num coerces text Excel rejects | src/calc.blood:550 | silent-wrong | EXPERIMENT 1235, 45351; issue #11 |
| c5 | near_zero fuzz on all comparisons | src/calc.blood:569 | silent-wrong | EXPERIMENT both directions wrong; issue #12 |
| c6 | CORREL ignores operand sizes | src/fns.blood:557 | silent-wrong | held |
| c7 | TODAY/NOW never refresh idle | src/calc.blood:478 + loop.blood:75 | silent-wrong | code-read; issue #7 |
| c8 | self-ref defined name -> #NAME? not #CIRC! | src/calc.blood:665 | silent-wrong | held |
| c9 | extra args ignored | src/fns.blood:285 | silent-wrong | EXPERIMENT ABS(1,2)=1, MID errors; in issue #11 |
| c10 | row index past 1048576 accepted | src/calc.blood:106 | silent-wrong | held |
| e1 | cross-sheet cut wipes undo | edit/act | silent-wrong | held |
| e2 | cut loses merged ranges | edit/act | silent-wrong | held |
| e3 | date entry clobbers number format | book.blood:528 | silent-wrong | held |
| e4 | row insert height vs col insert width | book.blood:648 | cosmetic | held |
| e5 | sort NaN breaks transitivity | calc.blood:89 | silent-wrong | held |
| e6 | stale REF nodes cause spurious recompute | calc.blood:448 | cosmetic | held |
| e7 | column restyle logs 100k undo edits | style.blood:94 | cosmetic | held |
| e8 | clear() orphans over-map entries | book.blood:619 | cosmetic | held |
| v1 | ragged CSV: width frozen at 64 rows, save drops columns | csv.blood:74 book.blood:248 files.blood:117 | silent-wrong | EXPERIMENT: convert drops 3,4,5; issue #8 |
| v2 | UTF-16 quote toggle differs from UTF-8 path | files.blood:79 vs csv.blood:165 | silent-wrong | EXPERIMENT: whole file one cell; issue #9 |
| v3 | parquet field ids off by one -> all empty | parquet.blood:222 | silent-wrong | EXPERIMENT DEAD: pyarrow files (dict+plain, snappy+none) read correctly |
| v4 | DataPageV2 ignores definition levels | parquet.blood:220 | silent-wrong | held (needs V2 fixture) |
| v5 | varint 10-byte no overflow check | parquet.blood:11 | silent-wrong | held |
| v6 | JSON BOM check tests first byte only | json.blood:60 | silent-wrong | held (unreachable for valid JSON) |
| v7 | json parsed twice on open | json.blood:62 | cosmetic | held |
| v8 | single row > 1 GiB truncated | csv.blood:216 | silent-wrong | held |
| v9 | block cache uncapped ~8 GiB | csv.blood:205 | crash | held |
| v10 | phantom row when CSV grows after EOF scan | csv.blood:105 | silent-wrong | held |
| v11 | jsonl read whole, no size guard | files.blood:68 | crash | held |

## Experiments

| claim | experiment | result |
|-------|-----------|--------|
| x5 | crafted ods, empty text+p formula | trap ods.blood:237 |
| x6 | crafted ods, row outside table | trap ods.blood:243 |
| x8 | crafted ods, date-value "2026-01" | renders 0 |
| c1 | xlsx chains 4k/8k/20k/50k terms | 4k=4000, 8k+=blank, no crash |
| v1 | ragged csv --convert | row 5-field -> 2 fields |
| v2 | u8 vs u16+bom `a"b,c:d` | 4 cells vs 1 cell |
| v3 | pyarrow parquet dict+plain | reads correct |

## Issues filed

#1 ods empty formula-string panic · #2 ods row-outside-table panic · #3 ods bad date-value ·
#4 xlsb/xls binary reader panic cluster · #5 xlsx pre-1900 t="d" text · #6 long formula
blank · #7 TODAY/NOW stale · #8 ragged CSV data loss · #9 UTF-16 quote swallow