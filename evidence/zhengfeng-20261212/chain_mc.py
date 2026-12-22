"""爭鋒逐場串接（粒子法）：每個樣本各自把殘血、殘攻帶到下一關，不取中位數那一場。

延續規則與 plan_route.py 相同：戰後值≤0 或已釋放＝陣亡；存活卡帶 min(戰後值, 滿值)；沒上場的卡維持原值。
下一關的起點只取「主隊無陣亡勝」的樣本（視為其他結果大退），再配對重抽回 N 場。
同一關的各陣容用同一組「種子＋起始狀態」，差異可以成對比較。
手機目錄獨立（/data/local/tmp/sg-zfchain），預設 3 個程序。
"""
import json, os, shutil, statistics, subprocess, sys, random
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
os.chdir(ROOT)
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tools/phone-native'), str(ROOT / 'evidence/zhengfeng-20261212')]
import export_zf as Z  # noqa: E402
E = Z.E
ADB = ['adb', '-s', 'R5CT120ZJLY']
DEST = '/data/local/tmp/sg-zfchain'
LEVELS = json.load(open('evidence/zhengfeng-20261212/expedition-levels.json', encoding='utf-8'))
JOBS = os.environ.get('ZF_JOBS', '3')
OUT = Path('outputs/zfchain')


def setup():
    subprocess.run(ADB + ['shell', f'mkdir -p {DEST}; [ -f {DEST}/libMyGame.so ] || cp /data/local/tmp/sg/libMyGame.so {DEST}/'], check=True)
    subprocess.run(ADB + ['push', 'outputs/phone-native/sgrun_zf', DEST + '/sgrun_zf'], check=True, capture_output=True)
    subprocess.run(ADB + ['shell', f'chmod 755 {DEST}/sgrun_zf'], check=True)


def _rows(a):
    spec, sid, lvl, gate, part = a
    E._memoize_file_pins()
    rows = []
    for i, lu, seed, carry in part:
        v = {'lineup': lu, 'sid': sid, 'lvl': lvl, 'gate': gate, 'carry': {str(k): c for k, c in carry.items()}}
        f, raw, *_ = Z.build(spec, 'v', v, seed)
        rows.append('\t'.join(map(str, [i, str(i), *f, raw])))
    return rows


_pool = None
def pool():  # 呼叫端腳本要有 if __name__ == '__main__'
    global _pool
    if _pool is None:
        from multiprocessing import Pool
        _pool = Pool(int(os.environ.get('ZF_EXPORT', '6')))
    return _pool


def run(tag, route, stage, cases, sid=11, gate=0, lvl=60):
    """cases: [(lineup keys, seed, carry{id:[at,hp]})] → 結果列表（同序）"""
    x = [y for y in LEVELS if y['route'] == route and y['stage'] == stage][0]
    spec = {'level_id': int(x['level_id']), 'enemy_wall': int(x['wall']), 'player_wall': 45000, 'expedition': True}
    out = OUT / tag
    shutil.rmtree(out, ignore_errors=True); (out / 'config').mkdir(parents=True)
    ent = E.manifest_entries()
    for n, e in ent.items(): (out / 'config' / n).write_bytes(e['raw'])
    (out / 'boot.txt').write_text(E.boot_plan(ent), encoding='utf-8', newline='\n')
    items = [(i, *c) for i, c in enumerate(cases)]
    parts = [items[i:i + 128] for i in range(0, len(items), 128)]
    rows = [r for p in pool().imap(_rows, [(spec, sid, lvl, gate, p) for p in parts]) for r in p]
    (out / 'cases.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    subprocess.run(ADB + ['shell', f'rm -rf {DEST}/{tag}'], check=True)
    subprocess.run(ADB + ['push', str(out), DEST + '/'], check=True, capture_output=True)
    r = subprocess.run(ADB + ['shell', f'cd {DEST} && ./sgrun_zf libMyGame.so {tag} -j {JOBS}; rm -rf {DEST}/{tag}'], check=True, capture_output=True)
    (out / 'result.jsonl').write_bytes(r.stdout)
    shutil.rmtree(out / 'config'); 
    res = sorted((json.loads(l) for l in r.stdout.decode('utf-8').splitlines() if l.startswith('{')), key=lambda a: a['index'])
    assert len(res) == len(cases) and not any('error' in a for a in res), [a for a in res if 'error' in a][:2]
    return res


def dead(r): return [c[0] for c in r['cards'] if c[1] <= 0 or c[7]]
def after(r, carry):
    new = dict(carry)
    for c in r['cards']:
        new.pop(c[0], None)
        a, h = min(c[4], c[5]), min(c[1], c[3])
        if a < c[5] or h < c[3]: new[c[0]] = [a, h]
    return new
def ci(p, n): return 1.96 * (p * (1 - p) / n) ** .5 * 100
def pci(d): return 100 * statistics.mean(d), 196 * statistics.pstdev(d) / len(d) ** .5


def score(res, core):
    """(勝, 全員無陣亡勝, 主隊無陣亡勝, 各卡陣亡%)"""
    n = len(res); dc = {}
    for r in res:
        for c in dead(r): dc[c] = dc.get(c, 0) + 1
    clean = [r['down_win'] and not dead(r) for r in res]
    cc = [r['down_win'] and not (set(dead(r)) & core) for r in res]
    return sum(r['down_win'] for r in res) / n, [int(x) for x in clean], [int(x) for x in cc], {k: round(v / n * 100, 1) for k, v in sorted(dc.items())}


def resample(states, n, seed): return random.Random(seed).choices(states, k=n)
