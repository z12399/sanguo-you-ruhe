"""探地牢自動推關（2027-01-02 這輪，使用者要求自動推到第 400 關）。
畫面操作沿用 ../dungeon-20261225 的 auto.py／ui.py／pickcards.py；選什麼、排誰都問探地牢助手（tools/dungeon/server.py），每一步也記進助手的紀錄，
所以隨時可以停，停下來以後打開助手網頁就能接著手打。
用法：python autoplay.py <打完第幾關就停> [最多打幾場]；先開助手：SG_NOBROWSER=1 python tools/dungeon/server.py
只按：挑戰、佈陣、保存、自動、跳過、銘文確定、放棄銘文、選卡確定、關閉獎勵視窗、免費的刷新與重置、吃體力丸；絕不按「重玩」、元寶或金券按鈕；不認得的畫面一律停下。
要暫停：在工作資料夾放一個叫 pause 的檔，打完手上這一關就停。"""
import json, os, re, sys, time, urllib.error, urllib.request
from pathlib import Path
import numpy as np

HERE = Path(__file__).resolve().parent; OLD = HERE.parent / 'dungeon-20261225'; sys.path.insert(0, str(OLD)); os.chdir(OLD)
import ui, auto as A, pickcards as P, brain as B, rogsim as R
sys.path.insert(1, str(HERE)); import pick
if not os.environ.get('SG_SLOWUI'): import fastui                # 點擊、認卡、換牌的加速版；設 SG_SLOWUI=1 就用上一輪的原版

W = Path(os.environ.get('AP_WORK') or 'E:/sanguo-you-ruhe/outputs/phone-native/rog-0102'); W.mkdir(parents=True, exist_ok=True)
B.RUN = W / 'run.json'; A.COST = W / 'cost.jsonl'            # 上一輪的紀錄不動，這一輪另外存
API = 'http://127.0.0.1:%d/api/' % int(os.environ.get('SG_PORT') or 8777)
ZF, EV = W / 'auto.json', W / 'events.txt'
quiet = lambda: any((pick.PW / x).exists() for x in ('first', 'hot'))      # first＝手機先算後段計畫、hot＝手機非常熱（cool.sh 放的）：助手的背景計算只在兩個時候打開：選銘文看表時、換過銘文或卡之後那一關排隊和打的時候（那時手機沒別的事，讓它把新的牌算進隊庫）
SLOT = lambda k: (148 + 194 * k, 1006)                      # 五選一銘文的五格
SOFT = ('清單裡找不到', '兵法選不到', '進不了佈陣', '格應為', '換位失敗', '佈陣核對不符', '保存沒有成功', '回不到關卡頁', '不認得的畫面', '沒有進入戰鬥', '回不到地圖', '認不出敵陣', '戰鬥逾時', '助手沒有回應', '截圖失敗')      # 不花任何資源的錯誤：自己重來，一小時最多 4 次
Stop = A.Stop
GOOD = lambda s: .95 if s < 301 else .96                   # 排隊勝率到這裡就不再多找（重置還多，多找幾秒省不了什麼）


def say(*a): A.say(*a)


def see(kinds, secs):
    """等畫面變成 kinds 之一，最多 secs 秒；回傳 (代號, 圖)。"""
    t = time.time()
    while True:
        im = ui.shot(); k = ui.state(im)
        if k in kinds or time.time() - t > secs: return k, im
        time.sleep(.06)


class Prof:
    """一段操作的時間花在哪：點擊指令、截圖、刻意等的時間、剩下的是比對圖片。"""
    N = {}
    def __init__(s): s.t, s.n = time.time(), {k: list(v) for k, v in Prof.N.items()}
    def text(s):
        d = {k: (v[0] - s.n.get(k, [0, 0])[0], v[1] - s.n.get(k, [0, 0])[1]) for k, v in Prof.N.items()}; w = time.time() - s.t; return '%.0f 秒（%s、比對 %.0f）' % (w, '、'.join('%s %d 次 %.0f' % (k, n, t) for k, (t, n) in d.items() if n), w - sum(t for t, _ in d.values()))


def _wrap(f, key):
    def g(*a, **k):
        t = time.time()
        try: return f(*a, **k)
        finally: v = Prof.N.setdefault(key(a), [0., 0]); v[0] += time.time() - t; v[1] += 1
    return g


