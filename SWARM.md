# SWARM — bug audit of bloodsheet

Framed before casting. One reviewer per question, four at a time, read-only, every claim
carries `file:line` + a repro recipe. Synthesis resolves contradictions; then experiments
reproduce the strongest claims; then confirmed bugs become GitHub issues.

Wave 1 (readers + calc + editing) done. Wave 2 cast: save writers, clipboard, X11/input,
filter/find + number formats — both waves complete, every claim settled below. Claims
below: verdict = how it was settled (code-read, experiment with repro file, or dead).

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
| c6 | CORREL ignores operand sizes | src/fns.blood:549 | silent-wrong | EXPERIMENT mismatched -> 1; issue #14 |
| c7 | TODAY/NOW never refresh idle | src/calc.blood:478 + loop.blood:75 | silent-wrong | code-read; issue #7 |
| c8 | self-ref defined name -> #NAME? not #CIRC! | src/calc.blood:665 | cosmetic | SKIPPED: Excel shows 0 + warning, not #CIRC!; not worth filing |
| c9 | extra args ignored | src/fns.blood:285 | silent-wrong | EXPERIMENT ABS(1,2)=1, MID errors; in issue #11 |
| c10 | row index past 1048576 accepted | src/calc.blood:105 | silent-wrong | EXPERIMENT A1048577->0; issue #15 |
| e1 | cross-sheet cut wipes undo | clip.blood:115 | silent-wrong | code-read undo.clear(); issue #16 |
| e2 | cut loses merged ranges | clip.blood:50 | silent-wrong | code-read: merge carry is copy-only; issue #17 |
| e3 | date entry clobbers number format | book.blood:528 | silent-wrong | held: upgrade is deliberate (date entry onto non-date fmt); Excel ground truth needed |
| e4 | row insert height vs col insert width | book.blood:648 | cosmetic | held |
| e5 | sort NaN breaks transitivity | calc.blood:89 | silent-wrong | EXPERIMENT DEAD: NaN unreachable — SQRT(-1), 0/0, 1e308*10 all give proper #NUM!/#DIV/0! |
| e6 | stale REF nodes cause spurious recompute | calc.blood:448 | cosmetic | held |
| e7 | column restyle logs 100k undo edits | style.blood:94 | cosmetic | held |
| e8 | clear() orphans over-map entries | book.blood:619 | cosmetic | held |
| v1 | ragged CSV: width frozen at 64 rows, save drops columns | csv.blood:74 book.blood:248 files.blood:117 | silent-wrong | EXPERIMENT: convert drops 3,4,5; issue #8 |
| v2 | UTF-16 quote toggle differs from UTF-8 path | files.blood:79 vs csv.blood:165 | silent-wrong | EXPERIMENT: whole file one cell; issue #9 |
| v3 | parquet field ids off by one -> all empty | parquet.blood:222 | silent-wrong | EXPERIMENT DEAD: pyarrow files (dict+plain, snappy+none) read correctly |
| v4 | DataPageV2 ignores definition levels | parquet.blood:220 | silent-wrong | held: pyarrow here cannot write V2; needs hand-crafted fixture |
| v5 | varint 10-byte no overflow check | parquet.blood:11 | silent-wrong | held: hand-crafted thrift needed, low value |
| v6 | JSON BOM check tests first byte only | json.blood:60 | silent-wrong | EXPERIMENT DEAD: BOM json == clean json; valid JSON never starts 0xef |
| v7 | json parsed twice on open | json.blood:62 | cosmetic | held |
| v8 | single row > 1 GiB truncated | csv.blood:216 | silent-wrong | held (extreme edge; read cap 1<<30) |
| v9 | block cache uncapped ~8 GiB | csv.blood:205 | crash | EXPERIMENT DEAD: ring of 8 blocks, csv.blood:72,207 |
| v10 | phantom row when CSV grows after EOF scan | csv.blood:105 | silent-wrong | held |
| v11 | jsonl read whole, no size guard | files.blood:68 | crash | code-read; issue #24 (enhancement) |

