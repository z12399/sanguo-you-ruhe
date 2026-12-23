"""週五魔孫堅：同一批亂數比較魔周瑜有沒有豪氣符文（另加對照組，確認符文在模擬裡有生效）。

用法：python evidence/config-check-20261223/friday_rune.py 2048  → 產生 outputs/fri-rune/{1004,1014}，再用 tools/phone-native/run_phone.sh 執行。
情境範本取自本機 outputs/cx18/g21t1004、g21t1014（手機模擬器的匯出目錄）。
"""
import json,random,shutil,sys
from pathlib import Path
R=Path(__file__).resolve().parents[2]; C=json.load(open(R/'evidence/roster-20261223/cards.json',encoding='utf8')); C=C if isinstance(C,list) else C['cards']
TEAM=[('童淵',5,80,'貪狼!'),('龐德',1,80,'幻化!'),('孟獲',5,60,'豪氣'),('甄姬',5,70,'悟法!'),('賈詡',5,60,'神速'),('曹沖',4,60,'紅瞳!'),('王越',5,70,'重生5'),('張星彩',4,60,'還魂')]
def pick(n,s,l,i):
    q=[c['card'] for c in C if c['tw']==n and c['card']['stars']==s and c['card']['level']==l and (c.get('ins_tw') or '')==i]; assert len(q)==1,(n,len(q),[(c['card']['stars'],c['card']['level'],c.get('ins_tw')) for c in C if c['tw']==n][:9]); return q[0]
own=[pick(*t) for t in TEAM]; N=int(sys.argv[1])
for t in ('1004','1014'):
    src=R/f'outputs/cx18/g21t{t}'; o=R/f'outputs/fri-rune/{t}'; shutil.rmtree(o,ignore_errors=True); o.mkdir(parents=True); shutil.copy(src/'boot.txt',o); shutil.copytree(src/'config',o/'config')
    f=(src/'cases.tsv').open(encoding='utf8').readline().rstrip('\n').split('\t'); base=json.loads(f[-1]); k=0; rows=[]; meta=[]
    for s in range(N):
        rng=random.Random(20261223_000+s+(500000 if t=='1014' else 0)); vec=[rng.randint(1,100) for _ in base['randinfo']['vectorrandom']]
        for v,rr in (('舊',{549:0}),('現行',{549:6756}),('主王裝豪氣',{549:6756,598:6756}),('周瑜裝假死',{549:6758}),('周瑜改無銘文',{549:0,'ins':0})):
            j=json.loads(json.dumps(base)); j['randinfo']['vectorrandom']=vec; d=j['playerinfodown']
            d['card']=[dict({q:c[q] for q in base['playerinfodown']['card'][0] if q in c},skin=0) for c in own]; d['strategy'].update(id=5,level=60); d['strategystartturn']=4
            for e in j['playerinfoup']['card']:
                e['rune']=rr.get(e['id'],e['rune']); e['inscription']=rr['ins'] if 'ins' in rr and e['id']==549 else e['inscription']
            six=lambda L:[str(x) for c in L for x in (c['id'],c['level'],c['stars'],c['inscription'],c['rune'],c['skin'])]
            rows.append('\t'.join([str(k),f'{v}/{s}',f[2],f[3],f[4],f[5],f[6],str(len(own))]+six(d['card'])+[str(len(j['playerinfoup']['card']))]+six(j['playerinfoup']['card'])+[json.dumps(j,ensure_ascii=False,separators=(',',':'))])); meta.append({'index':k,'variant':v,'seed':s}); k+=1
    (o/'cases.tsv').write_text('\n'.join(rows)+'\n',encoding='utf8',newline='\n'); (o/'meta.jsonl').write_text('\n'.join(json.dumps(m,ensure_ascii=False) for m in meta)+'\n',encoding='utf8')
    print(t,k,'場；我方',[(c['id'],c['level'],c['stars'],c['inscription']) for c in own])
