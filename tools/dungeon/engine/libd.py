"""背景陣容庫：針對目前持牌，輪流替接下來會遇到的每組敵陣找最佳隊，存 WORK/lib.d/<敵陣>.json。
推關程式拿它當種子、挑銘文時也用它評估。用法：python libd.py <part> <parts> <最長秒數> [每組秒數]
每次造訪：從庫裡的好隊出發加深，或（每三次一次）完全從頭找新路線；再把新舊陣容用同一組種子重打，留最好的 24 隊。"""
import json, os, subprocess, sys, time
import rogsim as R, opt, brain as B

D = R.WORK / 'lib.d'; D.mkdir(parents=True, exist_ok=True)


def stage_now(d): return 1 + max([e['stage'] for e in d['log'] if e.get('win')], default=0)


def hard(st):
    """眼前這段已接近全勝時，用來分高下的較難關卡（下一段敵陣）。"""
    return 45 if st <= 24 else 66 if st <= 54 else 126 if 81 <= st <= 119 else None


def rows(lid):
    """某敵陣的陣容庫：[[卡名順序, 兵法, 勝率, 評估關數]]，好的在前。"""
    p = D / ('%d.json' % lid)
    try: return json.load(open(p, encoding='utf-8'))
    except Exception: return []


def seeds(o, lid, k=12):
    pos = {}
    for i, (n, x) in enumerate(o.owned): pos.setdefault(n, []).append(i)
    out = []
    for names, sid, p, T in rows(lid)[:k]:
        t = tuple(pos[n][0] for n in names if n in pos)
        while len(t) > 1 and not o.ok(t): t = t[:-1]
        out.append((t, sid, 0))
    return [c for c in dict.fromkeys(out) if o.ok(c[0])]


def store(o, lid, cands, T, part=0, n=240, keep=24, same=3):
    """新找到的 cands 與庫裡舊隊一起重打，同一組卡最多留 same 種排法，存前 keep 隊。回傳最好的 (勝率, 候選)。"""
    P = list(dict.fromkeys(list(cands) + seeds(o, lid, 40))); o.eval(P, 80, 61); f = lambda c, b: o.stat[(c, b)][0] / o.stat[(c, b)][1]
    P = sorted(P, key=lambda c: -f(c, 61))[:keep + 8]; o.eval(P, n, 62); P.sort(key=lambda c: -f(c, 62)); out, cnt = [], {}
    for c in P:
        k = frozenset(c[0]); cnt[k] = cnt.get(k, 0) + 1
        if cnt[k] <= same and len(out) < keep: out.append(c)
    tmp = D / ('%d.tmp%d' % (lid, part)); tmp.write_text(json.dumps([[[o.owned[i][0] for i in c[0]], c[1], round(f(c, 62), 3), T] for c in out], ensure_ascii=False), encoding='utf-8'); os.replace(tmp, D / ('%d.json' % lid))
    return f(out[0], 62), out[0]


def battery(tries=3):
    """手機電量百分比；連讀幾次都讀不到就回傳 None。不能當成滿電，免得把手機用到關機。"""
    for _ in range(tries):
        try: return int(next(x for x in subprocess.run([*R.ADB, 'shell', 'dumpsys', 'battery'], capture_output=True, text=True, timeout=20).stdout.splitlines() if ' level:' in x).split(':')[1])
        except Exception: time.sleep(2)
    return None


