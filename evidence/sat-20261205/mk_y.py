"""晚場無封印：掃描前幾名 × 復生（預設第 3 回合起／設 5 = 第 5 回合起），1000 條新種子。"""
import json
w=json.load(open('outputs/sat/w15-spec.json',encoding='utf-8'))['variants']
pick=['廖化5★70@7','徐庶5★70@7','孙尚香5★70@2','董白5★70@2','于禁4★70@2','曹冲4★70@7']
v={}
for k in['基準']+pick:
    lu=w[k]['lineup']
    v[f'{k}|復生預設']={"lineup":lu,"sid":8,"lvl":60}
    v[f'{k}|復生起5']={"lineup":lu,"sid":8,"lvl":60,"gate":5}
json.dump({"out":"unused","seeds":list(range(68100,69100)),"control":"基準|復生預設","scenario":"models/boss-rotation-saturday1015-scenario-20261101-v1.json","variants":v},open('outputs/sat/y15-spec.json','w',encoding='utf-8'),ensure_ascii=False)
for k in pick:print(k,w[k]['lineup'])
