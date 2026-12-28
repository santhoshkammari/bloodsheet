# Benchmarks

![Bloodsheet benchmark graph](bench.png)

Bloodsheet also opens a 1,000,000-row CSV in 7.8 ms (median of 50 launches) and edits and saves a 10,000,000-row, 467 MB CSV in about 3 s at 12 MB PSS. Gnumeric and LibreOffice were not run at those sizes: at 100,000 rows they already take seconds and hold 105-228 MB.

| App | Empty window | 100,000-row CSV (s) | Empty window | 100,000-row CSV PSS (MB) |
|---|---|---|---|---|
| Bloodsheet | 0.006 | 0.0072 | 8 | 9 |
| Gnumeric | 0.26 | 8.69 | 28 | 105 |
| LibreOffice Calc | 2.11 | 3.15 | 164 | 228 |

Method: bench/compare.py (all three apps on empty and a 100,000-row CSV), bench/start.py (launch time, median of 50), bench/big.py (10M-row edit and save). Numbers live in docs/bench-data.json; regenerate the graph with tools/bench_graph.py.
