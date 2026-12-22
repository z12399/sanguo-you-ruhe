"""軍團副本單場追蹤（電腦端 Unicorn，同一支 libMyGame.so、同一份輸入）。

用法：python tools/phone-native/trace_guild.py 關卡 種子[,種子…] '隊伍' 兵法 起始回合 ['隊伍2' 兵法 起始回合 …]
      [--events 起-迄] [--every N] [--until N]
  引擎冷啟動約 35 秒，之後每場只要幾秒：同一隊多個種子用逗號連起來一次跑。
  隊伍寫法同 guild_instance.py，例：'曹衝 天罡／張郃 神速／宋朝 豪氣'。
  --events 5-9：第 5～9 回合逐一列出技能與傷害；--every 2：場面每 2 個 UI 回合印一次；--until 10：只跑到第 10 回合。
需要 SANGUO_NATIVE_LIBRARY（預設用本機凍結 ELF）。
"""
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'src'), str(Path(__file__).resolve().parent)]
# unicorn 裝在另一個同版本（3.12）的虛擬環境
sys.path.append(os.environ.get('SG_VENV', 'E:/sanguo-you-ruhe-local/venv-native/Lib/site-packages'))
os.environ.setdefault('SANGUO_NATIVE_LIBRARY',
                      'E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so')
import guild_instance as G  # noqa: E402

MANIFEST = 'evidence/client-resources/runtime-cache-google-20261031/manifest.json'


def engine():
    from sanguo.native_replay import NativeReplayBattle
    battle = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=MANIFEST)
    battle.load_combat_config()
    return battle


def start(battle, st, cards, sid, gate, seed):
    body = G.payload(st, cards, sid, gate, seed)
    source = {'kind': 'synthetic', 'description': '軍團副本追蹤：設定檔敵方、滿血首領、固定亂數帶'}
    excluded = {'side_0x60': {'down': 0, 'up': 0},
                'card_u16_0x3a': {'down': [0] * len(cards), 'up': [0] * len(st['info']['card'])},
                'dialog_id': 0, 'random_position': 0}
    parsed = battle.parse_replay_json(body, excluded_fields=excluded, input_source=source)
    boss = {'producer': 'guild_instance_response',
            'response_fields': {'0x14': st['pos'], '0x18': st['hp'], '0x1c': st['base']},
            'expected_card_id': st['info']['card'][st['pos']]['id'], 'input_source': source}
    battle.initialize_from_replay(parsed['id'], route='guild_instance_start', max_turns=st['max_turns'],
                                  boss_initialization=boss, input_source=source)


def name(card_id):
    return G.NAME.get(card_id, str(card_id))


def skill(skill_id):
    row = G.SKILL.get(skill_id)
    return G.T(row.get('Name') or row.get('NE')) if row is not None else str(skill_id)