ui.emu = _wrap(ui.emu, lambda a: '點擊' if 'input' in a else '別的指令'); ui.shot = _wrap(ui.shot, lambda a: '截圖'); time.sleep = _wrap(time.sleep, lambda a: '等待')


def event(*a):
    """給看守用的重點：輸、刷新、重置、獎勵、停止、每 10 關一行。"""
    s = ' '.join(map(str, a)); say(s)
    with open(EV, 'a', encoding='utf-8') as f: f.write(time.strftime('%m-%d %H:%M:%S ') + s + '\n')


def call(act=None, **k):
    q = API + 'state' if act is None else urllib.request.Request(API + 'act', json.dumps({'act': act, **k}).encode(), {'Content-Type': 'application/json'})
    for go in range(6):
        try: return json.load(urllib.request.urlopen(q, timeout=90))
        except urllib.error.HTTPError as e: raise Stop('助手不接受「%s」：%s' % (act, json.load(e).get('error')))
        except (OSError, ValueError) as e:
            if act is not None and go: raise Stop('助手沒有回應（%s）：%s' % (act, e))      # 動作可能已經記了，不重送，重來時看狀態決定
            time.sleep(5)
    raise Stop('助手沒有回應')


def done(what='', limit=900, good=None):
    """等助手算完，回傳最新狀態。手機在充電或降溫時會等比較久。
    good＝排隊時勝率到這麼高就幫使用者按「不等了，用目前最好的」（最後的複驗助手照樣會打完）；只剩寫理由時也按，理由是給人看的。"""
    t = time.time(); told = 0; cut = False
    while True:
        st = call(); j = st['job']
        if j is None: return st
        if j['state'] == 'error':
            if time.time() - t > limit: raise Stop('助手算不出來（%s）：%s' % (what, j['error']))
            say('  助手計算出錯，20 秒後再算一次：', j['error']); time.sleep(20); call('calc'); continue
        if time.time() - t > 120 + 300 * told: told += 1; say('  助手還在算%s：%s，%s' % (what, j['name'], st['phone'].get('why') or '手機正常'))
        if time.time() - t > limit + 3600: raise Stop('助手沒有回應：%s 算了 %.0f 分鐘' % (what, (time.time() - t) / 60))
        if good and not cut and j['kind'] == 'foe' and j['state'] == 'run' and j['step'] >= 2:
            m = re.search(r'([\d.]+)%', j['best'] or '')
            if m and float(m[1]) >= 100 * good or j['step'] >= 4: call('stop'); cut = True
        time.sleep(.25)


def calc(what='', **k): call('calc', **k); return done(what)


# ---------------------------------------------------------------- 自己的小紀錄：帳面體力、正在打的那一場、畫面已經按了但助手還沒記的動作
def load():
    try: return json.loads(ZF.read_text(encoding='utf-8'))
    except FileNotFoundError: return {}


def save(z): t = ZF.with_suffix('.tmp'); t.write_text(json.dumps(z, ensure_ascii=False), encoding='utf-8'); t.replace(ZF)


def tell(z, s, act, **k):
    """遊戲裡已經做完的事記進助手。先寫下來再送：送到一半斷掉，重來時會補送。"""
    z['todo'] = [s, act, k]; save(z); r = call(act, **k); z.pop('todo', None); save(z); return r


def book(st):
    """借用舊程式的函式要的紀錄格式。"""
    return dict(owned=[list(x) for x in st['owned']], log=[dict(stage=st['stage'] - 1, win=1)], left={'刷新': st['left']['refresh'], '重置': st['left']['reset']})


def feed(st):
    """現在的持牌寫給後段計畫（late.py）看；有變才寫。"""
    t = json.dumps(dict(owned=st['owned'], log=[dict(stage=st['stage'] - 1, win=1)], left={'刷新': st['left']['refresh'], '重置': st['left']['reset']}), ensure_ascii=False)
    if t != feed.old: f = pick.PW / 'run.tmp'; f.write_text(t, encoding='utf-8'); f.replace(pick.PW / 'run.json'); feed.old = t


feed.old = ''


# ---------------------------------------------------------------- 選銘文
NF = ui.OUT + 'insname.npz'; NL = dict(np.load(NF)) if os.path.exists(NF) else {}      # 認得的銘文名字條（讀準過一次就存圖，下次直接比圖，不用再做文字辨識）


