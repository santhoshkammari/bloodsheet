"""Writes a big CSV: make.py ROWS OUT.csv"""
import sys,random
n=int(sys.argv[1]);random.seed(5);c=['Delhi','Pune','Oslo','Lima','"Rio, BR"'];tail=[f'{random.randint(1,999)},{random.random()*1e4:.2f},2024-{i%12+1:02}-{i%28+1:02},{c[i%5]},note {i}' for i in range(9973)]
with open(sys.argv[2],'w') as f:
    f.write('id,qty,price,date,city,note\n')
    for a in range(1,n,100000): f.write(''.join(f'{i},{tail[i%9973]}\n' for i in range(a,min(a+100000,n))))
