"""電腦端平行跑小批對戰（一場約數秒），手機忙時用來篩方向；勝率結論仍以手機大量場次為準。
from pc import pc；pc({名稱: '隊伍|兵法|回合'}, [名次…], 種子數)"""
import sys, os, time, functools
sys.argv = sys.argv[:1]
from trace import *
from concurrent.futures import ProcessPoolExecutor
_b = _c = None


def one(job):
    global _b, _c
    a, d, seed = job
    if _b is None:
        _b = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=ROOT / 'evidence/client-resources/runtime-cache-google-20261031/manifest.json'); _b.load_combat_config(); _c = _b.checkpoint()
    else:
        _b.restore(_c)
        for l in (_b.skill_emissions, _b.damage_entries, _b.strategy_emissions): l.clear()
    r = body(who(a), who(d), 'arena', seed); r = r[0] if isinstance(r, tuple) else r
    ex = {'side_0x60': {'down': 0, 'up': 0}, 'card_u16_0x3a': {k: [0] * len(r['playerinfo' + k]['card']) for k in ('down', 'up')}, 'dialog_id': 0, 'random_position': 0}
    src = {'kind': 'synthetic', 'description': '競技場'}
    p = _b.parse_replay_json(r, excluded_fields=ex, input_source=src)
    _b.initialize_from_replay(p['id'], route='battle_start', max_turns=80, boss_initialization=None, input_source=src)
    s = _b.battle_snapshot()
    while not s['battle_end']: s = _b.step()
    P = s['players']; return job, bool(s['player_down_win']), s['turn_internal'] / 2, P['down']['wall_hp'], P['up']['wall_hp']


def pc(T, ranks, seeds=2, base=31, workers=9, show=False):
    J = [(t, str(r), base + q) for t in T.values() for r in ranks for q in range(seeds)]; inv = {v: k for k, v in T.items()}; R = {}; t0 = time.time()
    with ProcessPoolExecutor(workers) as ex:
        for (a, d, _), w, tn, wa, wd in ex.map(one, J): R.setdefault(inv[a], {}).setdefault(d, []).append((w, tn, wa, wd))
    print('%d 場 %.0f 秒' % (len(J), time.time() - t0))
    if show: print(R)
    for k, d in sorted(R.items(), key=lambda x: -sum(y[0] for v in x[1].values() for y in v)):
        print('%-26s' % k, ' '.join('第%s名 %d/%d 牆%.0fk:%.0fk R%.0f' % (r, sum(y[0] for y in v), len(v), sum(y[2] for y in v) / len(v) / 1e3, sum(y[3] for y in v) / len(v) / 1e3, sum(y[1] for y in v) / len(v)) for r, v in d.items()), flush=True)