def reserve():
    """大核心背景搜尋的電量門檻（低於停、高於續）。2026-12-26 量測：閒置每小時充 14%、大小核心全開每小時掉 6%、只有推關加省電核心大約持平，
    所以存下來的電幾乎都能給規劃用；第 300 關前的挑選最吃規劃品質，先用掉：12/27 05:00 前守住 32%（22:10 由 40% 調低，早點把計畫做好比較划算），之後放到 20:00 的 26%。推關程式自己不受這個限制（22%）。"""
    if os.environ.get('SG_RES'): return int(os.environ['SG_RES']), int(os.environ['SG_RES']) + 2      # 推關暫停、手機沒別的事時，臨時多用一點電
    at = lambda s: time.mktime(time.strptime(s, '%Y-%m-%d %H:%M')); f = R.WORK / 'rest.json'
    if f.exists():                                          # 夜裡推關休息：把電存到早上 85%，隔天的難關才有電慢慢算；高於這條線的電才給背景搜尋用
        P = [(at('2026-12-26 23:00'), 32), (at('2026-12-27 08:00'), 85), (at('2026-12-27 20:30'), 26)]; now = time.time(); i = next((i for i in range(2) if now < P[i + 1][0]), 1); (x, u), (y, v) = P[i], P[i + 1]; lo = u + (v - u) * min(1, max(0, (now - x) / (y - x))); return lo, lo + 2
    a, b = at('2026-12-27 05:00'), at('2026-12-27 20:00'); lo = 32 - 6 * min(1, max(0, (time.time() - a) / (b - a))); return lo, lo + 2


def power(lo=22, hi=28, who=''):
    """模擬手機能不能繼續算：低於 lo% 就停下充電，充到 hi% 才恢復；讀不到電量也當作不能算。
    推關用預設值；背景搜尋用較高的門檻（who='-bg'，30／34），只用多出來的電，推關才不會一直被卡住。另有獨立的看門狗 guard.py 做最後保險。"""
    f = R.WORK / ('charging' + who); b = battery()
    if b is None: return False
    if f.exists():
        if b < hi: return False
        f.unlink(missing_ok=True); return True
    if b < lo: f.write_text(str(b)); return False
    return True


if __name__ == '__main__':
    part, parts, limit = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]); secs = float(sys.argv[4]) if len(sys.argv) > 4 else 7
    t0 = time.time(); done = {}; cnt = {}
    while time.time() - t0 < limit:
        f = R.WORK / 'busy'
        while f.exists() and time.time() - f.stat().st_mtime < 420: time.sleep(1)
        lv = battery()
        if (lv or 0) < 30: time.sleep(120); continue
        w0 = time.time(); d = B.load(); st = stage_now(d); T = st + (2 if st < 55 else 8); key = json.dumps(d['owned'])
        ids = R.level_ids(T)[part::parts]; H = hard(st)
        if H: ids = ids + [l for l in R.level_ids(H)[part::parts] if l not in ids]      # 同時準備下一段
        def cost(l):                                       # 越小越先排：弱的多排幾輪，已接近全勝的少排
            v, t, p = done.get((l, key), (0, 0, None))
            if p is None: r = rows(l); p = r[0][2] if r else .3
            return (v + 1) * (.25 + p * p) * (4 if p >= .985 else 6 if p < .03 and v >= 2 else 1), t      # 找過幾次還是全敗的，等拿到新卡再說
        ids.sort(key=cost)
        l = ids[0]; TT = T if l in R.level_ids(T) else H; cnt[l] = cnt.get(l, 0) + 1; fresh = cnt[l] % 3 == 0 and done.get((l, key), (0, 0, 0))[2] < .97
        o = opt.Opt([tuple(x) for x in d['owned']], TT, [l], tag='lib%d' % part); o.rng.seed(time.time_ns())
        o.search(seeds=() if fresh else seeds(o, l, 24), iters=99, wide=220 if fresh or (l, key) not in done else 120, per0=8, secs=secs * (1.6 if fresh else 1), final=100, quiet=True)
        p, c = store(o, l, o.top(14), TT, part)
        done[(l, key)] = (done.get((l, key), (0, 0, 0))[0] + 1, time.time(), p)
        with open(R.WORK / 'lib.log', 'a', encoding='utf-8') as fh: fh.write('%s %d %d %s %.3f%s %s\n' % (time.strftime('%H:%M:%S'), TT, l, R.ROG[l].get('name'), p, ' 新' if fresh else '', o.text(c)))
        time.sleep((time.time() - w0) * (0 if lv >= 65 else .5 if lv >= 50 else 1.5 if lv >= 44 else 3))      # 電量越低休息越久
