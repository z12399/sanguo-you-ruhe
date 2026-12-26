"""12/25 持卡：把現用隊從 12/23 的卡對應到 12/25 的卡（同名同銘文、等級最接近）。"""
import json,sys,subprocess,re
from zr1 import M,G,teams
OLD=dict(M.CARDS);NEW={x['instance']:x for x in json.load(open('evidence/roster-20261225/cards.json',encoding='utf-8'))['cards']}
for x in NEW.values(): x['card']['skin']=0   # 離線執行器不認得 12/25 的皮膚；只影響曹操
M.CARDS.clear();M.CARDS.update(NEW)
def mp(k):
    o=OLD[k];c=[n for n,x in NEW.items() if x['card']['id']==o['card']['id'] and x['card']['inscription']==o['card']['inscription']]
    assert c,(o['tw'],o['ins_tw']);return min(c,key=lambda n:abs(NEW[n]['card']['level']-o['card']['level']))
def teams25(): return {g:([mp(k) for k in t],s,w,p) for g,(t,s,w,p) in teams().items()}
cost=lambda q:sum(M.CARDS[z]['cost'] for z in q)
lab=lambda k:(lambda x:f"{x['tw']} {x['card']['stars']}★{x['card']['level']}（{x['ins_tw']}）")(M.CARDS[k])
def bat():
    o=subprocess.run(['adb','-s','R5CT120ZJLY','shell','dumpsys','battery'],capture_output=True,text=True).stdout
    v=int(re.search(r'level: (\d+)',o).group(1));print('電量',v,flush=True);assert v>=22,'電量不足，停止';return v
