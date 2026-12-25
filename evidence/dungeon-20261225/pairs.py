"""比較幾種「一次選兩張」的組合。用法：python pairs.py "<關數:敵陣,敵陣;關數:...>" "<A+B> <A+C> ..." [每組秒數]"""
import itertools, json, subprocess, sys, time
import rogsim as R, opt, brain as B

if __name__ == '__main__':
    if sys.argv[1] == '-p':
        d = B.load(); own = [tuple(x) for x in d['owned']]
        for job in sys.argv[3].split():
            T, l, pr = job.split(':'); T, l = int(T), int(l); ins = '假死4' if T <= 20 else '假死5'; new = [n for n in pr.split('+') if n and n not in [x for x, _ in own]]
            ent = own + [(n, i) for n in new for i in ('', ins) if not i or R.IID[i] not in B.C[R.CID[n]]]
            o = opt.Opt(ent, T, [l], tag='pr' + sys.argv[2]); r = o.search(iters=9, wide=260, per0=8, secs=float(sys.argv[4]), final=300, quiet=True)
            print(json.dumps([T, l, pr, r[0][0], o.text(r[0][1])], ensure_ascii=False), flush=True)
        raise SystemExit
    G = [(int(a.split(':')[0]), int(l)) for a in sys.argv[1].split(';') for l in a.split(':')[1].split(',')]; P = sys.argv[2].split(); secs = sys.argv[3] if len(sys.argv) > 3 else '7'
    J = ['%d:%d:%s' % (T, l, p) for p in P for T, l in G]; K = 5; t0 = time.time()
    ps = [subprocess.Popen([sys.executable, '-X', 'utf8', __file__, '-p', str(k), ' '.join(J[k::K]), secs], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding='utf-8') for k in range(K)]
    rows = []
    for p in ps:
        a, e = p.communicate(); rows += [json.loads(x) for x in a.splitlines() if x.startswith('[')]
        if p.returncode: print(e[-500:])
    print('%.0f 秒' % (time.time() - t0), ' '.join('%d:%s' % (T, R.ROG[l].get('name')) for T, l in G))
    for p in sorted(P, key=lambda p: -sum(r[3] for r in rows if r[2] == p)):
        v = {(r[0], r[1]): r[3] for r in rows if r[2] == p}; print('  %-12s 平均 %.1f%% ' % (p, 100 * sum(v.values()) / len(v)), ' '.join('%3.0f' % (100 * v[g]) for g in G if g in v))
