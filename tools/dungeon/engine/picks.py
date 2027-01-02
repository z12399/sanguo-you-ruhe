"""探地牢助手的計算：銘文 5 選 1、選卡（8 選 2、5 選 1）、這關打誰、後續規劃。開局 20 選 8 在 open8.py。
每個函式吃 job.Job（進度條、「不等了」）和 know.Know（隊庫），回傳給網頁的 dict：卡和銘文用設定檔的簡體名當鍵，說明文字是繁體。
分數單位都是「平均要用掉幾次重置或刷新」，少用一次大約等於最後多推五、六關。"""
import collections, functools, itertools, json, math, re, time
import numpy as np
import rogsim as R, brain as B, draft, job, know, names as N
from know import use

LATE = draft.LATE                                           # 每張卡在第 120 關以後好隊裡的常用程度（0～1）
try: LINS = json.loads((R.data('fp125ins.json')).read_text(encoding='utf-8'))
except Exception: LINS = {}
# 後段表原本沒有這兩類，照 2026-12-27 那一輪實際推到第 410 關的用法補（只有一輪的資料）：第 301 關後才進卡池的四張卡、第 201 關後才有的「#」銘文最後裝在誰身上
LATE.update({'魔*孟获': 1., '关平': .4, '曹植': .3, '黄舞蝶': .2})
for _c, _i in (('吕绮玲', '星祈#'), ('吕绮玲', '刻死#'), ('于吉', '司命#'), ('左慈', '饕餮#'), ('周处', '猬甲#'), ('魔*孟获', '梼杌#'), ('董袭', '司命#'), ('鞠义', '合道#'), ('卑弥呼', '金蟾#'), ('南华', '司命#'), ('甄姬', '金蟾#'), ('辛宪英', '合道#'), ('朱然', '浑沌#'), ('曹彰', '刻死#'), ('陈武', '飞军#'), ('贺齐', '极武#')):
    _v = LINS.setdefault(_c, {}); _v[_i] = 1.2 * max(_v.values(), default=1.)


def horizon(stage, card=False): return (40 if card else 14) if stage <= 10 else (40 if card else 20) if stage <= 20 else (45 if card else 30) if stage <= 50 else (50 if card else 40) if stage <= 100 else 60
def late(c): return LATE.get(c, .1)
def kappa(stage): return 1.5 if stage <= 60 else 2. if stage <= 100 else 2.5      # 常用程度 1.0 的卡，早一點拿到大約省幾次


def table(d): return {int(x): v for x, v in d.items() if x != 'again'}, {int(x): v for x, v in d.get('again', {}).items()}


try: TAB, AGAIN = table(json.loads(R.data('table.json').read_text(encoding='utf-8')))      # table.py 整晚算的 {第幾關附近: {卡: 手上有這張，每遇到一次敵陣平均省幾次}}、{選卡的關卡: 還沒拿的卡被抽出來的機率}
except Exception: TAB, AGAIN = {}, {}
# 價值表是「先找最好的隊，再把那張牌拿掉」，找隊時沒想到用它的牌會算成 0。這三張 A 卡硬放進隊裡重新找（coretest.py，128 組敵陣，2027-01-02）比表上高：陳武 0.0028±0.0023、夏侯霸 0.0014±0.0011、諸葛瑾 0.0012±0.0007，照誤差打折後補上
for _c, _w in (('陈武', .0017), ('夏侯霸', .0009), ('诸葛瑾', .0009)):
    for _x, _d in TAB.items(): _d[_c] = max(_d.get(_c, 0), _w * (_x >= 75))


@functools.lru_cache(None)
def later(c, stage, H, end=400):
    """第 stage 關前就拿這張，第 stage＋H 關到第 end 關大約再省幾次重置或刷新。現在不拿，之後還可能再跳出來，所以越遠的關打越多折（乘上「到那時都沒再看到」的機率）。
    沒有 table.json 時，用第 120 關以後的常用程度粗估。"""
    if not TAB: return (1.8 if stage == 1 else kappa(stage)) * late(c)
    X = sorted(TAB); sv, out = 1., 0.
    for x in range(stage + 1, end + 1):
        if (x - 1) % 5 == 0:
            P = R.POOL[R.poolno(x - 1)]
            if R.CID[c] in P: sv *= 1 - AGAIN.get(x, min(1, (8 if x <= 100 else 5) / 40))
        if x < stage + H: continue
        i = next((i for i, y in enumerate(X) if y >= x), None)
        if i is None or i == 0: v = TAB[X[-1 if i is None else 0]].get(c, 0)
        else: a, b = X[i - 1], X[i]; q = (x - a) / (b - a); v = (1 - q) * TAB[a].get(c, 0) + q * TAB[b].get(c, 0)
        out += v * sv
    return out


FOREVER = frozenset(R.NAME[i] for i in R.POOL[4])          # 第 101 關後卡池還有的卡：S 和 5 張稀有 A（夏侯霸、王悅、袁術、鍾會、陳武）
SAFE = (.90, .97)                                          # 「戰力夠了」：拿了以後接下來 10 關平均勝率到 97% 才全算擠卡池，低於 90% 完全不算，中間按比例


def thin(s):
    """第 s 關前，後段卡池少一張自己用不到的卡，之後總共大約再省幾次（和 later 同單位）。拿過的卡不會再跳出來，池子小了，真正要的那十幾張會早一點出現。用 thintest.py pc 量的。"""
    X = ((1, .76), (46, .73), (101, .63), (201, .26), (301, .12), (396, 0.))
    for (a, p), (b, q) in zip(X, X[1:]):
        if s <= b: return p + (q - p) * max(0, s - a) / (b - a)
    return 0.


def squeeze(q, s, win):
    """擠卡池（使用者 2026-12-28 的想法）：戰力夠了，就多拿後段卡池也有的卡。q＝要拿的卡；win＝拿了以後接下來 10 關的平均勝率。"""
    return thin(s) * sum(c in FOREVER for c in q) * min(1., max(0., (win - SAFE[0]) / (SAFE[1] - SAFE[0])))


def keys(n=14):
    """第 120 關以後最有幫助的卡：[[卡, 說明]]。有整晚算的表就看表，表上沒量過的（第 301 關後才進卡池的四張）和沒有表時看常用程度。"""
    X = [x for x in TAB if 120 <= x <= 320]; v = {c: sum(TAB[x].get(c, 0) for x in X) / max(1, len(X)) for c in R.CID}; m = max(v.values(), default=0) or 1.
    s = {c: v[c] / m if v[c] else .5 * late(c) if X else late(c) for c in R.CID}
    return [[c, '手上有它，每遇到一次敵陣平均省 %.2f 次重置或刷新' % v[c] if v[c] else '在後段好隊裡的常用程度 %.0f%%' % (100 * late(c))] for c in sorted(s, key=lambda c: -s[c])[:n]]