def read_ins(im, stage):
    """五個候選的銘文名：先比存過的名字條，比不到才做文字辨識；小字讀不準就點開看。"""
    M = A.off_names(stage); K = list(M); ok = set(M.values()); out = []; strip = lambda k: im.crop((68 + 194 * k, 975, 230 + 194 * k, 1038))
    gray = lambda k: np.asarray(strip(k).convert('L')); unit = lambda a: (lambda z: z / (np.sqrt((z * z).sum()) + 1e-6))(a.astype(np.float32).ravel() - a.mean())
    def learn(k, n):
        if n not in NL: NL[n] = gray(k); np.savez_compressed(NF, **NL)
    for k in range(5):
        v = unit(gray(k)); s, n = max(((float(v @ unit(a)), q) for q, a in NL.items() if q in ok), default=(0, None))
        if s > .985: out.append(n); continue
        r, n, t = ui.read_name(strip(k), K); out.append(M[n] if r > .99 else None)
        if out[k]: learn(k, out[k])
    for k in range(5):
        if out[k] is None:
            ui.tap(*SLOT(k), 1.1); a = ui.shot(); t = [ui.T2S(z[0]) for z in ui.ocr(a.crop((160, 900, 960, 1200)))]; r, n, _ = ui.read_name(a.crop((440, 948, 640, 1000)), K)
            if r < .99: n = max((q for q in K if any(q in z for z in t)), key=len, default=None)
            ui.tap(716, 1370, .3); see({'ins'}, 1.5)
            if n is None: A.bail(a, '第 %d 個銘文讀不出：%s' % (k + 1, t))
            out[k] = M[n]; learn(k, M[n])
    return out


def table(st, secs=25, soft=99):
    """等助手的「用得到的銘文」表試完；等不到就回 None。只差剛換過銘文的那幾張還沒重算時，最多等 8 秒就先用（那幾張看後段計畫就好；有後段計畫時不等）。
    soft＝等超過幾秒就不管差多少、先用手上這張（有後段計畫時用：眼前幾乎都打得贏，等它或請助手整個重算要多花一分鐘，不划算）。"""
    t = time.time()
    while True:
        q = st['scan']
        if q and not q['left'] and (not q['wait'] or time.time() - t >= (8 if soft > 90 else 0) and len(q['wait']) <= 2): return q
        if q and time.time() - t > soft: return q
        if time.time() - t > secs or not st['bg']['on'] or st['bg']['pause']: return None
        time.sleep(1); st = call()


def choose_ins(st, opts):
    """回傳 (銘文, 裝給誰, 說明)；不選回 (None, None, 說明)。後段計畫算好了就由 pick.py 決定（計畫的值＋近處的影響）；
    還沒算好才只看助手：表上一個都沒有就放棄，只有一個就直接選，兩個以上請助手用更多場比。"""
    own = dict(map(tuple, st['owned'])); ready = pick.plan(own) is not None; st = call('bg', on=True); t = time.time(); q = table(st, soft=3 if ready else 99); hit = [r for r in q['rows'] if r[0] in opts] if q else None
    if hit is None or not ready and len(hit) > 1:
        call('opts', opts=[r[0] for r in hit] if hit else list(dict.fromkeys(opts))); r = calc('銘文')['rec']; b = r['rows'][0]
        if not ready: return (None, None, b.get('why', '')) if r['skip'] else (b['ins'], b['to'], '；'.join('%s→%s %.2f' % (x['ins'], x['to'], x['gain']) for x in r['rows'][:3] if x['to']))
        hit = [[x['ins'], x['to'], x['gain'], x.get('old'), .5 * (x.get('late') or 0)] for x in r['rows'] if x['to'] and x['gain'] > .02]
    if time.time() - t > 20: say('  選銘文等表用了 %.0f 秒' % (time.time() - t))
    if ready: call('bg', on=False); r = pick.choose(own, st['stage'], opts, hit, [c for c, _ in (st.get('last') or {}).get('team', [])]); call('bg', on=not quiet()); return r
    if not hit: return None, None, '五個都用不到'
    r = hit[0]; return r[0], r[1], '表上少用 %.2f 次（後段 %.2f）' % (r[2], r[4])


