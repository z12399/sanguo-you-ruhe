# 王悅在限女／限蜀關卡的價值：手機原生離線模擬執行器（Claude，2026-12-21）
# 寫法沿用 outputs/cx1217/wave.py 與 outputs/cx84/t84.py 的 run()（同一 cases.tsv 格式、同一 sgrun 指令），
# 只把輸出根目錄放在 outputs/claude-wangyue-stage，不寫入 outputs/cx18、cx84。
import os, sys, json, hashlib, random, shutil, statistics, subprocess as sp, time
import xml.etree.ElementTree as ET
from pathlib import Path
os.chdir('E:/sanguo-you-ruhe')
sys.stdout.reconfigure(encoding='utf-8')
OUT = Path('outputs/claude-story-1222')
X = Path('evidence/client-resources/runtime-cache-google-20261031/assets/config')
CB = {int(c.get('ID')): c for c in ET.parse(X / 'CardBaseInfo.xml').iter('Card')}
nm = {i: c.get('Name') for i, c in CB.items()}
fac = {i: int(c.get('shili') or -1) for i, c in CB.items()}
female = {i for i, c in CB.items() if c.get('Female') == '1'}
SK = {int(e.get('ID')): e.get('Name') for e in ET.parse(X / 'CardSkill.xml').getroot() if e.get('ID', '').isdigit()}
rare = {int(e.get('id')): int(e.get('rare')) for e in ET.parse(X / 'Inscription.xml').iter('Inscription') if e.get('rare')}
conf = {}
for r in json.load(open('models/inscription-conflicts-owned-20261208.json', encoding='utf8'))['cards']:
    conf.setdefault(r['card_id'], set()).update(x['id'] for x in r['conflicts'])
ROSTER = json.loads(Path('evidence/roster-20261218/cards.json').read_text('utf8'))['cards']
cards = {int(r['instance'][4:]): dict(card=dict(r['card']), cost=r['cost'], name=r['name']) for r in ROSTER}
# 關卡底稿（設定檔與 boot.txt 已核對 md5 相同；只取 cases.tsv 第一行的 Replay JSON 當敵方與特殊條件）
class _B(dict):
    def __missing__(self,k): return OUT/('base_'+k)
BASE=_B()
CFG = Path('outputs/cx84/base')
RAW = {}
def raw(stage):
    if stage not in RAW:
        RAW[stage] = json.loads((BASE[stage] / 'cases.tsv').open(encoding='utf8').readline().rstrip('\n').split('\t')[-1])
    return json.loads(json.dumps(RAW[stage]))
def need(stage):
    v = raw(stage)['specialinfo']['listvictoryconditon']
    return (v[0]['type'], v[0]['value']) if v else (0, 0)
# ---- 卡：整數＝12/18 卡表實例；字串＝假設卡（登錄於 H）
H = {}
def hyp(key, base, cost=None, **kw):
    c = dict(cards[base]['card'], **kw)
    if any(x in kw for x in ('level', 'evolve', 'stars')):
        c.update(hp=0., attack=0.)
    H[key] = dict(card=c, cost=cards[base]['cost'] if cost is None else cost, name=cards[base]['name'], base=base)
    return key
def C(x): return H[x] if isinstance(x, str) else cards[x]
def cid(x): return C(x)['card']['id']
def cost(a): return sum(C(x)['cost'] for x in a)
def match(stage, x):
    t, v = need(stage)
    i = cid(x)
    return i in female if t == 12 else fac[i] == t - 8 if 8 <= t <= 11 else True
def valid(stage, a):
    t, v = need(stage)
    names = [nm[cid(x)] for x in a]
    ok = 1 <= len(a) <= 8 and cost(a) <= 166 and len(set(names)) == len(a)
    if 8 <= t <= 12: ok = ok and sum(match(stage, x) for x in a) >= v
    return ok
def desc(x):
    c = C(x)['card']
    tag = '' if not isinstance(x, str) else '*'
    return '%s%s %d★%d %s' % (tag, nm[c['id']], c['stars'], c['level'], SK.get(c['inscription'], '無'))
