"""探地牢半自動推關：只點「挑戰」「自動」「跳過」與關閉獎勵視窗。
遇到不認得的畫面（選卡、選銘文、失敗）就停下，交給人判斷。不會點刷新、重置或任何花費按鈕。
用法: python rog_bot.py <輸出資料夾> <最多關數> <停止關數>
"""
import subprocess, sys, time, io, json
import numpy as np
from PIL import Image
ADB = 'C:/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb'
SER = 'emulator-5582'
OUT = sys.argv[1]; MAXN = int(sys.argv[2]); STOP_AT = int(sys.argv[3])
TPL = {k: np.asarray(Image.open(f'{OUT}/tpl_{k}.png').convert('L'), dtype=np.float32) for k in
       ['challenge_map', 'refresh', 'stage_cond', 'win', 'round', 'crystal']}

def shot():
    b = subprocess.run([ADB, '-s', SER, 'exec-out', 'screencap', '-p'], capture_output=True).stdout
    return Image.open(io.BytesIO(b)).convert('RGB')

def tap(x, y):
    subprocess.run([ADB, '-s', SER, 'shell', 'input', 'tap', str(x), str(y)])

def find(img, key, region=None, step=4):
    g = np.asarray(img.convert('L'), dtype=np.float32)
    t = TPL[key]
    x0, y0, x1, y1 = region or (0, 0, g.shape[1], g.shape[0])
    sub = g[y0:y1, x0:x1]
    th, tw = t.shape
    # 先 1/4 縮小粗找
    s = step
    sg = sub[::s, ::s]; st = t[::s, ::s]
    H, W = sg.shape; h, w = st.shape
    best = (1e18, 0, 0)
    for yy in range(0, H - h + 1):
        for xx in range(0, W - w + 1):
            d = np.mean(np.abs(sg[yy:yy+h, xx:xx+w] - st))
            if d < best[0]: best = (d, xx, yy)
    d, xx, yy = best
    # 全解析度在粗找位置附近細調
    bx, by = xx*s, yy*s; best = (1e18, bx, by)
    for yy in range(max(0, by-s), min(sub.shape[0]-th, by+s)+1):
        for xx in range(max(0, bx-s), min(sub.shape[1]-tw, bx+s)+1):
            d = np.mean(np.abs(sub[yy:yy+th, xx:xx+tw] - t))
            if d < best[0]: best = (d, xx, yy)
    d, xx, yy = best
    return d, x0 + xx + tw//2, y0 + yy + th//2

def reward_popup(img):
    # 水晶／元寶等「獲得」小視窗：固定位置的米色框
    a = np.asarray(img, dtype=np.float32)
    ok = True
    for y0, y1, x0, x1, ref in [(1010, 1050, 480, 900, (228, 214, 182)), (850, 870, 140, 940, (225, 216, 187))]:
        r = a[y0:y1, x0:x1]
        ok &= bool(np.all(np.abs(r.mean((0, 1)) - ref) < 10) and r.std() < 23)
    return ok

def state(img):
    r = {}
    r['map'] = find(img, 'refresh', (330, 500, 600, 640), 2)[0]
    r['stage'] = find(img, 'stage_cond', (200, 600, 900, 720))[0]
    r['win'] = find(img, 'win', (300, 560, 780, 800))[0]
    r['battle'] = find(img, 'round', (330, 1660, 750, 1770))[0]
    k = min(r, key=r.get)
    return (k if r[k] < 18 else 'unknown'), r

log = []
def save(img, name):
    img.resize((540, 960)).save(f'{OUT}/{name}.png')

stage_done = 0
img = shot(); st, sc = state(img)
t0 = time.time()
while True:
    img = shot()
    if reward_popup(img):
        tap(540, 1500); time.sleep(3); continue
    st, sc = state(img)
    if st == 'map':
        # 讀「最大關數」不可靠，用累計勝場判斷
        if stage_done >= MAXN: print('達到本次上限'); break
        d, x, y = find(img, 'challenge_map', (0, 600, 1080, 1550))
        if d > 25: save(img, 'bot_stop'); print('地圖上找不到挑戰鈕', d); break
        tap(x, y); time.sleep(3)
    elif st == 'stage':
        tap(745, 1440); time.sleep(6)
    elif st == 'battle':
        tap(900, 1712); time.sleep(2.5)  # 自動→跳過
    elif st == 'win':
        stage_done += 1; print('勝利', stage_done, round(time.time()-t0)); sys.stdout.flush()
        tap(540, 1100); time.sleep(3)
        img = shot()
        for _ in range(3):  # 水晶、元寶等獎勵視窗（框的左側圖示外框位置固定）
            if reward_popup(img):
                tap(540, 1500); time.sleep(3); img = shot()
            else: break
    else:
        save(img, 'bot_stop'); print('停止：未知畫面', {k: round(v, 1) for k, v in sc.items()}); break
