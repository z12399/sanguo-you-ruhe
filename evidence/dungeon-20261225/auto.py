"""探地牢自動推關。用法：python auto.py <最多打幾關> <停在第幾關前> [找陣容秒數]
只按：挑戰、佈陣、保存、自動、跳過、銘文確定、選卡確定、關閉獎勵視窗、免費的刷新與重置（各 10 次，視窗提到元寶或金券就取消並停下）。
絕不按「重玩」、元寶或金券按鈕；不認得的畫面一律停下。"""
import json, os, re, sys, time
import numpy as np
from PIL import Image
import ui, brain as B, rogsim as R, opt, libd, deepw, inswide, inslate, faces, decide, fast, cross, climb, planpick
import why as reason

SNAME = {1: '雷暴', 2: '援兵', 3: '石肤', 4: '破魔', 5: '鼓舞', 6: '骨刺', 7: '爆破', 8: '复生', 9: '毁灭', 10: '术镜', 11: '净化', 12: '修葺', 13: '禁言', 14: '缴械', 15: '封印', 16: '晕眩'}
FLOOR = .9                                # 低於這個模擬勝率才需要算「打還是刷新」
INAMES = [R.INAME[i] for i in R.INS if i in R.INAME]


def say(*a): print(time.strftime('%H:%M:%S'), *a, flush=True)


def text(im): return ' '.join(ui.T2S(z[0]) for z in ui.ocr(im))


def look():
    """看一次畫面：(代號, 圖, 文字)。固定圖樣認不出才用文字辨識。"""
    im = ui.shot(); k = ui.state(im); a = ''
    if k == '?':
        t = ''.join(ui.T2S(z[0]) for c in [im.crop((760, 1655, 1070, 1770))] for v in (c, c.resize((620, 230))) for z in ui.ocr(v))
        if '跳过' in t or '自动' in t: return 'battle', im, t      # 戰鬥中：右下角是「自動」或「跳過」。圖樣是 1 倍速拍的，遊戲改成 3 倍速就認不出來（2026-12-26 第 191 關卡在第 3 回合等人按）
        a = text(im)
        if '可选择' in a or ('张卡' in a and '选择' in a): k = 'cards'
        elif '失败' in a: k = 'lose'
        elif '获得' in a: k = 'get'
        elif '体力' in a and ('不足' in a or '购买' in a): k = 'nostam'
        if k == '?':                                        # 整頁辨識漏字時，單獨放大標題再讀一次
            for y in (700, 797):                            # 8 選 1 的標題在上面，5 選 1 的低一點（2026-12-26 第 216 關整頁辨識漏掉標題，停了 4 分鐘）
                c = im.crop((300, y, 780, y + 90)); t = ''.join(ui.T2S(z[0]) for v in (c, c.resize((1440, 270)), ui.white(c, 2, 190), ui.white(c, 3, 170)) for z in ui.ocr(v))
                if '可选择' in t or '选择以下' in t or '张卡' in t: k = 'cards'; break
    return k, im, a


def wait(kinds, timeout=12, gap=.25):
    t = time.time()
    while True:
        k, im, a = look()
        if k in kinds or time.time() - t > timeout: return k, im, a
        time.sleep(gap)


class Stop(Exception): pass


def bail(im, why): im.save(ui.OUT + 'stop.png'); raise Stop(why)


# ---- 體力 ----
def stamina(im):
    """左上角體力數字（上限 130）；幾種讀法投票，讀不到回 None。斜線常被讀掉，所以去掉結尾的 130／30 取前段。"""
    g = []
    for box, k, th in (((258, 272, 420, 326), 3, 200), ((258, 272, 420, 326), 2, 0), ((258, 272, 420, 326), 4, 0), ((258, 272, 420, 326), 4, 170), ((262, 278, 384, 322), 4, 170), ((262, 278, 384, 322), 3, 150), ((262, 276, 392, 326), 4, 210)):
        c = im.crop(box)
        if th: w = ui.white(c, k, th); v = Image.new('L', (w.width + 80, w.height + 80), 255); v.paste(w, (40, 40))
        else: v = c.resize((c.width * k, c.height * k), Image.LANCZOS)
        t = ''.join(z[0] for z in ui.ocr(v, 'one')).replace('O', '0').replace('o', '0').replace('／', '/'); x = ''.join(ch for ch in (t.split('/')[0] if '/' in t else t) if ch.isdigit())
        if '/' not in t: x = x[:-3] if x.endswith('130') else x[:-2] if x.endswith('30') else ''
        if x and int(x) <= 200: g += [int(x)] * (4 if '/' in t else 1)      # 有讀到斜線的才可靠：斜線讀不出來時，前面的 1 常跟著不見（51 讀成 5，2026-12-26 13:00）
    return max(set(g), key=g.count) if g and max(g.count(q) for q in set(g)) >= 2 else None


def goto_dungeon():
    """從任何主頁籤回到探地牢地圖。"""
    ui.tap(540, 1680, 2.0)
    for _ in range(2): ui.swipe(540, 1400, 540, 600, 700, 1.0)
    ui.tap(540, 740, 2.0); k, im, a = wait({'map'}, 8)
    if k != 'map': bail(im, '回不到探地牢地圖')
    return im


def refuel(n=3):
    """地圖頁 → 首頁背包吃 n 顆體力丸（每顆 +20，使用者同意）→ 回地圖。不碰元寶補體力。"""
    ui.tap(108, 1680, 2.0); ui.tap(93, 1290, 2.0); im = ui.shot(); t = text(im)
    f = stamina(im)
    if f is None or f >= 20: bail(im, '背包頁體力讀到 %s，不需要吃體力丸' % f)
    if '体力丸' not in t: bail(im, '背包沒看到體力丸')
    ui.tap(903, 690, 1.5); im = ui.shot(); t = text(im)
    if '使用' not in t or '最大' not in t: bail(im, '沒有出現使用數量視窗')
    for _ in range(n - 1): ui.tap(540, 969, .8)
    c = ui.shot().crop((180, 800, 900, 895)); q = [z[0] for v in (c, c.resize((1440, 190))) for z in ui.ocr(v)]
    if not any(str(n) == ''.join(ch for ch in x if ch.isdigit()) for x in q): ui.tap(735, 1192, 1.0); bail(ui.shot(), '體力丸數量不對 %s' % q)
    ui.tap(365, 1192, 2.0); im = goto_dungeon(); say('  吃體力丸 %d 顆，體力 %s' % (n, stamina(im)))


# ---- 兵法 ----
_SID = {}


