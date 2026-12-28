"""主線南華真人（Story 196）手機原生模擬：12/26 持卡、沙摩柯 Lv77。沿用 evidence/story-20261222/lib.py 的底稿與判定。
手機共用：nice 19、最多 3 程序；探地牢助手開著就讓、電量低於 40% 或高於 44 度就停；只刪自己的資料夾。
手機序號用環境變數 SG_PHONE。隊伍寫法＝卡實例編號；兵法起始回合 gate 3～6。"""
import os, sys, json, socket, re, time, shutil, hashlib, random, subprocess as sp
from pathlib import Path
os.chdir('E:/sanguo-you-ruhe'); sys.path.insert(0, 'evidence/story-20261222')
import st
from st import *
OUT = Path('outputs/claude-nanhua-1228'); OUT.mkdir(exist_ok=True); st.OUT = OUT
OLD = Path('outputs/claude-story-1222')
class _B(dict):
    def __missing__(self, k): return OLD / ('base_' + k)
st.BASE = _B()
R26 = json.loads(sp.run(['git', 'show', 'origin/main:evidence/roster-20261226/cards.json'], capture_output=True, check=True).stdout.decode('utf8'))['cards']
cards.clear(); cards.update({int(r['instance'][4:]): dict(card=dict(r['card']), cost=r['cost'], name=r['name']) for r in R26})
def panel(i, lv): return float(int(CB[i].get('AT')) + (lv - 1) * int(CB[i].get('APL'))), float(int(CB[i].get('HP')) + (lv - 1) * int(CB[i].get('HPL')))
def level(x, lv):
    c = cards[x]['card']; c['level'] = lv; c['attack'], c['hp'] = panel(c['id'], lv); c['evolve'] = max(c['evolve'], 6 if lv > 70 else 5 if lv > 60 else 4)
level(298, 77)
EG = int(os.environ.get('EGATE', '7'))   # 敵方兵法起始回合（LevelInfo AI=7；舊模擬用 0＝第 3 回合起）
FIELDS = [-1, 0, 0, 80]   # pos、起始生命、生命上限、上限回合；pos≥0＝魔王模式，會輸出王的終局生命
PROCS = os.environ.get('PROCS', '3')
ADB = ['adb', '-s', os.environ['SG_PHONE']]
def helper():
    with socket.socket() as k: k.settimeout(.3); return k.connect_ex(('127.0.0.1', 8777)) == 0
def ready():
    t0 = time.time()
    while True:
        o = sp.run(ADB + ['shell', "dumpsys battery | grep -E 'level|temperature'"], capture_output=True, timeout=20).stdout.decode()
        v = re.search(r'level: (\d+)\s+temperature: (\d+)', o)
        if v and int(v[1]) >= 40 and int(v[2]) < 440 and not helper(): return int(v[1]), int(v[2]) / 10
        if time.time() - t0 > 60: raise SystemExit('手機不可用：%s 助手%s' % (v and v.groups(), helper()))
        time.sleep(5)