def give_up():
    """不選：五選一的視窗開著時點左上角，會問「是否確定放棄這個銘文」，按確定（2027-01-02 第 202 關前實測）。"""
    for go in range(3):
        ui.tap(172, 430, .2); k, a = see({'confirm'}, 1.5)
        if k == 'confirm': time.sleep(.15); a = ui.shot(); break
    t = ''.join(ui.T2S(z[0]) for v in (a.crop((120, 860, 960, 960)), ui.white(a.crop((120, 850, 960, 960)), 2, 190), a.crop((120, 860, 960, 960)).resize((1680, 200))) for z in ui.ocr(v))
    if k != 'confirm' or not ('放' in t and '铭' in t):      # 「棄」常讀不出來
        A.bail(a, '放棄銘文：視窗不對（%s）：%s' % (k, t[:80]))
    ui.tap(350, 1094, .2); see({'map', 'stage'}, 2)


def do_ins(im, st, z):
    s = st['stage']; opts = read_ins(im, s); own = dict(map(tuple, st['owned'])); i, c, why = (None, None, '隊庫已經夠強，直接不選') if (W / 'fast').exists() else choose_ins(st, opts)      # fast 檔：後面各關平均都有 99% 以上時放，省下挑和裝的時間
    if i is None:
        say('第%d關前銘文' % s, '、'.join(opts), '→ 不選：', why); give_up(); call('opts', opts=opts); tell(z, s, 'noins'); return
    z['stale'] = 1; say('第%d關前銘文' % s, '、'.join(opts), '→ 選', i, '給', c, '（原%s）' % (own[c] or '無'), why)
    ui.tap(*SLOT(opts.index(i)), 1.4); a = ui.shot(); t = ''.join(ui.T2S(q[0]) for q in ui.ocr(a.crop((160, 900, 960, 1200)))); M = A.off_names(s); r2, n2, _ = ui.read_name(a.crop((440, 948, 640, 1000)), list(M))
    if not (M.get(n2) == i and r2 > .99 or i.rstrip('!#*+') in t): A.bail(a, '銘文詳情不符：要 %s，讀到 %s / %s' % (i, n2, t))
    ui.tap(362, 1370, .3); see({'inslist', 'list'}, 2.5); time.sleep(.3); A.equip(book(st), s, i, c, opts); call('opts', opts=opts); tell(z, s, 'takeins', ins=i, to=c)


# ---------------------------------------------------------------- 選卡
MUST = ('魔*孟获',)                                           # 一出現就拿：上一輪第 400 關有他平均 97.9%、沒有 77.2%；助手的價值表沒有量過他


def worth():
    """助手的價值表：每張卡後段大約值幾次。"""
    if not hasattr(worth, 'd'): worth.d = json.load(urllib.request.urlopen(API + 'boot', timeout=60))['late']
    return worth.d


_tiles = P.tiles


def tiles(im, names):
    """卡池快拿完時，候選會少於 5 張：第 386 關前 106 張只剩 4 張沒拿，視窗就只有 4 張。空白的格子不要。"""
    return [t for t in _tiles(im, names) if np.asarray(im.crop((t[2] - 60, t[3] - 60, t[2] + 60, t[3] + 60)).convert('L')).std() > 12]


P.tiles = tiles


