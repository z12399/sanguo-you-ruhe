# 三關共用銘文組合交叉驗證：新種子 400000 起 256 場
cd /e/sanguo-you-ruhe; S=evidence/story-20261214
Y=card206:s3
for sd in 167:2 172:2 173:1; do st=${sd%:*}; d=${sd#*:}
PYTHONIOENCODING=utf-8 python $S/mks.py $S/ix$st.json $st $d 256 8 \
 "原陣=$Y,card220:i2201,card150,card90,card82,card187,card145,card210" \
 "A鞠還魂南重生=$Y,card220:i2201,card150:i2208,card90,card82,card187,card145,card210:i2164" \
 "B高還魂鞠補刀=$Y,card220:i2201,card150:i2216,card90:i2208,card82,card187,card145,card210" \
 "C高城主董豪氣=$Y,card220:i2200,card150,card90:i2206,card82,card187,card145,card210" \
 "D鞠還魂南重生高城主=$Y,card220:i2201,card150:i2208,card90:i2206,card82,card187,card145,card210:i2164" \
 "E鞠還魂南重生高城主董豪氣=$Y,card220:i2200,card150:i2208,card90:i2206,card82,card187,card145,card210:i2164" \
 "F鞠補刀高還魂南重生=$Y,card220:i2201,card150:i2216,card90:i2208,card82,card187,card145,card210:i2164" \
 "G鞠還魂高還魂南重生=$Y,card220:i2201,card150:i2208,card90:i2208,card82,card187,card145,card210:i2164" \
 "H鞠補刀高城主董豪氣=$Y,card220:i2200,card150:i2216,card90:i2206,card82,card187,card145,card210" >/dev/null
python -c "import json;p='$S/ix$st.json';s=json.load(open(p,encoding='utf-8'));s['seeds']=list(range(400000,400256));json.dump(s,open(p,'w',encoding='utf-8'),ensure_ascii=False)"
echo "##### $st-$d"; sh $S/runs.sh ix$st | grep "%"; done
