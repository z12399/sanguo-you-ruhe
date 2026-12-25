"""有隨機格的敵陣：把目前最好的幾隊分別對每個版本打，看是「整體 25%」還是「某幾個版本必勝、其他必敗」。用法：python vers.py <關數> <敵陣> [每版場數] [幾隊]"""
import sys
import rogsim as R, brain as B, draft
T, l = int(sys.argv[1]), int(sys.argv[2]); n = int(sys.argv[3]) if len(sys.argv) > 3 else 100; K = int(sys.argv[4]) if len(sys.argv) > 4 else 6
own = [tuple(x) for x in B.load()['owned']]; ins = dict(own); V = R.enemy_versions(l); k = len(V)
print(R.ROG[l].get('name'), l, '版本', k); base = set.intersection(*[set((i, x) for i, _, x in v) for v in V])
for q, v in enumerate(V): print('  版本%d 不同的格：' % q, R.show([c for c in v if (c[0], c[2]) not in base]) or '（同）')
for r in draft.own_rows(own, l, 40):
    d = R.deck([(c, ins[c]) for c in r[0]])
    if R.cost(d) > R.cap(T): continue
    b = R.run([(d, r[1], 0, T, l)], n * k, seed0=77, tag='vs')[0]; z = b['bits']; print('%3.0f%% ' % (100 * b['win'] / b['n']), ' '.join('%3.0f' % (100 * sum(map(int, z[i * n:(i + 1) * n])) / n) for i in range(k)), ' 兵法%d ' % r[1], R.show(d)); K -= 1
    if K <= 0: break
