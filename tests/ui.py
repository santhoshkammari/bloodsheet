"""Uses the app like a person and checks the files it saves. Usage: ui.py BINARY [SHOTS_DIR]"""
import csv, os, re, sys, tempfile, time, traceback
from concurrent.futures import ProcessPoolExecutor
import openpyxl
from drive import App

BIN = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "bloodsheet"
SHOTS = sys.argv[2] if len(sys.argv) > 2 else tempfile.mkdtemp()

def same(got, want):
    assert got == want, f"got {got!r}, want {want!r}"

def save_as(a, path):
    a.key("ctrl+shift+s"); time.sleep(.1)
    a.key("ctrl+a"); a.type(path); a.shot(f"{SHOTS}/saveas.png"); a.key("Return")
    for _ in range(50):
        if os.path.exists(path): break
        time.sleep(.05)
    time.sleep(.2)
    return openpyxl.load_workbook(path) if path.endswith("xlsx") else open(path).read()

def table(a):
    a.enter("A1", "Name", "Pear", "Apple", "Fig", "Date"); a.enter("B1", "Qty", "3", "1.5", "7", "2")

def typing(a, t):
    a.type("first"); a.key("Tab"); a.type("12"); a.key("Tab"); a.type("50%"); a.key("Return")
    a.type("=B1*2"); a.key("ctrl+Return"); a.key("ctrl+z"); a.key("ctrl+y")
    a.enter("A5", "2024-03-01", "true", "'007", "a\tb"[:1])
    a.goto("D1"); a.type("=su"); a.shot(f"{SHOTS}/suggest.png"); a.key("Tab"); a.click(104, 147); a.shot(f"{SHOTS}/point.png"); a.key("Return")
    a.goto("D2"); a.type("="); a.key("Left", "F4"); a.type("+1"); a.key("Return")
    a.goto("A1"); a.key("F2"); a.type("ly"); a.key("Return")
    a.goto("B9"); a.type("x"); a.key("Escape"); a.goto("B10"); a.type("gone"); a.key("Return"); a.goto("B10"); a.key("Delete")
    w = save_as(a, t + "/typing.xlsx").active
    same([c.value for c in w[1]][:4], ["firstly", 12, .5, "=SUM(B1)"])
    same(w["A2"].value, "=B1*2"); same(w["D2"].value, "=$C$2+1"); same(w["C1"].number_format, "0%")
    same(str(w["A5"].value), "2024-03-01 00:00:00"); same(w["A6"].value, True); same(w["A7"].value, "007"); same(w["B9"].value, None); same(w["B10"].value, None)

def looks(a, t):
    table(a)
    a.goto("A1:B1"); a.key("ctrl+b"); a.click(346, 79); a.click(456, 79); a.click(493, 79); a.click(557, 79)
    a.goto("B2:B5"); a.click(784, 79); a.click(853, 79); a.click(420, 79)
    a.goto("A7:C8"); a.click(643, 79); a.type("Merged"); a.key("Return")
    a.goto("A2"); a.click(104, 79); a.shot(f"{SHOTS}/painter.png"); a.key("Escape")
    a.goto("B2"); a.click(104, 79); a.drag(56, 177, 56, 192)
    a.click(238, 79); a.click(255, 192)
    w = save_as(a, t + "/looks.xlsx").active
    f = w["A1"]; same((f.font.b, f.font.i, f.fill.fgColor.rgb[-6:], f.font.color.rgb[-6:], f.alignment.horizontal), (True, True, "FFFF00", "FF0000", "center"))
    print("fmt", w["B2"].number_format, w["B2"].border.left.style, w["A3"].number_format, w["A3"].font.sz, w["A2"].number_format)
    same(str(w.merged_cells.ranges[0] if isinstance(w.merged_cells.ranges, list) else list(w.merged_cells.ranges)[0]), "A7:C8"); same(w["A7"].value, "Merged")