def team(a): return '→'.join(desc(x) for x in a)
def tower(stage): return stage.startswith('T')
# ---- 執行：V＝[(卡列表, 兵法, 我方起始回合)]
def run(tag, stage, V, start, n, chunk=6000, timeout=900):
    o = OUT / tag
    if (o / 'done.json').exists():
        return load(tag)
    if o.exists(): shutil.rmtree(o)
    o.mkdir(parents=True)
    for a, s, g in V: assert valid(stage, a), (stage, team(a), cost(a))
    (o / 'teams.json').write_text(json.dumps(dict(stage=stage, start=start, n=n, V=V, cards={x: H[x] for a, s, g in V for x in a if isinstance(x, str)}), ensure_ascii=False), 'utf8')
    tapes = []
    for seed in range(start, start + n):
        rng = random.Random(seed); tapes.append([rng.randint(1, 100) for _ in range(256)])
    per = max(1, chunk // n)
    rows = []
    for b0 in range(0, len(V), per):
        sub = o / ('p%d' % b0); sub.mkdir()
        shutil.copytree(CFG / 'config', sub / 'config'); shutil.copy(CFG / 'boot.txt', sub)
        with (sub / 'cases.tsv').open('w', encoding='utf8', newline='\n') as f:
            for j in range(b0, min(len(V), b0 + per)):
                a, s, g = V[j]
                r = raw(stage)
                d = r['playerinfodown']
                d['card'] = [dict(C(x)['card'], skin=0, uid=h + 1) for h, x in enumerate(a)]
                d['strategy']['id'] = s
                d['strategy']['level'] = (1 if s >= 13 else 60) if s else 0
                d['strategystartturn'] = g
                fields = [-1, 0, 0, 80]
                for side in ('down', 'up'):
                    cs = r['playerinfo' + side]['card']; fields.append(len(cs))
                    for c in cs: fields.extend(c[k] for k in 'id level stars inscription rune skin'.split())
                for h, tape in enumerate(tapes):
                    r['randinfo']['vectorrandom'] = tape
                    b = json.dumps(r, ensure_ascii=False, separators=(',', ':'))
                    path = 'attributed/replay/' + hashlib.sha256(b.encode()).hexdigest() + '.json'
                    print((j - b0) * n + h, f'v{j}/{start + h}', path, *fields, b, sep='\t', file=f)
        loc = 'cst_%d_%s' % (time.time_ns(), hashlib.md5(str(sub).encode()).hexdigest()[:8])
        adb = ['adb', '-s', os.environ['SG_PHONE']]; dest = '/data/local/tmp/sg/'
        sp.run(adb + ['push', str(sub), dest + loc], check=True, stdout=sp.DEVNULL)
        with (sub / 'result.jsonl').open('wb') as f:
            sp.run(adb + ['shell', f'cd {dest} && ./sgrun libMyGame.so {loc} -j 3'], check=True, stdout=f, timeout=timeout)
        sp.run(adb + ['shell', 'rm', '-r', dest + loc], check=True)
        got = [json.loads(l) for l in (sub / 'result.jsonl').read_text().splitlines() if l.startswith('{')]
        m = min(len(V), b0 + per) - b0
        assert sorted(x['index'] for x in got) == list(range(m * n)), (tag, len(got), m * n)
        assert all('error' not in x for x in got)
        for x in got:
            j = b0 + x['index'] // n
            assert x['label'] == 'v%d/%d' % (j, start + x['index'] % n)
            x['index'] = j * n + x['index'] % n
        rows += got
        shutil.rmtree(sub / 'config'); (sub / 'cases.tsv').unlink()
    rows.sort(key=lambda x: x['index'])
    with (o / 'rows.jsonl').open('w', encoding='utf8') as f:
        for x in rows:
            f.write(json.dumps({k: x[k] for k in ('index', 'label', 'down_win', 'cond', 'time_over', 'ui_round', 'wall_down', 'wall_up', 'down_dhf', 'up_dhf')}) + '\n')
    (o / 'done.json').write_text('1')
    return load(tag)
def load(tag):
    o = OUT / tag
    meta = json.loads((o / 'teams.json').read_text('utf8'))
    for k, v in meta.get('cards', {}).items(): H.setdefault(k, v)
    rows = [json.loads(l) for l in (o / 'rows.jsonl').open(encoding='utf8')]
    n = meta['n']; V = meta['V']
    assert len(rows) == n * len(V)
    return meta['stage'], n, [(V[j], rows[j * n:(j + 1) * n]) for j in range(len(V))]
def win(r): return int(bool(r['down_win']) and bool(r['cond']) and (NEEDT!=0 or sum(r['up_dhf'])==0))
NEEDT=0
def left(r): return sum(r['up_dhf'])
def summary(tag, ref=0, show=True):
    global NEEDT
    stage, n, R = load(tag); NEEDT=need(stage)[0]
    base = [win(r) for r in R[ref][1]]
    out = []
    for j, ((a, s, g), rs) in enumerate(R):
        w = [win(r) for r in rs]
        d = [x - y for x, y in zip(w, base)]
        md = statistics.mean(d); se = statistics.pstdev(d) / len(d) ** .5
        p = sum(w) / n; sep = (p * (1 - p) / n) ** .5
        row = dict(j=j, team=a, sid=s, gate=g, wins=sum(w), n=n, rate=p, ci=1.96 * sep, diff=md, dci=1.96 * se,
                   left=statistics.mean(left(r) for r in rs), wall=statistics.mean(r['wall_down'] for r in rs),
                   wallbreak=sum(r['wall_down'] <= 0 for r in rs), rnd=statistics.mean(r['ui_round'] for r in rs),
                   anywin=sum(r['down_win'] for r in rs))
        out.append(row)
        if show:
            print('v%-3d %4d/%d %5.2f%%±%.2f 差%+6.2f±%.2f 剩敵%.2f 牆%7.0f 破牆%3d 回%.1f 勝(不計條件)%d | 兵%d起%d 統%d | %s' % (
                j, sum(w), n, 100 * p, 196 * sep, 100 * md, 196 * se, row['left'], row['wall'], row['wallbreak'], row['rnd'], row['anywin'], s, g, cost(a), team(a)), flush=True)
    return out
def need90(p):
    import math
    return math.inf if p <= 0 else math.ceil(math.log(0.1) / math.log(1 - p))
