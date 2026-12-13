"""通天塔貪婪補位（預設第 79 關；環境變數 FLOOR、FACTION=0魏1蜀2吳3群 只選該勢力、FULL=1 一定補滿 8 張）：從 12/13 持卡（含低等級卡）挑卡加到陣容末端，down_cards 直接帶卡。
用法：python greedy79.py 名稱 場數 起始鍵逗號 [兵法]"""
import json, os, shutil, subprocess, sys, xml.etree.ElementTree as ET
name, ns, start = sys.argv[1], int(sys.argv[2]), sys.argv[3].split(',')
sid = int(sys.argv[4]) if len(sys.argv) > 4 else 8
PY = 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe'
ADB = '/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb -s R5CT120ZJLY'
C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
base = {int(e.get('ID')): e.get('Name') for e in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
shili = {int(e.get('ID')): e.get('shili') for e in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
FLOOR = int(os.environ.get('FLOOR', 79)); FACTION = os.environ.get('FACTION'); FULL = os.environ.get('FULL') == '1'
sk = {int(e.get('ID')): e.get('Name') for e in ET.parse(C + 'CardSkill.xml').getroot().iter('Skill')}
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: r for r in n}
nm = lambda k: base.get(K[k]['card']['id'], '?')
lab = lambda k: f"{nm(k)}{K[k]['card']['stars']}★{K[k]['card']['level']}{sk.get(K[k]['card']['inscription'], '')}"
cost = lambda L: sum(K[k]['cost'] for k in L)
seen = {}
for k, r in K.items():
    c = r['card']
    if c['id'] in base and (FACTION is None or shili.get(c['id']) == FACTION): seen.setdefault((c['id'], c['stars'], c['level'], c['inscription']), k)
cands = list(seen.values())
def evaluate(lineups, tag):
    V = {f'v{i}': {'lineup': ['card82'], 'down_cards': [dict(K[k]['card']) for k in L], 'player_wall': 45000, 'player_level': 76, 'sid': sid} for i, L in enumerate(lineups)}
    spec = f'outputs/tower/g{FLOOR}-{name}-{tag}.json'; out = f'outputs/tower/g{FLOOR}-{name}-{tag}'
    json.dump({'floor': FLOOR, 'seeds': list(range(40000, 40000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec, 'w', encoding='utf-8'))
    shutil.rmtree(out, ignore_errors=True)
    env = dict(os.environ, MSYS_NO_PATHCONV='1', PYTHONPATH='src', PYTHONIOENCODING='utf-8')
    subprocess.run([PY, 'evidence/tower-20261213/export_tower.py', spec, out], env=env, check=True, capture_output=True)
    subprocess.run(['sh', 'tools/phone-native/run_phone.sh', out, '-j', '7'], env=dict(env, ADB=ADB), check=True, capture_output=True)
    agg = {}
    for l in open(out + '/phone-results.jsonl', encoding='utf-8'):
        if l.startswith('{'):
            r = json.loads(l)
            if 'error' in r: continue
            a = agg.setdefault(r['label'].rsplit('/', 1)[0], [0, 0, 0, 0]); a[0] += 1; a[1] += bool(r['down_win'] and r['cond']); a[2] += sum(r['up_dhf']); a[3] += r['ui_round']
    return {k: (a[1] / a[0], -a[2] / a[0], a[3] / a[0]) for k, a in agg.items()}
cur = start; best = evaluate([cur], 'base')['v0']; print('起始', [lab(k) for k in cur], best, flush=True)
while len(cur) < 8:
    names = {nm(k) for k in cur}
    trial = [cur + [k] for k in cands if nm(k) not in names and cost(cur + [k]) <= 166]
    res = evaluate(trial, f'r{len(cur)}')
    ranked = sorted(((res[f'v{i}'], L) for i, L in enumerate(trial) if f'v{i}' in res), key=lambda x: x[0], reverse=True)
    for s, L in ranked[:5]: print(f'  +{lab(L[-1])} 勝{100*s[0]:.1f}% 敵剩{-s[1]:.1f} 回合{s[2]:.1f}', flush=True)
    if not ranked or (ranked[0][0] <= best and not FULL): print('不再進步', flush=True); break
    best, cur = ranked[0]; print('輪選', lab(cur[-1]), [lab(k) for k in cur], '統率', cost(cur), best, flush=True)
print('最終', [lab(k) for k in cur], cur, best, flush=True)
