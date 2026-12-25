"""合併兩種長期價值：以目前持牌為底的抽樣（condlate.json）與全卡池打第 120 關以後敵陣的好陣容占比（fp125share.json）→ late.json"""
import json, shutil
import rogsim as R
W = R.WORK; old = W / 'late_old.json'
if not old.exists(): shutil.copy(W / 'late.json', old)
a, b, c = (json.load(open(p, encoding='utf-8')) for p in (W / 'condlate.json', W / 'fp125share.json', old))
v = {n: .5 * a.get(n, .05) + .4 * b.get(n, 0) + .1 * c.get(n, .1) if n in a else .5 * b.get(n, 0) + .5 * c.get(n, .1) for n in set(a) | set(b) | set(c)}
json.dump(v, open(W / 'late.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('長期價值前 40：', ' '.join('%s%.0f' % (n, 100 * v[n]) for n in sorted(v, key=lambda n: -v[n])[:40]))