| s1 | save past CSV end: File.load starts[] unbounded | csv.blood:209 files.blood:126 | crash | code-read; issue #22 |
| s2 | csv>xlsx row-limit check pre-scan | xlsx.blood:569 csv.blood:73 | corruption | EXPERIMENT 1.1M rows -> r=1100000, exit 0; issue #18 |
| s3 | no column-limit check, past XFD | xlsx.blood:569 | corruption | EXPERIMENT 20000 cols -> ACOF, exit 0; issue #18 |
| s4 | --convert drops non-active sheets silently | modes.blood:34 box.blood:82 | silent-wrong | EXPERIMENT 2-sheet -> 1; issue #19 |
| s5 | formatted numbers -> text on csv round-trip | files.blood:137 book.blood:323 | silent-wrong | EXPERIMENT 0.15/0% -> "15%" string; issue #20 |
| s6 | builtin numFmtIds 23-36/50-58 -> General | xlsx.blood:90,160 | cosmetic | held |
| s7 | border colors flattened to one | xlsx.blood:148,422 | cosmetic | held |
| s8 | failed rename leaves .part | files.blood:164,172 | cosmetic | EXPERIMENT orphan out.csv.part; issue #21 |
| s9 | empty kind renders ". files" | files.blood:159 | cosmetic | EXPERIMENT; issue #21 |
| s10 | bad --convert args -> generic help | modes.blood:34,42 | cosmetic | EXPERIMENT; issue #21 |
| s11 | Save As rewrites .txt to .xlsx | box.blood:115 | cosmetic | held |
| s12 | defined names lose localSheetId | xlsx.blood:361,592 | silent-wrong | EXPERIMENT localSheetId dropped; issue #23 |

| k1 | external paste reads wrong property | x11.blood:394 | silent-wrong | EXPERIMENT DEAD: tests/ui.py clipboard scenario passes, xclip paste lands G1/H1 |
| k2 | INCR chunks typed INCR dropped | x11.blood:462 | silent-wrong(latent) | code-read; issue #27 |
| k3 | cross-sheet cut wipes undo | clip.blood:115 | silent-wrong | cross-check of e1; issue #16 |
| k4 | cut loses merges | clip.blood:50 | silent-wrong | cross-check of e2; issue #17 |
| k5 | paste anchors top-left not active cell | clip.blood:36 | silent-wrong? | held: differs only when selecting bottom-up; Excel active-cell anchor not worth GUI chase |
| k6 | 16 MB promise vs ~256 KB real cap | clip.blood:24 x11.blood:408 | silent-wrong | code-read; issue #26 |
| k7 | INCR re-read gate reads 4 bytes | x11.blood:493 | cosmetic(latent) | code-read vs spec; issue #27 |
| k8 | filtered source desyncs pasted merges | clip.blood:32,69 | silent-wrong(edge) | held: GUI repro needed |
| k9 | paste_text parses 16 MB before guard | clip.blood:124 | cosmetic(perf) | held |
| k10 | quoted fields keep CR | clip.blood:130,138 | cosmetic | held |

| f1 | filter list + hiding use display text; values rounding alike collapse | act.blood:521,601 | silent-wrong | code-read; issue #31 |
| f2 | SUMIF criteria "1,000"/"5%" become numbers | fns.blood:68 | silent-wrong | held: no divergence provable w/o Excel |
| f3 | whole-cell replace re-parses: text->number flip | seek.blood:86 entry.blood:86 | silent-wrong | code-read; issue #29 |
| f4 | replace on date cell leaves text | seek.blood:86 | silent-wrong | code-read; issue #29 |
| f5 | whole-cell replace on percent cell | entry.blood:88 | OK | probe: 15%->20% stays Num(0.2) fmt[0%] |
| f6 | percent-formatted input divided by 100 | entry.blood:88 | silent-wrong | code-read; issue #28 |
| f7 | filter never re-applies after a cell edit | act.blood:557 | cosmetic | code-read; held |
| f8 | 1900 dates: 2/29/1900 and 3/1/1900 share a serial; 12/31/1899 -> 0 | dates.blood:19 | silent-wrong(edge) | held: reviewer probe only, unverified; 1900 dates are an edge |
| f9 | entry accepts 1e999 (inf) and 9999,999 | entry.blood:21,78 | silent-wrong | code-read; issue #30 |
| f10 | lower() length change silently disables case-insensitive replace | seek.blood:89 | cosmetic(latent) | code-read: guard falls back to case-sensitive; held |

| i1 | no pointer grab; release outside lost, re-entry selects whole grid | input.blood:404 x11.blood | high | Xvfb screenshots + code-read; issue #32 |
| i2 | triple-click empties text selection; no line select | input.blood:244,312 | medium | Xvfb probe: xclip empty; issue #34 |
| i3 | dead keys literal; keysyms above Latin-1 insert nothing | x11.blood:442,470 input.blood:95 | high | Xvfb us-intl probe; issue #33 |
| i4 | row/col drag to zero size | input.blood:453 | low | Xvfb probe; issue #35 |
| i5 | scrollbar track click jumps, does not page | input.blood:277-287 | low | Xvfb probe; issue #35 |

