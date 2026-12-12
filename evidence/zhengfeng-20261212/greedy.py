"""爭鋒貪婪選卡：每輪把每張候選卡加進陣容各模擬一次，留總勝率最高者，直到 7 張或不再進步。
用法: python greedy.py 名稱 路線 關次(逗號) 勢力碼(1蜀/2吳/0魏) 已陣亡名(逗號) 起始卡(逗號,可空) 場數"""
import json, re, subprocess, sys, os
sys.path.insert(0,'src')
import xml.etree.ElementTree as ET
from sanguo._guild_boss import io
name,route,stages,country,dead,start,ns=sys.argv[1:8]
sc=io.read('models/boss-rotation-special1002-scenario-20261102-v2.json')
roster,index,costs,refs=io.load_sources(sc)
C='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
base={int(e.get('ID')):e for e in ET.parse(C+'CardBaseInfo.xml').getroot().iter('Card')}
sk={e.get('ID'):e.get('Name') for e in ET.parse(C+'CardSkill.xml').getroot().iter() if e.get('ID')}
nm=lambda k:base[costs[k]['card']['id']].get('Name')
dead=set(x for x in dead.split(',') if x)
pool={}
for k,v in costs.items():
    c=v['card']; b=base.get(c['id'])
    if b is None or b.get('shili') not in (country,'3') or c['level']<60 or b.get('Name') in dead: continue
    key=(b.get('Name'),c['inscription']); s=(c['stars'],c['level'])
    if key not in pool or s>pool[key][1]: pool[key]=(k,s)
label={k:f"{n}{sk.get(str(i),'')}" for (n,i),(k,_) in pool.items()}
cost=lambda L:sum(costs[k]['cost'] for k in L)
cur=[x for x in start.split(',') if x]; best=-1
def run(V,tag):
    json.dump({k:{'lineup':L,'sid':11,'lvl':60,'gate':0} for k,L in V.items()},open(f'outputs/smash/zf-v-{tag}.json','w',encoding='utf-8'),ensure_ascii=False)
    out=subprocess.run(['sh','evidence/zhengfeng-20261212/zfsim.sh',tag,route,stages,f'outputs/smash/zf-v-{tag}.json'],capture_output=True,text=True,encoding='utf-8',env=dict(os.environ,NS=ns)).stdout
    R={};st=None
    for l in out.splitlines():
        m=re.match(r'== 第 (\d+)',l)
        if m: st=int(m.group(1)); continue
        p=l.split()
        if len(p)>3 and p[2].endswith('%'): R.setdefault(p[0],{})[st]=float(p[2][:-1])
    return R
r=0
while len(cur)<7:
    r+=1; names={nm(x) for x in cur}; V={}
    for k,lab in label.items():
        if nm(k) in names or cost(cur+[k])>166: continue
        V[lab]=cur+[k]
    R=run(V,f'{name}-g{r}')
    top=sorted(R.items(),key=lambda kv:-sum(kv[1].values()))
    print(f'第{r}輪', [(k,v) for k,v in top[:5]], flush=True)
    k,v=top[0]; s=sum(v.values())
    if s<=best: print('不再進步'); break
    best=s; cur=V[k]
print('結果', [label.get(x,x) for x in cur], cur, best)
