"""Time from starting the process until the X server has drawn the first full frame.
Usage: start.py BINARY [FILE] [-n RUNS] [-d DISPLAY]"""
import argparse, os, statistics as st, subprocess, sys, time
p = argparse.ArgumentParser(); p.add_argument("bin"); p.add_argument("file", nargs="?"); p.add_argument("-n", type=int, default=50); p.add_argument("-d", default=":78"); p.add_argument("-gap", type=float, default=0, help="idle seconds between runs; the CPU clocks down after about 0.02")
a = p.parse_args()
env = {**os.environ, "DISPLAY": a.d, "BLOODSHEET_ONCE": "1"}
x = None
if not os.path.exists("/tmp/.X11-unix/X" + a.d[1:]):
    x = subprocess.Popen(["Xvfb", a.d, "-screen", "0", "1366x768x24", "-noreset"], stderr=subprocess.DEVNULL); time.sleep(.6); env.pop("XAUTHORITY", None)
t = []
for i in range(a.n + 3):
    r, w = os.pipe()
    t0 = time.perf_counter_ns()
    pid = os.posix_spawn(a.bin, [a.bin] + ([a.file] if a.file else []), env, file_actions=[(os.POSIX_SPAWN_DUP2, w, 1)])
    os.close(w); got = os.read(r, 6); t1 = time.perf_counter_ns(); os.waitpid(pid, 0); os.close(r)
    assert got == b"shown\n", got
    if i >= 3: t.append((t1 - t0) / 1e6)
    time.sleep(a.gap)
if x: x.terminate(); x.wait()
t.sort(); print(f"{a.file or 'empty'} gap {a.gap}: median {st.median(t):.2f} ms, p95 {t[int(len(t) * .95)]:.2f}, min {t[0]:.2f}, max {t[-1]:.2f}, runs {len(t)}")
