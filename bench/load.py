"""Time from start until a big CSV is fully read, watched through the bytes the kernel has handed over.
Usage: load.py BINARY FILE.csv [RUNS] [cold]   cold drops the file from the page cache before each run"""
import os, statistics as st, subprocess, sys, time
exe, path = sys.argv[1:3]; size = os.path.getsize(path); t = []
x = subprocess.Popen(["Xvfb", ":79", "-screen", "0", "1366x768x24", "-noreset"], stderr=subprocess.DEVNULL); time.sleep(.6)
env = {**os.environ, "DISPLAY": ":79"}; env.pop("XAUTHORITY", None)
for _ in range(int(sys.argv[3]) if len(sys.argv) > 3 else 7):
    if 'cold' in sys.argv:
        with open(path, 'rb') as f: os.fsync(f.fileno()); os.posix_fadvise(f.fileno(), 0, 0, os.POSIX_FADV_DONTNEED)
    t0 = time.perf_counter(); p = subprocess.Popen([exe, path], env=env)
    while int(open(f"/proc/{p.pid}/io").readline().split()[1]) < size:
        assert time.perf_counter() - t0 < 60, "never read it all"
        time.sleep(.001)
    t.append(time.perf_counter() - t0); p.kill(); p.wait(); time.sleep(.2)
x.terminate(); print(f"{os.path.basename(path)}: {size / 1e6:.0f} MB read in {st.median(t):.2f} s (min {min(t):.2f}, max {max(t):.2f}, {len(t)} runs)")
