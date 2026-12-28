"""甲隊（復生 3）與乙隊（復生 4）：拿掉一張看掉多少；升級、升星、裝備用幻化看加多少。對手＝同套強隊、難打隊型、普通隊＋一張頂級。"""
from s8 import *
def rep(t, a, b): return [b if x == a else x for x in t]
def variants(T, ups):
    V = {'現況': T}
    for x in T: V['－' + x.split()[0]] = [y for y in T if y != x]
    for lab, prs in ups.items():
        t = T
        for a, b in prs: t = rep(t, a, b)
        V['＋' + lab] = t
    return V
UP1 = {'董襲 70 級': [(DX, DX + ' ~70')], '鞠義 70 級': [(JY, JY + ' ~70')], '陳武 70 級': [(CW, CW + ' ~70')], '三張都 70 級': [(DX, DX + ' ~70'), (JY, JY + ' ~70'), (CW, CW + ' ~70')],
       '沙摩柯 80 級': [(MO, '沙摩柯 冥陣 ~80')], '沙摩柯 3 星': [(MO, MO + ' ^3')], '沙摩柯 5 星': [(MO, MO + ' ^5')], '徐庶幻化': [(XS, XS + ' +幻化')], '董襲幻化': [(DX, DX + ' +幻化')]}
UP2 = {'王越 80 級': [(WANGY, WANGY + ' ~80')], '沙摩柯 3 星': UP1['沙摩柯 3 星'], '沙摩柯 5 星': UP1['沙摩柯 5 星'], '王越幻化': [(WANGY, WANGY + ' +幻化')], '董襲鞠義 70 級': UP1['三張都 70 級'][:2]}
if __name__ == '__main__':
    w = sys.argv[1]; H = {k: v for k, v in hard().items() if k[0] != '普通隊 80'}
    if w == '1': go(variants(T1, UP1), [('復生', 3)], 30, 924_000_000, 's9a', H=H)
    if w == '2': go(variants(T2, UP2), [('復生', 5)], 30, 924_000_000, 's9b', H=H)
