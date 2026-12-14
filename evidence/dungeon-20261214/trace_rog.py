"""逐回合追蹤一場探地牢對戰（電腦端原生 Unicorn，與手機 sgrun 一般對戰同路線）。
用法: SANGUO_NATIVE_LIBRARY=… python trace_rog.py SPEC.json 變體 關數 敵陣id 種子"""
import json, os, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / 'src'))
import export_rog_multi as M  # noqa: E402
X = M.X
from sanguo.native_replay import NativeReplayBattle  # noqa: E402
SOURCE = {'kind': 'synthetic', 'description': '探地牢追蹤：自訂我方卡＋RogInfo 敵陣。'}
cap = {}
_orig = X.validate_replay_json
def grab(payload, excluded):
    cap['p'], cap['e'] = payload, excluded
    return _orig(payload, excluded)
X.validate_replay_json = grab

def main():
    spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
    name, stage, lid, seed = sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])
    sub = dict(spec, level_id=lid, **M.stage_params(stage))
    b = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=X.E.MANIFEST)
    b.load_combat_config()
    skeleton = X.S.compose_case(X.SCEN, ['card146'], 1, 8)
    _, _, meta = X.build(sub, name, spec['variants'][name], seed, skeleton)
    parsed = b.parse_replay_json(cap['p'], excluded_fields=cap['e'], input_source=SOURCE)
    b.initialize_from_replay(parsed['id'], route='smash_start', max_turns=meta['max_turns'],
                             boss_initialization=None, input_source=SOURCE)
    snaps = b.run(max_steps=20000)['snapshots']
    last, prev = None, None
    for s in snaps + [None]:
        if s is not None and s['turn_internal'] == last:
            prev = s; continue
        if last is not None:
            line = ['T%d' % last]
            for side in ('down', 'up'):
                pl = prev['players'][side]
                f = ' '.join('%s(%d/%d)' % (X.S.card_name(c['card_id']), c.get('hp', -1), c.get('attack', -1)) for c in pl['field'])
                line.append('%s 牆%d 庫%d 手%d 墓%d [%s]' % ('我' if side == 'down' else '敵', pl['wall_hp'], len(pl['deck']),
                                                         len(pl['hand']), len(pl['grave']), f))
            print(' | '.join(line))
        if s is None: break
        last, prev = s['turn_internal'], s
    print('down_win', snaps[-1]['player_down_win'])

if __name__ == '__main__':
    main()