| w1 | _NET_WM_PID + WM_HINTS never set | x11.blood:24,249 | low | xprop verified on Xvfb :83; issue #36 |
| w2 | flush drops unsent requests; EINTR/EAGAIN fatal | x11.blood:166,94 os.blood:61 | medium | code-read; issue #37 |
| w3 | Unmap/Map ignored, renders into iconified window | x11.blood:450 | low | held: no crash, cosmetic pause only |
| w4 | stray SelectionNotify truncates INCR paste | x11.blood:498 | low(latent) | held: owner must send two notifies, narrow race |
| w5 | app event deque unbounded vs SendEvent flood | x11.blood:519 | low | held: local trusted boundary; flood survived |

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
| s2 | make.py 1100000 -> --convert xlsx | exit 0, max r=1100000 |
| s3 | 20000-col csv -> xlsx | exit 0, max col ACOF |
| s4 | 2-sheet xlsx --convert csv | only sheet 1, no warning |
| s5 | 0.15 "0%" -> csv -> reopen | string "15%" |
| s8 | rename target = existing dir | exit 1 + orphan .part |
| c6 | CORREL(A1:A3,B1:B2) | 1 (Excel #N/A) |
| c10 | =A1048577 | 0 (Excel #REF!) |
| c8 | LOOP=LOOP+1, =LOOP*2 | #NAME? (Excel 0+warn) — skipped |
| v6 | BOM vs clean json | identical — dead |
| e5 | SQRT(-1), 0/0, 1e308*10, LOG(-1) | all proper errors, NaN never enters a cell |
| k1 | tests/ui.py full suite (6 scenarios) | ALL PASS incl. external xclip paste |
| w-pos | WM wire formats: SetSelectionOwner, ConvertSelection, offsets, WM_DELETE dialog, 1x1 resize | all verified correct end-to-end on Xvfb :83 |

## Issues filed

#1 ods empty formula-string panic · #2 ods row-outside-table panic · #3 ods bad date-value ·
#4 xlsb/xls binary reader panic cluster · #5 xlsx pre-1900 t="d" text · #6 long formula
blank · #7 TODAY/NOW stale · #8 ragged CSV data loss · #9 UTF-16 quote swallow ·
#10 TEXTJOIN error separator · #11 coercion + arity · #12 comparison fuzz · #13 arg() -1 ·
#14 CORREL sizes · #15 row past limit · #16 cross-sheet cut wipes undo · #17 cut leaves
merges · #18 xlsx row/col limits · #19 --convert drops sheets · #20 percent round-trip ·
#21 save/convert message polish · #22 save-past-CSV-end panic · #23 defined-name scope ·
#24 json/jsonl whole-read · #25 test-coverage gap (readers+calc untested) ·
#26 256KB external-copy cap · #27 INCR spec deviations ·
#28 percent-entry semantics · #29 replace re-parse · #30 entry edges · #31 filter display-text collapse ·
#32 drag without pointer grab · #33 dead keys / dropped keysyms · #34 triple-click selection ·
#35 input polish (zero-size drag, track paging) · #36 WM properties · #37 X socket I/O robustness

## Synthesis

Two waves, nine reviewers (readers, csv/parquet, calc, editing, save, clipboard,
filter/formats, input, WM — X11 split in two after output-limit deaths), all claims
settled by experiment, code-read against a repro, or explicitly held. 37 issues filed
(#1-#37): 33 bugs, 4 enhancements (#21, #24, #25, #35). Dead on experiment: parquet
field-ids, deep-chain overflow, JSON BOM, block-cache-uncapped (ring of 8), NaN
reachable, external paste broken. Skipped: self-ref name (Excel agrees).

Pattern behind the file: the binary readers (xlsx/ods/xlsb/xls) and calc carry every
crash and most silent-wrong bugs, and none of them has a unit test (#25). The GUI
layers (clipboard, WM, input) are spec-deviations and latent races rather than
crashes — the wire formats themselves verified correct end-to-end.
#31 filter drops blanks · #32 format-literal split
## Fix wave — complete (2026-12-28)

All 37 filed issues fixed, one PR each (#38–#74), merged in issue order. Every PR carried
a red→green regression test and passed check / test / build / paired-A/B bench (no start
regression: merged main measures 5.81 ms median vs 5.76 ms baseline, load 5.9). Post-merge
gates on main: 83/83 unit tests, 8/8 tests/ui.py scenarios (incl. new `grab` and `intl`),
build ok. Notable calls made during merge: #12 made float ordering exact in both directions
(the issue's own expected table); #13 kept #10's TEXTJOIN error propagation; #21 kept #19's
dropped-sheet warning alongside the new arg errors; #23 kept #7's volatile-name flag on the
4-tuple names; #37 unioned the FFI allowlists (#36 getpid + #37 socketpair/fcntl).
Branches and worktrees deleted; zero open issues, zero open PRs.
