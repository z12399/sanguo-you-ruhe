"""電腦端小批對戰與逐回合追蹤（手機忙時看方向、看機制）。side 物件直接傳進來。"""
import sys, os, time
_a, sys.argv = sys.argv, sys.argv[:1]
from cross import *
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tools/phone-native')]; sys.path.append('E:/sanguo-you-ruhe-local/venv-native/Lib/site-packages')
os.environ['SANGUO_NATIVE_LIBRARY'] = 'E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
from sanguo.native_replay import NativeReplayBattle
from concurrent.futures import ProcessPoolExecutor
sys.argv = _a
_b = _c = None
SRC = {'kind': 'synthetic', 'description': '跨服競技'}
nn = lambda i: G.NAME.get(i, str(i))


def start(a, d, mode, seed):
    global _b, _c
    if _b is None:
        _b = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=ROOT / 'evidence/client-resources/runtime-cache-google-20261031/manifest.json'); _b.load_combat_config(); _c = _b.checkpoint()
    else:
        _b.restore(_c)
        for l in (_b.skill_emissions, _b.damage_entries, _b.strategy_emissions): l.clear()
    r = body(a, d, 'blood' if mode == '血戰' else 'cross', seed); r = r[0] if isinstance(r, tuple) else r
    ex = {'side_0x60': {'down': 0, 'up': 0}, 'card_u16_0x3a': {k: [0] * len(r['playerinfo' + k]['card']) for k in ('down', 'up')}, 'dialog_id': 0, 'random_position': 0}
    p = _b.parse_replay_json(r, excluded_fields=ex, input_source=SRC)
    _b.initialize_from_replay(p['id'], route='battle_start', max_turns=80, boss_initialization=None, input_source=SRC)
    return _b.battle_snapshot()


def one(j):
    k, a, d, m, seed = j; s = start(a, d, m, seed)
    while not s['battle_end']: s = _b.step()
    P = s['players']; return k, bool(s['player_down_win']), s['turn_internal'] / 2, P['down']['wall_hp'], P['up']['wall_hp']


def pc(jobs, seeds=2, base=71, workers=9):
    """jobs=[(鍵, 進攻, 防守, 模式)]；印進攻勝場、平均回合、雙方剩牆（萬）。"""
    t0 = time.time(); R = {}
    with ProcessPoolExecutor(workers) as ex:
        for k, *v in ex.map(one, [(*j, base + q) for j in jobs for q in range(seeds)]): R.setdefault(k, []).append(v)
    print('%d 場 %.0f 秒' % (len(jobs) * seeds, time.time() - t0))
    for k, v in R.items(): print(k, '勝%d/%d R%.0f 牆%.1f:%.1f' % (sum(x[0] for x in v), len(v), *(sum(x[i] for x in v) / len(v) / (1 if i == 1 else 1e4) for i in (1, 2, 3))), flush=True)
    return R


def trace(a, d, mode, seed=71, until=40, every=1):
    s = start(a, d, mode, seed)
    def show(q):
        P = q['players']; f = lambda k: ' '.join('%s[%d/%d 攻%d]' % (nn(c['card_id']), c['hp'], c['max_hp'], c['attack']) for c in P[k]['field']); z = lambda k, w: '、'.join(nn(c['card_id']) for c in P[k][w])
        print('R%d%s 攻牆%d【%s】手:%s 墓:%s\n     守牆%d【%s】手:%s 墓:%s' % ((q['turn_internal'] + 1) // 2, '攻' if q['current_side'] == 'down' else '守', P['down']['wall_hp'], f('down'), z('down', 'hand'), z('down', 'grave'), P['up']['wall_hp'], f('up'), z('up', 'hand'), z('up', 'grave')))
    while not s['battle_end'] and s['turn_internal'] <= until * 2:
        q = s; s = _b.step()
        if (s['turn_internal'] != q['turn_internal'] and q['turn_internal'] % (2 * every) < 2) or s['battle_end']: show(q)
    print('結束', s['turn_internal'] / 2, '進攻方勝', s['player_down_win'])
