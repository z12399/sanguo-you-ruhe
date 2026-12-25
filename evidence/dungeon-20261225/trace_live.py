"""逐回合追蹤一場探地牢對戰（電腦端原生引擎＋12/25 設定檔，和手機批次模擬同一套規則），看輸贏是在哪一回合決定的。
用法：E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe -X utf8 trace_live.py <關數> <敵陣> <種子[,種子]> [隊庫第幾隊，預設 0] [只印這幾回合，例如 1-8]"""
import hashlib, json, os, random, subprocess, sys
from copy import deepcopy
from pathlib import Path
sys.path[:0] = ['../../src', '../dungeon-20261214']
import rogsim as R
import export_rog_multi as M
from sanguo.native_replay import NativeReplayBattle, validate_replay_json
X, ROOT, LIB = M.X, 'E:/sanguo-you-ruhe', 'E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so'
SRC = {'kind': 'synthetic', 'description': '探地牢追蹤：自訂我方卡＋RogInfo 敵陣（2026-12-25 設定檔）。'}


def manifest():
    """把凍結清單裡有新版的設定檔換成 12/25 抓到的內容。"""
    d = json.loads((Path(__file__).resolve().parents[2] / X.E.MANIFEST).read_text(encoding='utf-8')); base = Path(__file__).resolve().parents[2]
    for m in d['members']:
        n = m['member'].rsplit('/', 1)[1]; f = Path(R.LIVE) / n; f = f if f.exists() else base / m['path']; raw = f.read_bytes(); m.update(path=str(f.resolve().relative_to(Path(ROOT).resolve())).replace('\\', '/'), bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    p = R.WORK / 'trace-manifest.json'; p.write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8'); return p


def fight(deck, sid, stage, lid, seed, ver=0, gate=0):
    b = NativeReplayBattle(LIB, ROOT, manifest=str(MAN)); b.load_combat_config(); req = deepcopy(SKEL); p = req['native_replay_json']; node = R.ROG[lid]; mv, ev = R.my_level(stage), R.enemy_level(stage)
    p['playerinfodown'].update(level=mv, hp=R.my_wall(stage), card=[X.card(i, mv, s, n, 0) for i, s, n in deck], strategy=dict(p['playerinfodown']['strategy'], id=sid, level=60), strategystartturn=gate)
    up = R.enemy_versions(lid)[ver]; p['playerinfoup'] = {'name': 'rog', 'playerid': 0, 'level': ev, 'icon': int(node.get('icon')), 'hp': R.enemy_wall(stage), 'strategystartturn': int(node.get('AI') or 0), 'serverid': 0,
                         'strategy': {'uid': 0, 'id': int(node.get('StrategyID')), 'level': int(node.get('StrategyLevel')), 'exp': 0, 'locked': 0}, 'card': [X.card(i, ev, s, n, 0) for i, s, n in up]}
    g = random.Random(seed); p['randinfo'] = {'vectorrandom': [g.randint(1, 100) for _ in range(X.TAPE)]}; p['turnofstrategy'] = []; ex = deepcopy(req['excluded_fields']); ex['card_u16_0x3a'] = dict(ex['card_u16_0x3a'], up=[0] * len(up), down=[0] * len(deck))
    t = b.parse_replay_json(validate_replay_json(p, ex), excluded_fields=ex, input_source=SRC); b.initialize_from_replay(t['id'], route='smash_start', max_turns=80, boss_initialization=None, input_source=SRC); return b.run(max_steps=20000)['snapshots']


def show(snaps, lo=1, hi=99):
    nm = lambda c: R.NAME.get(c['card_id'], str(c['card_id'])); last = prev = None
    for s in snaps + [None]:
        if s is not None and s['turn_internal'] == last: prev = s; continue
        if last is not None and lo <= last <= hi:
            for side, w in (('down', '我'), ('up', '敵')):
                q = prev['players'][side]; print('%s %s 牆%-7d 庫%d 手[%s] 墓%d 場[%s]' % ('T%-2d' % last if side == 'down' else '   ', w, q['wall_hp'], len(q['deck']), ' '.join(nm(c) for c in q['hand']), len(q['grave']), ' '.join('%s%d/%d' % (nm(c), c.get('attack', -1), c.get('hp', -1)) for c in q['field'])))
        if s is None: break
        last, prev = s['turn_internal'], s
    print('結果', '勝' if snaps[-1]['player_down_win'] else '敗', '回合', last, flush=True)


MAN = manifest(); SKEL = X.S.compose_case(X.SCEN, ['card146'], 1, 8)
if __name__ == '__main__':
    T, l = int(sys.argv[1]), int(sys.argv[2]); k = int(sys.argv[4]) if len(sys.argv) > 4 else 0; lo, hi = map(int, sys.argv[5].split('-')) if len(sys.argv) > 5 else (1, 99); r = json.loads(subprocess.run(['C:/Users/DefaultUser/AppData/Local/Programs/Python/Python312/python.exe', '-X', 'utf8', '-c', "import json, brain as B, draft; own = [tuple(x) for x in B.load()['owned']]; i = dict(own); r = draft.own_rows(own, %d, 12)[%d]; print(json.dumps([[[n, i[n]] for n in r[0]], r[1], r[2]]))" % (l, k)], capture_output=True, text=True, encoding='utf-8', check=True).stdout); D = R.deck(r[0])
    print(R.ROG[l].get('name'), l, '第%d關' % T, R.show(D), '兵法', r[1], '庫內勝率', r[2])
    for s in map(int, sys.argv[3].split(',')): show(fight(D, r[1], T, l, s, s % len(R.enemy_versions(l))), lo, hi)
