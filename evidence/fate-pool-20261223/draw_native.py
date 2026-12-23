"""命運!會跳出哪些牌：直接呼叫遊戲原本的抽卡函式（getBattleRandomCard，參數照命運!的召喚技能 S級／不限勢力／不限性別），
亂數 1～100 各抽一次；再實際開打幾場，確認真的跳出那張、幾星、幾級、有沒有銘文。"""
import sys, os, json, types, time
from collections import Counter
from pathlib import Path
R = Path(__file__).resolve().parents[2]; H = Path(__file__).resolve().parent
sys.stdout.reconfigure(encoding='utf8')
sys.path[:0] = [str(R / 'src')]   # 需要先設好環境變數 SANGUO_NATIVE_LIBRARY（本機的 libMyGame.so），用同時裝有 unicorn 和 opencc 的 Python 執行，約 1 分鐘
def load(name, subs):
    src = (R / f'tools/phone-native/{name}.py').read_text('utf8')
    for a, b in subs: assert a in src, a; src = src.replace(a, b)
    m = types.ModuleType(name); m.__file__ = str(R / f'tools/phone-native/{name}.py'); sys.modules[name] = m; exec(compile(src, name, 'exec'), m.__dict__); return m
G = load('guild_instance', [("ROOT / 'evidence/roster-20261218/cards.json'", "ROOT / 'evidence/roster-20261223/cards.json'")])
T = load('trace_guild', [])
t0 = time.time(); b = T.engine(); cold = b.checkpoint(); print('冷啟動', round(time.time() - t0), '秒', flush=True)
want_pool = json.load(open(H / 'pool.json', encoding='utf8')); live = {'pool': [p['id'] for p in want_pool['pool']], 'says': [p['id'] for p in want_pool['excluded']]}
st = G.stage('g5'); team, cost = G.team('女兵 +命運／王越 重生5')
tape0 = G.tape
# 一、原生抽卡函式：亂數帶放 1..100 循環，先讀一個值知道目前位置，再連抽 100 次
G.tape = lambda seed: [(i % 100) + 1 for i in range(256)]
T.start(b, st, team, 8, 4, 1)
first = b._call(0x9D8AE4, b.logic, 100, 1) & 0xffffffff
draw = {}
for k in range(1, 101):
    r = b._call(0xA39A48, b.config, b.logic, 4, 0, 2) & 0xffffffff
    draw[(first + k - 1) % 100 + 1] = r
c = Counter(draw.values()); pool = live['pool']
print('抽 100 次，不同的牌', len(c), '；和我整理的名單相同', set(c) == set(pool), '；抽到 2 次的', [G.NAME[i] for i, n in c.items() if n == 2], '；抽到 3 次以上', [G.NAME[i] for i, n in c.items() if n > 2])
print('有沒有 300 號以上', [i for i in c if i >= 300], '有沒有說明寫不能被隨機召喚的', [G.NAME[i] for i in c if i in live['says']])
print('全部是 S 級', all(G.CARD[i].get('Rare') == '4' for i in c))
json.dump({'by_random': {str(k): v for k, v in sorted(draw.items())}, 'count': {str(k): v for k, v in c.items()}}, open(H / 'draw.json', 'w'))
# 二、實際開打：亂數帶全部填同一個數字，看死掉那一刻場上多出哪張
for v in (77, 5, 40, 90, 97):
    want = draw[v]; b.restore(cold)
    G.tape = lambda seed: [v] * 256
    T.start(b, st, team, 8, 4, 1); snap = b.battle_snapshot(); got = None
    ids = {c['card_id'] for c in team} if 'card_id' in team[0] else {c['id'] for c in team}
    while not snap['battle_end'] and snap['turn_internal'] <= 30 and got is None:
        snap = b.step()
        got = next((x for x in snap['players']['down']['field'] if x['card_id'] not in ids), None)
    if got is None: print('亂數', v, '30 個半回合內沒觸發', snap['turn_internal']); continue
    full = {k: got[k] for k in got if isinstance(got[k], (int, float, str)) and k not in ('native_instance',)}
    print('亂數', v, '預期', G.NAME[want], '實際', G.NAME[got['card_id']], '相同' if got['card_id'] == want else '不同', '第', (snap['turn_internal'] + 1) // 2, '回合', json.dumps(full, ensure_ascii=False)[:420], flush=True)
print('總共', round(time.time() - t0), '秒')
