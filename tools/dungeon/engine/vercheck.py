"""核對遊戲有沒有改版：把模擬器裡現在的設定檔唯讀抄一份出來，和助手模擬用的那份逐項比，只看探地牢用得到的。
用法：python vercheck.py            從模擬器抄（遊戲要先開過、更新完）
      python vercheck.py <資料夾>   比已經抄好的那份
有變的話：確認內容後把環境變數 SG_LIVE（或 where.py 的 LIVE）改成新的資料夾，手機上的範本也要重做，見 README「遊戲改版之後」。"""
import io, os, re, subprocess, sys, tarfile, time, xml.etree.ElementTree as ET
from pathlib import Path
from where import ADB, LIVE

EMU, PKG = os.environ.get('SG_EMU') or 'emulator-5582', 'org.longs.cardgame.google'
VER = '0.43.3'                                              # 手機上那份戰鬥程式的版本
FILES = ('CardBaseInfo.xml', 'CardSkill.xml', 'CardPool.xml', 'RogInfo.xml', 'Inscription.xml', 'Strategy.xml', 'CommonConfig.xml')


def fetch():
    """唯讀抄出來，放進 outputs/live-config-<今天>/config。回傳 (資料夾, 遊戲版本)。"""
    a = [ADB[0], '-s', EMU]; v = re.search(r'versionName=(\S+)', subprocess.run([*a, 'shell', 'dumpsys', 'package', PKG], capture_output=True, timeout=30).stdout.decode('utf-8', 'replace')); root = '/data/data/%s/files/overseas' % PKG
    for su in ([], ['su', '0']):                                # 模擬器剛開機時一般權限讀不到遊戲的資料夾，換成管理者權限再讀一次（只讀，不改任何設定）
        d = subprocess.run([*a, 'shell', *su, 'ls', root], capture_output=True, timeout=30).stdout.decode().split(); d = [x for x in d if x.isdigit()]
        if d: break
    else: raise SystemExit('讀不到模擬器裡的遊戲設定。模擬器要開著、遊戲要開過。')
    b = subprocess.run([*a, 'exec-out', *su, 'tar', '-C', '%s/%s' % (root, max(d, key=int)), '-cf', '-', 'config'], capture_output=True, timeout=90).stdout; out = LIVE.parent.parent / ('live-config-' + time.strftime('%Y%m%d')); out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(b)) as t: t.extractall(out, filter='data')
    return out / 'config', v[1] if v else '讀不到'


def tree(p): return ET.fromstring(re.sub(r'^\ufeff', '', p.read_text(encoding='utf-8', errors='replace')))
def flat(e): return (e.tag, tuple(sorted(e.attrib.items())), (e.text or '').strip(), tuple(flat(x) for x in e))


def table(p, tag, key='ID'):
    """{編號: (名字, 整筆內容, 帶的技能編號)}；卡牌的技能寫在下一層，所以整棵都要比。"""
    out = {}
    for x in tree(p).iter(tag): out.setdefault(x.get(key), (x.get('Name') or x.get(key), flat(x), {k.get('ID') for k in x.iter('Skill')} if tag == 'Card' else ()))
    return out


def compare(new, old=LIVE):
    """回傳 [說明]；空的就是探地牢用到的都沒變。"""
    import names as N, rogsim as R
    out = []; A, B = table(old / FILES[0], 'Card'), table(new / FILES[0], 'Card'); S, T = table(old / FILES[1], 'Skill'), table(new / FILES[1], 'Skill'); foes = {i for l in R.ROG for x in R.slot_ids(l) for i in x}
    use = {str(i) for i in set(R.POOL_IDS) | foes}; name = lambda i: N.c((B.get(i) or A.get(i))[0]); chg = {i for i in set(S) | set(T) if S.get(i) != T.get(i)}
    c1 = sorted(i for i in set(A) | set(B) if A.get(i) != B.get(i)); c2 = sorted(i for i, c in B.items() if i not in c1 and c[2] & chg)
    for w, L in (('數值或技能換了', c1), ('技能內容改了', c2)):
        inn = [i for i in L if i in use]
        if inn: out.append('探地牢會用到的卡，%s：%s' % (w, '、'.join(dict.fromkeys(map(name, inn)))))
    ins = [i for i in map(str, R.INS) if i in chg]
    if ins: out.append('銘文內容改了：' + '、'.join(N.i((T.get(i) or S.get(i))[0]) for i in ins))
    for f, w in ((FILES[2], '選卡的卡池'), (FILES[3], '探地牢的敵陣或規則'), (FILES[4], '銘文清單'), (FILES[5], '兵法'), (FILES[6], '共用規則（統率、銘文花費等）')):
        a, b = tree(old / f), tree(new / f)
        if f == FILES[2]: a, b = [[flat(x) for x in t.findall('Rog')] for t in (a, b)]
        else: a, b = flat(a), flat(b)
        if a != b: out.append('%s有變（%s）' % (w, f))
    return out


if __name__ == '__main__':
    d, v = (Path(sys.argv[1]), None) if len(sys.argv) > 1 else fetch(); x = compare(d)
    if v and v != VER: x.insert(0, '遊戲版本是 %s，模擬用的戰鬥程式是 %s：要重新拿戰鬥程式' % (v, VER))
    print('比對：%s\n模擬用的：%s' % (d, LIVE)); print('\n'.join('・' + i for i in x) if x else '探地牢用到的卡、技能、銘文、兵法、卡池、敵陣都沒變，助手可以照用。'); sys.exit(bool(x))
