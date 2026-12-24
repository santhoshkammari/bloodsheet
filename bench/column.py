"""Whole-column work on a big CSV: a sum, then a sort. Usage: column.py BINARY FILE.csv"""
import csv, os, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tests"))
from drive import App
exe, path = sys.argv[1:3]; a = App(exe, path, display=":7" + str(5 + len(path) % 2)); tick = os.sysconf("SC_CLK_TCK")
def used():
    f = open(f"/proc/{a.p.pid}/stat").read().rsplit(")", 1)[1].split(); return (int(f[11]) + int(f[12])) / tick
def quiet(limit=100):
    t0 = last = time.time(); n = used()
    while time.time() - last < .6 and time.time() - t0 < limit:
        time.sleep(.02); m = used()
        if m - n > .02: n, last = m, time.time()
    return last - t0
def pss(): return next(int(l.split()[1]) // 1024 for l in open(f"/proc/{a.p.pid}/smaps_rollup") if l.startswith("Pss:"))
def clip():
    a.key("ctrl+c"); return subprocess.run(["xclip", "-o", "-selection", "clipboard"], env=a.env, capture_output=True, text=True, timeout=60).stdout.strip()
quiet(); a.goto("H1"); a.type("=SUM(B:B)"); t0 = time.time(); a.key("Return"); t = quiet() + .06
a.goto("H1"); quiet(); got = clip(); want = sum(int(r[1]) for r in csv.reader(open(path)) if r[1] != "qty")
print(f"sum of a column: about {t:.1f} s, {got} wanted {want}, PSS {pss()} MB", flush=True)
a.key("ctrl+z"); quiet(); a.goto("C2"); a.click(238, 48); time.sleep(.2); a.shot("/tmp/data.png")
if True:
    a.click(70, 79); t = quiet(); a.goto("C2"); first = clip(); print(f"sort: about {t:.1f} s, first price {first}, PSS {pss()} MB, alive {a.alive()}"); a.shot("/tmp/sorted.png")
a.close()
