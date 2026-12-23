"""命運!（隨機召喚 5 星 S 卡）的真正卡池：現用設定＋記憶體裡的排除名單＋卡牌說明文字，三邊對照。

用法：python pool_from_memory.py <本機私有資料夾>（要有 image.json 與 live-cardconfig.json）。只讀記憶體。
"""
import json,re,struct,sys
from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[2]; sys.path.insert(0,str(ROOT/'src'))
from sanguo.read_only_memory import AdbReadOnlyMemory
import opencc; CC=opencc.OpenCC('s2t'); T=lambda s: CC.convert(s).replace('曹衝','曹沖')
P=Path(sys.argv[1]); im=json.loads((P/'image.json').read_text('utf8')); B=im['base']
ADB=str(Path.home()/'AppData/Local/Android/Sdk/platform-tools/adb.exe')
root=ET.parse(ROOT/'outputs/live-config-20261223/config/CardBaseInfo.xml').getroot()
info={int(e.get('ID')):dict(e.attrib) for e in root.iter('Card') if e.get('Rare')}
for v in info.values(): v['Name']=T(v['Name'])
N=lambda i: info[i]['Name'] if i in info else str(i)
with AdbReadOnlyMemory(ADB,im['process'],deadline_seconds=20) as rd:
    # GOT 0x1253668 存的是 CardPool 物件本身的位址；最前面就是排除名單 vector<int>
    cp=struct.unpack('<Q',rd(B+0x1253668,8))[0]; a,e=struct.unpack('<QQ',rd(cp,16)); ab=struct.unpack('<%di'%((e-a)//4),rd(a,e-a))
cards=json.load(open(P/'live-cardconfig.json'))
live={c[0][0]:(c[0][1],c[0][2],c[1]) for c in cards}
says={i for i,v in info.items() if '无法被随机召唤' in v.get('desc','')}
pool=[c[0][0] for c in cards if c[0][2]==4 and c[0][0]<=299 and c[0][0] not in ab]
print('記憶體卡牌數',len(cards),'檔案卡牌數',len(info),'稀有度一致',all(live[i][1]==int(info[i]['Rare']) for i in live if i in info))
print('排除名單（記憶體）',len(ab),'種',len(set(ab)),'：',' '.join(N(i)+f'({i})' for i in sorted(set(ab))))
print('說明寫了無法被隨機召喚',len(says),'；名單有但沒寫',[N(i) for i in set(ab)-says],'；寫了但不在名單',[N(i) for i in says-set(ab)])
hi=[i for i in info if i>=300 and info[i]['Rare']=='4']
print('\n300 號以上 S 級',len(hi))
g={}
for i in hi: g.setdefault((info[i].get('type'),info[i].get('maxstar')),[]).append(i)
for k,v in sorted(g.items(),key=lambda x:str(x)): print('type/maxstar',k,len(v),' '.join(f'{N(i)}({i})' for i in v))
print('\n卡池',len(pool)); print(' '.join(f'{N(i)}({i})' for i in pool))
c=Counter(v%len(pool) for v in range(1,101)); print('兩倍機率',[N(pool[k]) for k,n in c.items() if n==2],'抽不到',[N(pool[k]) for k in range(len(pool)) if k not in c])
json.dump({'pool':pool,'abandon':sorted(set(ab)),'says':sorted(says),'names':{str(i):N(i) for i in info}},open(P/'fate-pool.json','w',encoding='utf8'),ensure_ascii=False)
