cd /e/sanguo-you-ruhe; S=evidence/story-20261214
T="card206:s3,card220:i2201,card150,card90,card82,card187,card145,card210"
for sd in 155:2 162:2 164:1 167:2 168:2 169:2 170:2 171:2 172:1 166:3 165:2 159:2 158:2 161:2 163:2 157:2 160:2 156:2; do
 st=${sd%:*}; d=${sd#*:}
 python - $st $d <<'PY'
import json,subprocess,sys
st,d=sys.argv[1],sys.argv[2]; V={}
for sid in (0,2,8,11):
    subprocess.run(['python','evidence/story-20261214/mks.py','evidence/story-20261214/tmp.json',st,d,'64',str(sid),'T-s%d=%s'%(sid,"card206:s3,card220:i2201,card150,card90,card82,card187,card145,card210")],capture_output=True)
    V.update(json.load(open('evidence/story-20261214/tmp.json',encoding='utf-8'))['variants'])
s=json.load(open('evidence/story-20261214/tmp.json',encoding='utf-8')); s['variants']=V
json.dump(s,open('evidence/story-20261214/t%s_%s.json'%(st,d),'w',encoding='utf-8'),ensure_ascii=False)
PY
 echo "##### $st-$d"; sh $S/runs.sh t${st}_$d | grep "%"
done
