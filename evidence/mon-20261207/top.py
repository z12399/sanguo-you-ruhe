"""各變體的最高幾場與分位。用法：top.py OUTDIR"""
import json,sys,collections
sys.stdout.reconfigure(encoding='utf-8')
d=sys.argv[1];by=collections.defaultdict(list)
for l in open(d+'/phone-results.jsonl',encoding='utf-8'):
    r=json.loads(l);v,s=r['label'].rsplit('/',1);by[v].append((r['primary_known'],int(s),r['ui_round']))
for v,xs in by.items():
    xs.sort(reverse=True);n=len(xs)
    print(v,'最高',[f'{a:,}(種{s},R{u})' for a,s,u in xs[:4]],'P90',f'{xs[n//10][0]:,}')
