cd /e/sanguo-you-ruhe; S=evidence/story-20261214
Y=card206:s3; D=card220:i2201; J=card150; G=card90; H=card82; C=card187; T=card145; N=card210; P=card213; SC=card188; W=card189
for sd in 167:2 171:2 172:1; do st=${sd%:*}; d=${sd#*:}
PYTHONIOENCODING=utf-8 python $S/mks.py $S/q${st}.json $st $d 128 8 \
 "原陣=$Y,$D,$J,$G,$H,$C,$T,$N" \
 "童淵華佗龐德=$T,$H,$P,$Y,$D,$J,$G,$C" \
 "童淵宋朝龐德=$T,$SC,$P,$Y,$D,$G,$H,$C" \
 "童淵宋朝龐德王越=$T,$SC,$P,$W,$D,$G,$H,$C" \
 "于吉後接童淵華佗龐德=$Y,$T,$H,$P,$D,$J,$G,$C" >/dev/null
echo "##### $st-$d"; sh $S/runs.sh q${st} | grep "%"; done
