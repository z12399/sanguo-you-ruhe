cd /e/sanguo-you-ruhe; S=evidence/story-20261214
Y=card206:s3; D=card220:i2201; J=card150; G=card90; H=card82; C=card187; T=card145; N=card210; P=card213
for sd in 172:2 173:1 174:1 175:1; do st=${sd%:*}; d=${sd#*:}
python - $st $d "$Y,$D,$J,$G,$H,$C,$T,$N" "$T,$H,$P,$Y,$D,$J,$G,$C" <<'PY'
import json,subprocess,sys
st,d,A,B=sys.argv[1:5]; V={}
for sid in (2,8,11):
    for nm,L in (('原陣',A),('童華龐',B)):
        subprocess.run(['python','evidence/story-20261214/mks.py','evidence/story-20261214/tmp.json',st,d,'128',str(sid),'%s-s%d=%s'%(nm,sid,L)],capture_output=True)
        V.update(json.load(open('evidence/story-20261214/tmp.json',encoding='utf-8'))['variants'])
s=json.load(open('evidence/story-20261214/tmp.json',encoding='utf-8')); s['variants']=V
json.dump(s,open('evidence/story-20261214/r%s_%s.json'%(st,d),'w',encoding='utf-8'),ensure_ascii=False)
PY
echo "##### $st-$d"; sh $S/runs.sh r${st}_$d | grep "%"; done
