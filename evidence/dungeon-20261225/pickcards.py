"""選卡視窗：讀出候選，或依名稱選卡。用法：python pickcards.py read | python pickcards.py take <關數> <卡A> [卡B]"""
import sys, time
import ui, auto as A, brain as B, rogsim as R


def tiles(im, names):
    """候選圖示（5 欄）。回傳 [(卡名, 相似度, x, y)]；找每格左上角亮框的列位置。"""
    n = 8 if ui.np.asarray(im.crop((74, 1106, 226, 1142)).convert('L')).std() > 15 else 5          # 5 張時這裡是空白底板
    y0 = 826 if n == 8 else 920
    return [(r[0], r[1], r[3], r[4], r[2]) for r in ui.read_tiles(im, y0, n, names)]


SK = {}
def skills():
    """卡名 → 技能名（五階數字去掉），用來在詳情頁認卡。"""
    if not SK:
        import csv
        for r in csv.DictReader(open('../dungeon-20261214/pool-lv56.csv', encoding='utf-8')):
            SK[r['名稱']] = [x.split('：')[0].strip().rstrip('0123456789') for x in r['技能'].split('／')]
    return SK


def by_detail(im, names):
    """詳情頁：用技能名與「某某專屬技」認卡，回傳 (命中數, 卡名, 文字)。"""
    t = ''.join(ui.T2S(z[0]) for v in (im.crop((60, 1140, 1040, 1520)), im.crop((60, 1140, 1040, 1520)).resize((1960, 760))) for z in ui.ocr(v))
    sc = sorted(((sum(s in t for s in skills().get(n, [])) + 2 * (n + '专属' in t), n) for n in names), reverse=True)
    return sc[0][0], (sc[0][1] if sc[0][0] >= 2 and sc[0][0] > sc[1][0] else None), t


BX = (18, 46, 156, 120)                                     # 小圖裡只取臉：避開外框、上方星星和下方卡名


def small(im, ts, names):
    """用小圖認候選，不必點進去看大圖（使用者 2026-12-26 建議）。樣板是安裝檔裡的小圖（faces.templates）；只看那幾格的範圍，不會讀到左上角的玩家頭像。
    回傳 [(卡名, 相關, 第二像的, 相關)]。存下來的 25 頁、125 張全部認對；只有凌操和活動卡「魔*孟獲」共用同一張小圖分不出來。"""
    import faces
    np = ui.np; T = faces.templates(); K = [n for n in names if str(R.CID.get(n)) in T]; norm = lambda a: (a - a.mean()) / (np.sqrt(((a - a.mean()) ** 2).sum()) + 1e-6); V = lambda q: norm(np.asarray(q.convert('RGB').resize((24, 14), ui.Image.BOX)).astype(np.float32)).ravel()
    M = np.stack([V(T[str(R.CID[n])].crop(BX)) for n in K]); out = []
    for t in ts:
        x, y = t[2] - 86, t[3] - 86; sc = np.max([M @ V(im.crop((x + BX[0] + a, y + BX[1] + b, x + BX[2] + a, y + BX[3] + b))) for a in (-3, 0, 3) for b in (-4, -1, 2, 5)], axis=0); o = np.argsort(-sc); out.append((K[o[0]], float(sc[o[0]]), K[o[1]], float(sc[o[1]])))
    return out


def sure_tiles(im, names):
    """讀候選：先用小圖認，和讀到的卡名不衝突就直接用；小圖分不出來、或和卡名衝突的才點開詳情確認。"""
    ts = [list(t) for t in tiles(im, names)]
    for t, (n, p, n2, p2) in zip(ts, small(im, ts, names)):
        if p > .78 and p - p2 > .08: t[0], t[1] = (n, 1.) if t[1] <= .99 or t[0] == n else (t[0], .5)
    known = [t[0] for t in ts if t[1] > .99]
    for t in ts:
        if t[1] > .99: continue
        ui.tap(t[2], t[3], 1.5); c = ui.shot(); h, n, x = by_detail(c, [z for z in names if z not in known])
        ui.tap(171, 298, 1.3)
        if n is None and t[4].startswith('文') and '蜀' in x and '文鸳' in names: n = '文鸳'          # 「鴛」字讀不出來；文鴦是魏、文醜是群
        if n is None: raise SystemExit('認不出候選（%s）：%s' % (t[4], x[:120]))
        t[0], t[1] = n, 1.0; known.append(n)
    return ts


def pool_names(stage):
    p = 0 if stage <= 16 else 1 if stage <= 46 else 2 if stage <= 96 else 3
    ids = set(R.POOL[p]) | (set(R.POOL[p + 1]) if p + 1 in R.POOL else set())
    return [R.NAME[i] for i in ids]


def read_offer(d):
    """在地圖或選卡視窗：回傳 (關數, 候選格)。"""
    k, im, a = A.look(); stage = 1 + max(e['stage'] for e in d['log'] if e.get('win'))
    if k == 'map':
        ui.tap(*((795, 1358) if stage % 2 else (278, 1364)), 1.8); k, im, a = A.look()
    if k != 'cards': raise SystemExit('不是選卡視窗：%s %s' % (k, a[:80]))
    im.save(ui.OUT + 'cards_s%d.png' % stage); ts = sure_tiles(im, pool_names(stage))
    print('第 %d 關前候選：' % stage, '、'.join('%s%s' % (t[0], '' if t[1] > .99 else '(%.2f %s)' % (t[1], t[4])) for t in ts), flush=True)
    return stage, ts, im


def take(d, stage, ts, want):
    if any(w not in [t[0] for t in ts] for w in want): raise SystemExit('候選裡沒有要的卡')
    for w in want:
        t = next(t for t in ts if t[0] == w); ui.tap(t[2], t[3], 1.5); c = ui.shot()
        ui.learn(w, c, (52, 394, 536, 1120)); c.crop((40, 380, 540, 1130)).save(ui.OUT + 'card_%d.png' % R.CID[w]); ui.tap(540, 1610, 1.5)
    k, im, a = A.look(); t = A.text(im)
    if k != 'confirm' or '张卡牌' not in t: im.save(ui.OUT + 'stop.png'); raise SystemExit('沒有出現確認視窗：%s %s' % (k, t[:100]))
    ui.tap(348, 1092, 2.5); im = ui.shot(); im.save(ui.OUT + 'got_s%d.png' % stage)
    got = [ui.read_name(im.crop((62 + 194 * q + 2, 570 + 122, 62 + 194 * q + 174, 570 + 170)), pool_names(stage)) for q in range(len(want))]
    print('結果頁：', [(g[1], round(g[0], 2)) for g in got])
    for w in want: d['owned'].append([w, ''])
    d['log'].append(dict(stage=stage, cards=want, opts=[t[0] for t in ts])); B.save(d)
    ui.tap(540, 1500, 2.0); print('現在畫面', A.look()[0], '持牌', len(d['owned']), flush=True)


if __name__ == '__main__':
    d = B.load(); stage, ts, im = read_offer(d)
    if sys.argv[1] == 'read': im.resize((540, 960)).save(ui.OUT + '_v.png'); raise SystemExit
    take(d, stage, ts, sys.argv[2:])
