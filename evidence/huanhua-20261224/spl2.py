"""把 z2 的第 34／35／36 關按敵方會隨機的銘文拆開。參數：hhzf2 目錄"""
import json,collections,sys
D='outputs/phone-native/'+sys.argv[1]+'/';Z=json.load(open('z2.json',encoding='utf8'));n=256
r={}
for l in open(D+'r.jsonl',encoding='utf8'):
    if l.startswith('{'): x=json.loads(l);r[x['index']]=x['down_win'] and not any(c[1]<=0 or c[7] for c in x['cards'])
IN={2184:'斬殺5',2203:'冥陣',2200:'豪氣',2154:'淨化5',2201:'神速',2202:'劍心',2213:'戰意',2271:'明道'}
want={i for i,z in enumerate(Z) if z[3][1] in (34,35,36)};o=collections.defaultdict(lambda:collections.defaultdict(list))
for i,l in enumerate(open(D+'cases.tsv',encoding='utf8')):
    j=i//n
    if j not in want: continue
    b=json.loads(next(x for x in l.rstrip('\n').split('\t') if x.startswith('{')));e=b['playerinfoup']['card']
    for k in range(len(e)): o[j][(k,e[k]['inscription'])].append(r[i])
out=[]
for j in sorted(want):
    d=o[j];ks=sorted({k for k,_ in d if len([1 for a,_ in d if a==k])==2});big=max(ks,key=lambda k:abs((lambda v:v[0]-v[1])([sum(d[q])/len(d[q]) for q in d if q[0]==k])))
    s={IN.get(q[1],q[1]):round(100*sum(d[q])/len(d[q])) for q in d if q[0]==big};out.append((Z[j][3][1],Z[j][0]+Z[j][1],Z[j][2],round(Z[j][5][0],1),f'敵第{big+1}張',s))
for x in sorted(out,key=lambda x:(x[0],-x[3])): print(*x)
json.dump(out,open('z2-split.json','w',encoding='utf8'),ensure_ascii=False)
