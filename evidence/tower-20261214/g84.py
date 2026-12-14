"""第 84 關逐步搜尋：每輪試「換一張卡／相鄰換位／假設洗銘文（只限王異、辛憲英、蔡文姬）」，
以 (勝場, -平均剩餘敵卡, 平均我方城牆) 排序，取最佳繼續；32 種子／變體，最佳者另跑 256 確認。"""
import json, subprocess, sys, os, shutil, collections
ROOT = 'E:/sanguo-you-ruhe'; os.chdir(ROOT)
PY = 'E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe'
ADB = '/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb -s R5CT120ZJLY'
OUT = 'evidence/tower-20261214/g84'
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}; KC = {r['instance']: r['cost'] for r in n}
POOL = dict(董白='card193', 諸葛果='card258', 文鴛='card143', 鮑三娘='card39', 甄姬='card211', 尚香明王='card192', 尚香橫掃='card179',
            辛憲英='card231', 王異='card95', 小喬神速='card94', 花曼='card149', 王悅='card115', 王桃神速='card32', 貂蟬神速='card208',
            貂蟬悟法='card60', 祝融='card73', 大喬='card57', 蔡文姬='card74', 夏侯涓='card180', 張星彩='card67', 關銀屏='card1', 小喬淨化='card256')
BASE_NAME = lambda k: k[:2]
WASHABLE = {'王異', '辛憲英', '蔡文姬'}
WASH = {'神速': 2201, '橫掃5': 2199, '吸血5': 2169, '天罡': 2207, '假死5': 2205, '多重5': 2221, '劍心': 2202, '冥陣': 2203, '豪氣': 2200}
def cost(L, wash): return sum(KC[POOL[x]] for x in L) + sum(2 for x in L if x in wash and K[POOL[x]].get('inscription', 0) == 0)
def card(x, wash):
    c = dict(K[POOL[x]])
    if x in wash: c['inscription'] = WASH[wash[x]]
    return c
def ok(L, wash):
    names = [BASE_NAME(x) for x in L]
    return len(set(names)) == 8 and cost(L, wash) <= 166
def variant(L, wash, sid):
    return {'lineup': ['card82'], 'down_cards': [card(x, wash) for x in L], 'player_wall': 45000, 'player_level': 76, 'sid': sid, 'lvl': 60, 'gate': 0}
def run(cands, ns, tag):
    V = {f'v{i}': variant(*c) for i, c in enumerate(cands)}
    spec = f'{OUT}/{tag}.json'; od = f'{OUT}/{tag}'
    shutil.rmtree(od, ignore_errors=True)
    json.dump({'floor': 84, 'seeds': list(range(130000, 130000 + ns)), 'player_wall': 45000, 'enemy_gate': 5, 'variants': V}, open(spec, 'w', encoding='utf-8'), ensure_ascii=False)
    env = dict(os.environ, MSYS_NO_PATHCONV='1', PYTHONPATH='src', PYTHONIOENCODING='utf-8')
    subprocess.run([PY, 'evidence/tower-20261213/export_tower.py', spec, od], env=env, check=True, capture_output=True)
    subprocess.run(['sh', 'tools/phone-native/run_phone.sh', od, '-j', '7'], env=dict(env, ADB=ADB), check=True, capture_output=True)
    g = collections.defaultdict(list)
    for l in open(od + '/phone-results.jsonl', encoding='utf-8'):
        if l.startswith('{'):
            r = json.loads(l)
            if 'error' not in r: g[r['label'].rsplit('/', 1)[0]].append(r)
    res = []
    for i, c in enumerate(cands):
        v = g[f'v{i}']; m = len(v) or 1
        res.append(((sum(r['down_win'] and r['cond'] for r in v), -sum(sum(r['up_dhf']) for r in v) / m, sum(r['wall_down'] for r in v) / m), c))
    res.sort(key=lambda x: x[0], reverse=True)
    shutil.rmtree(od, ignore_errors=True)
    return res
def desc(c):
    L, wash, sid = c
    return ' '.join(x + (f'[{wash[x]}]' if x in wash else '') for x in L) + f' 兵法{sid} 統{cost(L, wash)}'
def neigh(c):
    L, wash, sid = c; out = []
    for i in range(8):
        for x in POOL:
            if x in L: continue
            M = L[:i] + [x] + L[i + 1:]; w = {k: v for k, v in wash.items() if k in M}
            if ok(M, w): out.append((M, w, sid))
    for i in range(7):
        M = L[:]; M[i], M[i + 1] = M[i + 1], M[i]; out.append((M, wash, sid))
    for x in L:
        if BASE_NAME(x) in WASHABLE or x in WASHABLE:
            for wn in WASH:
                w = dict(wash); w[x] = wn
                if ok(L, w): out.append((L, w, sid))
    for s in (2, 5, 8, 11):
        if s != sid: out.append((L, wash, s))
    return out
cur = (['文鴛', '董白', '諸葛果', '尚香明王', '甄姬', '鮑三娘', '辛憲英', '王異'], {}, 2)
best = run([cur], 32, 'start')[0]
print('起點', best[0], desc(cur), flush=True)
for it in range(int(sys.argv[1])):
    res = run(neigh(cur), 32, f'it{it}')
    top = res[0]
    print(f'第{it}輪 候選{len(res)} 最佳', top[0], desc(top[1]), flush=True)
    for s, c in res[1:4]: print('   次', s, desc(c), flush=True)
    if top[0] <= best[0]:
        print('沒有改善，停', flush=True); break
    best, cur = top, top[1]
conf = run([cur], 256, 'confirm')[0]
print('最終 256 場', conf[0], desc(cur), flush=True)
