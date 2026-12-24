"""Opens a big CSV in the window, jumps around, and compares cells and a saved copy with the file.
Usage: big.py BINARY FILE.csv [SHOTS_DIR]"""
import csv, os, random, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../tests"))
from drive import App
binary, path = sys.argv[1:3]; shots = sys.argv[3] if len(sys.argv) > 3 else "/tmp"

def cpu(p):
    f = open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split(); return (int(f[11]) + int(f[12])) / os.sysconf("SC_CLK_TCK")
def mem(p):
    v = {l.split(":")[0]: int(l.split()[1]) / 1024 for l in open(f"/proc/{p}/smaps_rollup") if ":" in l and "kB" in l}
    return f"PSS {v['Pss']:.0f} MB, private {v['Private_Dirty'] + v['Private_Clean']:.0f} MB"
def settle(p, limit=60):
    t0 = t = time.time(); c = cpu(p)
    while time.time() - t0 < limit:
        time.sleep(.05); n = cpu(p)
        if n != c: c = n; t = time.time()
        elif time.time() - t > .4: break
    return t - t0

lines = open(path, newline="").read().split("\n"); lines = lines[:-1] if lines[-1] == "" else lines
n = len(lines)
a = App(binary, path, display=":88"); t = settle(a.p.pid) + .5
print(f"{n:,} rows: all read about {t:.1f} s after the start; {mem(a.p.pid)}")
def cell(ref):
    a.goto(ref); a.key("ctrl+c"); time.sleep(.1)
    return subprocess.run(["xclip", "-o", "-selection", "clipboard"], env=a.env, capture_output=True, text=True, timeout=5).stdout.rstrip("\n")
random.seed(3); bad = 0; picks = [1, 2, n, n - 1] + [random.randint(1, n) for _ in range(16)]
for r in picks:
    row = next(csv.reader([lines[r - 1]])); got = cell(f"A{r}:F{r}").split("\t")
    if got != row:
        try: ok = all(g == w or float(g) == float(w) for g, w in zip(got, row)) and len(got) == len(row)
        except ValueError: ok = False
        if not ok: bad += 1; print("row", r, got, row)
print(f"{len(picks)} rows compared, {bad} differ; {mem(a.p.pid)}")
a.key("ctrl+End"); a.shot(f"{shots}/big_end.png")
c = cpu(a.p.pid); t = time.time()
for _ in range(20): a.do("mousemove", 600, 400, "click", "--repeat", 5, "--delay", 5, 4)
print(f"100 wheel steps used {(cpu(a.p.pid) - c) * 10:.1f} ms of CPU each"); a.shot(f"{shots}/big_mid.png")
a.enter(f"E{n // 2}", "Edited"); out = f"/tmp/big_out.csv"
if os.path.exists(out): os.remove(out)
a.key("ctrl+shift+s"); time.sleep(.2); a.key("ctrl+a"); a.type(out); t = time.time(); a.key("Return"); s = settle(a.p.pid)
print(f"saved in about {s:.1f} s; {mem(a.p.pid)}"); a.shot(f"{shots}/big_saved.png")
diff = [i for i, (x, y) in enumerate(zip(lines, open(out, newline='').read().split('\n'))) if x != y]
print("lines that differ after one edit:", [d + 1 for d in diff[:5]], len(diff), "wanted", n // 2, "size", os.path.getsize(out), os.path.getsize(path))
os.remove(out); print("alive", a.alive(), a.close()[-300:])
