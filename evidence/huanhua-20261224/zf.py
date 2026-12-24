"""亂世爭鋒單關（滿血、延續血量規則 pos=-2）換位測試。看「勝且無陣亡」。"""
from hh import *
import hh
EX = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/ExpeditionInfo.xml'
import xml.etree.ElementTree as ET
NODES = {n.get('id'): n for n in ET.parse(EX).getroot().iter('Level') if n.find('Battle') is not None}
LV = {(x['route'][0], x['stage']): x for x in json.load(open('zf-levels.json', encoding='utf-8'))}
LEV = {1: 0, 60: 4, 70: 5, 80: 6, 90: 7}
def key(name, ins=None, lv=None, star=None):
    """從持卡挑一張；ins 指定現有銘文"""
    c = [k for k, x in M.CARDS.items() if k.startswith('card') and x['tw'] == name and (ins is None or x['ins_tw'].startswith(ins)) and (lv is None or x['card']['level'] == lv)]
    assert c, (name, ins); return max(c, key=lambda k: (M.CARDS[k]['card']['level'], M.CARDS[k]['card']['stars'], M.CARDS[k]['card']['inscription'] > 0))
def genzf(a):
    off, rows_in, n, seed0, cards, out = a; M.CARDS.update(cards); rows = []; i = off
    for j, (team, sid, gate, lv) in rows_in:
        cs = [M.card(k)[0] for k in team]; assert ok(team), nm(team); x = LV[lv]; node = NODES[x['level_id']]
        for c in cs: c['attack'], c['hp'] = map(float, G.panel(c['id'], c['level']))
        for k in range(n):
            s = seed0 + k; up, _ = X.enemy_cards(node, random.Random(s * 1000003 + 7), {}, None, None)
            info = {'name': 'zf', 'playerid': 0, 'level': int(node.get('level')), 'icon': int(node.get('icon')), 'hp': int(x['wall']), 'strategystartturn': 0, 'serverid': 0, 'card': up,
                    'strategy': {'uid': 0, 'id': int(node.get('StrategyID')), 'level': int(node.get('StrategyLevel')), 'exp': 0, 'locked': 0}}
            st = {'info': info, 'pos': -2, 'hp': 0, 'base': 0, 'max_turns': 80}; b = G.payload(st, cs, sid, gate, s)
            rows.append(G.case_line(i, str(j), st, b, b['playerinfodown']['card'], up)); i += 1
    Path(out).write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
def bz(jobs, n, seed0, tag='hhzf', gen=genzf):
    d = Path('outputs/phone-native') / tag; shutil.rmtree(d, ignore_errors=True); d.mkdir(parents=True)
    shutil.copytree(M.BASE / 'config', d / 'config'); shutil.copy(M.BASE / 'boot.txt', d / 'boot.txt'); P = 12; t0 = time.time()
    ej = list(enumerate(jobs)); q = (len(ej) + P - 1) // P; tmp = d.parent / (tag + '-parts'); shutil.rmtree(tmp, ignore_errors=True); tmp.mkdir()
    args = [(p * q * n, ej[p * q:(p + 1) * q], n, seed0, {k: v for k, v in M.CARDS.items() if not k.startswith('card')}, str(tmp / f'{p}.tsv')) for p in range(P) if ej[p * q:(p + 1) * q]]
    with Pool(P) as pool: pool.map(gen, args)
    with open(d / 'cases.tsv', 'wb') as f:
        for a in args: f.write(Path(a[-1]).read_bytes())
    t1 = time.time(); adb = str(Path.home() / 'AppData/Local/Android/Sdk/platform-tools/adb.exe'); D = '/data/local/tmp/sg'
    A = lambda *a, **k: subprocess.run([adb, '-s', os.environ['SG_PHONE'], *a], env=dict(os.environ, MSYS_NO_PATHCONV='1'), check=True, **k)
    A('shell', f'rm -rf {D}/{tag}'); A('push', str(d), D + '/', stdout=subprocess.DEVNULL); A('push', 'sgrun_zf', f'{D}/{tag}/sgrun_zf', stdout=subprocess.DEVNULL)
    with open(d / 'r.jsonl', 'wb') as f: A('shell', f'cd {D} && chmod 755 {tag}/sgrun_zf && ./{tag}/sgrun_zf libMyGame.so {tag} -j 6', stdout=f)
    A('shell', f'rm -rf {D}/{tag}')
    w = [0] * len(jobs); cl = [0] * len(jobs); c = [0] * len(jobs)
    for l in open(d / 'r.jsonl', encoding='utf-8'):
        if l[0] != '{': continue
        o = json.loads(l); assert 'error' not in o, o; j = o['index'] // n; c[j] += 1; w[j] += o['down_win']; cl[j] += o['down_win'] and not any(x[1] <= 0 or x[7] for x in o['cards'])
    assert all(x == n for x in c), '場數不齊'; print(f'[{len(jobs)} 組 × {n} 場，{time.time()-t0:.0f} 秒]', flush=True)
    return [(100 * a / n, 100 * b / n) for a, b in zip(cl, w)]