def label(im):
    """佈陣頁兵法名：先比對存過的字樣圖，比不出再用文字辨識，讀準了就存起來。"""
    f = ui.OUT + 'sid.npz'; c = im.crop((330, 1412, 462, 1474)); v = np.asarray(c.convert('L')).astype(np.float32)
    if not _SID and os.path.exists(f): _SID.update({k: np.load(f)[k] for k in np.load(f).files})
    z = [(float(np.corrcoef(v.ravel(), r.ravel())[0, 1]), k) for k, r in _SID.items()]
    if z and max(z)[0] > .97: return SNAME[int(max(z)[1])]
    best = (0, '')
    for u in (c, c.resize((264, 124)), *(ui.white(c, k, th) for k, th in ((2, 170), (4, 170), (6, 200), (2, 200)))):
        t = ''.join(ui.T2S(q[0]) for q in ui.ocr(u)); r = ui.match(t, list(SNAME.values())); best = max(best, (r[0], r[1] or ''))
        if best[0] > .99: break
    if best[0] > .99: _SID[str(next(k for k, n in SNAME.items() if n == best[1]))] = v; np.savez(f, **_SID)
    return best[1]


def set_strategy(sid):
    im = ui.shot()
    if label(im) == SNAME[sid]: return
    m, y = ((0, 677 + 257 * (sid - 1)) if sid <= 3 else (1, 677 + 257 * (sid - 1) - 832) if sid <= 7 else (2, 677 + 257 * (sid - 1) - 1664) if sid <= 10
            else (3, 677 + 257 * (sid - 1) - 2496) if sid <= 12 else (5, 1399 - 257 * (16 - sid)))
    def seek():                                         # 找到兵法名字（在左邊），回傳它旁邊按鈕的高度；按鈕中心約在名字下方 73 點
        a = [(ui.T2S(z[0]), *z[1:]) for z in ui.ocr(ui.shot())]; mid = lambda t: t[2] + t[4] // 2
        bt = [mid(t) for t in a if t[1] > 700 and any(w in t[0] for w in ('选择', '更换', '更換', '選擇'))]; nm = [mid(t) + 73 for t in a if SNAME[sid] in t[0] and t[1] < 520]
        for v in nm:
            if 600 < v < 1500: return min(bt, key=lambda b: abs(b - v)) if bt and min(abs(b - v) for b in bt) < 60 else v
        return None if nm or not bt or min(abs(b - y) for b in bt) > 90 else -min(bt, key=lambda b: abs(b - y))      # 名字讀不出來才用固定位置附近的按鈕（負號表示沒把握）
    for go in range(3):
        if look()[0] == 'strat': ui.tap(172, 440, 1.4)      # 上次沒點到，清單還開著：先關掉再開，捲動位置才會歸零
        ui.tap(176, 1496, 1.6)
        for _ in range(m if go < 2 else 0): ui.swipe(400, 1450, 400, 600, 900, .9)
        v = seek()
        for _ in range(0 if go < 1 else 3 if go < 2 else 9):      # 前面沒找到就一段一段往下捲著找
            if v and v > 0: break
            ui.swipe(400, 1300, 400, 850, 900, .9); v = seek()
        ui.tap(905, abs(v) if v else y, 1.5); im = ui.shot()
        if label(im) == SNAME[sid]: return
    bail(im, '兵法選不到 %s（目前 %s）' % (SNAME[sid], label(im)))


# ---- 佈陣 ----
def chk_level(im, stage, used):
    """佈陣頁的「已用／上限」：上限跟著我方等級走，和算出來的不符代表等級沒照規則升（例如停在 76 級），要停下來重新模擬。"""
    want, bad, m = R.cap(stage), [], None
    for _ in range(4):
        t = ''.join(z[0] for z in ui.ocr(im.crop((690, 1395, 960, 1465)))).replace(' ', ''); m = re.search(r'(\d{1,3})/(\d{3})$', t) or re.search(r'(\d{1,3})/(%d)\d$' % want, t)      # 邊框偶爾被讀成多一位數（171 → 1714）
        if m and int(m.group(2)) == want: break
        if m: bad.append(m.group(2))
        if len(bad) >= 2 and bad[-1] == bad[-2]: bail(im, '等級不符：第 %d 關應是 Lv%d、統率上限 %d，畫面是 %s' % (stage, R.my_level(stage), want, bad[-1]))
        time.sleep(1); im = ui.shot()
    else: say('  統率上限讀不到，這關沒核對到等級：%s' % t); return
    if int(m.group(1)) != used: say('  統率用量畫面 %s、算的是 %d' % (m.group(1), used))
    if stage % 5 == 1: say('  等級核對：第 %d 關 Lv%d，畫面統率上限 %d，相符' % (stage, R.my_level(stage), want))


def set_team(want, sid, own, stage):
    """在關卡頁：把陣容改成 want（卡名依上場順序）與兵法 sid，保存後回到關卡頁。"""
    ui.tap(302, 1440, 1.0); k, im, a = wait({'editor'})
    if k != 'editor': bail(im, '進不了佈陣')
    cost = dict((n, R.cost(R.deck([(n, i)]))) for n, i in own); names = [n for n, _ in own]
    cur = ui.lineup(im, names); chg = False; fac = None      # fac＝選卡頁現在用哪個勢力篩選；同勢力的連著換，少切幾次
    out = sorted((n for n in cur if n and n not in want), key=lambda n: -cost[n]); add = sorted((n for n in want if n not in cur), key=lambda n: cost[n]); cap = R.cap(stage)
    while out or add:
        chg = True; room = cap - sum(cost[n] for n in cur if n)
        P = [(o, n) for o in out for n in add if cost[n] - cost[o] <= room] if len(out) <= len(add) else []; pair = max(P, key=lambda z: 2.4 * (ui.faction(z[1]) == fac) + 3.5 * (len(want) == 8 and None not in cur and cur.index(z[0]) == want.index(z[1])), default=None)      # 換上去不會超統率的一對；同勢力少切一次篩選（2.4 秒），直接換在該站的位置少拖一次（3.5 秒）
        if pair:
            o, n = pair; out.remove(o); add.remove(n); s = cur.index(o); ui.tap(*ui.SLOT[s], 1.2); ui.tap(195, 1615, .9)
        elif out:                                                # 要拿掉的比較多，或直接換會超統率：先卸下最貴的
            o, n = out.pop(0), None; s = cur.index(o); ui.tap(*ui.SLOT[s], 1.2); ui.tap(875, 1615, 1.5)
        else:
            n = next((x for x in add if ui.faction(x) == fac), add[0]); add.remove(n); s = cur.index(None); ui.tap(*ui.SLOT[s], 1.5)
        if n:
            if not ui.pick(n): bail(ui.shot('err_list'), '清單裡找不到 %s' % n)
            fac = ui.faction(n)
        for q in range(5):                                      # 中途只截八格那幾行、只和這次會出現的卡比（全部 70 張要 2.5 秒）；最後保存前會用全部的卡再核對一次
            im = ui.shot(rows=ui.EROWS); now = ui.lineup(im, [x for x in names if x in want or x in cur])
            if now[s] == n and sum(x is not None for x in now) == sum(x is not None for x in cur) + (n is not None) - (cur[s] is not None): break
            if n and q == 1 and ui.opened(n): ui.tap(540, 1615, .8)      # 「上場」那一下沒點到，大圖還開著
            else: time.sleep(.5)
        else:
            im = ui.shot(); now = ui.lineup(im, names)
            if now[s] != n: bail(im, '第 %d 格應為 %s，實際 %s' % (s + 1, n, now))
        cur = now
    occ = [i for i in range(8) if cur[i]]
    for j, i in enumerate(occ):
        if cur[i] != want[j]:
            q = cur.index(want[j]); chg = True; ui.swipe(*ui.SLOT[q], *ui.SLOT[i], 600, .5)
            for _ in range(4):
                im = ui.shot(rows=ui.EROWS); cur = ui.lineup(im, want)
                if cur[i] == want[j] and len(set(cur) - {None}) == len(want): break
                time.sleep(.5)
            if cur[i] != want[j]: bail(im, '換位失敗 %s' % cur)
    if label(ui.shot()) != SNAME[sid]: set_strategy(sid); chg = True
    im = ui.shot(); cur = [n for n in ui.lineup(im, names) if n]
    if cur != list(want) or label(im) != SNAME[sid]: bail(im, '佈陣核對不符 %s' % cur)
    chk_level(im, stage, sum(cost[n] for n in want))
    if chg:
        ui.tap(810, 1527, 1.0); k, im, a = wait({'saved'}, 6)
        if k != 'saved': bail(im, '保存沒有成功訊息')
        ui.tap(540, 1650, .8)
    ui.tap(172, 384, 1.0); k, im, a = wait({'stage'})
    if k != 'stage': bail(im, '佈陣後回不到關卡頁')


