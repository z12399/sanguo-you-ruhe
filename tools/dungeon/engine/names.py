"""卡片、銘文、敵陣的中文名單（繁體）與每一段會出現的東西，給網頁用。
資料來源：實機設定檔（rogsim.LIVE）；繁體卡名與技能文字取自佈陣網站的圖鑑資料 site/data/catalog.json（main 分支）。
重建：python names.py build   → 寫 names.json；平常只讀 names.json。"""
import json, re, subprocess, sys
import rogsim as R

F = R.HERE / 'names.json'
RANK = {4: 'S', 3: 'A', 2: 'B', 1: 'C', 0: 'D'}
SID = {1: '雷暴', 2: '援兵', 3: '石膚', 4: '破魔', 5: '鼓舞', 6: '骨刺', 7: '爆破', 8: '復生', 9: '毀滅', 10: '術鏡', 11: '淨化', 12: '修葺', 13: '禁言', 14: '繳械', 15: '封印', 16: '暈眩'}


def build():
    import opencc, pypinyin
    cc, back = opencc.OpenCC('s2tw'), opencc.OpenCC('t2s'); fix = lambda s: cc.convert(s or '').replace('纹', '紋').replace('甦醒', '蘇醒')
    site = json.loads(subprocess.run(['git', 'show', 'origin/main:site/data/catalog.json'], capture_output=True, cwd=R.REPO).stdout.decode('utf-8')); S = {back.convert(c['n']): c for c in site['cards']}
    ids = set(R.POOL_IDS) | {i for n in R.ROG for v in R.slot_ids(n) for i in v}; PY = {'乐进': 'yue jin'}; py = lambda s: PY.get(s) or ' '.join(pypinyin.lazy_pinyin(s))
    last = lambda t: re.sub(r'\{([^{}]*)\}', lambda m: m[1].split('|')[-1], t[-1] if isinstance(t, list) else t or '')      # 圖鑑的 {1★|2★|…}（有的整段分星級寫成清單）：地牢的卡都是滿星，取最後一個
    C = {}
    for i in sorted(ids):
        n = R.NAME[i]; x = S.get(n); t = x['n'] if x else fix(n); old = C.get(n)
        if old and i not in R.POOL_IDS: continue
        C[n] = dict(t=t, py=py(n), r=RANK[int(R._card[i]['Rare'])], c=x['c'] if x else '', cost=R.COST[i], pool=[k for k, v in R.POOL.items() if i in v], sk=[[k['n'], k['k'], last(k['t'])] for k in x['sk']] if x else [])
    D = {}
    for l in open(R.REPO / 'evidence/dungeon-20261212/inscriptions.txt', encoding='utf-8'):
        p = l.rstrip('\n').split(' ', 3)
        if len(p) == 4: D[p[2]] = re.sub(r'\s+', ' ', p[3])
    I = {R.INAME[i]: dict(t=fix(R.INAME[i]), py=py(R.INAME[i].rstrip('!#*+0123456789')), tier=r, tt=fix(D.get(R.INAME[i], ''))) for i, r in R.INS.items() if r >= 3 and i in R.INAME}
    F.write_text(json.dumps(dict(cards=C, ins=I), ensure_ascii=False, indent=0), encoding='utf-8', newline='\n'); return C, I


_D = json.loads(F.read_text(encoding='utf-8')) if F.exists() else dict(cards={}, ins={})
CARD, INS = _D['cards'], _D['ins']


def c(n): return CARD[n]['t'] if n in CARD else n
def i(n): return INS[n]['t'] if n in INS else n or ''
def ci(n, x): return c(n) + ('［%s］' % i(x) if x else '')
def foe(l): return c(R.ROG[R.base(l)].get('name'))


if __name__ == '__main__' and sys.argv[1:] == ['build']:
    C, I = build(); print(len(C), '張卡', len(I), '個銘文'); bad = [n for n, v in C.items() if not v['sk']]; print('沒有技能文字：', bad)
    print('沒有效果文字：', [n for n, v in I.items() if not v['tt']][:30]); print(list(C.items())[5]); print(list(I.items())[60])
