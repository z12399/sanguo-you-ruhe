# 對所有仍缺星且已解鎖的（關,難度）做排序搜尋，每組 12 種排序 × 64 場
cd /e/sanguo-you-ruhe
for sd in 151_3 154_3 156_3 157_2 160_3 161_2 162_3 164_1 165_2 167_3 168_2 169_2 170_2 171_3 172_3 173_1; do
  st=${sd%_*}; d=${sd#*_}
  [ -f evidence/story-20261214/as/v$sd.json ] || { echo "## $sd 無陣容檔"; continue; }
  PYTHONIOENCODING=utf-8 python - $st $d <<'PY'
import json,random,subprocess,sys
st,d=sys.argv[1],sys.argv[2]
v=json.load(open('evidence/story-20261214/as/v%s_%s.json'%(st,d)))
args=[]
for tag in ('A','B','C'):
    if tag not in v: continue
    c=v[tag]; random.seed(int(st))
    for i in range(12):
        p=c[:]
        if i: random.shuffle(p)
        args.append('%s%d=%s'%(tag,i,','.join(p)))
subprocess.run(['python','evidence/story-20261214/mks.py','evidence/story-20261214/oa%s_%s.json'%(st,d),st,d,'64','8']+args,check=True,capture_output=True)
PY
  echo "## $sd"; sh evidence/story-20261214/runs.sh oa$sd | grep % | head -2
done
