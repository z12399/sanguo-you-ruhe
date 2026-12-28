"""2026-12-28 整週魔王重掃共用。持卡 12/26 快照，現用隊讀網站 JSON。"""
import pathlib,sys,os,re,json,time,statistics,subprocess,itertools
_rt=pathlib.Path.read_text
def _r(self,*a,**kw):
    if self.name=="smash-prep.json": self=pathlib.Path("E:/sanguo-you-ruhe/outputs/claude-hh1224/site/data/smash-prep.json")
    return _rt(self,*a,**kw)
pathlib.Path.read_text=_r
ARG=sys.argv[1:];sys.argv=['x','48']
OUTD='E:/sanguo-you-ruhe/outputs/bw28/'
_b=open('E:/sanguo-you-ruhe/outputs/claude-hh1224/bq3.py',encoding='utf8').read().replace("if __name__=='__main__':","if False:")
_b=re.sub(r"\nP='[^']*'",f"\nP='{OUTD}t/'",_b).replace("E:/sanguo-you-ruhe/outputs/claude-hh1224/boss",OUTD+"boss")
exec(_b)
BASE_IDS={i for i in cards if i<400}
for i in list(cards): del cards[i]
HYP.clear()
for r in json.load(open('E:/sanguo-you-ruhe/.claude/worktrees/zen-kepler-22f365/evidence/roster-20261226/cards.json',encoding='utf8'))['cards']:
    i=int(r['instance'][4:]);cards[i]=dict(card=r['card'],cost=r['cost'],name=r['name'],instance=r['instance'],inscription_name=r['inscription_name']);nm.setdefault(r['card']['id'],r['name']);conf.setdefault(r['card']['id'],set())
import xml.etree.ElementTree as ET
CFG='E:/sanguo-you-ruhe/outputs/live-config-20261228/config/'
RULE={}
for lv in ET.parse(CFG+'SpecialBossLevelInfo.xml').getroot().iter('BossInfo'):
    g=lambda t:{int(c.get('id')) for c in lv.findall(t)}
    RULE[lv.get('id')]=(int(lv.get('effectParam')),g('SpecialForce'),g('SpecialSex'),g('SpecialCard'),g('AbandonCard'))
CB={int(c.get('ID')):c for c in ET.parse(CFG+'CardBaseInfo.xml').getroot().iter('Card')}
def mult(t,a):
    e,F,X,K,_=RULE[t];n=0
    for i in a:
        c=CB[k(i)['id']];n+=(int(c.get('shili')) in F)+((1 if c.get('Female')=='1' else 2) in X)+(k(i)['id'] in K)
    return 1.35+e*n/100
def ok(t,a): return 1<=len(a)<=8 and len({k(i)['id'] for i in a})==len(a) and sum(cards[i]['cost'] for i in a)<=166 and not any(k(i)['id'] in RULE[t][4] for i in a)
def full(i): c=k(i);return f"{opencc.OpenCC('s2t').convert(nmi(i))}{c['stars']}★{c['level']}{opencc.OpenCC('s2t').convert(S.get(c['inscription'],'?')) if c['inscription'] else '無'}"
def bat(lo=30):
    while 1:
        o=subprocess.run(['adb','-s',PH,'shell','dumpsys battery'],capture_output=True,text=True).stdout;v=int(re.search(r'level: (\d+)',o).group(1));T=int(re.search(r'temperature: (\d+)',o).group(1))
        if v>=lo and T<440: return v
        print('電量',v,T,'等',flush=True);time.sleep(120)
def sim(tag,t,A,n,start,sid,gate):
    bat();tpl=SC[t][0];SC[t]=(tpl,sid,gate,A[0]);return [v for _,v,_ in go(tag,t,A,n,start)]
ALL=['1000','1010','1001','1011','1002','1012','1003','1013','1004','1014','1005','1015']
SKIP={'馬騰','马腾'}
POOL=[i for i in cards if i<400 and k(i)['level']>=50]
_f=next(i for i in POOL if t2s(nmi(i))=='法正');cards[92000005]=dict(cards[_f],card=dict(k(_f),stars=5));POOL.append(92000005)
