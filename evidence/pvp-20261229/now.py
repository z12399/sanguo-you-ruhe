"""使用者 12/29 畫面上的防守隊（援兵 60 級）：實際守得住誰。"""
from real import *
N = {'現在的防守隊': '黃月英 假死3／關銀屏 暴擊3／鮑三娘 緩速／張星彩 還魂／夏侯涓 多重5／王桃 神速／王悅 豪氣／甘氏 體魄3'}
if __name__ == '__main__':
    print([(G.NAME[c['id']], c['stars'], c['level'], c['attack'], c['hp']) for c in side(N['現在的防守隊'], '援兵', 3)['cards']])
    fight(N, [('援兵', g) for g in (3, 4, 5, 6)], 100, 985_000_000, 'now_d', defend=True)
    fight(N, [('援兵', 3)], 100, 986_000_000, 'now_a')
