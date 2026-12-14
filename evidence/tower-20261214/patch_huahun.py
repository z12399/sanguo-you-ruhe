"""實驗：把匯出目錄 config/CardSkill.xml 的 7039（花魂呼叫的「隨機召喚女性卡」）改成 Prototype 94「召喚指定卡」，
並更新 boot.txt 的位元組數與 sha256。只改匯出副本，不動原始設定與原生程式。
用法：patch_huahun.py OUTDIR CARD_ID STAR LEVEL"""
import sys, re, hashlib
from pathlib import Path
out, cid, star, lvl = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
p = out / 'config' / 'CardSkill.xml'
raw = p.read_bytes(); txt = raw.decode('utf-8')
pat = re.compile(r'(<Skill ID="7039"[^>]*Prototype=")98(">\s*<param1 Value=")100("/>\s*<param2 Value=")4("/>\s*<param3 Value=")4("/>\s*<param4 Value=")1("/>\s*<param5 Value=")5("/>)')
new, k = pat.subn(lambda m: m.group(1) + '94' + m.group(2) + '100' + m.group(3) + cid + m.group(4) + star + m.group(5) + lvl + m.group(6) + '11' + m.group(7), txt)
assert k == 1, k
nb = new.encode('utf-8'); p.write_bytes(nb)
b = out / 'boot.txt'; bt = b.read_text(encoding='utf-8')
old = hashlib.sha256(raw).hexdigest()
line = f'XML CardSkill.xml {len(raw)} {old}'; assert line in bt
b.write_text(bt.replace(line, f'XML CardSkill.xml {len(nb)} {hashlib.sha256(nb).hexdigest()}'), encoding='utf-8', newline='\n')
print('patched 7039 ->', cid, star, lvl)
