# 一眼看現況（只讀）：推關最後幾行、各規劃程式的最新一行、手機電量。用法：bash st.sh [推關行數]
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; date +%H:%M:%S
echo "== 推關"; tail -${1:-4} $W/auto.log | cut -c1-430; [ -e $W/busy ] && echo "（正在評估）"
for f in reach perturb assign3 plan free-little; do [ -e $W/$f.txt ] && echo "== $f" && tail -2 $W/$f.txt | cut -c1-330; done
cut -c1-175 $W/guard.json
