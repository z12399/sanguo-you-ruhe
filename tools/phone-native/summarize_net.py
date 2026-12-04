"""手機結果彙整（含王淨扣血）：python sum2.py <匯出目錄> [對照] ；net=5億-終局血量，dip=5億-最低血量"""
import json,sys,statistics as st,collections
d=sys.argv[1];ctrl=sys.argv[2] if len(sys.argv)>2 else None
sys.stdout.reconfigure(encoding='utf-8')
M=500000000
meta=[json.loads(l) for l in open(d+'/meta.jsonl',encoding='utf-8')]
res={}
for l in open(d+'/phone-results.jsonl',encoding='utf-8'):
    r=json.loads(l);res[r['index']]=r
by=collections.defaultdict(dict)
for m in meta:
    r=res.get(m['index'])
    if not r or 'error' in r or r.get('primary_hp_end',-1)<0: continue
    by[m['variant']][m['seed']]=(M-r['primary_hp_end'],r['primary_known'],M-min(r['primary_hp_min'],M),r['ui_round'])
base=by.get(ctrl,{})
rows=[]
for v,s in by.items():
    net=sorted(a[0] for a in s.values());n=len(net)
    row=dict(v=v,n=n,net=st.mean(net),p10=net[n//10],med=net[n//2],gross=st.mean(a[1] for a in s.values()),dip=st.mean(a[2] for a in s.values()),end=st.mean(a[3] for a in s.values()),pos=sum(x>0 for x in net)/n)
    if base and v!=ctrl:
        dd=[s[k][0]-base[k][0] for k in s if k in base]
        row['diff']=st.mean(dd);row['ci']=1.96*st.stdev(dd)/len(dd)**.5 if len(dd)>1 else 0
    rows.append(row)
rows.sort(key=lambda r:r['net'],reverse=True)
print(f"{'變體':<28}{'n':>5}{'淨扣平均':>12}{'淨P10':>11}{'淨中位':>11}{'有淨扣':>7}{'毛扣平均':>11}{'最深':>11}{'結束':>6}  對照差")
for r in rows:
    dd=f"{r['diff']:+,.0f} ±{r['ci']:,.0f}" if 'diff' in r else ''
    print(f"{r['v']:<28}{r['n']:>5}{r['net']:>12,.0f}{r['p10']:>11,}{r['med']:>11,}{r['pos']:>7.0%}{r['gross']:>11,.0f}{r['dip']:>11,.0f}{r['end']:>6.1f}  {dd}")
