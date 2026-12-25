"""量手機模擬的省電程度：同一批對戰用不同核心跑，比較每秒場數和電池電流（讀 dumpsys battery 的 current now）。
用法：python eff.py [每種秒數]"""
import re, statistics, subprocess, sys, threading, time
import rogsim as R, libd, brain as B, draft


def amps():
    t = subprocess.run([*R.ADB, 'shell', 'dumpsys battery'], capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    return int(re.search(r'current now: (-?\d+)', t).group(1)), int(re.search(r'Charge counter: (\d+)', t).group(1)) / 1000


CFG = {'all': ('', 8, 7200), 'small': ('taskset 0f ', 4, 1700), 'big': ('taskset f0 ', 4, 5900), 'big3': ('taskset 70 ', 3, 4400), 'big2': ('taskset 30 ', 2, 2900)}


def main(name, secs):
    mask, j, k = CFG[name]; own = [tuple(x) for x in B.load()['owned']]; enc = {n: R.deck([(n, i)])[0] for n, i in own}; J = []
    for l in (305, 316, 322, 326): J += [(tuple(enc[n] for n in r[0]), r[1], 0, draft.TL(l), l) for r in draft.own_rows(own, l, 6)]
    old = R.subprocess.run

    def run(cmd, *a, **kw):
        if isinstance(cmd, list) and 'sgbatch_p' in cmd[-1]: cmd = cmd[:-1] + [cmd[-1].replace('./sgbatch_p', mask + './sgbatch_p')]
        return old(cmd, *a, **kw)
    a0 = amps(); R.subprocess.run = run; I = []; stop = threading.Event()

    def watch():
        time.sleep(secs * .4)
        while not stop.is_set(): I.append(amps()[0]); time.sleep(1.5)
    n = max(1, int(k * secs) // len(J)); th = threading.Thread(target=watch); th.start(); t = time.time(); R.run(J, n, tag='eff', jobs_n=j); dt = time.time() - t; a1 = amps(); stop.set(); th.join()
    print('%s：%.1f 秒，每秒 %.0f 場；電流 %s；電量計 %.1f → %.1f mAh（平均 %.0f mA）；開始前 %d mA' % (name, dt, n * len(J) / dt, I, a0[1], a1[1], (a1[1] - a0[1]) * 3600 / dt, a0[0]), flush=True)


if __name__ == '__main__': main(sys.argv[1], float(sys.argv[2]))
