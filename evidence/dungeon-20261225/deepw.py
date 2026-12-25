"""加深搜尋：開幾個獨立行程各自從不同起點找，最後合併。
程式內用 deep(owned, stage, lid, secs, ...)；命令列 -w 是子行程。"""
import json, random, subprocess, sys, time
import rogsim as R, opt, libd


def deep(owned, stage, lid, secs, seeds=(), workers=3, final=1200, gates=(0,), sids=None):
    """回傳 (Opt, [(勝率, 候選)...])。secs＝子行程秒數；另加約四分之一時間合併。"""
    owned = [tuple(x) for x in owned]; f = R.WORK / ('dw-%d.json' % lid)
    f.write_text(json.dumps(dict(owned=owned, stage=stage, lid=lid, secs=secs, seeds=[list(map(lambda z: list(z) if isinstance(z, tuple) else z, c)) for c in seeds], gates=list(gates), sids=sids)), encoding='utf-8')
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, '-w', str(lid), str(k)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8') for k in range(workers)]
    tops = []; fights = 0; first = []
    for p in ps:
        a, e = p.communicate()
        if p.returncode: print('子行程失敗', e[-300:], flush=True); continue
        j = json.loads(a.strip().splitlines()[-1]); fights += j['fights']; first.append(round(j['best'], 3)); tops += [(tuple(t), s, g) for t, s, g in j['tops']]
    f.unlink(missing_ok=True)
    o = opt.Opt(owned, stage, [lid], tag='dw', gates=gates, **({'sids': sids} if sids else {}))
    r = o.search(seeds=list(dict.fromkeys(list(seeds) + tops)), iters=99, wide=40, per0=10, secs=max(12, secs * .25), final=final, quiet=True)
    o.info = '各起點 %s，共 %d 萬場' % ('/'.join('%.0f' % (100 * x) for x in first), (fights + o.fights) // 10000)
    return o, r


if __name__ == '__main__' and sys.argv[1] == '-w':
    lid, k = int(sys.argv[2]), int(sys.argv[3]); d = json.load(open(R.WORK / ('dw-%d.json' % lid), encoding='utf-8'))
    o = opt.Opt([tuple(x) for x in d['owned']], d['stage'], [lid], tag='dw%d_%d' % (lid, k), gates=tuple(d['gates']), **({'sids': d['sids']} if d['sids'] else {})); o.rng = random.Random(77 * k + d['stage'])
    sd = [(tuple(t), s, g) for t, s, g in d['seeds']]
    r = o.search(seeds=sd if k == 0 else sd[k::3][:6] if k == 1 else (), iters=999, wide=260, per0=8, secs=d['secs'], final=300, quiet=True)
    print(json.dumps(dict(best=r[0][0], fights=o.fights, tops=[[list(t), s, g] for t, s, g in o.top(14)])))
