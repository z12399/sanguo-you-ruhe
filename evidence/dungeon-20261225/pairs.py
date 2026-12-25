"""比較幾種「一次選兩張」的組合。用法：python pairs.py "<關數:敵陣,敵陣;關數:...>" "<A+B> <A+C> ..." [每組秒數]
每種組合各自搜尋後，把找到的陣容全部放在一起：只要用到的新卡都在組合裡就算得到，再用同一組種子重打，減少搜尋運氣造成的差異。"""
import itertools, json, subprocess, sys, time
import rogsim as R, opt, brain as B, libd

if __name__ == '__main__':
    d = B.load(); own = [tuple(x) for x in d['owned']]; have = {x for x, _ in own}
    if sys.argv[1] == '-p':
        for job in sys.argv[3].split():
            T, l, pr = job.split(':'); T, l = int(T), int(l); ins = '假死4' if T <= 20 else '假死5'; new = [n for n in pr.split('+') if n and n not in have]
            ent = own + [(n, i) for n in new for i in ('', ins) if not i or R.IID[i] not in B.C[R.CID[n]]]
            o = opt.Opt(ent, T, [l], tag='pr' + sys.argv[2]); r = o.search(seeds=libd.seeds(o, l, 20), iters=30, wide=260, per0=8, secs=float(sys.argv[4]), final=300, quiet=True)
            print(json.dumps([T, l, pr, r[0][0], o.text(r[0][1]), [[o.names(c), c[1]] for _, c in r]], ensure_ascii=False), flush=True)
        raise SystemExit
    G = [(int(a.split(':')[0]), int(l)) for a in sys.argv[1].split(';') for l in a.split(':')[1].split(',')]; P = sys.argv[2].split(); secs = sys.argv[3] if len(sys.argv) > 3 else '7'
    J = ['%d:%d:%s' % (T, l, p) for p in P for T, l in G]; K = 5; t0 = time.time(); busy = R.WORK / 'busy'; busy.write_text('pairs')
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, '-p', str(k), ' '.join(J[k::K]), secs], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8') for k in range(K)]
    rows = []
    for p in ps:
        a, e = p.communicate(); rows += [json.loads(x) for x in a.splitlines() if x.startswith('[')]
        if p.returncode: print(e[-500:])
    # 合併重打
    U = sorted({(T, l, tuple(map(tuple, t)), s) for T, l, _, _, _, tops in rows for t, s in tops})
    res = R.run([(R.deck(t), s, 0, T, l) for T, l, t, s in U], 160, seed0=701, tag='prm'); val = {u: x['win'] / x['n'] for u, x in zip(U, res)}
    need = lambda t: {n for n, _ in t} - have
    fin = set()
    for p in P:
        for g in G: fin |= set(sorted((u for u in U if u[:2] == g and need(u[2]) <= set(p.split('+'))), key=lambda u: -val[u])[:3])
    fin = sorted(fin); res = R.run([(R.deck(t), s, 0, T, l) for T, l, t, s in fin], 600, seed0=702, tag='prm'); val = {u: x['win'] / x['n'] for u, x in zip(fin, res)}
    out = []
    for p in P:
        for g in G:
            u = max((u for u in fin if u[:2] == g and need(u[2]) <= set(p.split('+'))), key=lambda u: val[u]); out.append([g[0], g[1], p, val[u], '兵法%d %s' % (u[3], R.show(R.deck(u[2])))])
    busy.unlink(missing_ok=True); json.dump(out, open(R.WORK / 'pairs.json', 'w', encoding='utf-8'), ensure_ascii=False); print('%.0f 秒' % (time.time() - t0), ' '.join('%d:%s' % (T, R.ROG[l].get('name')) for T, l in G))
    for p in sorted(P, key=lambda p: -sum(r[3] for r in out if r[2] == p)):
        v = {(r[0], r[1]): r[3] for r in out if r[2] == p}; print('  %-12s 平均 %.1f%% ' % (p, 100 * sum(v.values()) / len(v)), ' '.join('%3.0f' % (100 * v[g]) for g in G if g in v))
