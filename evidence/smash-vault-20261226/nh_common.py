from li1 import *
W=json.load(open('outputs/phone-native/diag79/nh0.json'))['5'];K=next(k for k,x in M.CARDS.items() if x['card']['id']==75 and x['ins_tw']=='豪氣');W['豪氣']=M.CARDS[K]['card']['inscription']
def nh(st,name):
    n=f'NH{st}_{name}'
    if n not in M.CARDS: x=json.loads(json.dumps(M.CARDS[K]));x['card']['stars']=st;x['card']['inscription']=W[name];x['ins_tw']=name;M.CARDS[n]=x
    return n
