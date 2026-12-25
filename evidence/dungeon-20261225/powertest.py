"""量手機不同核心組合的速度和耗電：同一批戰鬥分別用 8 核、4 顆省電核心、4 顆大核心跑，每秒讀一次電流。用法：python powertest.py [每種秒數]"""
import base64, gzip, os, subprocess, sys, time
import rogsim as R, brain as B, draft, libd
secs = float(sys.argv[1]) if len(sys.argv) > 1 else 25
own = [tuple(x) for x in B.load()['owned']]; have = dict(own); lines = []
for l in draft.weights(150):
    for t, s in draft.own_teams(own, l, 4): lines.append(R.template(len(lines), R.deck([(n, have[n]) for n in t]), s, 0, draft.TL(l), l, 0, 7 + len(lines), 16))
z = base64.b64encode(gzip.compress(('\n'.join(lines) + '\n').encode(), 1)); sh = lambda c, **k: subprocess.run([*R.ADB, 'shell', '-T', c], capture_output=True, env=dict(os.environ, MSYS_NO_PATHCONV='1'), **k).stdout.decode('utf-8', 'replace')
sh('cd %s; base64 -d | zcat > pt.tsv; wc -l pt.tsv' % R.DEST, input=z); print('每批', len(lines) * 16, '場')
cur = 'dumpsys battery | grep -i "current now" | tr -dc "0-9-"'
print('電流讀數', sh(cur).strip()[:60], '｜頻率', sh('cat /sys/devices/system/cpu/cpu*/cpufreq/cpuinfo_max_freq').split())
def test(name, pre, j):
    c = '''cd %s; rm -f pt.n; (while [ ! -e pt.stop ]; do %s ./sgbatch_p ../libMyGame.so base-live pt.tsv -j %d > /dev/null 2> pt.err; tail -1 pt.err >> pt.n; done) & sleep 6; a=$(wc -l < pt.n 2>/dev/null || echo 0); s=0; k=0; t0=$(date +%%s%%N); while [ $k -lt %d ]; do x=$(dumpsys battery | grep -i "current now" | tr -dc "0-9-"); echo -n "$x "; s=$((s+x)); k=$((k+1)); sleep 1; done; echo avg $((s/k)); touch pt.stop; wait; rm -f pt.stop; cat pt.n | tail -5''' % (R.DEST, pre, j, int(secs))
    o = sh(c); print('==', name, o.strip().replace('\n', ' | ')[:600], flush=True)
idle = sh('s=0; k=0; while [ $k -lt 10 ]; do x=$(dumpsys battery | grep -i "current now" | tr -dc "0-9-"); echo -n "$x "; s=$((s+x)); k=$((k+1)); sleep 1; done; echo $((s/k))'); print('閒置平均電流', idle.strip())
test('8 核', '', 8); time.sleep(8); test('4 顆省電核心', 'taskset 0f', 4); time.sleep(8); test('4 顆大核心', 'taskset f0', 4)
sh('cd %s; rm -f pt.*' % R.DEST)