# ---- 銘文 ----
from offer import off_names


def do_ins(im, d, stage, secs):
    opts, M = [], off_names(stage); K = list(M)
    for k in range(5):
        x = 62 + 194 * k; r, n, t = ui.read_name(im.crop((x + 6, 975, x + 168, 1038)), K)
        opts.append(M[n] if r > .99 else None)
    for k in range(5):
        if opts[k] is None:                             # 小字讀不準就點開看
            ui.tap(148 + 194 * k, 1006, 1.3); a = ui.shot(); t = [ui.T2S(z[0]) for z in ui.ocr(a.crop((160, 900, 960, 1200)))]
            r, n, _ = ui.read_name(a.crop((440, 948, 640, 1000)), K)
            if r < .99: n = max((q for q in K if any(q in z for z in t)), key=len, default=None)
            ui.tap(716, 1370, 1.2)
            if n is None: bail(a, '第 %d 個銘文讀不出：%s' % (k + 1, t))
            opts[k] = M[n]
    ow, op5 = [tuple(x) for x in d['owned']], list(dict.fromkeys(opts)); B.limit(d, stage)
    q = None
    if stage >= 36:                                     # 後段：連沒上場的卡一起考慮
        BUSY.write_text('ins')
        try:
            mod = planpick if stage > 224 else inslate if stage >= 107 else inswide      # 第 225 關起照「計畫湊齊後能省幾次」挑（planpick.py）；算不出來就退回舊方法
            try: q = (planpick.quick if QUICK and mod is planpick else mod.choose)(ow, op5, stage)
            except Exception as x:
                if mod is not planpick: raise
                say('  計畫版挑銘文出錯，改用舊方法：', repr(x)[:200]); mod = inslate; q = mod.choose(ow, op5, stage)
        finally: BUSY.unlink(missing_ok=True)
        if q: say('  銘文：第 %d 關%s' % (q[0], mod.choose.info))
    T, r = q or (B.choose_ins_lib(ow, op5, stage) if stage >= 11 else None) or B.choose_ins(ow, op5, stage, secs)
    base = next(p for p, i, n, o in r if i == '-')
    r = [x for x in r if x[1] != '-']; p, i, n, old = r[0]
    say('第%d關前銘文' % stage, '、'.join(opts), '→ 選', i, '給', n, '（原%s）' % (old or '無'), '第%d關池 %.1f%%→%.1f%%' % (T, 100 * base, 100 * p),
        '次選 ' + '；'.join('%s→%s %.1f%%' % (x[1], x[2], 100 * x[0]) for x in r[1:3]))
    do_ins.why = getattr(mod.choose, 'why', '') if q and stage >= 107 else ''
    if do_ins.why: say('  理由：', do_ins.why)
    ui.tap(148 + 194 * opts.index(i), 1006, 1.4); a = ui.shot(); t = ''.join(ui.T2S(z[0]) for z in ui.ocr(a.crop((160, 900, 960, 1200))))
    r2, n2, _ = ui.read_name(a.crop((440, 948, 640, 1000)), K)
    if not (M.get(n2) == i and r2 > .99 or i.rstrip('!#*+') in t): bail(a, '銘文詳情不符：要 %s，讀到 %s / %s' % (i, n2, t))
    ui.tap(362, 1370, 1.8); equip(d, stage, i, n, opts)
    if do_ins.why and 'ins' in d['log'][-1] and 'to' in d['log'][-1]: d['log'][-1]['why'] = do_ins.why; B.save(d)


def equip(d, stage, i, n, opts):
    """選卡清單（已鎖定銘文 i）裡把它裝給卡 n。"""
    old = dict((x, y) for x, y in d['owned'])[n]
    m = 4 + len(d['owned']) // 8                          # 一次捲兩排（8 張）
    if ui.set_filter(ui.shot(), ui.faction(n)) is None: say('  勢力篩選切不過去，改用全部慢慢找' if ui.show_all(ui.shot()) else '  勢力篩選切不過去')
    for q in range(2 * m):                              # 先往下找，再回頭往上找一輪
        a = ui.shot(); s, x, y = ui.locate(a, n)
        if s > .85 and 600 < y < 1480: break
        cand = max(locals().get('cand', (0,)), (s, q, x, y))
        ui.swipe(*((540, 1400, 540, 1400 - 2 * ui.GDY) if q < m else (540, 800, 540, 800 + 2 * ui.GDY)), 700, .9)
    else: bail(a, '裝銘文時找不到 %s（最像的 %.2f）' % (n, cand[0]))
    b0 = a; ui.tap(x, y, 1.3); a = ui.shot(); t = ''.join(ui.T2S(z[0]) for z in ui.ocr(ui.white(a.crop((120, 850, 960, 960)), 2, 190)))
    if '确定' not in t and '装上' not in t: bail(a, '沒有出現裝銘文確認：%s' % t)
    rr, nn = ui.match(t.replace('确定为', '').split('装上')[0], [z for z, _ in d['owned']])
    if nn != n:                                         # 名字只讀出一部分時：讀到的字要都在卡名裡，而且卡面比其他同樣符合的持牌更像
        z = t.replace('确定为', '').split('装上')[0]; ok = lambda q: z and all(ch in q for ch in z); f = lambda q: ui.same(b0, (x - 94, y - 142, x + 94, y + 142), q)
        if not (ok(n) and f(n) > .85 and all(f(q) < f(n) - .15 for q, _ in d['owned'] if q != n and ok(q))): bail(a, '確認視窗卡名不符：要 %s，讀到 %s' % (n, t))
    ui.tap(350, 1094, 1.8)
    for z in d['owned']:
        if z[0] == n: z[1] = i
    d['log'].append(dict(stage=stage, ins=i, to=n, old=old, opts=opts)); B.save(d)


