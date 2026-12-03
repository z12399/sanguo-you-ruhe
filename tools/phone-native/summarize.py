"""彙整手機結果：python summarize.py <匯出目錄> [對照變體] [--sort mean|p10|early]"""
import json,sys,statistics as st,collections
d=sys.argv[1];ctrl=sys.argv[2] if len(sys.argv)>2 and not sys.argv[2].startswith('--') else None
sortkey='mean'
if '--sort' in sys.argv:sortkey=sys.argv[sys.argv.index('--sort')+1]
sys.stdout.reconfigure(encoding='utf-8')
meta=[json.loads(l) for l in open(d+'/meta.jsonl',encoding='utf-8')]
res={}
for l in open(d+'/phone-results.jsonl',encoding='utf-8'):
    r=json.loads(l);res[r['index']]=r
by=collections.defaultdict(dict);bad=collections.Counter()
for m in meta:
    r=res.get(m['index'])
    if not r or 'error' in r or r.get('lethal_unverified'):bad[m['variant']]+=1;continue
    by[m['variant']][m['seed']]=(r['primary_known'],r['ui_round'])
base=by.get(ctrl,{})
rows=[]
for v,s in by.items():
    x=sorted(a for a,_ in s.values());e=[b for _,b in s.values()];n=len(x)
    row=dict(v=v,n=n,mean=st.mean(x),p10=x[n//10],p25=x[n//4],med=x[n//2],end=st.mean(e),early=sum(b<=24 for b in e)/n,bad=bad[v])
    if base and v!=ctrl:
        dd=[s[k][0]-base[k][0] for k in s if k in base]
        row['diff']=st.mean(dd);row['ci']=1.96*st.stdev(dd)/len(dd)**.5;row['win']=sum(t>0 for t in dd)/len(dd)
    rows.append(row)
rows.sort(key=lambda r:(-r['early'] if sortkey=='early' else r[sortkey]),reverse=True)
print(f"{'變體':<22}{'n':>5}{'平均':>10}{'P10':>10}{'P25':>10}{'中位':>10}{'結束':>6}{'≤24崩':>7}  對照差")
for r in rows:
    dd=f"{r['diff']:+,.0f} ±{r['ci']:,.0f} 勝{r['win']:.0%}" if 'diff' in r else ''
    print(f"{r['v']:<22}{r['n']:>5}{r['mean']:>10,.0f}{r['p10']:>10,}{r['p25']:>10,}{r['med']:>10,}{r['end']:>6.1f}{r['early']:>7.0%}  {dd}{'  錯誤'+str(r['bad']) if r['bad'] else ''}")
