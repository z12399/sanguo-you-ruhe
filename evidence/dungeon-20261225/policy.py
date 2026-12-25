"""重置／刷新的最佳用法：給定每關敵陣勝率分布，算「打或刷新」的門檻與期望最終關數。
假設：輸了用 1 次重置重打同一組；刷新換成隨機另一組；重置用完又輸就結束。"""
import functools, sys

def solve(dist, start, end, R0, F0, retry=1.0):
    """dist(stage) -> [(機率, 勝率)]；回傳 V[(stage,R,F)]＝期望再過幾關，以及門檻。"""
    @functools.lru_cache(None)
    def V(s, R, F):                      # 剛到第 s 關、還沒看到敵陣
        if s > end: return 0.0
        return sum(q * W(s, R, F, p) for q, p in dist(s))
    @functools.lru_cache(None)
    def W(s, R, F, p):                   # 已看到勝率 p 的敵陣
        # 一直打：贏→下一關；輸→耗重置，再決定
        best_after_loss = W(s, R - 1, F, p) if R > 0 else 0.0
        fight = p * (1 + V(s + 1, R, F)) + (1 - p) * best_after_loss
        if F > 0: return max(fight, V(s, R, F - 1))
        return fight
    def thr(s, R, F):                    # 低於這個勝率就刷新
        lo, hi = 0.0, 1.0
        for _ in range(12):
            m = (lo + hi) / 2; a = W.__wrapped__(s, R, F, m) if False else None
            f = m * (1 + V(s + 1, R, F)) + (1 - m) * (W(s, R - 1, F, round(m, 3)) if R > 0 else 0)
            if F > 0 and V(s, R, F - 1) > f: lo = m
            else: hi = m
        return hi
    return V, thr

if __name__ == '__main__':
    sys.setrecursionlimit(100000)
    shapes = {'目前持牌隨機、淺搜尋（第75關資料）': [.10, .17, .48, .54, .55, .58, .65, .66, .68, .81, .82, .87, .88, .96, .97, .98, .98, .99, 1.0],
              '加深搜尋、選牌較好（每組失敗率減半）': None}
    base = shapes['目前持牌隨機、淺搜尋（第75關資料）']; shapes['加深搜尋、選牌較好（每組失敗率減半）'] = [1 - (1 - p) / 2 for p in base]
    shapes['失敗率剩三分之一'] = [1 - (1 - p) / 3 for p in base]
    for n, v in shapes.items():
        V, thr = solve(lambda s: tuple((1 / len(v), p) for p in v), 60, 400, 10, 10)
        print(n, '平均勝率 %.0f%%' % (100 * sum(v) / len(v)), '從第 60 關起 期望可再過 %.0f 關（到第 %.0f 關）' % (V(60, 10, 10), 59 + V(60, 10, 10)), '門檻 R10F10 %.2f R5F5 %.2f R3F10 %.2f R10F3 %.2f' % (thr(60, 10, 10), thr(60, 5, 5), thr(60, 3, 10), thr(60, 10, 3)))
