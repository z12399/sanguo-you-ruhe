"""逐回合追蹤一場闖天關一般對戰（電腦端原生）：每個 UI 回合結束時雙方場上卡、牆、墓地數。
用法：python tools/phone-native/trace_smash.py SPEC.json 變體 關卡id 種子
"""
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sanguo.native_replay import NativeReplayBattle  # noqa: E402
from sanguo._guild_boss import search as S  # noqa: E402
import export_smash as X  # noqa: E402
import ref_smash as R  # noqa: E402


def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    name, level_id, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    b = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=X.E.MANIFEST)
    b.load_combat_config()
    _, _, payload, excluded, meta = X.build(spec, name, spec['variants'][name], seed, level_id)
    parsed = b.parse_replay_json(payload, excluded_fields=excluded, input_source=R.SOURCE)
    b.initialize_from_replay(parsed['id'], route='smash_start', max_turns=meta['max_turns'],
                             boss_initialization=None, input_source=R.SOURCE)
    snaps = b.run(max_steps=20000)['snapshots']
    last_turn = None
    for s in snaps + [None]:
        if s is not None and s['turn_internal'] == last_turn:
            prev = s
            continue
        if last_turn is not None:
            p = prev
            line = ['T%d' % last_turn]
            for side in ('down', 'up'):
                pl = p['players'][side]
                field = ' '.join('%s(%d/%d)' % (S.card_name(c['card_id']), c.get('hp', -1), c.get('attack', -1))
                                 for c in pl['field'])
                line.append('%s 牆%d 庫%d 手%d 墓%d 場[%s]' % (side, pl['wall_hp'], len(pl['deck']), len(pl['hand']),
                                                          len(pl['grave']), field))
            print(' | '.join(line))
        if s is None:
            break
        last_turn, prev = s['turn_internal'], s
    print('down_win', snaps[-1]['player_down_win'])


if __name__ == '__main__':
    main()
