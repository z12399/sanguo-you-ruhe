"""軍團副本壓力測試：把敵方卡的攻擊、小兵生命放大後再跑（例如想知道伺服器調高數值會怎樣）。

只改自己輸出資料夾裡的設定表副本，並替副本寫一份對應的清單（位元組數與 sha256）；原始設定檔不動。
第 1～5 關敵卡在設定檔裡升級不加數值，所以用 stage(level=…) 改等級測不出東西，要用這支。

用法：SG_PHONE=手機序號 python tools/phone-native/guild_stress.py 攻擊倍數 小兵生命倍數 場數 起始種子 '隊伍' 兵法 起始回合 [關卡…]
例：python tools/phone-native/guild_stress.py 2 1 256 352000000 '曹衝 天罡／張郃 神速／…' 復生 4 g1 g5

注意：第 6 關只放大曹丕、曹沖，不含隨機召喚出來的卡；隊伍裡如果也帶曹丕或曹沖，我方那張會一起被放大。
"""
from hashlib import sha256
from pathlib import Path
import re
import shutil
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import guild_instance as G  # noqa: E402

BOSS = {'520', '522', '524', '526', '528'}
MOB = {'521', '523', '525', '527'}
BOSS6, MOB6 = {'56'}, {'128'}  # 第 6 關的曹丕、曹沖；和我方的曹丕、曹沖是同一張卡，所以只在第 6 關放大


def scaled_boot(folder, attack, mob_hp, stage6=False):
    """複製冷啟動資料夾，放大敵方卡的攻擊與小兵生命，回傳新資料夾。stage6=True 只放大第 6 關的敵卡。"""
    boss, mob = (BOSS6, MOB6) if stage6 else (BOSS, MOB)
    shutil.rmtree(folder, ignore_errors=True)
    shutil.copytree(G.BOOT / 'config', folder / 'config')
    shutil.copy(G.BOOT / 'boot.txt', folder)
    table, seen = folder / 'config/CardBaseInfo.xml', []

    def scale(match):
        tag = match.group(0)
        found = re.search(r'\bID="(\d+)"', tag)
        if not found or found.group(1) not in boss | mob:
            return tag
        card = found.group(1)
        factors = {'AT': attack, 'APL': attack}
        if card in mob:
            factors.update(HP=mob_hp, HPL=mob_hp)
        for name, factor in factors.items():
            tag, count = re.subn(r'\b%s *="(\d+)"' % name,
                                 lambda m: '%s="%d"' % (name, round(int(m.group(1)) * factor)), tag)
            assert count == 1, (card, name, count)
        seen.append(card)
        return tag

    data = re.sub(r'<Card\b[^>]*>', scale, table.read_bytes().decode('utf-8')).encode('utf-8')
    assert sorted(seen) == sorted(boss | mob), seen
    table.write_bytes(data)
    boot = (folder / 'boot.txt').read_bytes().decode('utf-8')
    boot, count = re.subn(r'XML CardBaseInfo\.xml \d+ [0-9a-f]{64}',
                          'XML CardBaseInfo.xml %d %s' % (len(data), sha256(data).hexdigest()), boot)
    assert count == 1
    (folder / 'boot.txt').write_bytes(boot.encode('utf-8'))
    return folder


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    attack, mob_hp, n, seed = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
    line, sname, gate = sys.argv[5], sys.argv[6], int(sys.argv[7])
    stages = sys.argv[8:] or ['g%d' % i for i in range(1, 7)]
    G.OUT.mkdir(parents=True, exist_ok=True)
    base = G.BOOT
    for six in (False, True):  # 第 6 關另外一份設定表，免得第 1～5 關把我方的曹沖也放大
        group = [s for s in stages if (s == 'g6') == six]
        if not group:
            continue
        tag = 'stress_%s' % sha256(repr((sys.argv[1:], six)).encode()).hexdigest()[:10]
        G.BOOT = base
        G.BOOT = scaled_boot(G.OUT / ('boot_' + tag), attack, mob_hp, six)
        for r in G.run(tag, [('敵攻×%g 小兵生命×%g' % (attack, mob_hp), s, line, sname, gate) for s in group], n, seed, quiet=True):
            kill = sum(x >= r['hp'] for x in r['damage'])
            print(r['stage'], r['name'], '打死 %d／%d（%.1f%%）' % (kill, n, 100 * kill / n))


if __name__ == '__main__':
    main()
