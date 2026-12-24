import sys;sys.argv=['x']
from zf import *
import collections
inv={v:k for k,v in INS.items()}
for st,p in ((35,'wu3-35'),(34,'wu3-34'),(36,'shu3-36'),(32,'wu3-32'),(30,'wu3-30')):
    l=open(f'E:/sanguo-you-ruhe/outputs/phone-native/zfp-{p}/cases.tsv',encoding='utf8').readline().rstrip('\n').split('\t');b=json.loads(next(x for x in l if x.startswith('{')))
    print(st,'舊範本首列:',[G.CARD[c['id']].get('Name')+' '+str(inv.get(c['inscription'],c['inscription'])) for c in b['playerinfoup']['card']])
    lv=('吴',30) if st==30 else ('蜀',st);node=NODES[LV[lv]['level_id']];o=[collections.Counter() for _ in range(8)]
    for s in range(300):
        up,_=X.enemy_cards(node,random.Random(s*1000003+7),{},None,None)
        for i,c in enumerate(up): o[i][G.CARD[c['id']].get('Name')+' '+str(inv.get(c['inscription'],c['inscription']))]+=1
    print('   今天會抽:',[dict(x) for x in o if len(x)>1])
