"""兩種假設下，內圈放棄後移除該格，遇到任一目標就帶走。"""
from itertools import permutations
from math import isclose

# 索引 0 代表 12 點。第二組是外圈文字用作相對權重，總和 103。
OUTER = (1.6, 1.6, 4, 8, 8, .4, 20, 20, 15, 20, 4, .4)


def estimate(weights, targets, limit):
    remaining = {tuple(range(12)): 1.0}
    spent = 0.0
    for _ in range(limit):
        spent += 600 * sum(remaining.values())
        after = {}
        for pool, prob in remaining.items():
            total = sum(weights[i] for i in pool)
            for i in pool:
                if i not in targets:
                    rest = tuple(j for j in pool if j != i)
                    after[rest] = after.get(rest, 0) + prob * weights[i] / total
        remaining = after
    return 1 - sum(remaining.values()), spent


if __name__ == "__main__":
    # 固定 12 點宋朝、左慈、左慈、宋朝、司馬徽、司馬徽。1 點依照已觀察次數排列。
    orders = set(permutations("ABBBCC"))
    pairs = [(0, 3), (1, 2), (4, 5)]
    assert len(orders) == 60 and sum(sum(x[i] == x[j] for i, j in pairs) >= 2 for x in orders) == 12
    assert isclose(sum(OUTER), 103)
    for targets in ({3}, {8}, {10}, {3, 10}, {3, 8, 10}):
        for w in ((1,) * 12, OUTER):
            chance, cost = estimate(w, targets, 10)
            full, expected = estimate(w, targets, 12)
            assert isclose(full, 1)
            if w[0] == 1:
                assert isclose(expected, 600 * 13 / (len(targets) + 1))
            print(sorted(targets), "等權" if w[0] == 1 else "外圈權重",
                  f"十轉內 {chance:.2%}，限十轉平均花 {cost:.0f}，不限十轉 {expected:.0f}")
