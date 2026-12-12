"""列出爭鋒某路線某關敵卡的技能與銘文說明（設定檔原文，去掉顏色標記）。
用法：python stage_skills.py 路線 關次(逗號)；也可 python stage_skills.py 卡 卡名 星"""
import json, re, sys
import xml.etree.ElementTree as ET
C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
base = {e.get('ID'): e for e in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
byname = {}
for e in base.values(): byname.setdefault(e.get('Name'), e)
sk = {e.get('ID'): e for e in ET.parse(C + 'CardSkill.xml').getroot().iter('Skill') if e.get('Name')}
skname = {}
for e in sk.values(): skname.setdefault(e.get('Name'), e)
clean = lambda s: re.sub(r'\{/?cg[^}]*\}', '', s or '')
def card(cid, star, ins=''):
    b = base[str(cid)]
    out = [f"{b.get('Name')} {star}★ 勢力{b.get('shili')} AT{b.get('AT')} HP{b.get('HP')} APL{b.get('APL')} HPL{b.get('HPL')}"]
    for s in b.find(f'Skills_{star}') or []:
        e = sk.get(s.get('ID'))
        if e is not None: out.append(f"   技 {e.get('Name')}：{clean(e.get('Description'))}")
    if ins and ins != '無':
        e = skname.get(ins)
        out.append(f"   銘 {ins}：{clean(e.get('Description')) if e is not None else '?'}")
    return '\n'.join(out)
if sys.argv[1] == '卡':
    b = byname[sys.argv[2]]; print(card(b.get('ID'), sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else '')); sys.exit()
L = json.load(open('evidence/zhengfeng-20261212/expedition-levels.json', encoding='utf-8'))
for st in map(int, sys.argv[2].split(',')):
    x = [y for y in L if y['route'] == sys.argv[1] and y['stage'] == st][0]
    print(f"== 第{st}關 {x['name']} Lv{x['level']} 城牆{x['wall']} 兵法{x['strategy']}/{x['strategy_level']}")
    for c in x['cards']:
        if 'random' in c:
            print('  隨機：' + '／'.join(f"{r['name']}{r['ins']}({r['rate']})" for r in c['random']))
            for r in c['random']: print('  ' + card(r['id'], r['star'], r['ins']))
        else:
            print('  ' + card(c['id'], c['star'], c['ins']))
