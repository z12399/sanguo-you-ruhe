"""主線換銘文座標搜尋（使用者 2026-12-14 規則：現有六階以上銘文的卡不換；五階含以下都可換成可取得五階銘文）。
每輪：對每張可換卡試每個可取得五階銘文（排除原生衝突表、統率 >166），取最佳單一替換，直到不再進步。
用法：python insc_search.py TAG STORY DIFF SID NSEEDS ROUNDS 'card206:s3,card220:i2201,...'
卡鍵修飾：:sN 星級、:iN 現有銘文覆寫（遊戲內實況與 12/13 快照不同時用）。
統率：換成五階 = base_cost + 2 + rune_delta（search.INSCRIPTION_RARE_COST）。"""
import json, os, shutil, subprocess, sys, time
import xml.etree.ElementTree as ET
tag, story, diff, sid, ns, rounds, toks = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), sys.argv[7]
D = 'evidence/story-20261214/'
C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
PY = 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe'
ADB = '/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb -s R5CT120ZJLY'
UNOB6 = {2267, 2268, 2269, 2272, 2273}
RC = [0, 0, 1, 1, 2, 2, 3, 3, 0]
rare = {int(e.get('id')): int(e.get('rare')) for e in ET.parse(C + 'Inscription.xml').getroot().iter('Inscription') if e.get('rare')}
iname = {int(e.get('ID')): e.get('Name') for e in ET.parse(C + 'CardSkill.xml').getroot().iter() if e.get('ID') and e.get('Name')}
guide = {int(e.get('id')) for e in ET.parse(C + 'InscriptionGuide.xml').getroot().iter('Inscription')}
# 花魂、虎符、貪婪、明道 資料標 rare 5 但非一般混沌可洗（明道使用者稱六階），排除
CAND = sorted(i for i in guide if rare.get(i) == 5 and i not in (1998, 1999, 2270, 2271))
NM = {int(c.get('ID')): c.get('Name') for c in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}
conf = {}
for r in json.load(open('models/inscription-conflicts-owned-20261208.json', encoding='utf-8'))['cards']:
    conf.setdefault(r['card_id'], set()).update(x['id'] for x in r['conflicts'])
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
R = {r['instance']: r for r in n}
slots = []
for t in toks.split(','):
    k, *mods = t.split(':')
    c = dict(R[k]['card'], skin=0)
    for m in mods:
        c[{'s': 'stars', 'i': 'inscription', 'l': 'level'}[m[0]]] = int(m[1:])
    ins = c['inscription']
    slots.append({'k': k, 'card': c, 'base': R[k]['base_cost'] + R[k]['rune_delta'],
                  'lock': rare.get(ins, 0) >= 6, 'conf': conf.get(c['id'])})
def scost(s, ins): return s['base'] + RC[rare[ins] - 1] if ins else s['base']
def lab(i, ins): s = slots[i]; return f"{NM[s['card']['id']]}{s['card']['stars']}★{s['card']['level']}{iname.get(ins, '無')}"
def evaluate(V, step, nseed=None):
    nseed = nseed or ns
    spec = D + f'is-{tag}-{step}.json'; out = D + f'o-is-{tag}-{step}'
    var = {}
    for name, ins in V.items():
        var[name] = {'lineup': ['card82'], 'down_cards': [dict(s['card'], inscription=x) for s, x in zip(slots, ins)],
                     'player_level': 76, 'sid': sid, 'lvl': 0 if sid == 0 else 60, 'gate': 0}
    json.dump({'floor': story, 'story': story, 'diff': diff, 'seeds': list(range(170000, 170000 + nseed)), 'player_wall': 45000,
               'enemy_gate': 0, 'variants': var}, open(spec, 'w', encoding='utf-8'), ensure_ascii=False)
    shutil.rmtree(out, ignore_errors=True)
    env = dict(os.environ, MSYS_NO_PATHCONV='1', PYTHONPATH='src', PYTHONIOENCODING='utf-8')
    subprocess.run([PY, D + 'export_story.py', spec, out], env=env, check=True, capture_output=True)
    subprocess.run(['sh', 'tools/phone-native/run_phone.sh', out, '-j', '7'], env=dict(env, ADB=ADB), check=True, capture_output=True)
    agg = {}
    for l in open(out + '/phone-results.jsonl', encoding='utf-8'):
        if l.startswith('{'):
            r = json.loads(l)
            if 'error' in r: continue
            a = agg.setdefault(r['label'].rsplit('/', 1)[0], [0, 0, 0]); a[0] += 1; a[1] += bool(r['down_win'] and r['cond']); a[2] += sum(r['up_dhf'])
    shutil.rmtree(out, ignore_errors=True)
    return {k: (a[1] / a[0], -a[2] / a[0]) for k, a in agg.items()}
cur = [s['card']['inscription'] for s in slots]
print('可換五階銘文', len(CAND), '；鎖定（六階以上）：', [lab(i, cur[i]) for i, s in enumerate(slots) if s['lock']], flush=True)
NS2 = int(os.environ.get('NS2', '192')); TOPN = int(os.environ.get('TOPN', '24'))
t0 = time.time(); best = evaluate({'base': cur}, 'base', NS2)['base']
print(f'起始 {[lab(i, x) for i, x in enumerate(cur)]} 統率{sum(scost(s, x) for s, x in zip(slots, cur))} 勝{best[0]*100:.1f}% 敵剩{-best[1]:.1f}（{NS2}場 {time.time()-t0:.0f}s）', flush=True)
for step in range(1, rounds + 1):
    V = {}
    for i, s in enumerate(slots):
        if s['lock']: continue
        for ins in CAND:
            if ins == cur[i] or (s['conf'] and ins in s['conf']): continue
            new = list(cur); new[i] = ins
            if sum(scost(x, y) for x, y in zip(slots, new)) > 166: continue
            V[f'{i}:{ins}'] = new
    t0 = time.time(); res = evaluate(V, f'r{step}')
    top = sorted(res.items(), key=lambda kv: kv[1], reverse=True)[:TOPN]
    print(f'  第{step}輪篩選 {len(V)} 組×{ns}場 {time.time()-t0:.0f}s；前{TOPN}名確認 {NS2} 場', flush=True)
    t0 = time.time(); res2 = evaluate({k: V[k] for k, _ in top}, f'c{step}', NS2)
    top2 = sorted(res2.items(), key=lambda kv: kv[1], reverse=True)
    for k, sc in top2[:10]:
        i, ins = map(int, k.split(':')); print(f'  第{step}輪 {lab(i, cur[i])}→{iname[ins]} 勝{sc[0]*100:.1f}% 敵剩{-sc[1]:.1f}', flush=True)
    print(f'  （確認 {time.time()-t0:.0f}s）', flush=True)
    if not top2 or top2[0][1][0] <= best[0] + 0.02: print('不再進步（未超過現況 2 個百分點）', flush=True); break
    best = top2[0][1]; cur = V[top2[0][0]]
    print(f'第{step}輪選：{[lab(i, x) for i, x in enumerate(cur)]} 統率{sum(scost(s, x) for s, x in zip(slots, cur))} 勝{best[0]*100:.1f}%', flush=True)
print('最終', [lab(i, x) for i, x in enumerate(cur)], cur, best, flush=True)