def structure(a, t):
    table(a); a.enter("D1", "=SUM(B2:B5)")
    a.goto("A3"); a.click(919, 79); a.click(960, 107); a.goto("B1"); a.click(935, 79); a.click(960, 128)          # a row above 3, a column left of B
    a.key("shift+F11"); a.type("on two"); a.key("Return"); a.click(100, 671)
    a.click(148 + 60, 671); time.sleep(.1); a.shot(f"{SHOTS}/sheets.png")
    a.key("ctrl+Prior", "ctrl+Prior", "ctrl+Prior")
    a.goto("A1:C6"); a.click(1137, 79); a.shot(f"{SHOTS}/filter.png")
    a.key("ctrl+shift+l")
    b = save_as(a, t + "/structure.xlsx"); w = b.worksheets[0]; print("sheets", b.sheetnames)
    same(w["E1"].value, "=SUM(C2:C6)"); same(w["A3"].value, None); same(w["A4"].value, "Apple"); same(w["C4"].value, 1.5)

def tabs(a, t):
    # Three sheets, one from the + button; the last tab dragged to the front, a shaky click, then the front one to the end.
    a.enter("A1", "one"); a.click(155, 671); a.enter("A1", "two"); a.key("shift+F11"); a.enter("A1", "three")
    a.drag(240, 671, 78, 671); a.shot(f"{SHOTS}/tabs.png"); a.enter("B1", "moved")
    a.do("mousemove", 170, 671); a.do("mousedown", 1); a.do("mousemove", 173, 671); a.do("mouseup", 1); a.enter("B1", "clicked")
    a.do("mousemove", 95, 671); a.do("mousedown", 1); a.do("mousemove", 200, 671); a.do("mousemove", 600, 671); a.shot(f"{SHOTS}/tabdrag.png"); a.do("mouseup", 1); a.enter("C1", "last")
    b = save_as(a, t + "/tabs.xlsx")
    same([[c.value for c in w[1]] for w in b.worksheets], [["one", "clicked"], ["two"], ["three", "moved", "last"]])

def sorting(a, t):
    table(a); a.goto("A2"); a.click(1153, 79); a.click(1180, 107); a.shot(f"{SHOTS}/sorted.png")
    a.goto("F1"); a.type("1"); a.key("Return"); a.type("2"); a.key("Return"); a.goto("F1:F2"); a.shot(f"{SHOTS}/handle.png"); a.drag(319, 169, 300, 230)
    a.enter("G1", "Mon", ); a.goto("G1"); a.drag(367, 154, 350, 200)
    a.goto("H1:H4"); a.type("=F1*2"); a.key("ctrl+Return")
    w = save_as(a, t + "/sort.xlsx").active
    same([w.cell(i, 1).value for i in range(1, 6)], ["Name", "Apple", "Date", "Fig", "Pear"]); same([w.cell(i, 2).value for i in range(1, 6)], ["Qty", 1.5, 2, 7, 3])
    same([w.cell(i, 6).value for i in range(1, 7)], [1, 2, 3, 4, 5, 6]); same([w.cell(i, 7).value for i in range(1, 5)], ["Mon", "Tue", "Wed", "Thu"])
    same([w.cell(i, 8).value for i in range(1, 5)], [f"=F{i}*2" for i in range(1, 5)])

def clipboard(a, t):
    table(a); a.goto("A1:B3"); a.key("ctrl+c"); a.goto("D1"); a.key("ctrl+v"); a.goto("A5:B5"); a.key("ctrl+x"); a.goto("D8"); a.key("ctrl+v")
    out = os.popen(f"DISPLAY={a.d} timeout 2 xclip -selection clipboard -o 2>/dev/null").read()
    a.goto("A1:B2"); a.key("ctrl+c"); out = os.popen(f"DISPLAY={a.d} timeout 2 xclip -selection clipboard -o 2>&1").read(); print("clip", repr(out))
    os.system(f"printf 'x\\t1,234\\ny\\t5' | DISPLAY={a.d} xclip -selection clipboard -i"); a.goto("G1"); a.key("ctrl+v"); time.sleep(.2)
    w = save_as(a, t + "/clip.xlsx").active
    same([w["D1"].value, w["E3"].value, w["D8"].value, w["E8"].value, w["A5"].value], ["Name", 1.5, "Date", 2, None]); same([w["G1"].value, w["H1"].value, w["G2"].value, w["H2"].value], ["x", 1234, "y", 5])