def slim(pts, least=.25):
    """同一組敵陣有好幾個代表關數時，份量很小的（例如這一段只剩兩三關）併進旁邊那個：問的是同一件事，少打一些。"""
    out = dict(pts); by = collections.defaultdict(list)
    for p in sorted(pts): by[p[0]].append(p)
    for L in by.values():
        m = max(pts[p] for p in L)
        for k, p in enumerate(L):
            if pts[p] < least * m: q = L[k + 1] if k + 1 < len(L) else L[k - 1]; out[q] = out.get(q, 0) + out.pop(p)
    return out


SAME = '反击5 麒麟!|连击5 明王!|刃甲5 猬甲#|重生5 司命#|重伤5 刻死#|净化5 洁净!|刚烈4 刚烈5|豪气 信仰*'      # 效果是同一種、只是設定檔的說明寫法不同的，手動補


def finer():
    """{銘文: 它的升級版}：設定檔的說明除了數字以外一模一樣、沒有一個數字變小、階級更高。血咒連自己扣的血也變多，不算。"""
    num = re.compile(r'\d+(?:\.\d+)?'); G = collections.defaultdict(list); U = collections.defaultdict(set)
    for i, d in N.INS.items(): G[num.sub('', d['tt'])].append((d['tier'], [float(x) for x in num.findall(d['tt'])], i))
    for L in G.values():
        for a, x, i in L: U[i] |= {k for b, y, k in L if b > a and x != y and all(q >= p for p, q in zip(x, y)) and not i.startswith('血咒')}
    for q in SAME.split('|'): i, k = q.split(' '); U[i].add(k)
    for _ in range(4): [U[i].update(*(U[k] for k in list(U[i]) if k in U)) for i in list(U)]      # 升級版的升級版也算
    return {i: frozenset(v) for i, v in U.items() if v}


FINER = finer()
def better(new, old): return new in FINER.get(old, ())       # new 是 old 的升級版：效果同一種、數字更高


def late_ins(c, i):
    """這張卡配這個銘文在第 120 關以後好隊裡的比重（0～1）。升級版至少和原本的一樣高。"""
    v = LINS.get(c) or {}; return late(c) * max((w for k, w in v.items() if k == i or better(i, k)), default=0) / max(1e-9, max(v.values())) if v else 0.


def late_gain(k, own, stage): return .5 * (late_ins(k[1], k[0]) - late_ins(k[1], own[k[1]])) * (stage > 20)      # k＝(銘文, 卡)。裝了之後在後段（第 120 關後）多有用


def ready(K, own, pts, secs, j=None, need=.97, par=3):
    """讓隊庫跟上目前持牌：換過銘文的重打、跟別的敵陣借、還是弱的現場找 secs 秒。"""
    try:
        K.sync(own, pts); K.lend(own, pts, need=need); end = time.time() + secs
        while time.time() < end and not (j and j.over()):
            b = K.base(pts, own); W = sorted(((w * max(0, use(b[p][0]) - .03) / (1 + K.eff[p] / 8), p) for p, w in pts.items() if b[p][0] < need), reverse=True)[:par]
            if not W or W[0][0] < .01: break                # 背景已經替這幾組找過很久，再找幾秒幾乎不會變好，不讓人等
            C, S = K.usage(own, pts); t = max(2.5, min(6, end - time.time()))
            with job.pool(par) as ex: list(ex.map(lambda a: K.grow(own, a[1][1], t, C, S, tag='kr%d' % a[0]), enumerate(W)))
            K.lend(own, [p for p in pts if b[p][0] < .8], need=need)      # 剛找到的好隊馬上借給還弱的（一開始隊庫是空的，這樣補得快）
            if j: j.best = '%d 組敵陣平均勝率 %.1f%%' % (len({p[0] for p in pts}), 100 * avg(K, pts, own))
    except job.Halt: pass


def avg(K, pts, own, **k): b = K.base(pts, own, **k); return sum(w * b[p][0] for p, w in pts.items()) / sum(pts.values())


def helped(pts, a, b, k=4):
    """哪幾組敵陣差最多：[[敵陣, 關數, 原本, 之後]]（同一敵陣取差最多的那個關數）。"""
    m = {}
    for p in pts:
        d = (use(a[p][0]) - use(b[p][0])) * pts[p]
        if abs(d) > .004 and abs(a[p][0] - b[p][0]) >= .01 and abs(d) > abs(m.get(p[0], (0,))[0]): m[p[0]] = (d, p[1], round(a[p][0], 3), round(b[p][0], 3))
    return [[l, *v[1:]] for l, v in sorted(m.items(), key=lambda x: -x[1][0])[:k] if v[0] > 0], [[l, *v[1:]] for l, v in sorted(m.items(), key=lambda x: x[1][0])[:2] if v[0] < 0]


def say_foes(h): return '、'.join('%s %.0f→%.0f%%' % (N.foe(l), 100 * a, 100 * b) for l, _, a, b in h)


# ---------------------------------------------------------------- 銘文 5 選 1
INS_STEPS = [('整理現有的好隊', 5), ('五個銘文裝到每張卡上試打', 14), ('前幾名用更多場比', 7), ('最後複驗', 5)]


INS_RUN = dict(rough=12, again=(24, 60), top=9, more=(60, 4), last=(200, 0))      # 選銘文各輪打幾場。rough＝全部組合，每隊幾場；again＝(再打幾場, 只給前幾個組合)；top＝之後留幾個組合；more、last＝(每隊場數, 之後留幾個組合)。2026-12-28 用「真正勝率已知」的假資料試出來的：場數比原本少一半多，挑得還準一點
SCAN_RUN = dict(rounds=((8, .004, 4), (16, .008, 2), (36, .012, 2)), fair=(160, 320), far=(60, 100))      # 背景把全部銘文試一遍，一輪一輪淘汰。rounds＝(每隊再打幾場, 至少要省多少次才留, 每個銘文最多留幾種裝法)；fair＝最後用全新的亂數打幾場來算分數，(每隊幾場, 分數離門檻不到 CLOSE 的再多打幾場)；far＝還留著的在其他敵陣要打的場數（挑選, 算分數）
WEAK, MOST, MOST1 = .985, .9, .96                                  # 背景試銘文時，粗打只打最值得的敵陣：勝率不到 98.5%，而且從可省最多的算起、加起來佔九成就好（MOST1＝使用者在等的那種計算，佔 96%）。第 89 關的牌：65 個評估點裡 11 個就佔九成。其他的最後複驗才打，看會不會變差
SKIP = .02                                                  # 第 51 關起，五個銘文最好的也省不到這麼多次時，建議不選（遊戲可以放棄）。實測紀錄裡第 51～400 關約四分之一是這種，整輪加起來只差約 0.2 次
OVER = .03                                                  # 會蓋掉原本銘文的，要多省這麼多次才值得：差距小的時候分不出是真的有用還是剛好運氣好，蓋掉了又拿不回來
LIFT, USED = SKIP, .005                                     # 同效果的升級版、統率放得下：眼前不可能變差，量到負的是誤差、當 0；至少算 LIFT 次（剛好過「不用選」的門檻），也不扣 OVER（使用者 2027-01-01：悟法! 對多重5 完全是上位，沒有理由不裝）。只是保底，不會搶走更有用的銘文；同一個銘文要裝給誰時，升級多加 LIFT，不要給了還沒上場的卡。USED＝這張卡在接下來的好隊裡至少要出現這麼多，沒上場的卡升級了也沒用
CLOSE = .1                                                  # 分數離「要不要列」的門檻這麼近時，再多打一輪才決定
SYNC = (.05, .12, .13, .19, .49, .58, .72, .71)             # 只改第 1～8 格的銘文、用同一批亂數時，新舊兩隊的輸贏有多同步（2027-01-01 用第 89 關的牌 12,959 隊量的）。改前面的格子後面整場都不一樣，直接相減反而多一倍雜訊，所以照這個比例打折再減
CALM = .12                                                  # 接下來這段總共只會用掉不到這麼多次重置或刷新時，怎麼選眼前都差不到這個數，粗打一輪就回答，不讓人多等


