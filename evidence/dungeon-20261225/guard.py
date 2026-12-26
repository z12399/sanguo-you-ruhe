"""模擬手機的看門狗：獨立於推關與背景搜尋，每 20 秒讀一次電量、電壓、溫度、有沒有接著充電，絕不讓它用到關機。
平常的節奏由 libd.power 控制（推關 22% 停、28% 續；背景搜尋 30% 停、34% 續）；這裡是最後一道保險。
紅燈條件：電量 <=17%、電壓 <=3500 mV、溫度 >=45 度、沒接充電而且電量 <50%、連續 5 次讀不到。
紅燈時寫 WORK/charging-hard（所有模擬都會等它解除，見 rogsim.run），並停掉我自己在手機上的模擬程式；電量回到 25% 以上而且其他都正常才解除。
每 10 分鐘或狀態改變時在 WORK/guard.txt 記一行，最新讀數在 WORK/guard.json。用法：python guard.py"""
import json, subprocess, threading, time
import rogsim as R
HARD, VOLT, HOT, BACK = 17, 3500, 450, 25
RED, OUT, NOW = R.WORK / 'charging-hard', R.WORK / 'guard.txt', R.WORK / 'guard.json'
MINE = 'for p in $(pidof sgbatch_p); do [ "$(readlink /proc/$p/cwd)" = "%s" ] && %%s $p; done' % R.DEST      # 只動工作目錄是我那個資料夾的程式


def read():
    t = subprocess.run([*R.ADB, 'shell', 'dumpsys', 'battery'], capture_output=True, text=True, timeout=20).stdout
    v = dict(p for p in (l.strip().split(': ', 1) for l in t.replace('\r', '').splitlines()) if len(p) == 2)
    return dict(level=int(v['level']), volt=int(v['voltage']), temp=int(v['temperature']), plug='true' in (v.get('USB powered'), v.get('AC powered')), mA=v.get('current now'))


def judge(s, red):
    """回傳 (該不該亮紅燈, 理由)。"""
    w = []
    if s['level'] <= HARD: w.append('電量只剩 %d%%' % s['level'])
    if s['volt'] <= VOLT: w.append('電壓過低 %d mV' % s['volt'])
    if s['temp'] >= HOT: w.append('過熱 %.1f 度' % (s['temp'] / 10))
    if not s['plug'] and s['level'] < 50: w.append('沒有接著充電')
    if not w and red and (s['level'] < BACK or s['temp'] >= HOT - 40): w.append('還沒恢復')
    return bool(w), '、'.join(w)


def adb(cmd): return subprocess.run([*R.ADB, 'shell', cmd], capture_output=True, text=True, timeout=20).stdout.split()


def emu_watch():
    """每分鐘問一次模擬器有沒有回應；連續兩次沒回應就只重接模擬器那條連線（遊戲不受影響）。2026-12-26 03:58 卡過一次，推關停了 10 分鐘。"""
    A = [R.ADB[0], '-s', 'emulator-5582']; bad = 0
    while True:
        time.sleep(60)
        if (R.WORK / 'pause').exists(): bad = 0; continue      # 暫停時模擬器可能是使用者或別的工作在用，完全不碰
        try: ok = 'ok' in subprocess.run([*A, 'shell', 'echo', 'ok'], capture_output=True, text=True, timeout=20).stdout
        except Exception: ok = False
        bad = 0 if ok else bad + 1
        if bad and bad % 2 == 0:
            try: r = subprocess.run([*A, 'reconnect'], capture_output=True, text=True, timeout=20).stdout.strip()
            except Exception as x: r = type(x).__name__
            with open(OUT, 'a', encoding='utf-8') as f: f.write('%s 模擬器連續 %d 次沒回應，重接連線：%s\n' % (time.strftime('%m-%d %H:%M:%S'), bad, r))


def main():
    threading.Thread(target=emu_watch, daemon=True).start(); miss, last, red = 0, 0, RED.exists()
    while True:
        try: s = read(); miss = 0
        except Exception: s = None; miss += 1
        r, why = judge(s, red) if s else (red or miss >= 5, '連續 %d 次讀不到手機' % miss)
        if r and s:
            try: adb(MINE % 'kill')
            except Exception: pass
        if r: RED.write_text(why, encoding='utf-8')
        elif red: RED.unlink(missing_ok=True)
        NOW.write_text(json.dumps(dict(s or {}, t=time.strftime('%m-%d %H:%M:%S'), red=r, why=why), ensure_ascii=False), encoding='utf-8')
        if r != red or time.time() - last > 600:
            last = time.time()
            with open(OUT, 'a', encoding='utf-8') as f: f.write('%s %s %s\n' % (time.strftime('%m-%d %H:%M:%S'), '紅燈：' + why if r else '正常', '電量 %(level)d%% 電壓 %(volt)d 溫度 %(temp)d 充電 %(plug)s 電流 %(mA)s' % s if s else '讀不到'))
        red = r; time.sleep(20)


if __name__ == '__main__': main()
