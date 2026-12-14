"""第 82 關：使用者問辛憲英、左慈 3★70 幻化能否用上。推薦陣容（許操詡懿仁慈甄青）逐格替換。"""
import json, sys
spec_out, ns = sys.argv[1], int(sys.argv[2])
s = json.load(open('evidence/tower-20261213/v82f.json', encoding='utf-8'))
best = s['variants']['推薦 許操詡懿仁慈甄青 復生4']
n = json.load(open('outputs/player-current-cost-source-20261101/v2-with-ui-limits/capture20261213/snapshot.public.json', encoding='utf-8'))['snapshot']['state']['cost_source']['owned_card_costs']
K = {r['instance']: dict(r['card'], skin=0) for r in n}
def sw(*pairs):
    c = [dict(x) for x in best['down_cards']]
    for i, k in pairs: c[i] = dict(K[k])
    return dict(best, down_cards=c)
V = {'推薦（左慈1★Lv1）': best, '左慈換3★70幻化': sw((5, 'card229')), '左慈換1★70推拿5': sw((5, 'card194')),
     '辛憲英換甄姬': sw((6, 'card231')), '辛憲英換司馬懿': sw((3, 'card231')), '辛憲英換許褚': sw((0, 'card231'))}
s['variants'] = V; s['seeds'] = list(range(102000, 102000 + ns))
json.dump(s, open(spec_out, 'w', encoding='utf-8'), ensure_ascii=False); print(len(V))
