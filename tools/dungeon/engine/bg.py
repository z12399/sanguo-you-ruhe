"""背景規劃：你在手打的時候，手機先把後面會遇到的敵陣算好（隊庫），順便找「拿到哪張卡、哪個銘文幫最多」。前景一開始計算就讓路。"""
import collections, itertools, threading, time, types
import rogsim as R, brain as B, job, know, offer, picks, names as N
from know import use


SCAN_FROM = 51                                              # 從第幾關前開始，選銘文時只列用得到的（更早的現在看不出差別、後面常會用到，照舊五個一起比）
MANY = 8                                                    # 換過的卡超過這麼多張，清單才整張重算（兩三分鐘）；以內只算換過的那幾張，畫面上會寫還在算誰


def ahead(stage): return 40 if stage <= 20 else 45 if stage <= 50 else 60      # 往後看幾關：至少要到下一次選卡會看的那麼遠（picks.horizon），選卡時才不用現場從頭整理


class Bg:

    def __init__(s, K, get): s.K, s.get, s.sig, s.doing, s.on, s.tried, s.t = K, get, None, '', True, {}, None

    def start(s): s.t = threading.Thread(target=s.loop, daemon=True); s.t.start(); return s

    def loop(s):
        job.TL.bg = True
        while True:
            try:
                x = s.get()                                  # (own, stage) 或 None
                if not x or not s.on: s.doing = ''; time.sleep(1); continue
                s.once(*x)
            except SystemExit as e: s.doing = '手機沒有回應，10 秒後再試'; time.sleep(10)
            except Exception as e:
                import traceback; (R.WORK / 'bg-error.txt').write_text(traceback.format_exc(), encoding='utf-8'); s.doing = '背景計算出錯：%s' % repr(e)[:80]; time.sleep(5)

    def once(s, own, stage):
        K = s.K; pts = know.points(stage, ahead(stage), half=30); sig = (stage, tuple(sorted(own.items()))); changed = sig != s.sig
        if changed:
            s.doing = '把剛拿到的卡和銘文套進隊庫'
            if s.sig and dict(s.sig[1]) != own: [K.eff.__setitem__(p, K.eff[p] * .6) for p in pts]
            K.sync(own, pts, 'bs'); new = [c for c in own if not s.sig or c not in dict(s.sig[1])]; s.sig = sig
            if s.get() != (own, stage): return
            K.lend(own, pts, 'bs')
            if new and s.sig and len(new) <= 2: K.insert(own, [p for p in pts if K.best(p, own)[0] < .985], new, 'bs')
            K.save()
        if s.scan(own, stage): K.save(); return
        b = K.base(pts, own); W = sorted(((w * max(0, use(b[p][0]) - .01) / (1 + K.eff[p] / 10) ** 1.3, p) for p, w in pts.items() if b[p][0] < .985), reverse=True)[:3]
        if not W:
            if s.scan(own, stage, True): K.save(); return
            s.doing = '後面 %d 關都已經算好' % ahead(stage); s.wish(own, pts, b); time.sleep(3); return
        s.doing = '先算後面會遇到的隊：' + '、'.join('%s（第 %d 關左右）' % (N.foe(p[0]), p[1]) for _, p in W); C, S = K.usage(own, pts)
        with job.pool(3) as ex: list(ex.map(lambda a: K.grow(own, a[1][1], 5, C, S, tag='bg%d' % a[0]), enumerate(W)))
        K.lend(own, [p for _, p in W], 'bs'); K.save(); s.n = getattr(s, 'n', 0) + 1
        if s.n % 4 == 0: s.wish(own, pts, K.base(pts, own))

    def scan(s, own, stage, idle=False):
        """第 51 關起，把會出現的銘文全部對現在的牌試一遍，選銘文時畫面直接列出用得到的，不用等（使用者 2027-01-01 的想法：沒用的就當作沒出現）。
        一次一小批（約十秒），做了一批回傳 True。先試剛換過、剛拿到的卡，再試還沒試過的銘文，之後每十關（閒著時每三關）輪著重試。
        K.scan＝dict(own＝試的時候的牌, at＝{銘文: 第幾關時試的}, fresh＝有用的那些第幾關時重算過, gain＝[[銘文, 卡, 少用幾次]])。"""
        K = s.K; x = stage + (stage > 1 and (stage - 1) % 5 == 0)      # 下一次選銘文是第 x 關前
        if x < SCAN_FROM - 4: return False
        ins = [i for i in dict.fromkeys([*offer.off_names(max(x, SCAN_FROM)).values(), *offer.off_names(max(x, SCAN_FROM) + 5).values()]) if i in R.IID]; q = K.scan or {}; diff = [c for c in own if q.get('own', {}).get(c) != own[c]]
        if not q or len(diff) > MANY or x < q['fresh'] - 5: q = dict(own=dict(own), at={}, fresh=x, gain=[]); diff = []      # 第一次、換了很多張、退回很前面：從頭試
        gain = {(i, c): g for i, c, g in q['gain'] if c in own and own[c] != i and c not in diff}; good = set(gain); left = [i for i in ins if i not in q['at']]; old = sorted((i for i in ins if i in q['at'] and x - q['at'][i] >= (3 if idle else 10)), key=lambda i: q['at'][i]); at, fresh = dict(q['at']), q['fresh']; part = []
        def stop(): o = (s.get() or ({},))[0]; return any(c not in o for c in own) or any(o[c] != own[c] for c in diff[:2])      # 少了牌（退回、新的一輪）、或正在補的那兩張又換了才停；別張換了照樣算完，換過的下一批再補
        more = diff[2:]                                     # 一次補兩張，做完就記下來：打得快的時候才不會還沒算完又換牌、每次從頭來。最後一批再把用得到的一起重算
        if diff: only = {(i, c) for i in ins if i in at for c in diff[:2]} | (set() if more else good); fresh = fresh if more else x; s.doing = '試%s還能裝什麼銘文' % '、'.join(map(N.c, diff[:2]))
        elif left: part = left[:12]; s.doing = '把全部銘文試一遍，看哪些用得到（%d／%d）' % (len(ins) - len(left), len(ins))
        elif good and x - fresh >= 5: only = good; fresh = x; s.doing = '用得到的銘文再算一次'
        elif old: part = old[:12]; s.doing = '銘文輪著再試（%s等 %d 個）' % (N.i(part[0]), len(part))
        else: return False
        if part: only = {(i, c) for i in part for c in own}; at.update(dict.fromkeys(part, x))
        ks = {i for i, _ in only}; r = picks.pick_ins(types.SimpleNamespace(step=lambda *a: None, want=False, best=''), K, own, [i for i in ins if i in ks], x, scan=dict(only=only, stop=stop)) if only else {}
        if r is not None: gain = {k: v for k, v in gain.items() if k not in only}; gain.update(r); K.scan = dict(own={c: i for c, i in own.items() if c not in more}, at=at, fresh=fresh, gain=[[i, c, g] for (i, c), g in sorted(gain.items(), key=lambda y: -y[1])]); K.dirty = True
        return True

    def wish(s, own, pts, b):
        """最弱的兩組敵陣：還沒有的卡、會出現的銘文，各放進現在最好的隊試一遍。結果記在 K.wish，後續規劃畫面用。"""
        K = s.K; stage = s.sig[0]; K.wish = {k: v for k, v in K.wish.items() if int(k.split(',')[1]) >= stage}; W = sorted((p for p in pts if b[p][0] < .95 and b[p][1] and s.tried.get((p, s.sig[1]), 0) < 1), key=lambda p: -pts[p] * use(b[p][0]))[:2]
        for p in W:
            s.tried[(p, s.sig[1])] = 1; s.doing = '找%s缺什麼卡、什麼銘文' % N.foe(p[0]); t, sid = b[p][1], b[p][2]; pool = R.POOL[R.poolno(p[1])]; new = [R.NAME[i] for i in pool if R.NAME[i] not in own]
            if s.get() is None or s.get()[0] != own: return
            K.insert(own, [p], new, 'bw', rough=5, teams=1); g = {}
            for c in new: q = K.best(p, own, new=(c,))[0]; g[c] = q
            X = [(p, tuple((a, i if a == c else x) for a, x in t), sid) for c, y in t for i in offer.off_names(min(max(2, stage), 400)).values() if i != y and R.IID[i] not in B.C[R.CID[c]]]; X = [x for x in X if sum(map(know.cost, x[1])) <= R.cap(p[1])]
            z = K.rate(X, 16, 81, 'bw', keep=False); o = sorted(range(len(X)), key=lambda k: -(z[k][0] + .02 * z[k][1]))[:12]; z = K.rate([X[k] for k in o], 200, 82, 'bw', keep=False); h = {}
            for k, (a, _) in zip(o, z): d = next((c, i) for (c, i), (_, y) in zip(X[k][1], t) if i != y); h[d] = max(h.get(d, 0), a)
            K.wish['%d,%d' % p] = dict(p=round(b[p][0], 3), cards=[[c, round(q, 3)] for c, q in sorted(g.items(), key=lambda x: -x[1])[:5] if q > b[p][0] + .02], ins=[[c, i, round(q, 3)] for (c, i), q in sorted(h.items(), key=lambda x: -x[1])[:5] if q > b[p][0] + .02]); K.dirty = True
