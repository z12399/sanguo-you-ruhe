"""規劃用的關數或代價改了以後，把 plan.json 整份重算一次（勝率、每樣缺件值幾次、每張卡的重要程度），其他程式才不會把新舊數字混在一起比。
用法：python rebase.py（先停掉 plan.py、softclimb.py）；舊的存成 plan-before-rebase.json"""
import json, shutil, time
import plan, plansearch

t0 = time.time(); say = lambda *x: print(time.strftime('%H:%M:%S'), *x, flush=True); shutil.copy(plan.F, plan.F.with_name('plan-before-rebase.json')); s = plansearch.load(); s.J0 = 0; s.refresh((40, 500)); o = s.cur(); j = s.J(o, s.a); u = j - s.J({}, s.a) + sum(s.wt[l] * plan.draft.use(0) for l in s.wt)
say('第 %s 關、算到第 %d 關：%.2f 次（打的 %.2f＋等缺件的 %.2f）' % ('／'.join(map(str, plan.TPS)), plan.END2, j, u, j - u)); s.J0 = j; s.deps(); N = s.need(); bad = [x for x in N if x[0] == '銘' and x[3] < plan.LI]
for x in bad: s.a[x[2]] = s.now.get(x[2], '')
s.refresh(); s.save([x for x in N if x not in bad]); s.save(keep=s.keeps()); say('存好，%.0f 秒。缺 %d 樣：' % (time.time() - t0, len(N) - len(bad)) + '、'.join('%s %.2f' % ('＋' + x[1] if x[0] == '卡' else '%s[%s]' % (x[2], x[1]), x[3]) for x in N[:26] if x not in bad)); o = s.cur()
print('最低的：' + ' '.join('%s %.0f' % (plan.name(l), 100 * o[l][0]) for l in sorted(o, key=lambda l: o[l][0])[:28]))
