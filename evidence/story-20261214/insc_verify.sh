# 換銘文最終組合驗證：新種子 300000 起 384 場，與原陣對照
cd /e/sanguo-you-ruhe; S=evidence/story-20261214
O='card206:s3,card220:i2201,card150,card90,card82,card187,card145,card210'
v(){ st=$1; d=$2; shift 2; PYTHONIOENCODING=utf-8 python $S/mks.py $S/iv$st.json $st $d 384 8 "原陣=$O" "$@" >/dev/null
python -c "import json;p='$S/iv$st.json';s=json.load(open(p,encoding='utf-8'));s['seeds']=list(range(300000,300384));json.dump(s,open(p,'w',encoding='utf-8'),ensure_ascii=False)"
echo "##### $st-$d"; sh $S/runs.sh iv$st | grep "%"; }
v 167 2 "南華重生5+鞠義還魂=card206:s3,card220:i2201,card150:i2208,card90,card82,card187,card145,card210:i2164" "只南華重生5=card206:s3,card220:i2201,card150,card90,card82,card187,card145,card210:i2164" "只鞠義還魂=card206:s3,card220:i2201,card150:i2208,card90,card82,card187,card145,card210"
v 172 2 "高順還魂+鞠義補刀=card206:s3,card220:i2201,card150:i2216,card90:i2208,card82,card187,card145,card210" "只高順還魂=card206:s3,card220:i2201,card150,card90:i2208,card82,card187,card145,card210"
v 173 1 "高順城主+董襲豪氣=card206:s3,card220:i2200,card150,card90:i2206,card82,card187,card145,card210" "只高順城主=card206:s3,card220:i2201,card150,card90:i2206,card82,card187,card145,card210"
