cd /e/sanguo-you-ruhe; S=evidence/story-20261214
Y=card206:s3; D=card220:i2201; J=card150; G=card90; H=card82; C=card187; T=card145; N=card210; P=card213
for sd in 167:2 171:2 172:1; do st=${sd%:*}; d=${sd#*:}
PYTHONIOENCODING=utf-8 python $S/mks.py $S/p${st}.json $st $d 128 8 \
 "原陣=$Y,$D,$J,$G,$H,$C,$T,$N" \
 "南華換龐德末=$Y,$D,$J,$G,$H,$C,$T,$P" \
 "龐德童淵最前=$P,$T,$Y,$D,$J,$G,$H,$C" \
 "于吉龐德童淵=$Y,$P,$T,$D,$J,$G,$H,$C" \
 "董襲龐德童淵=$D,$P,$T,$Y,$J,$G,$H,$C" \
 "華佗龐德童淵=$H,$P,$T,$Y,$D,$J,$G,$C" \
 "原陣童淵前移=$Y,$T,$D,$J,$G,$H,$C,$N" >/dev/null
echo "##### $st-$d"; sh $S/runs.sh p${st} | grep "%"; done
