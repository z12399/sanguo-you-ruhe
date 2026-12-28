import json,collections
from eng import *
Z=json.load(open('outputs/phone-native/inv/guo2-豪氣.json',encoding='utf-8'));p=Z['果5'];I=collections.Counter()
SN={1:'雷暴',2:'援兵',3:'石膚',4:'破魔',5:'鼓舞',6:'骨刺',7:'爆破',8:'復生',9:'毀滅',10:'術鏡',11:'淨化',12:'修葺'}
import re
nm={}
for l in open('docs/smash-levels.md',encoding='utf-8'):
    m=re.match(r'\| (\d+) \| ([^|]+) \|',l)
    if m: nm[m[1]]=m[2].strip()
b=json.load(open('outputs/phone-native/inv/ladder2.json',encoding='utf-8'))['基準'];o=[]
for g,v in p.items():
    t,s,w=v['j'][:3];h=[k for k in t if k.startswith('N155|')]
    if h: I[G.INS_NAME[get(h[0])['card']['inscription']]]+=1
    o.append(f"| {nm[g]} {g} | {b[g]['v']['180']:.0f}% → {v['v']['180']:.0f}% | {'、'.join(get(k)['tw']+('**5★**' if k in h else '')+'（'+G.INS_NAME.get(get(k)['card']['inscription'],'')+'）' for k in t)} | {SN[s]} 第 {w} 回合 |" if h else '')
print(I);print('\n'.join(x for x in o if x))
