import json,sys
sc=sys.argv[1]; out=sys.argv[2]
KC,YZ,DD,JL,JW='+2278','+6628','+2292','+2294','+2300'
MS,JG,BN,HQ='#6705','#6806','#6753','#6756'
BEI=lambda k=KC+MS:'new164~90'+k
GUO=lambda k=KC+MS:'new155~90'+k
NING='new178~90'+DD+HQ; FU='new174~90'+JL+HQ; XI='new167~90'+DD+HQ
def V(l,sid=5,gate=4):return {"lineup":l,"sid":sid,"lvl":60,"gate":gate}
U=[BEI(),GUO(),NING,FU,XI]
v={"定案(持有)":{"lineup":['card257+2092','card194+2258','card193+2258','card216+2240','card177+2211','card163','card203+2253','card262+2221']},
 "U 卑果寧伏戲":V(U),
 "U 淨化":{"lineup":U},
 "卑一字滅蜀":V([BEI(YZ+MS)]+U[1:]),
 "卑狂刺金戈":V([BEI(KC+JG)]+U[1:]),
 "卑狂刺霸女符":V([BEI(KC+BN)]+U[1:]),
 "卑極武滅蜀":V([BEI(JW+MS)]+U[1:]),
 "果一字滅蜀":V([U[0],GUO(YZ+MS)]+U[2:]),
 "董白代卑":V(['new153~90'+KC+MS]+U[1:]),
 "黃舞蝶代卑":V(['new315~90'+KC+MS]+U[1:]),
 "孫尚香代果":V([U[0],'new24~90'+KC+MS]+U[2:]),
 "第5張關興":V(U[:4]+['new181~90'+JL+HQ]),
 "第5張張仲景":V(U[:4]+['new158~90'+JL+HQ]),
 "第5張甄姬":V(U[:4]+['new35~90'+DD+HQ]),
 "第5張董白":V(U[:4]+['new153~90'+KC+MS]),
 "第3格孫尚香(晚場對位)":V(U[:2]+['new24~90'+KC+MS]+U[2:4]),
}
json.dump({"scenario":f"models/boss-rotation-special{sc}-scenario-20261102-v2.json","seeds":list(range(30000,30300)),"workers":3,"control":"U 卑果寧伏戲","variants":v},open(out,"w",encoding="utf-8"),ensure_ascii=False,indent=1)
