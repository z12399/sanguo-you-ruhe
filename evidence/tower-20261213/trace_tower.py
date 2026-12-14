"""逐回合追蹤一場通天塔（電腦端原生，與手機同一支引擎）：列出敵方所有卡（含召喚卡）的 id/等級/星/攻/血。
用法：python evidence/tower-20261213/trace_tower.py SPEC.json 變體 種子
"""
import json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'src')); sys.path.insert(0, str(ROOT / 'tools' / 'phone-native')); sys.path.insert(0, str(Path(__file__).resolve().parent))
from sanguo.native_replay import NativeReplayBattle
from sanguo._guild_boss import search as S
import export_tower as T
import export_cases as E
import ref_smash as R

spec = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
name, seed = sys.argv[2], int(sys.argv[3])
b = NativeReplayBattle(os.environ['SANGUO_NATIVE_LIBRARY'], ROOT, manifest=E.MANIFEST)
b.load_combat_config()
CAP = {}
_orig = T.validate_replay_json
def _cap(payload, excluded):
    CAP['ex'] = excluded; return _orig(payload, excluded)
T.validate_replay_json = _cap
fields, raw, meta = T.build(spec, name, spec['variants'][name], seed)
payload = json.loads(raw)
excluded = CAP['ex']
parsed = b.parse_replay_json(payload, excluded_fields=excluded, input_source=R.SOURCE)
b.initialize_from_replay(parsed['id'], route='tower_start', max_turns=meta['max_turns'], boss_initialization=None, input_source=R.SOURCE)
snaps = b.run(max_steps=20000)['snapshots']
orig = {c['id'] for c in payload['playerinfoup']['card']}
seen = {}
for s in snaps:
    for zone in ('deck', 'hand', 'field', 'grave'):
        for c in s['players']['up'][zone]:
            k = c['native_instance']
            if k not in seen:
                seen[k] = (s['turn_internal'], zone, c['card_id'], c['level'], c['stars'], c.get('attack'), c.get('max_hp', c.get('hp')))
for k, (t, z, cid, lv, st, at, hp) in sorted(seen.items(), key=lambda kv: kv[1][0]):
    print('T%-3d %-5s %s%s Lv%d %d★ 攻%s 血%s' % (t, z, S.card_name(cid), '' if cid in orig else '（召喚）', lv, st, at, hp))
print('down_win', snaps[-1]['player_down_win'], 'turns', snaps[-1]['turn_internal'])
