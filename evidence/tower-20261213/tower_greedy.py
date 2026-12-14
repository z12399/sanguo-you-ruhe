"""通天塔貪婪選卡：每輪把每張持有卡（不換銘文）加到陣容末端各模擬 N 場，
依（勝率、敵方剩餘張數少、存活回合多）留最佳者，直到 8 張或不再進步。
用法（venv python, PYTHONPATH=src）：python tower_greedy.py 名稱 樓層 場數 [起始卡鍵,逗號] [兵法id]
"""
import json
import os
import shutil
import subprocess
import sys
import xml.etree.ElementTree as ET

sys.path.insert(0, 'src')
from sanguo._guild_boss import io  # noqa: E402

name, floor, ns = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
start = [x for x in (sys.argv[4] if len(sys.argv) > 4 else '').split(',') if x]
sid = int(sys.argv[5]) if len(sys.argv) > 5 else 11
CAP = int(os.environ.get('CAP', '166'))
PY = 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe'
ADB = '/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb -s R5CT120ZJLY'
sc = io.read('models/boss-rotation-special1002-scenario-20261102-v2.json')
_, _, costs, _ = io.load_sources(sc)
C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
base = {int(e.get('ID')): e for e in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
sk = {e.get('ID'): e.get('Name') for e in ET.parse(C + 'CardSkill.xml').getroot().iter() if e.get('ID')}


def nm(k):
    return base[costs[k]['card']['id']].get('Name')


def label(k):
    c = costs[k]['card']
    return f"{nm(k)}{c['stars']}★{c['level']}{sk.get(str(c['inscription']), '')}"


pool = {}
for k, v in costs.items():
    c = v['card']
    if c['id'] not in base or c['level'] < 60:
        continue
    key = (nm(k), c['inscription'])
    s = (c['stars'], c['level'])
    if key not in pool or s > pool[key][1]:
        pool[key] = (k, s)
cands = [k for k, _ in pool.values()]


def cost(L):
    return sum(costs[k]['cost'] for k in L)


def evaluate(variants, tag):
    out = f'outputs/tower/g-{name}-{tag}'
    spec = {'floor': floor, 'seeds': list(range(1000, 1000 + ns)), 'player_wall': 45000, 'enemy_gate': int(os.environ.get('ENEMY_GATE', '0')),
            'variants': {k: {'lineup': L, 'sid': sid, 'lvl': 0 if sid == 0 else 60} for k, L in variants.items()}}
    sp = out + '.json'
    json.dump(spec, open(sp, 'w', encoding='utf-8'), ensure_ascii=False)
    shutil.rmtree(out, ignore_errors=True)
    env = dict(os.environ, MSYS_NO_PATHCONV='1', PYTHONPATH='src', PYTHONIOENCODING='utf-8')
    subprocess.run([PY, 'evidence/tower-20261213/export_tower.py', sp, out], env=env, check=True,
                   capture_output=True)
    subprocess.run(['sh', 'tools/phone-native/run_phone.sh', out, '-j', '7'], env=dict(env, ADB=ADB), check=True,
                   capture_output=True)
    res = {}
    for line in open(out + '/phone-results.jsonl', encoding='utf-8'):
        if not line.startswith('{'):
            continue
        r = json.loads(line)
        if 'error' in r:
            continue
        k = r['label'].rsplit('/', 1)[0]
        a = res.setdefault(k, [0, 0, 0, 0])
        a[0] += r['down_win'] and r['cond']
        a[1] += sum(r['up_dhf'])
        a[2] += r['ui_round']
        a[3] += 1
    return {k: (a[0] / a[3], -a[1] / a[3], a[2] / a[3]) for k, a in res.items() if a[3]}


cur, best = list(start), None
if cur:
    best = evaluate({'cur': cur}, 'start')['cur']
    print('起始', [label(k) for k in cur], best, flush=True)
step = 0
while len(cur) < 8:
    step += 1
    names = {nm(k) for k in cur}
    V = {}
    for k in cands:
        if nm(k) in names or cost(cur + [k]) > CAP:
            continue
        V[k] = cur + [k]
    if not V:
        break
    R = evaluate(V, f's{step}')
    top = sorted(R.items(), key=lambda kv: kv[1], reverse=True)
    for k, sc_ in top[:5]:
        print(f'  第{step}輪 +{label(k)} 勝{sc_[0]*100:.1f}% 敵剩{-sc_[1]:.1f} 回合{sc_[2]:.1f}', flush=True)
    k, s = top[0]
    if best is not None and s <= best:
        print('不再進步，停止', flush=True)
        break
    cur.append(k)
    best = s
    print(f'第{step}輪選 {label(k)}：{[label(x) for x in cur]} 統率{cost(cur)} {s}', flush=True)
print('最終', [label(k) for k in cur], cur, best)
