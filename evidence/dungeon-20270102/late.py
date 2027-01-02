"""這一輪的後段計畫（2027-01-02）：沿用上一輪的規劃程式（../dungeon-20261225 的 plan.py、assign.py、plansearch.py），
換成這一輪的持牌、自己的工作資料夾、只看到第 400 關。上一輪的檔案只拿來抄一份當起點，不會改到。
用法：python late.py plan <總秒數> [每段秒數]　｜　python late.py assign [退火秒數] [輪數]　｜　python late.py search <總秒數> [每組秒數]　｜　python late.py need　｜　python late.py fix　｜　python late.py show
持牌由 autoplay.py 每一步寫進 plan/run.json。手機低於 40%、高於 41 度，或工作資料夾有 hold 檔時自己停下來等。"""
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

HERE = Path(__file__).resolve().parent; OLD = HERE.parent / 'dungeon-20261225'; sys.path.insert(0, str(OLD)); os.chdir(OLD)
import rogsim as R

SRC, W = R.WORK, Path(os.environ.get('LATE_WORK') or 'E:/sanguo-you-ruhe/outputs/phone-native/rog-0102/plan'); W.mkdir(parents=True, exist_ok=True)
for f in [*(SRC / x for x in ('conflict.json', 'late.json', 'insgain.json', 'fp125ins.json', 'enemylv.json', 'plan.json', 'free.jsonl', 'plan-found.jsonl', 'target.jsonl', 'pickteams.jsonl', 'core-found.jsonl')), *SRC.glob('draft-*.jsonl')]:
    if f.exists() and not (W / f.name).exists(): shutil.copy(f, W / f.name)
R.WORK, R.RED = W, W / 'charging-hard'                       # 之後載入的模組都會用新的資料夾
import climb, plan

END, TP, TPS = 400, 370, (345, 390)                          # 只要打到第 400 關：勝率看第 345、390 關的平均
plan.END2, plan.TP, plan.TPS = END, TP, TPS
_ok = [0.]


def battery():
    t = subprocess.run([*R.ADB, 'shell', 'dumpsys battery'], capture_output=True, timeout=20).stdout.decode('utf-8', 'replace'); g = lambda k: int(re.search(r'^\s*%s: (\d+)' % k, t, re.M)[1]); return g('level'), g('temperature') / 10


def idle():
    """每分鐘看一次手機；電量低、太熱、或有人要它讓路就等。"""
    told = 0
    while True:
        if not (W / 'hold').exists():
            if time.time() - _ok[0] < 60: return
            try: b, t = battery()
            except Exception: b, t = 0, 99
            if b >= 40 and t < 41: _ok[0] = time.time(); return
            if not told: told = 1; print(time.strftime('%H:%M:%S'), '手機 %d%%、%.1f 度，先等' % (b, t), flush=True)
        time.sleep(10)


climb.idle = idle


def show():
    d = json.load(open(plan.F, encoding='utf-8')); print('計畫 %s：到第 %d 關約用 %.2f 次（照現在的裝法 %.2f 次），缺 %d 樣' % (d['when'], END, d['J'], d['J0'], len(d.get('need', []))))
    for k, op, n, v, by in d.get('need', [])[:45]: print('  %-5.2f %s' % (v, ('＋' + op) if k == '卡' else '%s[%s]' % (n, op)), ' '.join('%s%.2f' % (R.ROG[int(l)].get('name'), x) for l, x in sorted(by.items(), key=lambda z: -z[1])[:4]))
    print('  已經裝對、別蓋掉：', '、'.join('%s[%s]%.2f' % (n, v[0], v[1]) for n, v in sorted(d.get('keep', {}).items(), key=lambda z: -z[1][1]) if v[1] > .03))
    print('  各敵陣：', ' '.join('%s%.0f' % (R.ROG[int(l)].get('name'), 100 * x[0]) for l, x in sorted(d['p'].items(), key=lambda z: z[1][0])))


def need():
    """只重算「還缺的各值幾次、裝對的別蓋掉」，不找新隊。"""
    import plansearch
    t = time.time(); s = plansearch.load(); s.J0 = json.load(open(plan.F, encoding='utf-8')).get('J0', 0); s.sharp = 1; s.refresh(); s.deps(); print('%.0f 秒：計畫約用 %.2f 次' % (time.time() - t, s.J(s.cur(), s.a)), flush=True); idle(); N = s.need(); s.save(N); s.save(keep=s.keeps()); print('%.0f 秒：缺 %d 樣' % (time.time() - t, len(N)), flush=True); show()


def fix():
    """計畫裡已經等不到的銘文（上一輪在第 200 關前拿的四階，第 202 關後不會再出）：換成還拿得到的、或現在裝著的裡面最好的。每張卡全部試一遍，看全部敵陣的總次數。"""
    import plansearch, target, brain as B
    t = time.time(); s = plansearch.load(); s.J0 = json.load(open(plan.F, encoding='utf-8')).get('J0', 0); s.sharp = 1; s.refresh(); s.deps(); print('%.0f 秒：計畫約用 %.2f 次' % (time.time() - t, s.J(s.cur(), s.a)), flush=True)
    for n in [n for n in s.a if s.a[n] and s.a[n] != s.now.get(n, '') and s.a[n] not in target.OPS]:
        C = list(dict.fromkeys([s.now.get(n, '')] + [o for o in target.OPS if R.IID[o] not in B.C[R.CID[n]]])); ls = [l for l in s.wt if any(n in x[1] for x in s.p.get(l, [])[:3])]
        for q, m in (((8, 40), 24), ((24, 200), 6), ((24, 1200), 1)):
            o = s.cur(q[1]); z = [(s.J({**o, **s.damp(r, o, q[1])}, {**s.a, n: c}), c) for c, r in zip(C, s.rates([({**s.a, n: c}, ls, {n}) for c in C], q))]; z.sort(); C = [c for _, c in z[:m]]
            if m > 1: print('  %s 前幾名：' % n, '、'.join('%s %.2f' % (c or '（不裝）', j) for j, c in z[:8]), '%.0f 秒' % (time.time() - t), flush=True)
        print('%s：%s → %s' % (n, s.a[n], C[0] or '（不裝）'), flush=True); s.a[n] = C[0]; s.refresh(); s.deps()
    N = s.need(); s.save(N); s.save(keep=s.keeps()); print('%.0f 秒：改完約用 %.2f 次' % (time.time() - t, s.J(s.cur(), s.a)))


if __name__ == '__main__':
    a = sys.argv[1:]; os.environ.setdefault('SG_BG', '1')
    if a[0] == 'plan': plan.main(float(a[1]), float(a[2]) if len(a) > 2 else 40)
    elif a[0] == 'assign': import assign; assign.main(float(a[1]) if len(a) > 1 else 40, True, int(a[2]) if len(a) > 2 else 30)
    elif a[0] == 'search': import plansearch; plansearch.main(float(a[1]), float(a[2]) if len(a) > 2 else 60)
    elif a[0] == 'need': need()
    elif a[0] == 'fix': fix()
    elif a[0] == 'show': show()
