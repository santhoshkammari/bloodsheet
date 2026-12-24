"""Time to open and memory in use, for this app, Gnumeric and LibreOffice, each on a private X server.
Usage: compare.py BINARY FILE.csv... ("" for an empty window). Ready = the window is up and the program has gone quiet."""
import os, subprocess, sys, tempfile, time
import statistics as st
prof = tempfile.mkdtemp()
APPS = {"bloodsheet": [sys.argv[1]], "gnumeric": ["gnumeric", "--no-splash"],
        "libreoffice": ["soffice", f"-env:UserInstallation=file://{prof}", "--norestore", "--nologo", "--nofirststartwizard", "--infilter=CSV:44,34,76,1", "--calc"]}
TICK = os.sysconf("SC_CLK_TCK")
def tree(p):
    kids = {}
    for d in os.listdir("/proc"):
        if d.isdigit():
            try: kids.setdefault(int(open(f"/proc/{d}/stat").read().rsplit(")", 1)[1].split()[1]), []).append(int(d))
            except OSError: pass
    out, todo = [], [p]
    while todo: q = todo.pop(); out.append(q); todo += kids.get(q, [])
    return out
def cpu(ps):
    t = 0
    for p in ps:
        try: f = open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split(); t += int(f[11]) + int(f[12])
        except OSError: pass
    return t / TICK
def mem(ps):
    r = [0, 0]
    for p in ps:
        try:
            for l in open(f"/proc/{p}/smaps_rollup"):
                if l.startswith("Pss:"): r[0] += int(l.split()[1]) / 1024
                if l.startswith("Rss:"): r[1] += int(l.split()[1]) / 1024
        except OSError: pass
    return r
def run(cmd, d, limit=170):
    env = {**os.environ, "DISPLAY": d}; env.pop("XAUTHORITY", None); env.pop("DBUS_SESSION_BUS_ADDRESS", None)
    t0 = time.time(); p = subprocess.Popen(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    seen = False; last = cpu([p.pid]); quiet = t0
    while time.time() - t0 < limit and p.poll() is None:
        time.sleep(.05); ps = tree(p.pid); n = cpu(ps); now = time.time()
        if not seen: seen = subprocess.run(["xdotool", "search", "--onlyvisible", "--name", "."], env=env, capture_output=True).stdout.strip() != b""
        # Up to 4% of a core still counts as quiet: a blinking caret is not work.
        if n - last > .04 * 1.0: last = n; quiet = now
        elif seen and now - quiet > 1.2: break
    m = mem(tree(p.pid)); shot = f"/tmp/cmp_{d[1:]}.png"; subprocess.run(["import", "-display", d, "-window", "root", shot], env=env)
    for q in tree(p.pid)[::-1]:
        try: os.kill(q, 9)
        except OSError: pass
    p.wait(); return max(quiet - t0, 0), *m, time.time() - t0 >= limit
d = f":{90 + os.getpid() % 9}"
x = subprocess.Popen(["Xvfb", d, "-screen", "0", "1366x768x24", "-noreset"], stderr=subprocess.DEVNULL); time.sleep(.5)
only = os.environ.get("ONLY", "").split(",") if os.environ.get("ONLY") else list(APPS)
for name in only:
    if name == "libreoffice": run(APPS[name], d)  # makes its profile
    for f in sys.argv[2:] or [""]:
        big = f and os.path.getsize(f) > 5e6
        r = [run(APPS[name] + ([f] if f else []), d) for _ in range(1 if big else 3)]
        print(f"{name:12} {os.path.basename(f) or 'empty':10} {st.median(a[0] for a in r):7.2f} s  PSS {st.median(a[1] for a in r):6.0f} MB  RSS {st.median(a[2] for a in r):6.0f} MB{'  still busy at the limit' if r[-1][3] else ''}", flush=True)
x.terminate()
