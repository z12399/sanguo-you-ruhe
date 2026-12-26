"""目標隊的缺件換算：WORK/target.jsonl（target.py 算的「湊齊就打得過」的隊）裡，每一樣還沒到手的卡或銘文，值多少次刷新或重置。
一隊湊齊能省 V＝之後會遇到幾次 ×（現在每次要用掉的 − 湊齊後每次用掉的）；還缺的幾樣按「少了它會掉多少勝率」分這個 V，再打 DISC 折（不一定湊得齊）。越接近湊齊，剩下的每一樣越值錢。
用法：python goals.py（列出目前最值錢的缺件）"""
import collections, json
import rogsim as R, draft

DISC = .6
F = R.WORK / 'target.jsonl'
PLAN, PD = R.WORK / 'plan.json', .85                        # plan.py 的全局計畫（所有敵陣一起算、每張卡只裝一個銘文）；有的話就只看它


def plan(own):
    """全局計畫裡還缺的：{缺件: (少了它會多用幾次, {敵陣: 幾次})}；沒有計畫就回傳 None。"""
    try: N = json.load(open(PLAN, encoding='utf-8'))['need']
    except Exception: return None
    have = dict(own); return {(('卡', op) if k == '卡' else ('銘', op, n)): (PD * v, {int(l): PD * x for l, x in by.items()}) for k, op, n, v, by in N if v > 0 and (op not in have if k == '卡' else have.get(n) != op)}


def final(own):
    """(計畫湊齊後每張現有卡的銘文 [(卡, 銘文)], 計畫裡用得到的隊 {敵陣: [(卡名順序, 兵法)]})；沒有計畫就回傳 (own, {})。"""
    try: d = json.load(open(PLAN, encoding='utf-8')); a, sh = d['a'], d['sh']
    except Exception: return list(own), {}
    have = {n for n, _ in own}; return [(n, a.get(n, i)) for n, i in own], {int(l): [(tuple(t), s) for t, s in v if all(n in have for n in t)] for l, v in sh.items()}


def kept(own):
    """全局計畫裡已經裝對、換掉會變差的：{卡: {敵陣: 多用幾次}}。"""
    try: K = json.load(open(PLAN, encoding='utf-8'))['keep']
    except Exception: return {}
    have = dict(own); return {n: {int(l): x for l, x in v[2].items()} for n, v in K.items() if have.get(n) == v[0]}


def teams():
    """每組敵陣的目標隊（可以有好幾隊）：[{l, T, p, sid, team, need}]"""
    try: return [json.loads(x) for x in open(F, encoding='utf-8') if x.strip()]
    except OSError: return []


def missing(t, have):
    """這一隊還缺什麼：[('卡', 卡名)] 或 [('銘', 銘文, 卡名)]。只算 target.py 確認過少了會變差的。"""
    need = {a for a, _ in t['need']}; out = []
    for n, i in t['team']:
        if n not in have: out.append(('卡', n))
        if i and '%s[%s]' % (n, i) in need and have.get(n) != i: out.append(('銘', i, n))
    return out


def credit(own, wt, now, most=6):
    """own＝[(卡, 銘文)]，wt＝{敵陣: 還會遇到幾次}，now＝{敵陣: 現在最好的勝率}。回傳 {缺件: 值幾次}（同一件在好幾組敵陣都有用就加起來）。"""
    P = plan(own)
    if P is not None: return P
    have = dict(own); best = collections.defaultdict(dict)
    for t in teams():
        l = t['l']; m = missing(t, have); v = wt.get(l, 0) * (draft.use(now.get(l, 0)) - draft.use(t['p']))
        if not m or len(m) > most or v <= 0: continue
        q = {a: b for a, b in t['need']}; w = {x: max(.02, q.get('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1])) or .08) for x in m}; z = sum(w.values())      # 按「少了它會掉多少」分；沒拿到的卡沒有這個數字，當 8%
        for x in m: best[x][l] = max(best[x].get(l, 0), DISC * v * w[x] / z)
    return {x: (sum(v.values()), v) for x, v in best.items()}


if __name__ == '__main__':
    import brain as B, libd
    d = B.load(); own = [tuple(x) for x in d['owned']]; C = credit(own, draft.weights(libd.stage_now(d)), draft.bases(own, 'gl'))
    for x, (v, by) in sorted(C.items(), key=lambda z: -z[1][0])[:40]: print('%.2f 次 %s｜%s' % (v, '＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), ' '.join('%s%d %.2f' % (R.ROG[l].get('name'), l, q) for l, q in sorted(by.items(), key=lambda z: -z[1]))))
