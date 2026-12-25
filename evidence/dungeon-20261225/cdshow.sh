# 顯示兩份選卡評估的重點
for f in cda cdb; do head -9 $1/$f.txt | cut -c1-140; tail -n 20 $1/$f.txt | awk '{print $2,$3}' | tr '\n' '|'; echo; done
