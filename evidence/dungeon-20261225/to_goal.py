"""打到指定關數就好的時候（WORK/quick 存在），打還是刷新改成比較「過得了那一關的機率」。
輸了一定要用重置才能再打（刷新不能救），所以重置是最稀少的；刷新只能在開打前換掉不好打的敵陣。
W(關, 重置, 刷新, 這組勝率 p)＝max( p·V(下一關) ＋ (1－p)·W(少一次重置), V(少一次刷新) )，V＝各敵陣平均；用 reach.py 存的勝率表（現在的牌）由後往前算。
用法：python to_goal.py [目標關數]（重算 WORK/to-goal.json 並列出各關的刷新門檻）"""
import json, math, sys
import rogsim as R

F = R.WORK / 'to-goal.json'; _V = {}


def build(goal=400, start=None):
    import reach, brain as B, libd
    A = {int(l): {int(t): p for t, p in v.items()} for l, v in json.load(open(R.WORK / 'reach.json'))['now'].items()}; ids = R.level_ids(310); st = start or libd.stage_now(B.load())
    P = {s: [min(.985, 1 / (1 + math.exp(-reach.at(A[l], s)))) for l in ids] for s in range(st, goal + 1)}      # 留一點餘地：最高算 98.5%
    V = {(goal + 1, r, f): 1. for r in range(11) for f in range(11)}
    for s in range(goal, st - 1, -1):
        for f in range(11):
            for r in range(11): V[(s, r, f)] = sum(_w(V, s, r, f, p) for p in P[s]) / len(ids)
    F.write_text(json.dumps(dict(goal=goal, start=st, V={'%d %d %d' % k: round(v, 5) for k, v in V.items()}, avg={s: round(sum(v) / len(v), 4) for s, v in P.items()})), encoding='utf-8'); return V


def _w(V, s, r, f, p):
    lo = V[(s, 0, f - 1)] if f else 0.; w = max(p * V[(s + 1, 0, f)], lo)
    for k in range(1, r + 1): w = max(p * V[(s + 1, k, f)] + (1 - p) * w, V[(s, k, f - 1)] if f else 0.)
    return w


def advise(stage, p, r, f):
    """回傳 (打的話過得了目標關的機率, 刷新的話的機率)；超過目標關或沒有表就回傳 None。"""
    if not _V:
        try: _V.update({tuple(map(int, k.split())): v for k, v in json.load(open(F, encoding='utf-8'))['V'].items()})
        except Exception: return None
    if (stage + 1, r, f) not in _V or (stage, r, f) not in _V: return None
    a = p * _V[(stage + 1, r, f)] + (1 - p) * (_w(_V, stage, r - 1, f, p) if r else 0.); return a, (_V[(stage, r, f - 1)] if f else 0.)


SEC = 1 / 100 / 300                                         # 1 個百分點「過得了目標關」的機率，值 5 分鐘


def price(stage, p, left):
    """現在多輸一場（多用一次重置）會讓過關機率少多少；超過目標關就當 0。"""
    r, f = left['重置'], left['刷新']
    if advise(stage, p, r, f) is None: return 0.
    return max(0., _V[(stage + 1, r, f)] - (_w(_V, stage, r - 1, f, p) if r else 0.))


def slack(stage, p, left):
    """(勝率最多直接讓多少, 每省 1 秒排陣時間可以再讓多少)：重置還多時每秒讓 0.1 個百分點，剩少了自動變嚴。"""
    return .01, min(.001, SEC / max(1e-6, price(stage, p, left)))


def deeper(stage, p, left, secs=56):
    """值不值得再花 secs 秒深搜（假設能補回一半的敗率）。"""
    return .5 * (1 - p) * price(stage, p, left) > secs * SEC


if __name__ == '__main__':
    g = int(sys.argv[1]) if len(sys.argv) > 1 else 400; V = build(g); d = json.load(open(R.WORK / 'run.json', encoding='utf-8'))['left']; z = json.load(open(F, encoding='utf-8')); st = z['start']; r, f = d['重置'], d['刷新']
    print('從第 %d 關起、%d 次重置 %d 次刷新，過得了第 %d 關的機率 %.1f%%；少 1 次重置 %.1f%%、少 1 次刷新 %.1f%%' % (st, r, f, g, 100 * V[(st, r, f)], 100 * V[(st, r - 1, f)], 100 * V[(st, r, f - 1)]))
    for s in range(st, g + 1, 12):
        th = next((q for q in range(5, 100) if (lambda x: x[0] >= x[1])(advise(s, q / 100, r, f))), None); print('  第 %d 關：平均勝率 %.1f%%，低於 %s%% 就刷新' % (s, 100 * z['avg'][str(s)], th))
