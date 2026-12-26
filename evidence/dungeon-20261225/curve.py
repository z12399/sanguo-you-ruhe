"""同一批好隊在各關數的勝率曲線，看是慢慢掉還是某一關突然斷崖。用法：python curve.py <敵陣,敵陣> [關數,關數…] [幾隊] [場數]"""
import sys
import rogsim as R, brain as B, draft
own = [tuple(x) for x in B.load()['owned']]; ins = dict(own); TS = [int(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else [280, 295, 303, 310, 318, 326, 334]; K = int(sys.argv[3]) if len(sys.argv) > 3 else 6; n = int(sys.argv[4]) if len(sys.argv) > 4 else 160
for l in map(int, sys.argv[1].split(',')):
    T = [r for r in draft.own_rows(own, l, 3 * K) if R.cost(R.deck([(c, ins[c]) for c in r[0]])) <= R.cap(318)][:K]; J = [(R.deck([(c, ins[c]) for c in r[0]]), r[1], 0, t, l) for r in T for t in TS]; z = R.run(J, n, seed0=31, tag='cv'); print('%s%d 關數' % (R.ROG[l].get('name'), l), TS)
    for i, r in enumerate(T): print('  ', ' '.join('%3.0f' % (100 * x['win'] / x['n']) for x in z[i * len(TS):(i + 1) * len(TS)]), ' 兵法%d ' % r[1], R.show(R.deck([(c, ins[c]) for c in r[0]])), flush=True)