def grab(a, t):
    # A drag holds the pointer grab: while held, the pointer is confined to the window;
    # the release lets it go. Shrunk to 500px so the pointer can leave the window
    # (staying inside the 700px screen, which is all the default Xvfb gives us).
    wid = os.popen(f"DISPLAY={a.d} xdotool search --name Bloodsheet 2>/dev/null").read().split("\n")[0]
    os.system(f"DISPLAY={a.d} xdotool windowsize {wid} 1366 500"); time.sleep(.4)
    table(a)
    a.do("mousemove", 108, 170); a.do("mousedown", 1); a.do("mousemove", 155, 210)
    a.do("mousemove", 155, 650)   # below the 500px window, still on the 700px screen
    held = int(os.popen(f"DISPLAY={a.d} xdotool getmouselocation 2>/dev/null").read().split("y:")[1].split(" ")[0])
    a.do("mouseup", 1); a.do("mousemove", 155, 650)
    free = int(os.popen(f"DISPLAY={a.d} xdotool getmouselocation 2>/dev/null").read().split("y:")[1].split(" ")[0])
    a.shot(f"{SHOTS}/grab.png")
    same(held < 500, True); same(free, 650)

def finding(a, t):
    table(a); a.goto("A1"); a.key("ctrl+f"); a.type("p"); a.key("Return"); a.shot(f"{SHOTS}/find.png"); a.key("Return"); a.key("Escape")
    a.key("ctrl+h"); a.key("ctrl+a"); a.type("e"); a.key("Tab"); a.type("EE"); a.shot(f"{SHOTS}/replace.png")
    a.key("Escape"); a.key("F5"); a.shot(f"{SHOTS}/goto.png"); a.key("Escape"); a.key("F1"); a.shot(f"{SHOTS}/help.png"); a.key("Escape")
    a.key("alt+q"); a.type("free"); a.shot(f"{SHOTS}/search.png"); a.key("Escape")
    a.key("ctrl+o"); time.sleep(.1); a.shot(f"{SHOTS}/open.png"); a.shot(f"{SHOTS}/dirty.png"); a.key("Escape")
    a.click(166, 79, 1); a.key("Escape"); a.click(60, 300, 3); a.shot(f"{SHOTS}/cellmenu.png"); a.key("Escape"); a.click(100, 132, 3); a.shot(f"{SHOTS}/colmenu.png"); a.key("Escape")
    s = save_as(a, t + "/find.csv"); a.shot(f"{SHOTS}/csvsaved.png"); same(s.replace("\r", "").strip().split("\n")[1], "Pear,3")


def intl(a, t):
    # us-intl dead keys and legacy Latin Extended keysyms, as they arrive on the wire.
    os.system(f"DISPLAY={a.d} setxkbmap -layout us -variant intl")
    dump = t + "/map.xkb"
    os.system(f"DISPLAY={a.d} xkbcomp {a.d} - > {dump} 2>/dev/null")
    patched, n = re.subn(r"key <FK13> \{[^}]*\};", "key <FK13> { [ scaron, scaron ] };", open(dump).read())
    assert n == 1, "could not patch the keymap"
    open(dump, "w").write(patched)
    os.system(f"DISPLAY={a.d} xkbcomp {dump} {a.d} 2>/dev/null")
    a.goto("A1"); a.key("dead_acute"); a.type("a"); a.key("Return")   # ' a composes to á
    a.goto("A2"); a.key("scaron"); a.key("Return")                    # the legacy keysym 0x01b9 types š
    w = save_as(a, t + "/intl.xlsx").active
    same([w["A1"].value, w["A2"].value], ["á", "š"])


def run(job):
    i, f = job
    t = tempfile.mkdtemp(); a = None
    try:
        a = App(BIN, display=f":{80 + i}", env={"HOME": t}); f(a, t); ok = a.alive(); why = "" if ok else "the app died: " + a.close()
    except Exception as e: ok, why = False, traceback.format_exc(limit=-2)
    if a and a.x.poll() is None:
        try: a.shot(f"{SHOTS}/end_{f.__name__}.png")
        except Exception: pass
        a.close()
    return f.__name__, ok, why

if __name__ == "__main__":
    with ProcessPoolExecutor(6) as ex: res = list(ex.map(run, enumerate([typing, looks, structure, tabs, sorting, clipboard, grab, finding, intl])))
    for n, ok, why in res: print("ok  " if ok else "FAIL", n, why)
    sys.exit(not all(r[1] for r in res))
