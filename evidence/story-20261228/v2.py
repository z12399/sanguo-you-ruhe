"""200 級定稿複驗（全新種子）。免費候選各 4,096 場；升星與備用銘文各 2,048 場。"""
from nh import *
B=[226,145,213,224,187,298,229,211]; W=[226,145,213,224,187,298,211,229]
V=[(B,8,6),(W,8,6),([226,145,213,224,187,298,94,211],8,6),([226,145,213,224,32,298,229,211],8,6),([213,145,226,224,187,298,229,211],8,6)]
V=[v for v in V if valid(K,v[0])]
run('v2',K,V,920000000,4096,chunk=8192); rep('v2',9)
def M(k,x,**kw):
    hyp(k,x,**kw)
    if x==298: H[k]['card'].update(level=77,attack=cards[298]['card']['attack'],hp=cards[298]['card']['hp'])
    return k
fate=next(i for i in rare if SK.get(i)=='命运!'); hua=1998
U=[(B,8,6)]+[([M('S%d'%s,298,stars=s) if x==298 else x for x in B],8,6) for s in (2,3,5)]+[([M('PF',213,inscription=fate) if x==213 else x for x in B],8,6),([M('PH',213,cost=22,inscription=hua) if x==213 else x for x in B],8,6)]
run('v2u',K,U,930000000,2048,chunk=8192); print('升級比較'); rep('v2u',9,False)
run('v2e0',K,V[:2],940000000,2048,chunk=8192,eg=0); print('敵方兵法第3回合起'); rep('v2e0',9)
