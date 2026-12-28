"""逐半回合追蹤（電腦端）：python tr.py '[[卡編號…],兵法,起始]' 種子,種子 [事件起-迄] [到第幾回合]"""
import sys, json, os
A = sys.argv[1:]
from nh import *
sys.path[:0] = ['src', 'tools/phone-native']; sys.path.append('E:/sanguo-you-ruhe-local/venv-native/Lib/site-packages')
os.environ['SANGUO_NATIVE_LIBRARY'] = 'E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
from sanguo.native_replay import NativeReplayBattle
import sanguo.native_replay as NR
def body(a, s, g, seed, eg=EG, edit=None):
    r = raw(K); d = r['playerinfodown']
    d['card'] = [dict(C(x)['card'], skin=0, uid=h + 1) for h, x in enumerate(a)]
    d['strategy']['id'] = s; d['strategy']['level'] = 60 if s else 0; d['strategystartturn'] = g
    r['playerinfoup']['strategystartturn'] = eg
    rng = random.Random(seed); r['randinfo']['vectorrandom'] = [rng.randint(1, 100) for _ in range(256)]
    if edit: edit(r)
    r['specialinfo'] = {'listextracard': [], 'listvictoryconditon': []}   # 追蹤器不支援特殊條件；全滅自己看
    return r
def engine():
    b = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], Path('.').resolve(), manifest='evidence/client-resources/runtime-cache-google-20261031/manifest.json'); b.load_combat_config(); return b
def nn(i): return nm.get(i, str(i))
def trace(b, r, ev, until):
    src = {'kind': 'synthetic', 'description': '南華真人追蹤'}
    ex = {'side_0x60': {'down': 0, 'up': 0}, 'card_u16_0x3a': {'down': [0] * len(r['playerinfodown']['card']), 'up': [0] * len(r['playerinfoup']['card'])}, 'dialog_id': 0, 'random_position': 0}
    p = b.parse_replay_json(r, excluded_fields=ex, input_source=src)
    b.initialize_from_replay(p['id'], route='battle_start', max_turns=80, boss_initialization=None, input_source=src)
    s = b.battle_snapshot(); side = {}
    def show(q):
        P = q['players']; f = lambda d: ' '.join('%s[%d/%d 攻%d]' % (nn(c['card_id']), c['hp'], c['max_hp'], c['attack']) for c in P[d]['field'])
        z = lambda d, k: '、'.join(nn(c['card_id']) for c in P[d][k])
        print('R%d%s 我牆%d【%s】手:%s 墓:%s\n      敵牆%d【%s】手:%s 墓:%s' % ((q['turn_internal'] + 1) // 2, '我' if q['current_side'] == 'down' else '敵', P['down']['wall_hp'], f('down'), z('down', 'hand'), z('down', 'grave'), P['up']['wall_hp'], f('up'), z('up', 'hand'), z('up', 'grave')))
    while not s['battle_end'] and s['turn_internal'] <= until * 2:
        for d in ('down', 'up'):
            for k in ('deck', 'hand', 'field', 'grave'):
                for c in s['players'][d][k]: side[c['native_instance']] = d
        m = (len(b.skill_emissions), len(b.damage_entries)); q = s; s = b.step(); ui = (q['turn_internal'] + 1) // 2
        if ev and ev[0] <= ui <= ev[1]:
            t = ['%s%s:%s' % ('我' if side.get(x['source_instance']) == 'down' else '敵', nn(x['source_card_id']), SK.get(x['skill_id'], x['skill_id'])) for x in b.skill_emissions[m[0]:]]
            t += ['→%s%s-%d(剩%d)' % ('我' if side.get(x['target_instance']) == 'down' else '敵', nn(x['target_card_id']), x['requested_signed32'], x['hp_before']) for x in b.damage_entries[m[1]:]]
            if t: print('    ', ' '.join(t))
        if s['turn_internal'] != q['turn_internal'] or s['battle_end']: show(q)
    print('結束', s['turn_internal'] / 2, '勝', s['player_down_win'])
if __name__ == '__main__':
    a, s, g = json.loads(A[0]); ev = tuple(int(x) for x in A[2].split('-')) if len(A) > 2 and '-' in A[2] else None
    b = engine(); cold = b.checkpoint()
    for i, sd in enumerate(A[1].split(',')):
        if i:
            b.restore(cold)
            for l in (b.skill_emissions, b.damage_entries, b.strategy_emissions): l.clear()
        print('=====', sd, team(a)); trace(b, body(a, s, g, int(sd)), ev, int(A[3]) if len(A) > 3 else 40)
