"""Drives the real window on a private X server with a mouse and a keyboard."""
import os, subprocess, time

class App:
    def __init__(self, binary, *args, display=":77", size="1366x700", env=None):
        self.d = display
        self.x = subprocess.Popen(["Xvfb", display, "-screen", "0", size + "x24", "-noreset"], stderr=subprocess.DEVNULL)
        for _ in range(100):
            if os.path.exists("/tmp/.X11-unix/X" + display[1:]): break
            time.sleep(.02)
        time.sleep(.1)
        self.env = {**os.environ, "DISPLAY": display, **(env or {})}
        self.env.pop("XAUTHORITY", None)
        self.p = subprocess.Popen([binary, *args], env=self.env, stderr=subprocess.PIPE)
        time.sleep(.5)
    def do(self, *a):
        subprocess.run(["xdotool", *map(str, a)], env=self.env, check=True)
        time.sleep(.06)
    def key(self, *k): self.do("key", *k)
    def type(self, s): self.do("type", "--delay", "4", s)
    def click(self, x, y, b=1, n=1): self.do("mousemove", x, y, "click", *(["--repeat", n, "--delay", 60] if n > 1 else []), b)
    def drag(self, x, y, x2, y2):
        self.do("mousemove", x, y, "mousedown", 1); self.do("mousemove", (x + x2) // 2, (y + y2) // 2)
        self.do("mousemove", x2, y2); self.do("mouseup", 1)
    def goto(self, ref):
        self.click(50, 106); self.type(ref); self.key("Return")
    def enter(self, ref, *vals):
        self.goto(ref)
        for v in vals: self.type(v); self.key("Return")
    def shot(self, name): subprocess.run(["import", "-display", self.d, "-window", "root", name], check=True)
    def alive(self): return self.p.poll() is None
    def close(self):
        self.p.kill(); self.p.wait(); self.x.terminate(); self.x.wait()
        return self.p.stderr.read().decode()
