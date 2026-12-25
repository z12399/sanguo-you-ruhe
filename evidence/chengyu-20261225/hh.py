"""幻化!／悟法! 候選卡（諸葛亮、法正、馬騰、沙摩柯）在闖天關的換位測試。環境變數 SG_PHONE＝手機序號。"""
import sys, os, json, random, shutil, subprocess, time
from pathlib import Path
from multiprocessing import Pool
os.chdir(Path(__file__).resolve().parent); sys.path[:0] = ['tools/phone-native', 'src']
import types
try: import opencc
except ImportError:
    class _C:
        def __init__(s,*a): pass
        def convert(s,t): return t
    sys.modules['opencc']=types.SimpleNamespace(OpenCC=_C)
import smash_matchup as M
G, X = M.G, M.X
ID = {'諸葛亮': 10, '法正': 80, '馬騰': 78, '沙摩柯': 170, '左慈': 64, '盧植': 120, '程昱': 166}
INS = dict(G.INS_BY_NAME); INS['無'] = 0
RAREC = G.INS_COST
def mk(name, star, lv, ins):
    cid = ID[name]; i = INS[ins]; a, h = G.panel(cid, lv)
    bad = G.CONFLICT.get((cid, star)) or G.CONFLICT.get((cid, 4)) or G.CONFLICT.get((cid, 5)) or set()
    assert i not in bad, ('衝突', name, ins)
    x = json.loads(json.dumps(next(iter(M.CARDS.values()))))
    base = int(G.CARD[cid].get('cost')); x['cost'] = base + (RAREC[G.INS_RARE[i] - 1] if i else 0)
    x['card'].update(id=cid, level=lv, stars=star, inscription=i, attack=a, hp=h, uid=9000 + cid, rune=0, skin=0, evolve=G.LEVEL_EVOLVE.get(lv, 5))
    x['name'] = x['tw'] = name; x['ins_tw'] = ins; k = f'{name}{star}★{lv}{ins}'; M.CARDS[k] = x; return k
def teams():
    d = json.load(open('evidence/smash-matchup-20261223/result.json')); W = json.load(open('evidence/smash-weak-20261224/result.json', encoding='utf-8'))['groups']; o = {}
    for g, r in d.items():
        if g in W: o[g] = (W[g]['team'], W[g]['sid'], W[g]['gate'])
        else:
            c = max(r['curves'], key=lambda c: sum(c['wins'][2:6])); o[g] = (['card298' if z == 'card317' else z for z in c['team']], c['sid'], c['gate'])
    return o
cost = lambda q: sum(M.CARDS[z]['cost'] for z in q)
nm = lambda q: '、'.join(M.CARDS[z].get('tw') or M.CARDS[z]['name'] for z in q)
ok = lambda q: cost(q) <= 166 and len({M.CARDS[z]['card']['id'] for z in q}) == len(q) <= 8
def _gen(a):
    part, off, rows_in, n, seed0, cards, out = a; M.CARDS.update(cards); rows = []; i = off
    for j, (team, sid, gate, gid, fl) in rows_in:
        cs = [M.card(k)[0] for k in team]; assert ok(team), nm(team); node = X.smash_level(gid)
        for k in range(n):
            s = seed0 + k; up, _ = X.enemy_cards(node, random.Random(s * 1000003 + 7), {}, fl + 39, None)
            info = {'name': 'smash', 'playerid': 0, 'level': 70, 'icon': int(node.get('icon')), 'hp': 3000 * (fl - 22), 'strategystartturn': int(node.get('AI')), 'serverid': 0, 'card': up,
                    'strategy': {'uid': 0, 'id': int(node.get('StrategyID')), 'level': int(node.get('StrategyLevel')), 'exp': 0, 'locked': 0}}
            st = {'info': info, 'pos': -1, 'hp': 0, 'base': 0, 'max_turns': 80}; b = G.payload(st, cs, sid, gate, s)
            rows.append(G.case_line(i, str(j), st, b, b['playerinfodown']['card'], up)); i += 1
    Path(out).write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
def batch(jobs, n, seed0, tag='hh1224'):
    d = Path('outputs/phone-native') / tag; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    shutil.copytree(M.BASE / 'config', d / 'config'); shutil.copy(M.BASE / 'boot.txt', d / 'boot.txt'); P = 12; t0 = time.time()
    ej = list(enumerate(jobs)); q = (len(ej) + P - 1) // P; tmp = d.parent / (tag + '-parts'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    args = [(p, p * q * n, ej[p * q:(p + 1) * q], n, seed0, {k: v for k, v in M.CARDS.items() if not k.startswith('card')}, str(tmp / f'{p}.tsv')) for p in range(P) if ej[p * q:(p + 1) * q]]
    with Pool(P) as pool: pool.map(_gen, args)
    with open(d / 'cases.tsv', 'wb') as f:
        for a in args: f.write(Path(a[-1]).read_bytes())
    t1 = time.time(); adb = str(Path.home() / 'AppData/Local/Android/Sdk/platform-tools/adb.exe'); D = '/data/local/tmp/sg'
    A = lambda *a, **k: subprocess.run([adb, '-s', os.environ['SG_PHONE'], *a], env=dict(os.environ, MSYS_NO_PATHCONV='1'), check=True, **k)
    A('shell', f'rm -rf {D}/{tag}'); A('push', str(d), D + '/', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); A('push', 'E:/sanguo-you-ruhe/outputs/phone-native/sgrun', f'{D}/{tag}/sgrun_hh', stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    with open(d / 'phone-results.jsonl', 'wb') as f: A('shell', f'cd {D} && chmod 755 {tag}/sgrun_hh && ./{tag}/sgrun_hh libMyGame.so {tag} -j 6', stdout=f, stderr=subprocess.DEVNULL)
    A('shell', f'rm -rf {D}/{tag}')
    w = [0] * len(jobs); c = [0] * len(jobs)
    for l in open(d / 'phone-results.jsonl', encoding='utf-8'):
        if l[0] != '{': continue
        o = json.loads(l); assert 'error' not in o, o; j = o['index'] // n; w[j] += o['down_win']; c[j] += 1
    assert all(x == n for x in c), '場數不齊'; print(f'[{len(jobs)} 組 × {n} 場，匯出 {t1-t0:.0f} 秒，手機 {time.time()-t1:.0f} 秒]', flush=True)
    return [100 * x / n for x in w]
