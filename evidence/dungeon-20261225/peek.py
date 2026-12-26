"""停手前先把下一次「5 選 1」的五個選項讀下來（只看不選），讓手機可以對著真的選項慢慢算。用法：python peek.py <下一關>
寫 WORK/offer.json＝{stage, kind, opts}，畫面存 ui.OUT/offer_s<關>.png。點 挑戰 才會打開選擇頁。離開的方法：點空白處會跳出「是否確定放棄這個銘文」，一定要按「取消」（按確定就真的丟掉了），
畫面就回到地圖，再點 挑戰 還是同樣五個（2026-12-26 21:00 實測）。"""
import json, sys, time
import rogsim as R, brain as B, ui, auto

if __name__ == '__main__':
    stage = int(sys.argv[1]); d = B.load(); im = ui.shot(); k = ui.state(im); print('現在畫面', k)
    if k == 'map':
        g = auto.maxstage(im, stage - 1)
        if g != stage - 1: raise SystemExit('最大關數讀到 %s，不是 %d，不動' % (g, stage - 1))
        ui.tap(*((795, 1358) if stage % 2 else (278, 1364)), 1.5); im = ui.shot(); k = ui.state(im)
    if k != 'ins': im.save(ui.OUT + 'offer_s%03d.png' % stage); raise SystemExit('打開後是 %s，不是選銘文頁；畫面已存' % k)
    im.save(ui.OUT + 'offer_s%03d.png' % stage, compress_level=1); M = auto.off_names(stage); K = list(M); opts = []
    for q in range(5): x = 62 + 194 * q; r, n, t = ui.read_name(im.crop((x + 6, 975, x + 168, 1038)), K); opts.append([M[n], round(r, 3), t])
    json.dump(dict(stage=stage, kind='ins', opts=[o[0] for o in opts], read=opts, t=time.strftime('%m-%d %H:%M:%S')), open(R.WORK / 'offer.json', 'w', encoding='utf-8'), ensure_ascii=False); print(time.strftime('%H:%M:%S'), '五個選項：', opts)
    ui.tap(540, 1580, 1.2); im = ui.shot(); k = ui.state(im)
    if k == 'confirm': ui.tap(728, 1094, 1.2); k = ui.state(ui.shot())      # 「是否確定放棄」→ 取消
    print('離開後的畫面', k)
