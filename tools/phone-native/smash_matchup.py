"""闖天關「敵陣對照表」：每組敵陣挑隊伍＋兵法＋首次施放回合，再算勝率隨關數（敵方等級）的變化。

用法：python tools/phone-native/smash_matchup.py [組號,...]   結果逐組寫入 WORK/result.json，可中斷續跑。
敵方等級＝關數＋39、城牆＝3000×（關數−22）、敵方兵法起始回合取 SmashInfo 的 AI 欄位（實戰確認為 5）。
"""
import json, os, random, shutil, subprocess, sys, types
from pathlib import Path
sys.path[:0] = ['tools/phone-native', 'src']
try:
    import opencc  # noqa: F401
except ImportError:                       # 本機 venv 沒裝；這裡用不到轉換
    class _C:
        def __init__(self, *a): pass
        def convert(self, t): return t
    sys.modules['opencc'] = types.SimpleNamespace(OpenCC=_C)
import export_smash as X, guild_instance as G

WORK = Path('outputs/phone-native/matchup'); BASE = Path('outputs/phone-native/diag79/base')
GROUPS = [*range(107, 116), *range(200, 208), *range(300, 308)]
FLOORS = [70, 80, 90, 100, 110, 120, 130, 140, 150]
SIDS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11]   # 都有 Lv60
ROSTER = Path('evidence/roster-20261223/cards.json')   # 321 張，已含沙摩柯冥陣 Lv67、鞠義衛道! Lv64
CARDS = {x['instance']: x for x in json.load(open(ROSTER, encoding='utf-8'))['cards']}


def card(k):
    return dict(CARDS[k]['card']), CARDS[k]['cost']


LOSS = []   # 最近一批每個 job 的敗因：[城牆被打穿, 卡死光或超時, 敗場回合總和]


