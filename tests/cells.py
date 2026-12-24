"""Compares every cell the app reads with openpyxl. Usage: cells.py BINARY FILE REFERENCE.xlsx"""
import sys,subprocess,datetime as D,math
from openpyxl import load_workbook
exe,f,ref=sys.argv[1:4]
out=subprocess.run([exe,"--cells",f],capture_output=True)
if out.returncode: print(f,"FAILED",out.stderr.decode()); sys.exit(1)
def un(s): 
    r=[];i=0
    while i<len(s):
        if s[i]=="\\": r.append({"t":"\t","n":"\n","r":"\r","\\":"\\"}[s[i+1]]); i+=2
        else: r.append(s[i]); i+=1
    return "".join(r)
got={}
for l in out.stdout.decode().split("\n")[:-1]:
    a=l.split("\t"); 
    if a[3]!="e": got[tuple(map(int,a[:3]))]=(a[3],un(a[4]),un(a[5]),un(a[6]))
wb=load_workbook(ref,data_only=True); want={}
for si,ws in enumerate(wb.worksheets):
    for row in ws.iter_rows():
        for c in row:
            if c.value is not None: want[(si,c.row-1,c.column-1)]=c.value
from openpyxl.utils.datetime import to_excel
bad=0;new=0
for k in sorted(set(got)|set(want)):
    g=got.get(k); w=want.get(k)
    if w is None and g[1]=="" and g[0]=="s": continue
    if w is None and g[3]: new+=1; continue
    ok=g is not None and w is not None
    if ok:
        if isinstance(w,bool): ok=g[0]=="b" and (g[2]=="TRUE")==w
        elif isinstance(w,(D.datetime,D.date,D.time,D.timedelta)): ok=g[0]=="n" and abs(float(g[1])-to_excel(w))<1e-6
        elif isinstance(w,(int,float)): ok=g[0]=="n" and (float(g[1])==w or math.isclose(float(g[1]),w,rel_tol=1e-14))
        elif isinstance(w,str) and w in ("#N/A","#DIV/0!","#REF!","#NAME?","#VALUE!","#NUM!","#NULL!"): ok=g[0]=="x" and g[2]==w
        else: ok=g[0]=="s" and g[1]==str(w).replace("\r\n","\n")
    if not ok:
        bad+=1
        if bad<6: print("  ",k,"want",repr(w),"got",g)
print(f,"cells",len(want),"bad",bad,"computed",new, out.stderr.decode().strip())
