"""南華保留豪氣（使用者 12/15），只換鞠義、高順：兩卡銘文組合網格，三關各 128 場（新種子 500000 起）。"""
import json, sys, subprocess
st, d, out = sys.argv[1], sys.argv[2], sys.argv[3]
J = {'推拿5': 0, '還魂': 2208, '補刀': 2216, '火咒5': 2009, '斬殺5': 2184, '城主': 2206, '反擊5': 2074, '格擋5': 2084}
G = {'巫蠱4': 0, '還魂': 2208, '城主': 2206, '重生5': 2164, '毒咒5': 2014, '斬殺5': 2184, '巫蠱5': 2194}
args = []
for jn, ji in J.items():
    for gn, gi in G.items():
        j = 'card150' + (f':i{ji}' if ji else ''); g = 'card90' + (f':i{gi}' if gi else '')
        args.append(f'鞠{jn}高{gn}=card206:s3,card220:i2201,{j},{g},card82,card187,card145,card210')
subprocess.run(['python', 'evidence/story-20261214/mks.py', out, st, d, '128', '8'] + args, check=True, capture_output=True)
s = json.load(open(out, encoding='utf-8')); s['seeds'] = list(range(500000, 500128)); json.dump(s, open(out, 'w', encoding='utf-8'), ensure_ascii=False)
