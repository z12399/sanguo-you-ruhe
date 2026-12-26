"""從指定隊伍開始，用 polish.py 的「單步改動全試」往上爬（可換任何卡、任何會出現的銘文）。用法：python climbfrom.py <敵陣> "<隊伍>" <兵法> [另一隊 兵法 …]；結果精簡後交給 plan.py。"""
import json, sys, time
import rogsim as R, brain as B, target, polish, core, draft
l = int(sys.argv[1]); own = {n: i for n, i in (tuple(x) for x in B.load()['owned'])}; A = {**own, **{c: '' for c in draft.pool(set(own))}}; A.update(json.load(open(R.WORK / 'plan.json', encoding='utf-8'))['a'])
ops = {n: [op for op in target.OPS if R.IID[op] not in B.C[R.CID[n]]] for n in A}; say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True)
for t, s in zip(sys.argv[2::2], sys.argv[3::2]):
    t0 = time.time(); p, u, s2, k = polish.climb1(tuple(core.parse(t)), int(s), l, A, ops, say); say('%s%d %d 步 → %.0f%%（%.0f 秒）' % (R.ROG[l].get('name'), l, k, 100 * p, time.time() - t0)); core.pack(l, u, s2, say=lambda *x, **k: say(*x))