def blocked(own, stage, deployed=()):
    """哪些組合不能裝：原本就是這個、和原本的技能衝突、上一場出戰的卡裝了會超過統率（遊戲不給裝）。"""
    room = R.cap(max(1, stage - 1)) - sum(know.cost((c, own[c])) for c in deployed if c in own)
    return lambda i, c: own[c] == i or R.IID[i] in B.C[R.CID[c]] or (c in deployed and know.cost((c, i)) - know.cost((c, own[c])) > room)


def lifts(K, own, stage, combos):
    """combos 裡是升級版、而且裝了沒有壞處的：{(銘文, 卡): 這張卡在接下來的好隊裡出現的比例}。要多付統率的，這張卡上場的好隊全都還放得下才算；放不下的照一般算法比。"""
    L = [(i, c) for i, c in combos if own.get(c) and better(i, own[c])]
    if not L: return {}
    pts = slim(know.points(stage, horizon(stage))); C = K.usage(own, pts)[0]; out = {}; T = [(p, {c for c, _ in r[1]}, sum(map(know.cost, r[1]))) for p in pts for r in K.top(p, own, 1)]
    for i, c in L:
        d = know.cost((c, i)) - know.cost((c, own[c]))
        if C[c] >= USED and not (d > 0 and any(c in t and k + d > R.cap(p[1]) for p, t, k in T)): out[(i, c)] = round(C[c], 3)
    return out