def do_card(im, st, z):
    d = book(st); s, ts, im = P.read_offer(d); f = [t[0] for t in ts]
    if s != st['stage'] or len(ts) != min(st['need'][0], len(st['cand'])): A.bail(im, '選卡的關數或張數不符：第 %s 關、%d 張' % (s, len(ts)))
    bad = [c for c in f if c not in st['cand']]
    if bad: A.bail(im, '選卡讀到不該出現的卡：%s' % '、'.join(bad))
    call('opts', opts=f); w = [c for c in f if c in MUST][:1]; why = '後段核心，直接拿'
    q = pick.plan(dict(map(tuple, st['owned']))); need = q[2] if q else {}; top = max(need.get(c, 0) for c in f)
    if not w and q:                                         # 照表選，不請助手試打（一次要 40～80 秒）：計畫值（湊齊後少了它會多用幾次）和 cardgain.py 算的（現在放進好隊能少用幾次）
        g = (pick.read(pick.PW / 'cardgain.json') or {}) if (pick.PW / 'cardgain.json').exists() else {}; v = lambda c: max(g.get(c, 0), .5 * (pick.PD * need.get(c, 0) + g.get(c, 0))) + .1 * worth().get(c, 0)
        if top >= 1 or s <= 296 or g: w = [max(f, key=v)]; why = '計畫值 %.2f 次、現在放進好隊 %.2f 次、價值表 %.2f；其他 %s' % (need.get(w[0], 0), g.get(w[0], 0), worth().get(w[0], 0), ' '.join('%s%.2f' % (c, v(c)) for c in f if c != w[0]))
    if not w:                                               # 近處看助手；後段看助手的價值表和計畫裡「少了這張會多用幾次」，取大的
        r = calc('選卡')['rec']['rows']; v = lambda x: x['near'] + max(x['late'], pick.PD * sum(need.get(c, 0) for c in x['cards'])); r.sort(key=lambda x: -v(x)); w = r[0]['cards']
        why = '；'.join('%s %.2f（近 %.2f、後 %.2f、計畫 %.2f）' % ('、'.join(x['cards']), v(x), x['near'], x['late'], sum(need.get(c, 0) for c in x['cards'])) for x in r[:3])
    event('第%d關前選卡' % s, '、'.join(f), '→', '、'.join(w), why); P.take(d, s, ts, w); z['stale'] = 1; tell(z, s, 'takecards', cards=w)


# ---------------------------------------------------------------- 打
def find(im, st):
    """讀敵陣、請助手排隊。"""
    s = st['stage']; lid, ids, why = A.enemy(im, s)
    if lid is None: A.bail(im, '認不出敵陣：' + why)
    if st['phase'] == 'fight' and st['foe'] == lid and st['team']: return st
    if st['phase'] == 'lost': raise Stop('助手記著這關輸了還沒重置，先人工核對')
    st = call('foe', lid=lid, slots=ids); return done('排隊', good=GOOD(s))


def text(t): return '、'.join('%s%s' % (c, '[%s]' % i if i else '') for c, i in t['team']) + '｜' + A.SNAME[t['sid']]


def won(z, st, p, im, t0):
    s = st['stage']; z.pop('fight', None); tell(z, s, 'win'); z.setdefault('log', []).append([s, time.strftime('%m-%d %H:%M:%S'), 1, round(p, 3), round(time.time() - t0)]); save(z); im.save(ui.OUT + 'r%03d_win.png' % s, compress_level=1)
    (event if s % 10 == 0 else say)('  → 勝 第 %d 關（%.0f 秒）' % (s, time.time() - t0))


def level(im, s):
    """核對敵方等級和公式（2×關數−62）一不一樣；讀不到就算了。"""
    if im is None: return
    w, v = R.enemy_level(s) if hasattr(R, 'enemy_level') else 2 * s - 62, A.live_level(im)
    if v and v != w: event('  ！敵方等級讀到 %d，公式是 %d（第 %d 關）' % (v, w, s))


def do_stage(im, st, z):
    s = st['stage']; im.save(ui.OUT + 's%03d.png' % s, compress_level=1)
    if st['phase'] in ('ins', 'card'): A.bail(im, '遊戲已經在第 %d 關的關卡頁，助手卻還沒記錄這一步' % s)
    st = find(im, st); t, adv = st['team'], st['adv']; p = t['p']; say('第%d關 %s %.1f%% %s' % (s, R.ROG[st['foe']].get('name'), 100 * p, text(t)))
    if p < .9 and z.get('lost') == s and not z.get('more') == s: z['more'] = s; save(z); st = calc('再找一次', more=60); t, adv = st['team'], st['adv']; p = t['p']; say('  輸過一次，再找 60 秒：%.1f%% %s' % (100 * p, text(t)))
    if adv and adv['do'] == 'refresh' and p < .9:
        event('  第 %d 關 %s 只有 %.0f%%：打期望再過 %s 關、刷新 %s 關 → 刷新' % (s, R.ROG[st['foe']].get('name'), 100 * p, adv['fight'], adv['refresh']))
        ui.tap(172, 440, 1.5); k, im, a = A.wait({'map'}, 8)
        if k != 'map': A.bail(im, '回不到地圖')
        A.spend('刷新', book(st), s); tell(z, s, 'refresh'); return
    if quiet() and z.pop('stale', 0) and not (pick.PW / 'hot').exists(): call('bg', on=True)
    z['fight'] = [s, p, time.time()]; save(z); t0 = time.time(); pr = Prof(); A.set_team([c for c, _ in t['team']], t['sid'], [tuple(x) for x in st['owned']], s); w = pr.text() + '；' + ' '.join('%s%.0f' % (k, v) for k, v in getattr(sys.modules.get('fastui'), 'LAP', {}).items() if v >= .5); pr = Prof(); res, im = A.fight(stage=s); say('  排隊 %s；打 %s' % (w, pr.text())); after(res, im, st, z, p, t0)