def run(tag, stage, V, start, n, chunk=6000, timeout=600, eg=None, edit=None):
    """V=[(卡列表, 兵法, 起始回合)]；edit＝可選的 Replay 修改函式（拿掉敵卡之類的診斷用）。"""
    o = OUT / tag; eg = EG if eg is None else eg
    if (o / 'done.json').exists(): return load(tag)
    if o.exists(): shutil.rmtree(o)
    o.mkdir(parents=True)
    for a, s, g in V: assert valid(stage, a), (stage, team(a), cost(a))
    (o / 'teams.json').write_text(json.dumps(dict(stage=stage, start=start, n=n, eg=eg, V=V, cards={x: H[x] for a, s, g in V for x in a if isinstance(x, str)}), ensure_ascii=False), 'utf8')
    tapes = []
    for seed in range(start, start + n):
        rng = random.Random(seed); tapes.append([rng.randint(1, 100) for _ in range(256)])
    per = max(1, chunk // n); rows = []
    for b0 in range(0, len(V), per):
        sub = o / ('p%d' % b0); sub.mkdir()
        shutil.copytree(CFG / 'config', sub / 'config'); shutil.copy(CFG / 'boot.txt', sub)
        with (sub / 'cases.tsv').open('w', encoding='utf8', newline='\n') as f:
            for j in range(b0, min(len(V), b0 + per)):
                a, s, g = V[j]; r = raw(stage); d = r['playerinfodown']
                d['card'] = [dict(C(x)['card'], skin=0, uid=h + 1) for h, x in enumerate(a)]
                d['strategy']['id'] = s; d['strategy']['level'] = 60 if s else 0; d['strategystartturn'] = g
                r['playerinfoup']['strategystartturn'] = eg
                if edit: edit(r)
                fields = list(FIELDS)
                for side in ('down', 'up'):
                    cs = r['playerinfo' + side]['card']; fields.append(len(cs))
                    for c in cs: fields.extend(c[k] for k in 'id level stars inscription rune skin'.split())
                for h, tape in enumerate(tapes):
                    r['randinfo']['vectorrandom'] = tape
                    b = json.dumps(r, ensure_ascii=False, separators=(',', ':'))
                    print((j - b0) * n + h, f'v{j}/{start + h}', 'attributed/replay/' + hashlib.sha256(b.encode()).hexdigest() + '.json', *fields, b, sep='\t', file=f)
        loc = 'nhzr_%d' % time.time_ns(); dest = '/data/local/tmp/sg/'; ready()
        try:
            sp.run(ADB + ['push', str(sub), dest + loc], check=True, stdout=sp.DEVNULL, stderr=sp.DEVNULL)
            with (sub / 'result.jsonl').open('wb') as f:
                sp.run(ADB + ['shell', f'cd {dest} && nice -n 19 ./sgrun libMyGame.so {loc} -j {PROCS}'], check=True, stdout=f, timeout=timeout)
        finally: sp.run(ADB + ['shell', 'rm', '-r', dest + loc])
        got = [json.loads(l) for l in (sub / 'result.jsonl').read_text().splitlines() if l.startswith('{')]
        m = min(len(V), b0 + per) - b0
        assert sorted(x['index'] for x in got) == list(range(m * n)), (tag, len(got), m * n)
        assert all('error' not in x for x in got)
        for x in got: x['index'] += b0 * n
        rows += got; shutil.rmtree(sub)
    rows.sort(key=lambda x: x['index'])
    with (o / 'rows.jsonl').open('w', encoding='utf8') as f:
        for x in rows: f.write(json.dumps({k: x[k] for k in ('index', 'label', 'down_win', 'cond', 'time_over', 'ui_round', 'wall_down', 'wall_up', 'down_dhf', 'up_dhf', 'primary_hp_end', 'primary_hp_min', 'primary_known') if k in x}) + '\n')
    (o / 'done.json').write_text('1'); return load(tag)
st.run = run
def key(r): return (-r['wins'], r['left'], -r['rnd'])
def rep(tag, k=20, sort=True):
    stage, n, R = load(tag); S_ = summary(tag, show=False); out = []
    for r, (v, rs) in zip(S_, R):
        r['tmo'] = sum(x['time_over'] for x in rs); r['wipe'] = sum(sum(x['down_dhf']) == 0 for x in rs); r['wu'] = statistics.mean(x['wall_up'] for x in rs); out.append(r)
    if sort: out = sorted(out, key=key)
    for r in out[:k]: print('v%-3d %d/%d=%.1f%% 剩敵%.2f 回%.1f 破牆%.0f%% 全滅%.0f%% 超時%.0f%% 敵牆%.0fk 兵%d起%d 統%d %s' % (r['j'], r['wins'], n, 100 * r['rate'], r['left'], r['rnd'], 100 * r['wallbreak'] / n, 100 * r['wipe'] / n, 100 * r['tmo'] / n, r['wu'] / 1000, r['sid'], r['gate'], cost(r['team']), ' '.join(T_(x) for x in r['team'])), flush=True)
    return out
def T_(x): c = C(x)['card']; return nm[c['id']] + ('' if not isinstance(x, str) else '*') + {2200: '豪', 2164: '重', 2054: '推', 2060: ''}.get(c['inscription'], '')
K = '196_1'
MO, YJ, YJ1, CW, JY, DX, ZC, XS, ZJ, BS, WY, LR, TY, PD, LB, HT, CR, WP, NH, CW2 = 298, 226, None, 321, 224, 220, 229, 152, 211, 39, 189, 111, 145, 213, 191, 82, 109, 223, 210, 187
YJ1 = next(x for x in cards if nm[cid(x)] == '于吉' and C(x)['card']['stars'] == 3)