# ---- 找陣容 ----
def lib_seeds(d, o, lid):
    out = []
    pos = {n: k for k, (n, _) in enumerate(o.owned)}
    for e in d['log'][::-1]:
        if 'deck' in e and (e.get('lid') == lid or len(out) < 12):
            t = tuple(pos[n] for n in e['deck'] if n in pos); out.append((t, e['sid'], 0))
    if o.stage > 100:
        import draft
        out = [(tuple(pos[n] for n in t), sid, 0) for t, sid in draft.own_teams(d['owned'], lid)] + out
    return [c for c in dict.fromkeys(out) if o.ok(c[0])][:30]


QUICK = (R.WORK / 'quick').exists()       # 求快：現有的牌已經夠到第 400 關（估期望第 455 關），少算一點、多用重置，換時間（2026-12-27 13:20 使用者指示）
BUSY = R.WORK / 'busy'                    # 有這個檔時背景陣容庫暫停，讓出手機


def secs_of(c, cur, sid):
    """把佈陣從 cur（卡的編號順序）、兵法 sid 改成候選 c 大約要幾秒：照 set_team 的做法數換幾張、換幾次位、要不要換兵法。完全一樣就 0。"""
    want = list(c[0]); now = list(cur); out = [i for i in now if i not in want]; add = [i for i in want if i not in now]; n = len(add) + max(0, len(out) - len(add))
    for x in sorted(add, key=lambda x: not (want.index(x) < len(now) and now[want.index(x)] in out)):
        q = want.index(x)
        if q < len(now) and now[q] in out: out.remove(now[q]); now[q] = x
        elif out: now[now.index(out.pop())] = x
        else: now.append(x)
    now = [i for i in now if i not in out]; m = 0
    for j in range(len(want)):
        if now[j] != want[j]: q = now.index(want[j]); now[q], now[j] = now[j], now[q]; m += 1
    return 0 if not (n or m or c[1] != sid) else 14 + 10 * n + 4 * m + 14 * (c[1] != sid)


NEAR = (.005, .0001)                      # 找省時間的隊：勝率最多讓 0.5 個百分點，再加上每省 1 秒 0.01 個百分點


def near(o, r, e, stage, NEAR=NEAR):
    """幾隊差不多穩時，挑排起來最省時間的：現在佈陣上的隊直接用最省，其次是換一張、換兵法。2026-12-27 量到：完全不動的關 22 秒打完，換 1～7 張的要 75～145 秒。"""
    pos = {n: i for i, (n, _) in enumerate(o.owned)}; cur = tuple(pos[n] for n in e['deck'] if n in pos); sid = e['sid']; ok = lambda c: o.ok(c[0]) and (stage % 5 == 0 or sum(o.c[i] for i in c[0]) <= o.cap - 2)
    b0 = r[0][1]; T = [c for _, c in r[:5]] + o.top(8); new = list(dict.fromkeys(i for c in T for i in c[0] if i not in cur)); ss = list(dict.fromkeys([sid, b0[1]]))
    V = [(cur, s, 0) for s in o.sids] + [(cur[:j] + (i,) + cur[j + 1:], s, 0) for i in new for j in range(len(cur)) for s in ss] + [c for _, c in r] + o.top(40); V = [c for c in dict.fromkeys(V) if ok(c)]
    o.eval(V, 60, 43); t = {c: secs_of(c, cur, sid) for c in V + [b0]}; w = lambda c, k: o.stat[(c, k)][0] / o.stat[(c, k)][1]
    K = sorted(V, key=lambda c: -(w(c, 43) - NEAR[1] * t[c]))[:8]; K += [c for c in ((cur, sid, 0),) if ok(c) and c not in K]; o.eval(K + [b0], 1000, 42);      # 現在佈陣上的隊一定要細打：粗打只有 60 場，幾百隊裡總有幾隊剛好運氣好，會把它擠掉（2026-12-27 第 338 關重打時發生）
    G = [c for c in K if w(c, 42) >= w(b0, 42) - NEAR[0] - NEAR[1] * max(0, t[b0] - t[c])]
    b = max(G + [b0], key=lambda c: w(c, 42) - NEAR[1] * t[c])
    if t[b] < t[b0]: say('  改用省時間的隊：%.1f%% → %.1f%%，排陣約 %d → %d 秒' % (100 * w(b0, 42), 100 * w(b, 42), t[b0], t[b])); return [(w(b, 42), b)] + [x for x in r if x[1] != b]
    return r


