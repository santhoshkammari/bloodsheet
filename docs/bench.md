# Benchmarks

![Bloodsheet benchmark graph](bench.png)

Bloodsheet also opens a 1,000,000-row CSV with the window on screen in 8 ms and fully idle in 130 ms, where Gnumeric needs 87 s and 787 MB and LibreOffice 13.4 s and 303 MB. It reads all 10,000,000 rows (467 MB) in 0.7 s at 10 MB PSS, and edits and saves the whole file in about 2.4 s with exactly the edited row changed. The installed-size bar for LibreOffice counts libreoffice-calc alone; a full LibreOffice install pulls in core and common too (~318 MB on disk). Gnumeric's conversion time is ssconvert from the same package.

| App | Empty window | 1,000-row xlsx | 100,000-row CSV | 1,000,000-row CSV (s) | Empty window | 1,000-row xlsx | 100,000-row CSV | 1,000,000-row CSV PSS (MB) |
|---|---|---|---|---|---|---|---|---|
| Bloodsheet | 0.0058 | 0.0082 | 0.0082 | 0.13 | 8 | 9 | 9 | 10 |
| Gnumeric | 0.25 | 0.25 | 7.26 | 87.02 | 26 | 30 | 104 | 787 |
| LibreOffice Calc | 2.02 | 1.99 | 3.69 | 13.35 | 163 | 226 | 226 | 303 |

| Also measured | Bloodsheet | Gnumeric | LibreOffice Calc |
|---|---|---|---|
| Convert 1,000-row xlsx to csv (s) | 0.0048 | 0.096 | 0.85 |
| Installed size (MB) | 2.4 | 9.6 | 28.5 |

Method: bench/compare.py (all three apps on empty, a 1,000-row xlsx with formulas, a 100,000-row and a 1,000,000-row CSV), bench/start.py (first frame, median of 50 launches), bloodsheet --convert vs ssconvert vs soffice --headless --convert-to csv on the same xlsx (median of 5-7 runs), dpkg Installed-Size. Numbers live in docs/bench-data.json; regenerate the graph with tools/bench_graph.py.