def pick_ins(j, K, own, opts, stage, deployed=(), scan=None):
    """own＝{卡: 銘文}；deployed＝上一場出戰的卡（裝了會超過統率的，遊戲不給裝）。
    scan＝背景用：dict(only＝只試這些 (銘文, 卡)、None 是全部；stop＝該不該停的函式)。這時不整理隊庫，回傳 {(銘文, 卡): 少用幾次}，只有看得出好處的；中途停掉回傳 None。"""
    pts = slim(know.points(stage, horizon(stage))); ban, tag = blocked(own, stage, deployed), 'bi' if scan else 'pi'; by = lambda v: lambda k: (-round(v(k), 3), bool(own[k[1]]))      # by＝分數一樣時，先裝在還沒有銘文的卡上，不要白白蓋掉原本的
    if not scan: j.step(0); ready(K, own, pts, 0 if stage <= 3 else 6, j)
    base = K.base(pts, own); total = K.spend(pts, base); combos = [(i, c) for i in opts for c in own if not ban(i, c) and (not scan or scan['only'] is None or (i, c) in scan['only'])]; near, some, sofar = {}, sorted((p for p in pts if base[p][0] < WEAK), key=lambda p: -pts[p] * use(base[p][0])), 0.
    for p in some:                                          # near＝粗打時要打的敵陣
        if sofar >= (MOST if scan else MOST1) * sum(pts[q] * use(base[q][0]) for q in some): break
        near[p] = pts[p]; sofar += pts[p] * use(base[p][0])
    late = lambda k: late_gain(k, own, stage)
    if scan and not near: return {k: round(late(k), 3) for k in combos if late(k) >= SKIP / 2}      # 眼前怎麼打都穩：只看後段用不用得到
    if scan and not combos: return {}
    near = near or dict(pts)
    if not combos: return dict(rows=[dict(ins=i, to=None, gain=0, why='沒有卡可以裝') for i in opts], skip=True, avg=round(avg(K, pts, own), 4), span=[stage, stage + horizon(stage) - 1])      # 牌很少時會發生：全部都上場，裝了會超過統率

    def variants(keep, cov):
        """把組合套進各評估點的隊：[(評估點, 隊, 兵法, 組合)]；超過統率就拿掉一張（最後那張、或最便宜的那張）。"""
        X = []
        for p, D in cov.items():
            for (t, sid), cs in D.items():
                h = K.T[p].get((t, sid))
                if not (h and h[1]): continue
                lib.setdefault((p, t, sid), (h[0], h[1]))
                for i, c in keep:
                    if c not in cs: continue
                    u = tuple((a, i if a == c else b) for a, b in t)
                    L = [u] if sum(map(know.cost, u)) <= R.cap(p[1]) else [K.fit(v, p[1]) for q in {len(u) - 1, min(range(len(u)), key=lambda q: (u[q][0] == c, know.cost(u[q])))} for v in (u[:q] + u[q + 1:],) if any(a == c for a, _ in v)]
                    for v in L: x = (p, v, sid, (i, c)); X.append(x); orig[x] = (p, t, sid)
        return X

    def alive(X, seen, wo, most):
        """只留還可能派上用場的新隊：同一個組合在同一個評估點最好的幾隊，而且追得上「不用這張卡」時最好的那隊（差距在兩倍誤差以內）。seen＝{(評估點, 隊, 兵法): (勝率, 場數)}。"""
        by = collections.defaultdict(list)
        for x in X:
            if x[:3] in seen or x[0] not in near: by[(x[0], x[3])].append((*seen.get(x[:3], (1., 1)), x))      # 很穩的敵陣粗打時沒打過，複驗時一定要打
        return [x for (p, (i, c)), L in by.items() for a, n, x in sorted(L, key=lambda y: -y[0])[:most] if a + 2 * (max(.02, a * (1 - a)) / n) ** .5 >= wo(p, c)]

    def refs(keep, n):
        """要跟新隊比的舊隊：每個評估點最好的一隊，和這張卡改裝以後（不能再用原本的銘文）剩下最好的一隊。已經打過這麼多場的不再打：它的誤差不會比新隊大，再打只是讓人多等。"""
        C = {c for _, c in keep}; X = []
        for p in pts: b = K.best(p, own); X += [(p, r) for r in (b, *(K.best(p, own, without=c) for c in C & {c for c, _ in b[1]}))]
        return list(dict.fromkeys((p, r[1], r[2]) for p, r in X if r[1] and r[3] < n))

    def score(keep):
        """每個組合：裝上去之後，全部評估點剩下要用的次數（別的隊沒這張卡的照舊，原本的銘文會被蓋掉）。"""
        out = {}
        for i, c in keep:
            b = K.base(pts, {**own, c: i}); out[(i, c)] = (total - K.spend(pts, b) + late((i, c)), b)
        return out

    def hit(T, n, sd, keep=False):
        """上手機打。背景要分小批（每批約三秒），使用者一按計算才不會等它；換了牌就停。"""
        if not scan: return K.rate(T, n, sd, tag, keep=keep)
        sd = K.turn() if sd is None else sd; m = max(60, 12000 // n); out = []
        for a in range(0, len(T), m):
            if scan['stop'](): raise job.Halt
            out += K.rate(T[a:a + m], n, sd, tag, keep=keep)
        return out
    G = {}; keep = []; orig = {}; lib = {(p, *r[1:3]): (r[0] * r[3], r[3]) for p, r in base.items() if r[1]}      # orig＝{新隊: 它是從哪一隊改來的}；lib＝用到的舊隊在隊庫裡的 (勝場, 場數)，先抄一份：背景試到一半，隊庫可能被使用者按的計算改掉
    try:
        j.step(1); cov = {p: K.cover(p, own) for p in near}; X = variants(combos, cov); A, rough, wo, first = {}, {}, {}, lambda i: next((k for k in o1 if k[0] == i), None)      # first＝這個銘文目前最好的裝法；A＝{(評估點, 隊, 兵法): [勝場, 剩牌差總和, 場數]}，只給這一次用

        got = collections.defaultdict(dict)                 # got[組合][評估點]＝(大約的勝率, 新隊)

        def others(P):
            """不用這張卡（或它換了銘文、原本的隊不能再用）時，最好能到多少、是哪一隊。"""
            for p in P:
                L = K.top(p, own, 999)
                for c in own: r = next((r for r in L if all(c != x for x, _ in r[1])), None); wo[(p, c)] = (r[0], (p, r[1], r[2])) if r else (0, None); r and lib.setdefault((p, r[1], r[2]), (r[0] * r[3], r[3]))

        def after(k, p):
            """裝了之後在評估點 p 用哪一隊：(大約的勝率, 新隊)；新隊是 None＝用沒有這張卡的那隊。"""
            v = got[k].get(p, (0, None)); return v if v[0] > wo[(p, k[1])][0] else (wo[(p, k[1])][0], None)
        others(near)

        def trial(ks, X, n, sd):
            """新隊 X 和它們原本的隊用同一批亂數各打 n 場（和前一輪的加起來），重算 ks 裡每個組合大約能省幾次。回傳 {(評估點, 隊, 兵法): (大約的勝率, 場數)}。
            新隊的勝率＝新隊打出來的 − 同步程度 ×（原本那隊這幾場比平常多贏多少）：同一批亂數，舊隊剛好運氣好時新隊通常也是。以前拿這幾場裡最好的那隊當基準，會剛好挑到運氣好的，把真正有用的刷掉（2027-01-01 拿實戰的牌比過）。"""
            T = list(dict.fromkeys([orig[x] for x in X] + [x[:3] for x in X]))
            for t, (a, g) in zip(T, hit(T, n, sd)): v = A.setdefault(t, [0, 0, 0]); v[0] += a * n; v[1] += g * n; v[2] += n
            tie = lambda t: .02 * math.tanh(A[t][1] / A[t][2] / 3); new, out = {}, {}
            for x in X:
                o, q = orig[x], x[:3]; r = pooled(o); b = sync(x); e = min(1., max(0., know.shrink(A[q][0] / A[q][2] - b * (A[o][0] / A[o][2] - r) + tie(q) - tie(o), r, A[q][2] * 1.3 / (1 - b * b)))); y = (x[3], q[0])
                if e > new.get(y, (-1,))[0]: new[y] = (e, x)
                out[q] = (max(e, out.get(q, (0,))[0]), A[q][2])
            for (k, p), v in new.items(): got[k][p] = v
            for k in ks: rough[k] = sum(w * (use(base[p][0]) - use(after(k, p)[0])) for p, w in near.items()) + late(k)
            return out

        def pooled(o): v = lib[o]; a = A.get(o, (0, 0, 0)); return (v[0] + a[0]) / (v[1] + a[2])      # 手上這一隊的勝率：隊庫裡的加上這次打的

        def sync(x): return SYNC[min(next((q for q, (a, b) in enumerate(zip(orig[x][1], x[1])) if a != b), 7), 7)]

        def fair(ks, P, runs):
            """最後打分數：每個組合在這些評估點一共能省幾次。每個評估點用哪一隊前面幾輪已經決定了，這裡換全新的亂數，只打決定好的那隊和它原本的隊；離門檻太近的再打一輪。
            拿挑選時的場次來打分數，會剛好挑到運氣好的：2027-01-01 拿實戰的牌查過，清單後段有一半是這樣混進來的，尤其是會蓋掉好銘文的，裝了其實會變差。"""
            D = {(k, p): after(k, p)[1] for k in ks for p in P if p in near or p in got[k] or own[k[1]]}; Z = []; g = {}

            def now(x, p, c):
                if not x: return pooled(wo[(p, c)][1]) if wo[(p, c)][1] else 0.
                L = [(n, z) for n, z in Z if x[:3] in z]; m = sum(n for n, _ in L); o = orig[x]; return min(1., max(0., sum(n * (z[x[:3]] - sync(x) * z[o]) for n, z in L) / m + sync(x) * pooled(o)))
            for n in runs:
                X = [x for (k, _), x in D.items() if x and k in ks]; T = list(dict.fromkeys([orig[x] for x in X] + [x[:3] for x in X])); z = {t: a for t, (a, _) in zip(T, hit(T, n, 65 + len(Z)))}; Z.append((n, z))
                for t in {orig[x] for x in X}: v = A.setdefault(t, [0, 0, 0]); v[0] += z[t] * n; v[2] += n
                was = {p: pooled((p, *base[p][1:3])) if base[p][1] else 0. for p in P}; g.update({k: sum(pts[p] * (use(was[p]) - use(now(x, p, k[1]))) for (q, p), x in D.items() if q == k) for k in ks}); ks = [k for k in ks if abs(g[k] + late(k) - SKIP - OVER * bool(own[k[1]])) < CLOSE]
                if not ks: break
            return g
        top = lambda p, c: wo[(p, c)][0] - .02
        if scan:                                            # 都不記進隊庫：裝的是還沒有的銘文，記進去會把現在能用的隊擠掉
            keep, seen, far = combos, {}, [p for p in pts if p not in near]
            for r, (n, least, most) in enumerate(SCAN_RUN['rounds']):
                X = [x for x in X if x[3] in keep]; seen.update(trial(keep, alive(X, seen, top, 3) if r else X, n, 60 + r)); cnt = collections.Counter(); some = {k: rough[k] for k in keep}; keep = [k for k in sorted(keep, key=by(rough.get)) if rough[k] >= least and not cnt.update([k[0]]) and cnt[k[0]] <= most]
                if not keep: return {}
            g = {k: v + late(k) for k, v in fair(keep, near, SCAN_RUN['fair']).items()}; W = [x for x in variants([k for k in keep if g[k] >= SKIP / 2], {p: {base[p][1:3]: {c for c, _ in base[p][1]}} for p in far}) if own[x[3][1]] or len(x[1]) < len(orig[x][1])]
            if W: others(far); a, b = SCAN_RUN['far']; trial([], W, a, 64); g.update({k: g[k] + v for k, v in fair(list({x[3] for x in W}), far, (b,)).items()})      # 其他敵陣（很穩的）：會蓋掉原本的銘文、或裝了超過統率要少帶一張的，要看會不會變差
            top1 = {i: max(v for k, v in g.items() if k[0] == i) for i, _ in g}; g.update({k: min(v, top1[k[0]]) for k, v in some.items() if k not in g and k[0] in top1})      # 同一個銘文的其他裝法沒有重新打分數，不會高過第一名
            return {k: round(v, 3) for k, v in g.items() if v >= SKIP / 2}
        with j.last(): seen = trial(combos, X, INS_RUN['rough'], 61)      # 這一輪一定打完，太早按「不等了」也有東西可看
        o1 = sorted(rough, key=by(rough.get)); G = {k: (rough[k], None) for k in o1}; j.best = '目前領先：%s' % N.ci(o1[0][1], o1[0][0])
        if total >= CALM:
            j.step(2); n, k = INS_RUN['again']; g = {*o1[:k], *filter(None, map(first, opts))}; low = min(rough[k] for k in g); seen.update(trial(g, alive([x for x in X if x[3] in g], seen, top, 3), n, 62))      # 第一輪場數少，最好的常常排不進前幾名：前幾十個組合再打一輪才篩
            rough.update({k: min(rough[k], low) for k in o1 if k not in g}); o1 = sorted(rough, key=by(rough.get)); G = {k: (rough[k], None) for k in o1}; keep = list(dict.fromkeys([*o1[:INS_RUN['top']], *filter(None, map(first, opts))]))
            cov = {p: K.cover(p, own) for p in pts}; others(p for p in pts if p not in near)
            for st, (n, k) in ((2, INS_RUN['more']), (3, INS_RUN['last'])):
                if st == 3: j.step(3)
                X = alive(variants(keep, cov), seen, top, 2); hit(refs(keep, n) + [x[:3] for x in X], n, None, True); seen = {(p, *q): (v[0] / v[1], v[1]) for p in pts for q, v in K.T[p].items() if v[1]}; top = functools.lru_cache(None)(lambda p, c: K.best(p, own, without=c)[0]); base = K.base(pts, own); total = K.spend(pts, base); g = score(keep); G.update(g); keep = sorted(keep, key=by(lambda x: g[x][0])); j.best = '目前領先：%s' % N.ci(keep[0][1], keep[0][0])
                if k: keep = list(dict.fromkeys([*keep[:k], *filter(None, (next((x for x in keep if x[0] == i), None) for i in opts))]))
    except job.Halt:
        if scan: return None
        if not G: raise
    rows = []; lift = lifts(K, own, stage, combos); val = lambda k: max(LIFT, max(0., (G[k][0] - late(k)) * sure(k)) + late(k)) if k in lift else G[k][0]; sure = lambda k: bool(G[k][1] or not keep)      # sure＝有複驗過的排前面；沒複驗的只是第一輪粗打的數字
    for i in opts:
        q = sorted((k for k in G if k[0] == i), key=lambda k: (k not in lift and not sure(k), -round(val(k) + LIFT * (k in lift), 3), -lift.get(k, 0), bool(own[k[1]])))
        if not q: rows.append(dict(ins=i, to=None, gain=0, why='持有的卡都不能裝')); continue
        c = q[0][1]; v, b = G[q[0]]; up, dn = helped(pts, base, b) if b else ([], []); rows.append(dict(ins=i, to=c, old=own[c], gain=round(val(q[0]), 3), up=up, down=dn, late=round(late_ins(c, i), 2), alt=[[k[1], round(val(k), 3)] for k in q[1:3]], sure=q[0] in lift or sure(q[0]), **({'lift': round(v, 3)} if q[0] in lift else {})))      # lift＝這是升級版，值是模擬量到的次數（可能是 0 或誤差）
    worth = lambda r: r['gain'] - OVER * bool(r.get('old') and stage > 50 and 'lift' not in r); rows.sort(key=lambda r: (not r.get('sure'), -worth(r), not r['to'], bool(r.get('old')))); r = rows[0]; m = avg(K, pts, own); idle = r['gain'] < .005; skip = not r['to'] or (worth(r) < SKIP if stage > 50 else idle and bool(r['old']))      # 前 50 關只看得到接下來 14～30 關，現在看不出差別的後面常常會用到（2026-12-28 這輪第 2～50 關選的 40 個，26 個後來有上場），所以還有空的卡就照樣裝
    if skip and r['to']:
        r['why'] = ('這%s個對接下來 %d 關都沒有幫助' % ('一兩三四五'[min(len(opts), 5) - 1], horizon(stage)) if idle else '最好的也只能讓接下來 %d 關少用 %.2f 次重置或刷新' % (horizon(stage), max(0, r['gain'])) + ('' if r['old'] else '，等於沒差')) + ('，還會蓋掉%s的%s%s' % (N.c(r['to']), N.i(r['old']), '' if idle else '，不值得') if r['old'] else '')
    elif 'lift' in r:
        d = know.cost((r['to'], r['ins'])) - know.cost((r['to'], r['old'])); e = '%s的%s升級成%s：效果一樣、數字更高，' % (N.c(r['to']), N.i(r['old']), N.i(r['ins'])) + ('統率要多 %d 點，常用的隊都還放得下' % d if d else '統率不變') + '，裝了沒有壞處'
        r['why'] = e + ('；接下來 %d 關平均少用 %.2f 次重置或刷新' % (horizon(stage), r['lift']) + ('，最有幫助的是 ' + say_foes(r['up']) if r.get('up') else '') if r['lift'] >= SKIP else '；眼前看不出差別')
    elif r['to'] and idle:
        r['why'] = '接下來 %d 關打得很穩，現在看不出差別；%s還沒有銘文，先裝上去，後面可能會用到。想省事也可以不選' % (horizon(stage), N.c(r['to']))
    elif r['to']:
        e = '裝在%s' % N.c(r['to']) + ('（蓋掉%s）' % N.i(r['old']) if r['old'] else '') + '，接下來 %d 關平均少用 %.2f 次重置或刷新' % (horizon(stage), max(0, r['gain']))
        r['why'] = e + ('；最有幫助的是 ' + say_foes(r['up']) if r.get('up') else '；現在各隊勝率都很高，差別很小' if m >= .95 else '；對眼前的敵陣幫不上什麼忙') + ('；後段也常這樣配' if r['late'] > .3 else '')
    return dict(rows=rows, skip=skip, avg=round(m, 4), span=[stage, stage + horizon(stage) - 1])


# ---------------------------------------------------------------- 選卡：8 選 2、5 選 1
CARD_STEPS = [('整理現有的好隊', 10), ('每張候選放進各敵陣的好隊試打', 14), ('對還不夠穩的敵陣，找兩張一起用的隊', 15), ('最後複驗', 7)]

CARD_RUN = dict(put=((36, 1), (120, 0)), pair=(6, 8, 5), last=400)      # 選卡各步打多少。put＝候選放進好隊時，粗打之後每輪 (每隊場數, 每張卡留幾隊)；pair＝(替最弱的幾組敵陣找隊, 總共大約幾秒, 每組最多幾秒)；last＝前 4 名最後每隊幾場。2026-12-28 手機實測：前面試打完的第一名，再找 50 秒答案也幾乎不變


def pick_cards(j, K, own, opts, stage, n):
    """soon、sure＝接下來 10 關的敵陣和平均勝率，用來判斷戰力夠不夠；mixed＝候選裡有後面不會再出現的卡（全是後段卡池也有的卡時，擠卡池每個選法都一樣，不用算）。"""
    H = horizon(stage, True); pts = know.points(stage, H); soon = know.points(stage, 10); sure = lambda b: sum(w * b[p][0] for p, w in soon.items()) / sum(soon.values()); mixed = any(c not in FOREVER for c in opts); j.step(0); ready(K, own, pts, 8, j); base = K.base(pts, own); sets = list(itertools.combinations(opts, n)); V = {}

    def score():
        b0 = K.base(pts, own); t0 = K.spend(pts, b0); one = {c: K.base(pts, own, new=(c,)) for c in opts}
        for q in sets:
            b = K.base(pts, own, new=q) if n > 1 else one[q[0]]; V[q] = (t0 - K.spend(pts, b), sum(later(c, stage, H) for c in q), b, squeeze(q, stage, sure(b)) if mixed else 0.)
        return b0
    full = lambda q: V[q][0] + V[q][1] + V[q][3]; rank = lambda: sorted(V, key=lambda q: -full(q))
    try:
        j.step(1); L = sorted((p for p in pts if base[p][0] < .985), key=lambda p: -pts[p] * use(base[p][0])); g = [L[i::4] for i in range(4) if L[i::4]]
        for r in range(0, max(1, len(L)), 12):              # 一次 12 個評估點，中途停也有東西可看
            if not L[r:r + 12]: break
            K.insert(own, L[r:r + 12], opts, 'pc', more=CARD_RUN['put']); score(); j.best = '目前領先：%s' % '、'.join(map(N.c, rank()[0]))
        base = score(); calm = K.spend(pts, base) < CALM; W = [] if calm else [p for p in L if K.best(p, own, new=opts)[0] < .97][:CARD_RUN['pair'][0]]
        if not calm: j.step(2)
        if W and not j.over():
            C, S = K.usage(own, pts); z = max(C.values(), default=1); C.update({c: .5 * z for c in opts}); _, secs, hi = CARD_RUN['pair']; t = max(3, min(hi, secs / math.ceil(len(W) / 3)))
            with job.pool(3) as ex: list(ex.map(lambda a: K.grow(own, a[1], t, C, S, tag='pc%d' % (a[0] % 3), new=opts, maxnew=n), enumerate(W)))
        base = score(); X = []
        if not calm: j.step(3)
        for q in rank()[:4] if not calm else ():
            for p in L: X += [(p, r[1], r[2]) for r in K.top(p, own, 2, new=q)]
        if X: K.rate(list(dict.fromkeys(X)), CARD_RUN['last'], None, 'pc')
    except job.Halt: pass
    base = score(); r = rank(); rows = []
    for q in r[:6]: up, _ = helped(pts, base, V[q][2]); rows.append(dict(cards=list(q), gain=round(full(q), 3), near=round(V[q][0], 3), late=round(V[q][1], 3), pool=round(V[q][3], 3), sure=round(sure(V[q][2]), 4), up=up))
    plain = max(V, key=lambda q: V[q][0] + V[q][1]); rows[0]['plain'] = list(plain)      # 不算擠卡池的話會拿誰
    solo = sorted(((round(K.spend(pts, base) - K.spend(pts, K.base(pts, own, new=(c,))), 3), round(later(c, stage, H), 2), c) for c in opts), key=lambda x: -(x[0] + x[1])); b = rows[0]; m = avg(K, pts, own)
    b['why'] = '接下來 %d 關平均少用 %.2f 次重置或刷新' % (H, b['near']) + ('；最有幫助的是 ' + say_foes(b['up']) if b['up'] else '；眼前各隊勝率都很高，主要看後段' if m >= .95 else '；對眼前的敵陣都幫不上什麼忙，主要看後段') + (('；第 %d 關以後大約再省：' % (stage + H) + '、'.join('%s %.1f 次' % (N.c(c), later(c, stage, H)) for c in b['cards'])) * (b['late'] >= .05) if TAB else '；後段常用程度：' + '、'.join('%s %.0f%%' % (N.c(c), 100 * late(c)) for c in b['cards']))
    if mixed:
        g, k = b['sure'], sum(c in FOREVER for c in b['cards'])
        b['why'] += '。接下來 10 關平均 %.1f%%，' % (100 * g) + ('還不穩，先顧過關，不擠卡池' if g <= SAFE[0] else ('戰力夠了' if g >= SAFE[1] else '戰力差不多了') + ('，順便擠卡池：%s後面卡池也有，先拿走，要等的卡會早一點出現，大約再省 %.1f 次' % ('兩張' if k == 2 else '有一張' if n > 1 else '這張', b['pool']) if k else '，但這裡直接拿有用的比擠卡池划算'))
        if set(plain) != set(b['cards']): b['why'] += '（不算擠卡池的話會拿 %s）' % '、'.join(map(N.c, plain))
    return dict(rows=rows, solo=[dict(card=c, near=a, late=l) for a, l, c in solo], avg=round(m, 4), span=[stage, stage + H - 1])


# ---------------------------------------------------------------- 這關打誰
FOE_STEPS = [('手上的好隊逐一試打', 4), ('針對這一隊繼續找', 25), ('前幾名複驗', 6), ('看看為什麼這樣排', 4)]


def diff(t, prev):
    """和上一關的隊比，要動哪幾格：[[格, 'new'|'move'|'same', 上一關在第幾格]]。"""
    old = {c: i for i, (c, _) in enumerate(prev or ())}; return [[i + 1, 'new' if c not in old else 'same' if old[c] == i else 'move', old.get(c, -1) + 1] for i, (c, _) in enumerate(t)]


def moves(t, prev): return sum({'new': 1, 'move': .6, 'same': 0}[k] for _, k, _ in diff(t, prev)) + max(0, len(prev or ()) - len(t)) * .5


def lineup(j, K, own, stage, lid, prev=None, more=0, why=True):
    """more＝使用者按「再找久一點」時多找幾秒。prev＝上一關的隊（勝率差不多時挑改動少的）。"""
    p = (lid, stage); j.step(0); A = {}; res = None

    def show(r): j.best = '目前最好 %.1f%%：%s' % (100 * r[0], '、'.join(N.c(c) for c, _ in r[1])) if r and r[1] else ''
    try:
        for q in sorted(K.T, key=lambda q: (R.base(q[0]) != R.base(lid), abs(q[1] - stage))):
            if R.base(q[0]) == R.base(lid) or abs(q[1] - stage) <= 30:
                for r in K.top(q, own, 12 if R.base(q[0]) == R.base(lid) else 2): A.setdefault((K.fit(r[1], stage), r[2]), 0)
        X = [(p, t, s) for t, s in list(A)[:90] if t]
        if X: z = K.rate(X, 40, 71, 'fo', keep=False); X = [x for x, _ in sorted(zip(X, z), key=lambda y: -(y[1][0] + .02 * math.tanh(y[1][1] / 3)))[:14]]; K.rate(X, 250, None, 'fo')
        b = K.best(p, own); show(b); w = b[0]; secs = (more or (0 if w >= .99 else 6 if w >= .97 else 14 if w >= .93 else 25 if w >= .85 else 45)); j.step(1, max(1, secs))
        if secs:
            C, S = K.usage(own, know.points(stage, 20)); end = time.time() + secs
            while not j.over(end - 1) and K.best(p, own)[0] < .992:
                t = max(3, min(9, end - time.time()))
                with job.pool(3) as ex: list(ex.map(lambda k: K.grow(own, p, t, C, S, tag='fg%d' % k, seeds=[] if k == 2 else [x[1:] for x in X]), range(3)))
                show(K.best(p, own))
    except job.Halt: pass
    with j.last():
        j.step(2); T = K.top(p, own, 6)
        if not T:
            K.grow(own, p, 6, tag='fg'); T = K.top(p, own, 6)
        K.rate([(p, r[1], r[2]) for r in T], 700, None, 'fo'); T = K.top(p, own, 8); w = T[0][0]; T = [r for r in T if r[3] >= 600] or T[:1]
        gap = 1 if stage < 20 else 2 if stage < 200 else 3       # 下一關前要裝銘文時，滿統率的隊裝不上去：勝率差不多就挑有留位子的
        best = min((r for r in T if r[0] >= T[0][0] - .006), key=lambda r: moves(r[1], prev) + .9 * (stage % 5 != 0 and R.cap(stage) - sum(map(know.cost, r[1])) < gap)); show(best); note = ''
        if why and not j.want:
            j.step(3)
            try: note = reason(best[1], best[2], stage, lid)
            except (job.Halt, SystemExit): pass
    team = lambda r: dict(team=[list(x) for x in r[1]], sid=r[2], p=round(r[0], 4), n=r[3], cost=sum(map(know.cost, r[1])), diff=diff(r[1], prev))
    return dict(stage=stage, lid=R.base(lid), best=team(best), alt=[team(r) for r in T if r is not best][:3], why=note, cap=R.cap(stage), foe=R.enemy_level(stage), me=R.my_level(stage))


def reason(team, sid, stage, lid):
    """一句話的理由（why.ablate：拿掉哪張掉最多、哪個銘文最有用、兵法換掉差多少），繁體。"""
    import why
    T = stage; p, A, S, _ = why.ablate(list(team), sid, T, lid, 120, 'why')
    if p - min(a for a, _ in A.values()) < .06: T = stage + 30; p, A, S, _ = why.ablate(list(team), sid, T, lid, 120, 'why')
    x = sorted(A.items(), key=lambda z: z[1][0])[:3]; y = sorted(((c, p - b) for c, (a, b) in A.items() if b is not None), key=lambda z: -z[1])[:1]; ins = dict(team); k, v = max(S.items(), key=lambda z: z[1])
    s = ('' if T == stage else '這關太穩看不出差別，拿第 %d 關的難度比：' % T) + '原本 %.0f%%，' % (100 * p) + '、'.join('少了%s剩 %.0f%%' % (N.c(c), 100 * a) for c, (a, _) in x)
    if y and y[0][1] >= .04: s += '；%s的%s值 %.0f%%' % (N.c(y[0][0]), N.i(ins[y[0][0]]), 100 * y[0][1])
    return s + ('；兵法不用%s、改%s剩 %.0f%%' % (N.SID[sid], N.SID[k], 100 * v) if p - v >= .03 else '；兵法用%s或%s差不多' % (N.SID[sid], N.SID[k]))


# ---------------------------------------------------------------- 後續規劃
def gains(a, b):
    """第 a 關打完到第 b 關開打前，還會選幾次卡、幾次銘文：(張數, 銘文數)。"""
    c = i = 0
    for s in range(a + 1, b + 1):
        if (s - 1) % 5 == 0: c += 2 if s <= 100 else 1
        else: i += 1
    return c, i


def odds(P, reset, refresh, tail=80, drift=.04):
    """照遊戲規則由後往前算：輸了要用一次重置、再打同一組；開打前可以用一次刷新換一組。P＝[這一關對各敵陣的勝率]，從現在這關起。
    回傳 (每一關過得去的機率, 現在這關的價值表, 下一關的價值表)；價值＝期望還能再過幾關。P 之後的關卡沒有資料，用最後一關的勝率每關再難一點（logit -drift）往後推，只拿來避免快到底時亂花次數。"""
    Q = [np.clip(np.array(p, float), .004, .996) for p in P]; z = np.log(Q[-1] / (1 - Q[-1])); Q += [1 / (1 + np.exp(drift * k - z)) for k in range(1, tail + 1)]
    N = np.zeros((reset + 1, refresh + 1)); T = [N]; how = {}
    for k in range(len(Q) - 1, -1, -1):
        p, v, prev = Q[k], np.zeros_like(N), None
        for a in range(reset + 1):
            cur = []
            for b in range(refresh + 1):
                w = p * (1 + N[a, b]) + ((1 - p) * prev[b] if a else 0)
                if b: m = v[a, b - 1] > w; w = np.where(m, v[a, b - 1], w); how[(k, a, b)] = m if k < len(P) and m.any() else None
                v[a, b] = w.mean(); cur.append(w)
            prev = cur
        N = v; T.append(v)
    T.reverse(); m = np.zeros_like(N); m[reset, refresh] = 1.; out = []
    for k in range(len(P)):
        p, nx, hold = Q[k], np.zeros_like(m), {}
        for a in range(reset, -1, -1):
            for b in range(refresh, -1, -1):
                x = m[a, b] / len(p) + hold.pop((a, b), 0.); h = how.get((k, a, b)); x = np.broadcast_to(x, p.shape)
                if x.sum() < 1e-9: continue
                if h is not None: m[a, b - 1] += x[h].sum(); x = np.where(h, 0, x)
                nx[a, b] += (x * p).sum()
                if a: hold[(a - 1, b)] = hold.get((a - 1, b), 0.) + x * (1 - p)
        m = nx; out.append(float(m.sum()))
    return out, T[0], T[1]


def advise(V, p, reset, refresh):
    """眼前這組勝率 p：打還是刷新，各期望還能再過幾關。V＝route 回傳的價值表。"""
    if not V: return None
    v0, v1 = V; a0, b0 = min(reset, len(v0) - 1), min(refresh, len(v0[0]) - 1); w = 0.
    for a in range(a0 + 1): f = p * (1 + v1[a][b0]) + (1 - p) * w; w = max(f, v0[a][b0 - 1]) if b0 and a < a0 else f
    r = v0[a0][b0 - 1] if b0 else -1.; return dict(fight=round(w, 1), refresh=round(r, 1) if b0 else None, do='refresh' if b0 and r > w else 'fight')


_O = [None, None]                                            # 上一次算好的（勝率和次數都沒變就不重算）
GIFT = (20, 40, 60, 80, 100, 150, 200, 250, 300, 350, 400)     # 有過關獎勵的關數（docs/dungeon-rewards-20261216.md）


def route(K, own, stage, left=(10, 10), far=60):
    """不打，只查隊庫：這一段和之後每組敵陣目前的勝率、過得了哪一關的機會、想要的卡和銘文。left＝(剩重置, 剩刷新)。"""
    out = []; curve = []; cache = {}; P = []; miss = set()

    def val(l, T):
        if (l, T) not in cache: r = K.best((l, T), own); cache[(l, T)] = r[0] if r[1] else None
        return cache[(l, T)]

    def at(l, x):
        """第 x 關對敵陣 l 的勝率：兩個代表關數之間用 logit 內插。"""
        A = know.SEC[know.section(x)][2]; hi = know.anchor(x); lo = max((a for a in A if a <= x), default=hi); a, b = val(l, lo), val(l, hi)
        if a is None or b is None or lo >= hi: return b if b is not None else a
        g = lambda p: math.log(max(.004, min(.996, p)) / (1 - max(.004, min(.996, p)))); return min(max(a, b), max(min(a, b), 1 / (1 + math.exp(-(g(a) + (g(b) - g(a)) * (x - lo) / (hi - lo))))))
    for x in range(stage, stage + far):
        v = [at(l, x) for l in R.level_ids(x)]; kn = [a for a in v if a is not None]
        if len(kn) < len(v) * .8: break                       # 太多組還沒算，後面先不畫
        miss |= {l for l, a in zip(R.level_ids(x), v) if a is None}; P.append(kn); curve.append([x, round(sum(kn) / len(kn), 4), round(min(kn), 4)])
    k = (str([[round(a, 3) for a in v] for v in P]), left)
    if P and _O[0] != k: _O[:] = [k, odds(P, *left)]
    al, v0, v1 = _O[1] if P else ([], None, None)
    for r, a in zip(curve, al): r.append(round(a, 4))
    for k in range(know.section(stage), len(know.SEC)):
        a, b, T = know.SEC[k]; lo = max(stage, a + 1 if a > 1 else 1)
        if lo > stage + far: break
        rows = []
        for l in R.level_ids(lo):
            v = [(t, at(l, t)) for t in T if t >= stage or t == T[-1]]; v = [(t, w) for t, w in v if w is not None]
            if v: rows.append(dict(lid=l, name=R.ROG[l].get('name'), at=[[t, round(w, 3)] for t, w in v], p=round(min(w for _, w in v), 3)))
        n = len(R.level_ids(lo)); avg = [sum(r['at'][0][1] for r in rows) / len(rows)] if rows else [None]; out.append(dict(a=lo, b=b + 1, n=n, known=len(rows), first=T[0], avg=avg[0] and round(avg[0], 3), more=gains(stage, lo), rows=sorted(rows, key=lambda r: r['p'])))
    mid = next((x for (x, *_), a in zip(curve, al) if a < .5), None); gift = [[x, round(a, 3)] for (x, *_), a in zip(curve, al) if x in GIFT][:2]
    return dict(stage=stage, curve=curve, sections=out, mid=mid, gift=gift, miss=sorted(miss), upto=curve[-1][0] if curve else stage), (v0.tolist(), v1.tolist()) if P else None


def wanted(K, own, stage, n=6):
    """還沒拿到、之後還會出現的卡裡最想要的 n 張：[[卡, 合計, 眼前, 後段]]，和 pick_cards 同樣的算法。眼前＝隊庫裡只差這一張就能用的隊，加上背景替最弱的敵陣試過、還算數的（Bg.wish），換上去能少用幾次。一次掃完，不用每張卡各查一遍。"""
    x = next(x for x in range(stage, stage + 6) if x > 1 and (x - 1) % 5 == 0); H = horizon(x, True); pts = know.points(x, H); near = collections.Counter(); pool = {R.NAME[i] for i in R.POOL[R.poolno(x - 1)]} - set(own)
    if not pool: return []
    for p, w in pts.items():
        have, lack = (-9., 0.), {}                          # 現在湊得齊的最好的一隊、只差某一張卡的最好的一隊：(保守估, 勝率)
        with K.lock: D = list(K.T.get(p, {}).items())
        for (t, _), v in D:
            if not v[1]: continue
            m = [(c, i) for c, i in t if own.get(c) != i]; r = (K.val(v), v[0] / v[1])
            if not m: have = max(have, r)
            elif len(m) == 1 and not m[0][1] and m[0][0] in pool: lack[m[0][0]] = max(lack.get(m[0][0], (-9., 0.)), r)
        v = K.wish.get('%d,%d' % p); g = {c: use(have[1]) - use(r[1]) for c, r in lack.items() if r > have}; [g.__setitem__(c, max(g.get(c, 0.), use(v['p']) - use(q))) for c, q in (v['cards'] if v and abs(have[1] - v['p']) <= .03 else ()) if c in pool]
        for c, d in g.items(): near[c] += w * max(0., d)
    V = sorted(((near[c] + later(c, x, H), near[c], later(c, x, H), c) for c in pool), reverse=True); return [[c, round(v, 2), round(a, 2), round(b, 2)] for v, a, b, c in V[:n] if v >= .05]


def wanted_ins(K, own, stage, n=5):
    """第 51 關前（還沒有把全部銘文試過的表）：背景替最弱的幾組敵陣找過的銘文，只留現在還算數的：還會出現的階級、還沒打過的關數、那一組的勝率也沒有變。[[銘文, 卡, 少用幾次, 原本的, 0, 是不是升級版]]"""
    import offer
    pts = know.points(stage, horizon(stage)); ok = set(offer.off_names(max(2, stage)).values()); G = collections.Counter()
    for k, v in K.wish.items():
        p = tuple(map(int, k.split(',')))
        if p not in pts or abs(K.best(p, own)[0] - v['p']) > .03: continue
        for c, i, q in v['ins']:
            if c in own and own[c] != i and i in ok and R.IID[i] not in B.C[R.CID[c]]: G[(i, c)] += pts[p] * (use(v['p']) - use(q))
    return [[i, c, round(g, 2), own[c], 0., int(better(i, own[c]))] for (i, c), g in G.most_common(n) if g >= SKIP]