def find_team(d, stage, lid, secs):
    """先用陣容庫當種子快搜；不夠穩就加深。回傳 (Opt, [(勝率, 候選)...])。"""
    BUSY.write_text(str(time.time()))
    try:
        T = R.virtual(stage)                                   # 模擬用的關數：敵方等級和公式不同時換成等價的公式關數（rogsim.virtual）
        o = (fast.Fast if stage > 100 else opt.Opt)([tuple(x) for x in d['owned']], T, [lid], tag='ft'); seeds = list(dict.fromkeys(libd.seeds(o, lid) + lib_seeds(d, o, lid)))
        left = d.get('left') or {'刷新': 10, '重置': 10}
        if QUICK: import to_goal; secs = min(secs, 5)
        r = o.search(seeds=seeds, wide=200, secs=secs, final=400) if stage > 100 else o.search(seeds=seeds, iters=12, wide=260, per0=10, secs=secs, final=400, quiet=True)
        alt = None
        for b in ((40,) if stage < 30 else (45, 110) if stage < 60 else (60, 180) if stage < 101 else (40, 100, 200, 300)):
            if QUICK and (b > 40 or not to_goal.deeper(stage, r[0][0], left)): break      # 求快：重置還多時輸一場只多花約 45 秒，不深搜；重置剩少了 to_goal 會自動變嚴
            if r[0][0] >= (.93 if stage < 30 else .965 if stage < 166 else .955 if b == 40 else .88): break      # 2026-12-27：剩下的時間變成限制，九成五以上不再加深、九成附近只加深 40 秒（之前 100 秒那次幾乎都是 0）
            if stage > 100 and alt is None:                       # 別組敵陣的好隊、別的兵法拿來互試，免得一直卡在同一種打法
                pos = {n: i for i, (n, _) in enumerate(o.owned)}; X = cross.cross([tuple(x) for x in o.owned], T, lid, keep=24); alt = [(tuple(pos[n] for n in t), s, 0) for _, t, s in X]
                say('  互試別組好隊：最好 %.0f%%（兵法%d）' % (100 * X[0][0], X[0][2]))
            o2, q = fast.deep(o.owned, T, lid, b, seeds=[c for _, c in r] + seeds, alt=alt) if stage > 100 else deepw.deep(o.owned, stage, lid, b, seeds=[c for _, c in r] + seeds)
            say('  加深 %d 秒 %.1f%% → %.1f%%（%s）' % (b, 100 * r[0][0], 100 * q[0][0], o2.info)); up = q[0][0] - r[0][0]; r = q if up > 0 else sorted(r + q, key=lambda x: -x[0])
            if up < .006 and (r[0][0] >= (FLOOR if stage < 166 else .7) or b >= 100): break                 # 幾個起點都到頂了，再加深也沒用（2026-12-26 統計第 206～232 關：前 40 秒沒進步的，再加 100 秒也都是 0，白花 2 分鐘的電）
            if stage > 100 and r[0][0] < {40: .06, 100: .2}.get(b, 0): break      # 差太多，再搜也到不了該打的勝率，省下電力直接考慮刷新
        if stage > 160 and r[0][0] < (.47 if QUICK else .8):                      # 難隊再從低關數爬一次坡（climb.py），找直接搜尋跳不過去的打法
            own = [tuple(x) for x in o.owned]; pos = {n: i for i, (n, _) in enumerate(own)}; st = sorted({max(105, T - k) for k in (50, 34, 20, 9, 0)})
            q = climb.climb(own, lid, 15, tag='fc', say=lambda *x, **k: None, steps=st, extra=[([own[i][0] for i in c[0]], c[1]) for _, c in r[:6]])
            z = [(tuple(pos[n] for n, _ in x[2]), x[3], 0) for x in q if x[0] >= T - 9]; o.eval(z + [r[0][1]], 1000, 42); f = lambda c: o.stat[(c, 42)][0] / o.stat[(c, 42)][1]
            say('  爬坡 %s｜這關 %.1f%% → %.1f%%' % (' '.join('%d:%.0f' % (x[0], 100 * x[1]) for x in q), 100 * f(r[0][1]), 100 * max([f(c) for c in z] + [0])))
            if z and max(map(f, z)) > f(r[0][1]): b = max(z, key=f); r = [(f(b), b)] + r
        # 下一關前要裝銘文：上陣的卡加統率不能超上限，所以勝率差不多時選留 2 點空位的隊
        if stage % 5 and sum(o.c[i] for i in r[0][1][0]) > o.cap - 2 and r[0][0] >= .9:
            ks = [c for c in o.top(400) if sum(o.c[i] for i in c[0]) <= o.cap - 2 and o.stat[c][1] >= 10][:24]
            ks += [(c[0][:j] + c[0][j + 1:], c[1], c[2]) for _, c in r[:3] for j in range(len(c[0]))]
            ks = [c for c in dict.fromkeys(ks) if o.ok(c[0])]; o.eval(ks, 200, 41); z = sorted(ks, key=lambda c: -o.stat[(c, 41)][0])[:4]
            o.eval(z + [r[0][1]], 1000, 42); f = lambda c: o.stat[(c, 42)][0] / o.stat[(c, 42)][1]
            if z:
                b = max(z, key=f)
                if f(b) >= f(r[0][1]) - .008: r = [(f(b), b)] + r
        # 幾隊差不多穩時，挑排起來最省時間的
        e = next((x for x in d['log'][::-1] if 'deck' in x), None)
        if e and r[0][0] >= (.6 if QUICK else .9): r = near(o, r, e, stage, to_goal.slack(stage, r[0][0], left) if QUICK else NEAR)
        return o, r
    finally: BUSY.unlink(missing_ok=True)


def enemy(im, stage):
    """關卡頁 → (敵陣編號, 8 個實際卡牌編號, 說明)。頭像比對為主，標題的敵將名當核對。"""
    L = R.level_ids(stage); S = {l: R.slot_ids(l) for l in L}
    f = faces.read(im, {str(i) for v in S.values() for q in v for i in q}); Q = faces.unknown(im); ids = [0 if Q[q] else int(k) for q, (_, k) in enumerate(f)]      # 0＝畫面上是「？」
    NOART = {150}                                       # 魔*王越 在安裝檔裡沒有頭像：那格比不出來就當作是它
    one = lambda v, q: len(v[q]) > 1 if Q[q] else ids[q] in v[q] and f[q][0] > .8 or f[q][0] <= .8 and bool(v[q] & NOART)
    hit = {l: sum(one(v, q) for q in range(len(v))) / len(v) for l, v in S.items()}; lid = max(hit, key=lambda l: hit[l])
    ids = [150 if not Q[q] and f[q][0] <= .8 and 150 in S[lid][q] else ids[q] for q in range(len(S[lid]))]
    c = im.crop((385, 385, 695, 475)); best = (0, '', '')
    for v in (c, ui.white(c, 2, 200), ui.white(c, 3, 180), c.resize((620, 180)), ui.white(c, 1, 200)):
        t = ''.join(ui.T2S(z[0]) for z in ui.ocr(v)).replace('屛', '屏'); r, n = ui.match(t, list(dict.fromkeys(R.ROG[l].get('name') for l in L))); best = max(best, (r, n or '', t))
        if best[0] > .99: break
    why = '頭像 %d%% 符合 %s(%d)，標題讀到「%s」' % (100 * hit[lid], R.ROG[lid].get('name'), lid, best[2])
    if hit[lid] < .99 and not (hit[lid] >= .7 and best[1] == R.ROG[lid].get('name') and best[0] > .5): return None, ids, why
    if sum(h == hit[lid] for h in hit.values()) > 1: return None, ids, why + '，有兩組以上同樣符合'
    return lid, ids, why


def fight(start=True, stage=None):
    if start: ui.tap(742, 1440, 2.5)
    t = time.time(); seen = not start; odd = 0; fight.live = None
    while time.time() - t < 150:
        k, im, a = look()
        if k in ('win', 'lose'): return k, im
        if k == 'nostam': bail(im, '體力不足')
        if k == 'battle':
            seen = True; fight.live = im if fight.live is None else fight.live; ui.tap(904, 1710, .8)      # 留一張戰鬥中的畫面：勝負畫面常被跳過鍵關掉，敵方等級改從這張讀
        elif k == 'map' and stage and maxstage(im, stage) == stage: return 'win', im      # 勝利畫面被跳過鍵關掉了，用最大關數確認
        elif k == 'map' and stage and seen and maxstage(im, stage - 1) == stage - 1: return 'lose', im      # 失敗畫面被跳過鍵關掉了
        elif k in ('stage', 'map') and time.time() - t > 12:
            odd += 1                                        # 勝利畫面剛被關掉、地圖還在動時會讀不到最大關數，多看幾次再放棄（2026-12-26 第 201 關）
            if odd >= 6: bail(im, '沒有進入戰鬥')
            time.sleep(1)
        else: time.sleep(.4)
    bail(im, '戰鬥逾時')