def trace(st, cards, sid, gate, seed, events=None, every=1, out=print, battle=None, until=99):
    """回傳 (逐半回合場面, 對首領的傷害來源統計)。events＝(起, 迄) UI 回合。"""
    battle = battle or engine()
    start(battle, st, cards, sid, gate, seed)
    snap = battle.battle_snapshot()
    boss_id = st['info']['card'][st['pos']]['id']
    boss_inst = snap['players']['up']['deck'][st['pos']]['native_instance'] if snap['players']['up']['deck'] else None
    if boss_inst is None:  # 已經抽進手牌
        for zone in ('hand', 'field'):
            for c in snap['players']['up'][zone]:
                if c['card_id'] == boss_id:
                    boss_inst = c['native_instance']
    side_of = {}
    source_total, history = {}, []

    def flush(previous):
        ui = (previous['turn_internal'] + 1) // 2
        history.append(previous)
        if ui % every and not (events and events[0] <= ui <= events[1]):
            return
        p = previous['players']
        f = lambda side: ' '.join('%s[%d/%d 攻%d]' % (name(c['card_id']), c['hp'], c['max_hp'], c['attack'])
                                  for c in p[side]['field'])
        z = lambda side, zone: '、'.join(name(c['card_id']) for c in p[side][zone])
        out('R%d t%d %s｜牆%d 場 %s｜手 %s｜庫 %s｜墓 %s ‖ 敵牆%d 場 %s｜手 %s｜墓 %s' % (
            ui, previous['turn_internal'], '我' if previous['current_side'] == 'down' else '敵', p['down']['wall_hp'],
            f('down'), z('down', 'hand'), z('down', 'deck'), z('down', 'grave'), p['up']['wall_hp'], f('up'),
            z('up', 'hand'), z('up', 'grave')))

    previous = snap
    while not snap['battle_end'] and snap['turn_internal'] <= until * 2:
        for side in ('down', 'up'):
            for zone in ('deck', 'hand', 'field', 'grave'):
                for c in snap['players'][side][zone]:
                    side_of[c['native_instance']] = side
        marks = (len(battle.skill_emissions), len(battle.damage_entries), len(battle.strategy_emissions))
        previous = snap
        snap = battle.step()
        ui = (snap['turn_internal'] + 1) // 2
        new_s = battle.skill_emissions[marks[0]:]
        new_d = battle.damage_entries[marks[1]:]
        new_p = battle.strategy_emissions[marks[2]:]
        show = events and events[0] <= ui <= events[1]
        if show and (new_s or new_d or new_p):
            text = []
            for x in new_p:
                text.append('〔兵法 %s〕' % G.STRATEGY.get(x['strategy_id'], x['strategy_id']))
            for x in new_s:
                text.append('%s%s:%s' % ('我' if side_of.get(x['source_instance']) == 'down' else '敵',
                                         name(x['source_card_id']), skill(x['skill_id'])))
            for x in new_d:
                text.append('→%s%s-%d(剩%d)' % ('我' if side_of.get(x['target_instance']) == 'down' else '敵',
                                              name(x['target_card_id']), x['requested_signed32'], x['hp_before']))
            out('   t%d p%d %s' % (snap['turn_internal'], snap['phase'], ' '.join(text)))
        for x in new_d:
            if x['target_instance'] == boss_inst:
                who = new_s[-1] if new_s else None
                label = '普攻／未標' if who is None else name(who['source_card_id']) + ':' + skill(who['skill_id'])
                source_total.setdefault(label, [0, 0])
                source_total[label][0] += 1
                source_total[label][1] += min(x['requested_signed32'], max(x['hp_before'], 0))
        if snap['turn_internal'] != previous['turn_internal'] or snap['battle_end']:
            flush(previous if not snap['battle_end'] else snap)
    return history, source_total, snap


def option(args, flag, default, kind=int):
    if flag not in args:
        return default
    i = args.index(flag)
    value = args[i + 1]
    del args[i:i + 2]
    return kind(value)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    args = sys.argv[1:]
    events = option(args, '--events', None, lambda x: (int(x.split('-')[0]), int(x.split('-')[-1])))
    every, until = option(args, '--every', 1), option(args, '--until', 99)
    st, seeds = G.stage(args[0]), [int(x) for x in args[1].split(',')]
    battle, cold = engine(), None
    for line, sname, gate in zip(args[2::3], args[3::3], args[4::3]):
        cards, cost = G.team(line)
        for seed in seeds:
            if cold is None:
                cold = battle.checkpoint()
            else:
                battle.restore(cold)
                for log in (battle.skill_emissions, battle.damage_entries, battle.strategy_emissions):
                    log.clear()
            print('=====', st['name'], '種子', seed, '統率', cost, '／'.join(G.label(c) for c in cards), sname, gate)
            _, total, last = trace(st, cards, G.SID[sname], int(gate), seed, events, every, battle=battle, until=until)
            print('結束', last['turn_internal'] / 2, '我方牆', last['players']['down']['wall_hp'], '我方勝',
                  last['player_down_win'], '超時', last['time_over'])
            for k, (n, d) in sorted(total.items(), key=lambda x: -x[1][1]):
                print('  對首領 %-22s %4d 次 %12d' % (k, n, d))


if __name__ == '__main__':
    main()
