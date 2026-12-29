"""電腦端逐半回合追蹤一場競技場對戰，只用來看機制。
python trace.py 進攻 防守 種子 [事件回合 起-迄] [到第幾回合]；進攻、防守寫名次（真實陣容）或「隊伍文字|兵法|起始回合」。"""
import sys, os, json, importlib.util
A = sys.argv[1:]
from real import *
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'pvp-20261229b'))
sys.path[:0] = [str(ROOT / 'src'), str(ROOT / 'tools/phone-native')]; sys.path.append('E:/sanguo-you-ruhe-local/venv-native/Lib/site-packages')
os.environ['SANGUO_NATIVE_LIBRARY'] = 'E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
from sanguo.native_replay import NativeReplayBattle
import xml.etree.ElementTree as ET
SK = {int(n.get('id')): (n.get('Name') or n.get('name') or n.get('id')) for n in ET.parse(G.CFG / 'CardSkill.xml').getroot().iter() if n.get('id') and n.get('id').isdigit()}
nn = lambda i: G.NAME.get(i, str(i))


def who(t):
    if t.isdigit(): return real(int(t))
    x, s, g = t.split('|')
    if '／' in x: return side(x, s, int(g))
    from peak import team; return team(x, s, int(g))  # 80 級寫法，見 pvp-20261229b/peak.py


def main(a, d, seed, ev, until):
    r = body(who(a), who(d), 'arena', seed); r = r[0] if isinstance(r, tuple) else r
    b = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=ROOT / 'evidence/client-resources/runtime-cache-google-20261031/manifest.json'); b.load_combat_config()
    src = {'kind': 'synthetic', 'description': '競技場追蹤'}
    ex = {'side_0x60': {'down': 0, 'up': 0}, 'card_u16_0x3a': {k: [0] * len(r['playerinfo' + k]['card']) for k in ('down', 'up')}, 'dialog_id': 0, 'random_position': 0}
    p = b.parse_replay_json(r, excluded_fields=ex, input_source=src)
    b.initialize_from_replay(p['id'], route='battle_start', max_turns=80, boss_initialization=None, input_source=src)
    s = b.battle_snapshot(); side_ = {}

    def show(q):
        P = q['players']; f = lambda k: ' '.join('%s[%d/%d 攻%d]' % (nn(c['card_id']), c['hp'], c['max_hp'], c['attack']) for c in P[k]['field']); z = lambda k, w: '、'.join(nn(c['card_id']) for c in P[k][w])
        print('R%d%s 進攻牆%d【%s】手:%s 墓:%s\n      防守牆%d【%s】手:%s 墓:%s' % ((q['turn_internal'] + 1) // 2, '攻' if q['current_side'] == 'down' else '守', P['down']['wall_hp'], f('down'), z('down', 'hand'), z('down', 'grave'), P['up']['wall_hp'], f('up'), z('up', 'hand'), z('up', 'grave')))
    while not s['battle_end'] and s['turn_internal'] <= until * 2:
        for k in ('down', 'up'):
            for w in ('deck', 'hand', 'field', 'grave'):
                for c in s['players'][k][w]: side_[c['native_instance']] = k
        m = (len(b.skill_emissions), len(b.damage_entries)); q = s; s = b.step(); u = (q['turn_internal'] + 1) // 2
        if ev and ev[0] <= u <= ev[1]:
            t = ['%s%s:%s' % ('攻' if side_.get(x['source_instance']) == 'down' else '守', nn(x['source_card_id']), SK.get(x['skill_id'], x['skill_id'])) for x in b.skill_emissions[m[0]:]]
            t += ['→%s%s-%d(剩%d)' % ('攻' if side_.get(x['target_instance']) == 'down' else '守', nn(x['target_card_id']), x['requested_signed32'], x['hp_before']) for x in b.damage_entries[m[1]:]]
            if t: print('    ', ' '.join(t))
        if s['turn_internal'] != q['turn_internal'] or s['battle_end']: show(q)
    print('結束回合', s['turn_internal'] / 2, '進攻方勝', s['player_down_win'])


if __name__ == '__main__':
    e = tuple(map(int, A[3].split('-'))) if len(A) > 3 and A[3] != '-' else None
    main(A[0], A[1], int(A[2]), e, int(A[4]) if len(A) > 4 else 12)
