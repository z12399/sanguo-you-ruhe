"""擠卡池的分數（picks.thin）會不會太武斷？用一副真的手牌核對，不打仗、不連手機，只用價值表走很多輪。用法：python squeeze_check.py
手牌＝使用者 2026-12-29 第 28 關時的 18 張（其中 17 張後段卡池也有），從第 31 關前的選卡接著走到第 400 關。印三件事：
  1. 後段卡池少一張用不到的卡，之後多省幾次（和固定曲線 picks.thin(31) 比）
  2. 不算擠卡池、曲線砍半、現在的曲線、曲線加倍、照手牌即時算，五種選法差多少
  3. 照手牌即時算的話，不同的手牌會差多少
注意：價值表是用比較弱的牌量的，這裡的「省幾次」比實際大，只能拿來比大小。"""
import multiprocessing as mp, pathlib, random, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'tools/dungeon/engine'))
import rogsim as R, picks, thintest as T

OWN = '甘宁 乐进 曹操 孟优 徐晃 孙权 大乔 姜维 赵云 孙策 严颜 鲍三娘 华佗 魏延 荀彧 韩当 贾诩 陆抗'.split(); START = 31
VAL = {c: [T.v(c, x) for x in range(T.END + 6)] for c in T.CARDS}; WANT = [c for c in sorted(T.LATE | set(T.MORE)) if T.CUM[c][1] > .3]


def hand(s, got):
    """照手牌算「少一張」值幾次：每張還沒拿到的重點卡，會早多少出現 × 它每關省幾次。沒算到兩張重點卡同時出現只能拿一張，所以會略高。"""
    out = 0.; L = [(x, set(T.POOL[R.poolno(x - 1)])) for x in range(s + 5, T.END + 1, 5)]; L = [(x, P, sum(c not in got for c in P)) for x, P in L]
    for c in WANT:
        if c in got: continue
        a = b = 1.; k = 0
        for x, P, size in L:
            if c in P: m = 8 if x <= 100 else 5; n = max(m + 1, size - k); a *= 1 - m / n; b *= 1 - min(1, m / max(m, n - 1))
            k += 2 if x <= 100 else 1; out += (a - b) * sum(VAL[c][x:x + 5])
    return out


def draft(seed, bonus, gone=0):
    """從 OWN 接著走。gone＝一開始就從後段卡池拿掉幾張用不到的。"""
    rng = random.Random(seed); got = {c: START for c in OWN}; G = set(random.Random(seed + 1).sample([c for c in sorted(T.LATE) if c not in got and T.CUM[c][1] < .3], gone))
    for s in range(START, T.END + 1, 5):
        P = T.POOL[R.poolno(s - 1)]; O = [c for c in rng.sample(P, len(P)) if c not in got and c not in G][:8 if s <= 100 else 5]; h = bonus(s, got) if s <= 96 else 0.      # 第 101 關後的候選全都會留到最後，加不加都一樣
        for c in sorted(O, key=lambda c: -(T.worth(c, s) + (h if c in T.LATE else 0)))[:2 if s <= 100 else 1]: got[c] = s
    return got


now = lambda s, g: picks.thin(s)
WAY = {'不算擠卡池': lambda s, g: 0., '曲線砍半': lambda s, g: .5 * picks.thin(s), '現在的曲線': now, '曲線加倍': lambda s, g: 2 * picks.thin(s), '照手牌即時算': hand}
def one(x): g = draft(x, now); return sum(T.total(draft(x, now, 1))) - sum(T.total(g))
def ways(x): G = {k: draft(x, f) for k, f in WAY.items()}; g = G['現在的曲線']; return {k: (sum(T.total(v)), v == g) for k, v in G.items()}, {s: hand(s, {c for c, y in g.items() if y < s or c in OWN}) for s in (31, 51, 76, 96)} if x % 10 == 0 else {}
def ms(d): m = sum(d) / len(d); return m, (sum((x - m) ** 2 for x in d) / len(d) / len(d)) ** .5


if __name__ == '__main__':
    with mp.Pool(6) as p: A = p.map(one, range(1000, 4000), 50); B = p.map(ways, range(900), 25)
    print('1. 少 1 張：多省 %.2f±%.2f 次（3000 輪）；固定曲線是 %.2f' % (*ms(A), picks.thin(START))); print('2. 各種算法（900 輪）')
    for k in WAY: print('   %s：和現在差 %+.2f±%.2f 次，選出來的牌完全相同的有 %.0f%%' % (k, *ms([b[k][0] - b['現在的曲線'][0] for b, _ in B]), 100 * sum(b[k][1] for b, _ in B) / len(B)))
    print('3. 照手牌即時算一張值幾次（中間 80% 的範圍）：', '；'.join('第 %d 關前 %.2f～%.2f，曲線 %.2f' % (s, L[len(L) // 10], L[-len(L) // 10], picks.thin(s)) for s in (31, 51, 76, 96) for L in [sorted(h[s] for _, h in B if h)]))