def home():
    """打贏以後：勝利畫面、「獲得水晶」的小視窗，一個一個點掉，直到回地圖。"""
    t = time.time()
    while time.time() - t < 10 and see({'map'}, .25)[0] != 'map': ui.tap(540, 1500, .25)


def rewards(s):
    """50 的倍數關打贏以後，獎勵視窗一個一個跳（水晶、元寶、突破丹、寶箱開出的魂）：每個都留圖、點空白處關掉，直到回地圖。"""
    t = time.time(); last = None; n = calm = 0
    while time.time() - t < 45 and calm < (30 if n == 0 else 5):      # 第 350 關實測：回到地圖後過一兩秒才跳，一張都還沒看到時最多等 15 秒
        im = ui.shot()
        if ui.state(im) in ('map', 'ins'): calm += 1; time.sleep(.5); continue
        calm = 0; f = lambda q: np.asarray(q.crop((60, 560, 1020, 1180)).convert('L').resize((96, 62))).astype(float); v = f(im)
        if last is None or abs(v - last).mean() > 3:
            time.sleep(.4); im = ui.shot(); last = f(im); n += 1; im.save(ui.OUT + 'reward_%03d_%d.png' % (s, n)); event('  第 %d 關的獎勵視窗 %d：%s' % (s, n, ''.join(ui.T2S(q[0]) for q in ui.ocr(im.crop((120, 560, 960, 1180))))[:60]))
        ui.tap(540, 1400, .7)


def after(res, im, st, z, p, t0):
    s = st['stage']
    try: level(getattr(A.fight, 'live', None), s)
    except Exception as e: say('  敵方等級讀不到：', e)
    if res == 'win':
        won(z, st, p, im, t0)
        if s % 50 == 0: rewards(s)
        home(); return
    im.save(ui.OUT + 'r%03d_lose.png' % s); v = getattr(A.fight, 'live', None); v is not None and v.save(ui.OUT + 'r%03d_live.png' % s); z['lost'] = s; z['n_lost'] = z.get('n_lost', 0) + 1; z.pop('fight', None); tell(z, s, 'lose'); z.setdefault('log', []).append([s, time.strftime('%m-%d %H:%M:%S'), 0, round(p, 3), round(time.time() - t0)]); save(z)
    event('  → 敗 第 %d 關，模擬勝率 %.0f%%，這一關第 %d 次輸' % (s, 100 * p, sum(x[0] == s and not x[2] for x in z['log'])))
    if p >= .9 and sum(x[0] == s and not x[2] and x[3] >= .9 for x in z['log']) >= 2: raise Stop('第 %d 關模擬九成以上卻輸了兩次，停下查原因' % s)
    if st['left']['reset'] <= 0: raise Stop('重置用完了')
    A.close_lose(); A.spend('重置', book(st), s); tell(z, s, 'reset'); event('  用掉一次免費重置，剩 %d 次' % (st['left']['reset'] - 1))


# ---------------------------------------------------------------- 主迴圈
def fuel(im, z, d):
    """帳面體力（不計自然恢復，只會低估）快沒了、畫面也讀到很低，才吃體力丸（使用者同意）。回傳有沒有離開地圖。"""
    n = len(z.get('log', [])); u = z.get('fuel')
    if u and u[0] - 2 * (n - u[1]) >= 10: return False
    f = A.stamina(im)
    if f is None: say('  體力讀不到，先繼續'); z['fuel'] = [14, n]; save(z); return False
    z['fuel'] = [f, n]; save(z); say('  體力 %d' % f)
    if f >= 14: return False
    A.refuel(3); z['fuel'] = [f + 60, n]; z['pills'] = z.get('pills', 0) + 3; save(z); event('  吃體力丸 3 顆'); return True


