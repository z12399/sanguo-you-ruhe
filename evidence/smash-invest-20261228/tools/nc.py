"""未持有卡（1★70）篩選：弱組、各換一張、放第1格或原位；初篩後前3變化以新種子複驗。nc.py scan|conf [卡…]"""
from up import *
import xml.etree.ElementTree as ET
CF=str(M.BASE/'config')+'/'
SK={int(e.get('ID')):(int(e.get('Prototype') or 0),[c.get('Value') for c in e]) for e in ET.parse(CF+'CardSkill.xml').getroot().iter('Skill') if (e.get('ID') or '').isdigit()}
CB={int(c.get('ID')):c for c in ET.parse(CF+'CardBaseInfo.xml').getroot().iter() if (c.get('ID') or '').isdigit() and c.get('Pre')}
CG=[{int(s.get('id')) for s in g} for g in ET.parse(CF+'Inscription.xml').getroot().find('ConflictSkills')]
def can(i,st,ins):
    n=CB[i].find(f'Skills_{st}');h={SK[int(z.get('ID'))][0] for z in (n if n is not None else []) if (z.get('ID') or '').isdigit() and int(z.get('ID')) in SK};p=SK[ins][0]
    return p not in h and not any(p in g and h&g for g in CG)
NAMES='凌操 沮授 周處 臧霸 戲志才 徐芸 張仲景 郝昭 朱然 呂綺玲 關平 黃承彥 文欽 孫魯育 張寧 卑彌呼 伏皇后 關興'.split()
ID={}
for i,n in G.NAME.items():
    if n in NAMES and i not in ID.values() and n not in ID and i<330: ID[n]=i
def weak():
    b={g:max(v['160'] for v in B[g].values()) for g in GR};return [g for g in GR if b[g]<90]
def variants(t,k):
    o=[]
    for i in range(len(t)):
        r=t[:i]+t[i+1:]
        for p in dict.fromkeys((0,i)):
            q=r[:p]+(k,)+r[p:]
            if ok(q): o.append(q)
    if len(t)<8:
        for p in (0,2,len(t)):
            q=t[:p]+(k,)+t[p:]
            if ok(q): o.append(q)
    if len(o)<6:
        for a in range(len(t)):
            for c in range(a+1,len(t)):
                r=tuple(z for n,z in enumerate(t) if n not in(a,c));q=(k,)+r
                if ok(q): o.append(q)
    return o
P='outputs/phone-native/inv/nc.json'
if __name__=='__main__':
    D=json.load(open(P,encoding='utf-8')) if os.path.exists(P) else {}
    W=weak();print('弱組',W,ID,flush=True);S=str.join
    if '基準' not in D:
        D['基準']=dict(zip(W,sim([(*tops(g,1)[0],int(g),165) for g in W],300,940_000_000)))
    for n in (sys.argv[1:] or NAMES):
        for ins in (2201,) if can(ID[n],1,2201) else (2200,):
            key=f'{n}|{ins}'
            if key in D or not can(ID[n],1,ins): continue
            t0=time.time();J=[]
            for g in W:
                t,s,w=tops(g,1)[0];J+=[(q,s,w,int(g),165) for q in variants(t,new(ID[n],ins))]
            R=sim(J,24,941_000_000);d={}
            for j,r in zip(J,R): d.setdefault(str(j[3]),[]).append((r,list(j[0]),j[1],j[2]))
            D[key]={g:sorted(v,key=lambda x:-x[0])[:3] for g,v in d.items()}
            json.dump(D,open(P,'w',encoding='utf-8'),ensure_ascii=False)
            e={g:sum(x[0] for x in v)/len(v)-D['基準'][g] for g,v in D[key].items()}
            print(f"{key}｜前三平均差 {sum(max(0,x) for x in e.values())/26:.1f}｜",' '.join(f'{g}{x:+.0f}' for g,x in sorted(e.items(),key=lambda a:-a[1])[:7]),f'｜{len(J)*24}場 {time.time()-t0:.0f}秒',flush=True)