def foe_level(im):
    """勝負畫面左上角的敵方等級「LV.268」；幾種讀法裡有兩種以上讀到同一個三位數才算，否則回 None。"""
    e = im.point(lambda v: min(255, int(v * 2.6))); c = e.crop((80, 176, 232, 216)); r = im.crop((80, 176, 232, 216)); g = []      # 勝負畫面會變暗所以要調亮；戰鬥中的畫面不暗，用原圖
    for v in (ui.white(c, 3, 170), ui.white(c, 4, 150), c.resize((c.width * 2, c.height * 2)), c.resize((c.width * 4, c.height * 4)), ui.white(c, 3, 200), ui.white(r, 3, 200), ui.white(r, 4, 170), r.resize((r.width * 3, r.height * 3)), r.resize((r.width * 4, r.height * 4))):
        for z in ui.ocr(v):
            x = ''.join(ch for ch in z[0].replace('O', '0').replace('o', '0') if ch.isdigit())
            if len(x) == 3: g.append(int(x))
    return max(set(g), key=g.count) if g and max(g.count(q) for q in set(g)) >= 2 else None


def live_level(im):
    """戰鬥中的畫面讀敵方等級：左上角「LV.346」只留最白的字（白髮的頭像會干擾），再用城牆數字對一次（第 90 級後城牆＝87000＋3000×(等級－90)）。兩次以上一樣才算，否則回 None。"""
    if im is None: return None
    r, c, g = im.crop((80, 176, 232, 216)), im.crop((280, 205, 470, 275)), []
    for v in (ui.white(r, 3, 235), ui.white(r, 3, 245), ui.white(r, 4, 250), ui.white(r, 4, 240)):
        x = ''.join(ch for z in ui.ocr(v, 'one') for ch in z[0].replace('O', '0').replace('o', '0') if ch.isdigit())
        if len(x) == 3: g.append(int(x))
    for k in (1.5, 2, 2.5, 3):
        for z in ui.ocr(c.resize((int(c.width * k), int(c.height * k)))):
            x = ''.join(ch for ch in z[0].replace('O', '0').replace('o', '0') if ch.isdigit())
            if 5 <= len(x) <= 7 and (int(x) - 87000) % 3000 == 0 and int(x) > 87000: g.append(90 + (int(x) - 87000) // 3000)
    return max(set(g), key=g.count) if g and max(g.count(q) for q in set(g)) >= 2 else None


def finish(d, res, im, n, t0):
    e = d.pop('pending'); e.update(win=int(res == 'win'), t=time.strftime('%m-%d %H:%M')); d['log'].append(e); B.save(d)
    im.save(ui.OUT + 'r%03d_%s.png' % (e['stage'], res))
    say('  →', '勝' if res == 'win' else '敗', '（本次第 %d 場，%.0f 秒）' % (n, time.time() - t0))
    if ui.state(im) == 'map' and getattr(fight, 'live', None) is not None: im = fight.live
    if getattr(fight, 'live', None) is not None: fight.live.save(ui.OUT + 'live_last.png')
    if e['stage'] > 101 and ui.state(im) != 'map':         # 核對敵方等級，和公式不同就改用實測值往後推（2026-12-26 第 166 關：公式少算一半的成長，把 72% 看成 100%）
        w = R.real_level(e['stage']); lv = live_level(getattr(fight, 'live', None)); lv = lv if lv and w - 5 <= lv <= w + 80 else foe_level(im)
        if lv and lv != w and w - 5 <= lv <= w + 80: R.saw_level(e['stage'], lv); say('  敵方等級改用實測：第 %d 關 Lv%d（公式是 Lv%d），第 %d 關起推估 Lv%d' % (e['stage'], lv, w, e['stage'] + 1, R.real_level(e['stage'] + 1)))
        elif lv == w: say('  敵方等級核對：Lv%d，相符' % lv)
    if res == 'win' and ui.state(ui.shot()) != 'map': ui.tap(540, 1500, 1.8)
    return res == 'win'


def left_of(im, kind):
    """讀地圖上「刷新(N)」「重置(N)」的剩餘免費次數；讀不到回 None。"""
    c = im.crop((590, 540, 792, 600) if kind == '刷新' else (828, 540, 1032, 600)); g = []
    for v in (c, c.resize((c.width * 2, c.height * 2)), ui.white(c, 2, 190), ui.white(c, 3, 170), ui.white(c, 4, 200)):
        x = ''.join(ch for z in ui.ocr(v) for ch in z[0] if ch.isdigit())
        if x and int(x) <= 10: g.append(int(x))
    return max(set(g), key=g.count) if g else None


def yuanbao(im):
    """右上角的元寶數量（主頁、地圖都有這條，被彈窗蓋暗也讀得到）。讀到兩次以上的才算；尾數常被吃掉（14700 讀成 147），所以取位數最多的那個。讀不到回 None。"""
    g = []
    for box, ks, yel in (((866, 194, 984, 232), (2, 3, 4), 1), ((850, 180, 1002, 246), (2, 3), 1), ((862, 190, 1000, 236), (3, 4), 0)):
        c = im.crop(box); V = [c.resize((c.width * k, c.height * k), Image.LANCZOS) for k in ks]
        if yel:                                             # 只留黃色的字
            q = np.asarray(c).astype(int); w = Image.fromarray(np.where((q[..., 0] > 150) & (q[..., 1] > 120) & (q[..., 2] < 120) & (q[..., 0] - q[..., 2] > 70), 0, 255).astype('uint8'))
            w = w.resize((w.width * 3, w.height * 3), Image.LANCZOS); p = Image.new('L', (w.width + 80, w.height + 80), 255); p.paste(w, (40, 40)); V.append(p.convert('RGB'))
        for v in V:
            x = ''.join(ch for z in ui.ocr(v, 'one') for ch in z[0].replace('O', '0').replace('o', '0') if ch.isdigit())
            if x: g.append(int(x))
    z = [x for x in set(g) if g.count(x) >= 2]; return max(z, key=lambda x: (len(str(x)), g.count(x))) if z else None


def bill(t):
    """視窗文字（簡體）要收什麼：('金券' 或 '元宝', 數量；讀不到數量是 None)；沒提到收費回 (None, 0)。「重玩」「重新開始」一定是收金券。"""
    for w in ('金券', '元宝'):
        if w in t:
            m = re.search(r'(\d+)[个枚张]?' + w, t) or re.search(w + r'\D{0,3}(\d+)', t); return w, int(m[1]) if m else None
    return ('金券', None) if any(w in t for w in ('重玩', '重新开始', '购买', '花费')) else (None, 0)


COST = R.WORK / 'cost.jsonl'                               # 每次按刷新、重置的花費（使用者 2026-12-26 14:30：要吃元寶就記下來，要吃金券就停下來問）


def note_cost(kind, stage, text, before, after, what):
    r = dict(t=time.strftime('%m-%d %H:%M:%S'), kind=kind, stage=stage, popup=text[:80], yuanbao=[before, after], what=what)
    with open(COST, 'a', encoding='utf-8') as f: f.write(json.dumps(r, ensure_ascii=False) + '\n')
    say('  花費紀錄：第 %d 關%s，元寶 %s → %s，%s' % (stage, kind, before, after, what))


def spend(kind, d, stage):
    """在地圖上用一次免費的刷新或重置。次數要和紀錄相符，視窗文字要對；按之前和之後的元寶都記進 COST，視窗說要收元寶或金券就先取消、記下來。"""
    left = d.setdefault('left', {'刷新': 10, '重置': 10}); im = ui.shot(); n = left_of(im, kind)
    if n != left[kind] or n <= 0: bail(im, '%s 次數讀到 %s，紀錄是 %s' % (kind, n, left[kind]))
    y0 = yuanbao(im)
    ui.tap(690 if kind == '刷新' else 928, 568, 1.6); k, im, a = look(); im.save(ui.OUT + '%s_popup.png' % ('refresh' if kind == '刷新' else 'reset'))
    c = im.crop((120, 730, 960, 1190)); V = [''.join(ui.T2S(z[0]) for z in ui.ocr(v)) for v in (c, c.resize((1680, 920)), ui.white(c, 2, 190), ui.white(c, 3, 170))]; t, one = ''.join(V), max(V, key=len)
    want = '刷新当前关卡' if kind == '刷新' else '重置探地牢'                      # 免費時的視窗原文（2026-12-12 截圖）：確定刷新當前關卡？／是否要重置探地牢？
    cur, num = bill(t)
    if cur:                                                 # 要收費：一律先按取消、記下來。收金券要停下來問使用者
        ui.tap(728, 1094, 1.2); note_cost(kind, stage, one, y0, yuanbao(ui.shot()), '視窗說要收%s %s，已按取消' % ({'元宝': '元寶'}.get(cur, cur), '（數量沒讀到）' if num is None else num))
        bail(im, ('要收金券，停下來問使用者：' if cur == '金券' else '要收元寶，已記下並取消：') + t[:80])
    if k != 'confirm' or want not in t:
        if k == 'confirm': ui.tap(728, 1094, 1.2)
        bail(im, '%s 視窗不對（%s）：%s' % (kind, k, t[:80]))
    if not (R.WORK / ('ok_refresh' if kind == '刷新' else 'ok_reset')).exists(): bail(im, '第一次用%s，視窗停在畫面上等人看：%s' % (kind, t[:80]))
    ui.tap(350, 1094, 2.2); k, im, a = wait({'map'}, 8); n2 = left_of(im, kind)
    if k != 'map' or n2 != n - 1: bail(im, '%s 之後畫面不對（%s，剩 %s）' % (kind, k, n2))
    y1 = yuanbao(im); paid = y0 is not None and y1 is not None and y1 < y0
    left[kind] = n - 1; d.setdefault('spent', []).append(dict(kind=kind, stage=stage, t=time.strftime('%m-%d %H:%M'), yuanbao=[y0, y1])); B.save(d)
    say('  用掉一次免費%s，剩 %d 次' % (kind, n - 1))
    note_cost(kind, stage, one, y0, y1, '視窗沒說要收費，元寶卻少了 %d' % (y0 - y1) if paid else '免費' if y0 is not None and y0 == y1 else '元寶變多了（別的獎勵）' if y0 is not None and y1 is not None else '元寶沒讀到，要人工核對')
    if paid: bail(im, '%s沒說要收費，元寶卻少了 %d，停下來查' % (kind, y0 - y1))


def close_lose():
    """關掉失敗畫面回到地圖。"""
    for y in (1500, 1500, 1400, 1650, 1300):
        k, im, a = look()
        if k == 'map': return
        ui.tap(540, y, 1.5)
    k, im, a = wait({'map'}, 6)
    if k != 'map': bail(im, '失敗後回不到地圖')


def maxstage(im, want=None):
    """讀地圖上的「最大關數」；幾種讀法裡有一種等於 want 就算相符。"""
    g = []
    for v in (im.crop((40, 545, 320, 600)), ui.white(im.crop((40, 545, 320, 600)), 2, 190), ui.white(im.crop((40, 545, 320, 600)), 3, 160), im.crop((150, 540, 330, 605)).resize((540, 195))):
        x = ''.join(ch for z in ui.ocr(v) for ch in z[0] if ch.isdigit())
        if x: g.append(int(x))
        if want is not None and int(x or -1) == want: return want
    return max(set(g), key=g.count) if g else None


def again(d, im, stage):
    """輸了：用一次免費重置，回到同一關。同一關勝率九成以上卻輸兩次就停下查原因。"""
    bad = [e for e in d['log'] if e['stage'] == stage and not e.get('win') and e.get('p', 0) >= .9]
    if len(bad) >= 2: bail(im, '第 %d 關模擬九成以上卻輸了 %d 次，停下查原因' % (stage, len(bad)))
    if d.setdefault('left', {'刷新': 10, '重置': 10})['重置'] <= 0: bail(im, '重置用完了')
    close_lose(); spend('重置', d, stage)


def pace(d, stage):
    """照時間表放慢：WORK/pace.json＝[{"end": "2026-12-27 06:00", "last": 300}, {"end": "2026-12-27 21:00", "last": 350}]，每段把剩下的時間平均分給剩下的關數，
    還沒輪到就在地圖頁等，讓背景搜尋多算一點。回傳有沒有等過（等完要重看畫面）。沒有這個檔、或已超過最後一段就不等。"""
    f = R.WORK / 'pace.json'; told = False
    while f.exists() and not (R.WORK / 'pause').exists():
        try:
            C = json.load(open(f, encoding='utf-8')); c = next((x for x in (C if isinstance(C, list) else [C]) if stage <= x['last']), None)
            if c is None: return told
            end = time.mktime(time.strptime(c['end'], '%Y-%m-%d %H:%M'))
            t = max(time.mktime(time.strptime(c['end'][:5] + e['t'], '%Y-%m-%d %H:%M')) for e in d['log'][-12:] if 'win' in e)
        except Exception as x: say('  時間表讀不到，不等：', x); return told
        left = t + (end - t) / max(1, c['last'] - stage + 2) - 330 - time.time()      # 挑銘文、找陣容加打一場大約 5 分半（12/26 18:00 改用勢力篩選和計畫版挑銘文後）
        if left <= 0: return told
        if not told: say('  照時間表在地圖頁等 %.0f 分鐘，讓背景搜尋多算（這關分到 %.0f 分鐘）' % (left / 60, (end - t) / max(1, c['last'] - stage + 2) / 60)); told = True
        time.sleep(min(20, left + 1))
    return told


def rest(stage):
    """休息時段：WORK/rest.json＝{"from": "2026-12-26 23:00", "to": "2026-12-27 08:00"}，這段時間停在地圖頁、還沒打開下一次的五選一（讓隔天用更好的計畫挑）；時間到自動繼續，刪掉檔案就馬上繼續。回傳有沒有等過。"""
    f = R.WORK / 'rest.json'; told = False; at = lambda x: time.mktime(time.strptime(x, '%Y-%m-%d %H:%M'))
    while f.exists():
        try: c = json.load(open(f, encoding='utf-8')); a, b = at(c['from']), at(c['to'])
        except Exception as x: say('  休息時段讀不到，不休息：', x); return told
        if not a <= time.time() < b: return told
        if not told: say('  休息到 %s，停在第 %d 關前' % (c['to'], stage)); told = True
        time.sleep(min(20, b - time.time() + 1))
    return told


def main(maxn, stop, secs):
    d = B.load(); n = odd = 0; t0 = time.time()
    try:
        while True:
            k, im, a = wait({'map', 'ins', 'cards', 'stage', 'win', 'lose', 'battle', 'editor', 'strat', 'list', 'get', 'saved'}, 12)
            stage = 1 + max([e['stage'] for e in d['log'] if e.get('win')], default=0)
            if k in ('battle', 'win', 'lose') and 'pending' in d:        # 接手沒收尾的戰鬥
                res, im = (k, im) if k != 'battle' else fight(False, d['pending']['stage']); n += 1
                if not finish(d, res, im, n, t0): again(d, im, stage)
            elif k == 'map' and 'pending' in d and maxstage(im, d['pending']['stage']) == d['pending']['stage']: finish(d, 'win', im, n, t0)      # 已贏但還沒登記
            elif k == 'map':
                if n >= maxn or stage >= stop: say('到達本次上限，停在第 %d 關前' % stage); break
                u = d.setdefault('fuel', dict(v=191, n=len(d['log']))); est = u['v'] - 2 * sum('win' in e for e in d['log'][u['n']:])      # 帳面體力（不計自然恢復，只會低估）
                if est < 10:                                # 帳面快沒了，而且畫面也讀到很低，才吃體力丸
                    f = stamina(im)
                    if f is not None and f < 14: refuel(3); d['fuel'] = dict(v=f + 60, n=len(d['log'])); B.save(d); continue
                    if f is not None: d['fuel'] = dict(v=f, n=len(d['log'])); B.save(d)
                if stage > 100 and not libd.power():        # 模擬用的手機電量太低就停下來充電，免得它自己降速或關機
                    say('  手機電量 %s%%，先停下來充電' % libd.battery())
                    while not libd.power(): time.sleep(60)
                    say('  手機電量 %s%%，繼續' % libd.battery()); continue
                if stage > 100 and (rest(stage) or pace(d, stage)): continue
                g = maxstage(im, stage - 1)
                if g is not None and g != stage - 1: bail(im, '最大關數讀到 %s，與紀錄的第 %d 關不符' % (g, stage))
                ui.tap(*((795, 1358) if stage % 2 else (278, 1364)), 1.3)
            elif k == 'ins': do_ins(im, d, stage, 11)
            elif k == 'cards':
                import autopick, pickcards as K
                stage, ts, im = K.read_offer(d); f = [t[0] for t in ts]
                if (len(ts) == 5) != (stage > 100): bail(im, '候選張數 %d 與第 %d 關不符' % (len(ts), stage))
                w, rk = autopick.single(f, stage) if len(ts) == 5 else autopick.evaluate(f, stage); say('  選卡：', '、'.join(w)); K.take(d, stage, ts, w)
                if len(ts) == 5: say('  理由：', autopick.single.why); d['log'][-1]['why'] = autopick.single.why; B.save(d)
            elif k == 'win': ui.tap(540, 1500, 1.5)
            elif k == 'saved': ui.tap(540, 1650, .8)
            elif k == 'editor': ui.tap(172, 384, 1.5)
            elif k in ('strat', 'list'): ui.tap(172, 440, 1.5)
            elif k == 'stage':
                if (R.WORK / 'pause').exists(): say('停在第 %d 關的關卡頁（有暫停檔）' % stage); break
                im.save(ui.OUT + 's%03d.png' % stage, compress_level=1)          # 敵方頭像，之後分辨同名敵陣用
                lid, seen, why = enemy(im, stage)
                if lid is None: bail(im, '認不出敵陣：' + why)
                name = R.ROG[lid].get('name'); rnd = [q for q, c in enumerate(R.ROG[lid].find('Battle')) if c.findall('RandomCard')]
                if rnd: say('  隨機卡：', '、'.join(R.NAME.get(seen[q], '？') for q in rnd)); R.see(lid, seen)      # 只針對這次實際出現的卡
                try: o, rows = find_team(d, stage, lid, secs)
                finally: R.see()
                p, c = rows[0]; deck = [x[0] for x in o.names(c)]
                say('第%d關 %s(%d) %.1f%% %s' % (stage, name, lid, 100 * p, o.text(c)))
                if p < FLOOR:                               # 打還是刷新：平常比較期望還能過幾關；求快時比較過得了第 400 關的機率
                    left = d.setdefault('left', {'刷新': 10, '重置': 10})
                    if QUICK:
                        import to_goal
                        a, b = to_goal.advise(stage, p, left['重置'], left['刷新']) or (p, .5); a, b = (0, 1) if p < .5 and left['刷新'] else (a, b - 45 * to_goal.SEC if left['刷新'] else 0.)      # 刷新要多花約 45 秒，好處要大過這段時間才刷新
                        say('  打 → 過得了第 400 關 %.1f%%；刷新 → %.1f%%（剩重置 %d、刷新 %d）→ %s' % (100 * a, 100 * b, left['重置'], left['刷新'], '刷新' if b > a else '打'))
                    else:
                        a, b, th = decide.advise(stage, p, left['重置'], left['刷新'], .01)
                        say('  打 → 期望再過 %.1f 關；刷新 → %.1f 關；門檻 %.0f%%（剩重置 %d、刷新 %d）→ %s' % (a, b, 100 * th, left['重置'], left['刷新'], '刷新' if b > a else '打'))
                    if b > a:
                        ui.tap(172, 440, 1.5); k, im, a = wait({'map'}, 8)
                        if k != 'map': bail(im, '回不到地圖')
                        d.setdefault('skipped', []).append(dict(stage=stage, lid=lid, p=round(p, 3))); spend('刷新', d, stage); continue
                note = ''
                try: note = reason.text(o.names(c), c[1], R.virtual(stage), lid) if stage > 100 else ''
                except (SystemExit, Exception) as e: say('  理由算不出來', e)
                if note: say('  理由：', note)
                set_team(deck, c[1], [tuple(x) for x in d['owned']], stage)
                d['pending'] = dict(stage=stage, lid=lid, p=round(p, 3), sid=c[1], deck=deck, ins=[x[1] for x in o.names(c)], why=note); B.save(d)
                res, im = fight(stage=stage); n += 1
                if not finish(d, res, im, n, t0): again(d, im, stage)
            elif '获得' in a:                               # 過關獎勵，點空白處關閉；50 的倍數關和第 400 關後留圖（寶箱開出什麼、之後還有沒有獎勵）
                if stage > 340 and ((stage - 1) % 50 == 0 or stage > 401): im.save(ui.OUT + 'reward_%03d_%s.png' % (stage - 1, time.strftime('%H%M%S')))
                say('  獎勵視窗', a[:60]); ui.tap(540, 1400, 1.2)
            else:
                odd += 1                                    # 可能是動畫途中，等一下再看
                if odd >= 4: bail(im, '不認得的畫面：' + a[:120])
                time.sleep(1.5); continue
            odd = 0
    except Stop as e: say('停止：', e)


if __name__ == '__main__': main(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3]) if len(sys.argv) > 3 else 9)
