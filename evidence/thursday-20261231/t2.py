import json,glob,sys,statistics
D={}
for f in glob.glob('E:/sanguo-you-ruhe/outputs/th31/'+sys.argv[1]):
    for r in json.load(open(f,encoding='utf8')): D.setdefault((tuple(r[6]),r[2],r[3]),[[],r[0]/r[4]*100 if r[4] else 0])[0].extend(r[8])
o=[(statistics.mean(v)*m/100,statistics.mean(v),sorted(v)[len(v)//10],sum(x<5e5 for x in v)/len(v),m,q,len(v)) for q,(v,m) in D.items()]
for s,m,p,b,x,q,n in sorted(o,reverse=True)[:int(sys.argv[2])]: print(f'{s:.0f} 傷{m/1e4:.0f} P10 {p/1e4:.0f} 崩{b*100:.1f}% ×{x:.2f} n{n} 兵{q[1]}/{q[2]} '+' '.join(q[0]))