def loop(stop, most):
    z = load(); n = odd = 0
    while True:
        k, im, a = A.wait({'map', 'ins', 'cards', 'stage', 'win', 'lose', 'battle', 'editor', 'strat', 'list', 'get', 'saved', 'confirm'}, 12); st = call(); feed(st)
        if st['bg']['on'] == quiet(): call('bg', on=not quiet())
        if 'todo' in z:                                     # 上次畫面已經按完、還沒記進助手
            s, act, q = z['todo']
            if s == st['stage'] and {'noins': 'ins', 'takeins': 'ins', 'takecards': 'card', 'win': 'fight', 'lose': 'fight', 'reset': 'lost', 'refresh': 'fight'}[act] == st['phase']: say('  補記上次沒記到的：', act, q); st = call(act, **q)
            z.pop('todo'); save(z); continue
        s, ph, f = st['stage'], st['phase'], z.get('fight')
        if k in ('battle', 'win', 'lose') and f and f[0] == s:        # 接手沒收尾的戰鬥
            res, im = (k, im) if k != 'battle' else A.fight(False, s); n += 1; after(res, im, st, z, f[1], f[2])
        elif k == 'map' and f and f[0] == s and A.maxstage(im, s) == s: n += 1; won(z, st, f[1], im, f[2])      # 已經贏了但還沒登記
        elif k == 'map':
            if s > stop:
                time.sleep(3); k, im, a = A.look()           # 過關獎勵的視窗可能晚一點才跳出來
                if k != 'map': continue
                event('到了：第 %d 關打完，停在地圖頁' % stop); return 0
            if (W / 'pause').exists() or n >= most: event('停在第 %d 關前（%s）' % (s, '有暫停檔' if n < most else '打滿 %d 場' % n)); return 0
            if fuel(im, z, st): continue
            g = A.maxstage(im, s - 1)
            if g is not None and g != s - 1: A.bail(im, '最大關數讀到 %s，與助手的第 %d 關不符' % (g, s))
            ui.tap(*((795, 1358) if s % 2 else (278, 1364)), .2); see({'stage', 'ins', 'confirm'}, 1.3 if ph == 'card' else 2.5)
        elif k == 'ins':
            if ph != 'ins': A.bail(im, '遊戲在選銘文，助手卻在「%s」（第 %d 關）' % (ph, s))
            do_ins(im, st, z)
        elif k == 'cards':
            if ph != 'card': A.bail(im, '遊戲在選卡，助手卻在「%s」（第 %d 關）' % (ph, s))
            do_card(im, st, z)
        elif k == 'stage': do_stage(im, st, z); n += 1
        elif k == 'win': ui.tap(540, 1500, 1.5)
        elif k == 'saved': ui.tap(540, 1650, .8)
        elif k == 'confirm': say('  有沒預期的確認視窗，按取消'); ui.tap(728, 1094, 1.2)
        elif k == 'editor': ui.tap(172, 384, 1.5)
        elif k in ('strat', 'list'): ui.tap(172, 440, 1.5)
        elif '获得' in a:                                     # 過關獎勵，點空白處關閉；50 的倍數關留圖（寶箱開出什麼）
            if (s - 1) % 50 == 0: im.save(ui.OUT + 'reward_%03d_%s.png' % (s - 1, time.strftime('%H%M%S'))); event('  第 %d 關的獎勵視窗：%s' % (s - 1, a[:80]))
            ui.tap(540, 1400, 1.2)
        else:
            odd += 1                                        # 可能是動畫途中，等一下再看
            if odd >= 4: A.bail(im, '不認得的畫面：' + a[:120])
            time.sleep(1.5); continue
        odd = 0


def main(stop, most=9999):
    T = []
    while True:
        try: return loop(stop, most)
        except (Stop, SystemExit) as e: why = str(e)
        except Exception as e:
            import traceback; say(traceback.format_exc()); why = '程式出錯：%r' % e
        T = [t for t in T if time.time() - t < 3600]
        if not any(w in why for w in SOFT) or len(T) >= 4: event('停止：', why); return 1
        T.append(time.time()); event('  小錯，20 秒後自己重來（一小時內第 %d 次）：%s' % (len(T), why)); time.sleep(20)


if __name__ == '__main__': sys.exit(main(int(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 9999))
