#!/usr/bin/env python3
"""Screenshot bloodsheet under each theme. Usage: python3 theme_shots.py BIN OUTDIR"""
import os, sys, time, subprocess, tempfile

BIN, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)

# a small workbook to look at
wb_dir = tempfile.mkdtemp()
import openpyxl
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Budget"
rows = [["Item", "Qty", "Price", "Total"],
        ["Blood bag", 120, 4.50, "=B2*C2"],
        ["Saline 500ml", 300, 2.10, "=B3*C3"],
        ["Cannula", 80, 1.25, "=B4*C4"],
        ["Total", "", "", "=SUM(D2:D4)"]]
for r in rows:
    ws.append(r)
xlsx = os.path.join(wb_dir, "budget.xlsx")
wb.save(xlsx)

for i, theme in enumerate(["white", "dark", "midnight", "amoled", "grey"]):
    home = tempfile.mkdtemp()
    os.makedirs(os.path.join(home, ".config", "bloodsheet"), exist_ok=True)
    with open(os.path.join(home, ".config", "bloodsheet", "theme"), "w") as f:
        f.write(theme)
    d = f":{90 + i}"
    srv = subprocess.Popen(["Xvfb", d, "-screen", "0", "1366x768x24"])
    time.sleep(1.2)
    env = dict(os.environ, DISPLAY=d, HOME=home)
    app = subprocess.Popen([BIN, xlsx], env=env)
    time.sleep(2.5)
    # open the View tab so the theme picker is visible, then shot
    subprocess.run(["xdotool", "key", "--window", "Bloodsheet", "alt+v"], env=env, capture_output=True)
    time.sleep(0.6)
    subprocess.run(["import", "-display", d, "-window", "root", f"{OUT}/{theme}.png"],
                   env=env, capture_output=True)
    app.terminate()
    srv.terminate()
    srv.wait()
    print("shot", theme)
print("done", OUT)