def batch(jobs, n, seed0):
    """jobs=[(隊, 兵法, 首次回合, 敵陣, 關)]，回傳各 job 的 (勝場, 平均回合)。同批同種子。"""
    d = WORK / 'run'
    if d.exists(): shutil.rmtree(d)
    d.mkdir(parents=True); shutil.copytree(BASE / 'config', d / 'config'); shutil.copy(BASE / 'boot.txt', d / 'boot.txt')
    rows = []; own = []
    for j, (team, sid, gate, gid, fl) in enumerate(jobs):
        cs = [card(k) for k in team]; cards = [c for c, _ in cs]
        assert len({c['id'] for c in cards}) == len(cards) <= 8 and sum(x for _, x in cs) <= 166, team
        node = X.smash_level(gid)
        for k in range(n):
            s = seed0 + k; up, _ = X.enemy_cards(node, random.Random(s * 1000003 + 7), {}, fl + 39, None)
            info = {'name': 'smash', 'playerid': 0, 'level': 70, 'icon': int(node.get('icon')), 'hp': 3000 * (fl - 22),
                    'strategystartturn': int(node.get('AI')), 'serverid': 0, 'card': up,
                    'strategy': {'uid': 0, 'id': int(node.get('StrategyID')), 'level': int(node.get('StrategyLevel')), 'exp': 0, 'locked': 0}}
            st = {'info': info, 'pos': -1, 'hp': 0, 'base': 0, 'max_turns': 80}
            b = G.payload(st, cards, sid, gate, s)
            rows.append(G.case_line(len(rows), str(j), st, b, b['playerinfodown']['card'], up)); own.append(j)
    (d / 'cases.tsv').write_text('\n'.join(rows) + '\n', encoding='utf-8', newline='\n')
    env = dict(os.environ, MSYS_NO_PATHCONV='1', ANDROID_SERIAL='R5CT120ZJLY', SGRUN='E:/sanguo-you-ruhe/outputs/phone-native/sgrun')
    sh = shutil.which('sh') or 'C:/Program Files/Git/usr/bin/sh.exe'
    subprocess.run([sh, 'tools/phone-native/run_phone.sh', d.as_posix(), '-j', '6'], env=env, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    w = [0] * len(jobs); r = [0] * len(jobs); c = [0] * len(jobs); LOSS[:] = [[0, 0, 0] for _ in jobs]
    for l in open(d / 'phone-results.jsonl', encoding='utf-8'):
        if l[0] != '{': continue
        o = json.loads(l); assert 'error' not in o, o
        j = own[o['index']]; w[j] += o['down_win']; r[j] += o['ui_round']; c[j] += 1
        if not o['down_win']:
            x = LOSS[j]; x[0] += o['wall_down'] <= 0; x[1] += o['wall_down'] > 0; x[2] += o['ui_round']
    assert all(x == n for x in c), '場數不齊'
    return [(a, b / n) for a, b in zip(w, r)]


def one(gid, teams):
    log = {}; base = gid * 1_000_000
    fl = 100
    # 1. 全部現有隊，帶原本的兵法
    J = [(t, s, 0, gid, fl) for t, s in teams]
    R = batch(J, 100, base); order = sorted(range(len(J)), key=lambda i: -R[i][0])
    if R[order[3]][0] >= 99:                    # 太容易就拉高到 130 關才分得出好壞
        fl = 130; J = [(*j[:4], fl) for j in J]; R = batch(J, 100, base + 5000); order = sorted(range(len(J)), key=lambda i: -R[i][0])
    log['pick_floor'] = fl; log['teams'] = [[J[i][0], J[i][1], R[i][0]] for i in order]
    tops = []
    for i in order:
        if J[i][0] not in tops: tops.append(J[i][0])
    # 2. 前 6 隊 × 11 種兵法（換兵法會改變隊伍排名，要一起比）
    J = [(t, s, 0, gid, fl) for t in tops[:6] for s in SIDS]
    R = batch(J, 100, base + 10000); order = sorted(range(len(J)), key=lambda i: -R[i][0])
    log['strategies'] = [[J[i][0], J[i][1], R[i][0]] for i in order]
    # 3. 前 4 組合 × 首次施放第 3～5 回合（模擬器裡第 6 回合起與第 3 回合起逐場相同，實機未驗證，不列入）
    J = [(*J[i][:2], g, gid, fl) for i in order[:4] for g in (3, 4, 5)]
    R = batch(J, 200, base + 20000); order = sorted(range(len(J)), key=lambda i: -R[i][0])
    log['gates'] = [[*J[i][:3], R[i][0]] for i in order]
    # 4. 兩個方案用全新種子畫勝率曲線
    picks = [J[order[0]][:3]]
    picks.append(next(J[i][:3] for i in order if J[i][:2] != picks[0][:2]))   # 第二選擇要換隊或換兵法
    J = [(*p, gid, f) for p in picks for f in FLOORS]; R = batch(J, 500, base + 30000)
    log['curves'] = [{'team': p[0], 'sid': p[1], 'gate': p[2], 'wins': [R[a * len(FLOORS) + b][0] for b in range(len(FLOORS))],
                      'round100': round(R[a * len(FLOORS) + FLOORS.index(100)][1], 1)} for a, p in enumerate(picks)]
    log['samples'] = 500; log['floors'] = FLOORS
    return log


if __name__ == '__main__':
    WORK.mkdir(parents=True, exist_ok=True); out = WORK / 'result.json'
    res = json.load(open(out)) if out.exists() else {}
    T = []
    for v in json.load(open('outputs/phone-native/diag79/site_teams.json')).values():
        if (v['team'], v['sid']) not in T: T.append((v['team'], v['sid']))
    for gid in [int(x) for x in sys.argv[1].split(',')] if len(sys.argv) > 1 else GROUPS:
        if str(gid) in res: continue
        res[str(gid)] = r = one(gid, T); out.write_text(json.dumps(res), encoding='utf-8')
        print(gid, r['pick_floor'], [(c['sid'], c['gate'], c['wins']) for c in r['curves']], flush=True)
