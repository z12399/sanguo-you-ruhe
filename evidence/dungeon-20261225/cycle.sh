#!/bin/bash
# cycle.sh <停止時刻，例如 "2026-12-27 21:30">：整夜輪流改進全局計畫（大核心；省電核心上另外一直跑 softclimb.py）
# 一輪＝放開爬坡 refree → 整體配置 assign → 自動硬收再修補 perturb ×2 → plan.py 打磨 30 分鐘。每一步都會重讀最新的計畫，比較省才寫回去
W=E:/sanguo-you-ruhe/outputs/phone-native/rog; END=$(date -d "$1" +%s); k=0; export SG_BG=1 SG_CORES=big
say() { echo "$(date +%H:%M:%S) $*" >> $W/cycle.txt; }
while [ $(date +%s) -lt $END ]; do
  k=$((k+1)); say "第 $k 輪開始"; J() { python -X utf8 -c "import json;print('%.2f'%json.load(open('$W/plan.json',encoding='utf-8'))['J'])"; }
  [ -e $W/skip-refree ] && rm -f $W/skip-refree || { SG_NICE=4 python -X utf8 -u refree.py all 2 > $W/refree.txt 2>&1; say "放開爬坡完：$(grep -c 秒 $W/refree.txt) 支"; }
  SG_NICE=3 SG_CORES=all python -X utf8 -u assign.py 40 > $W/assign5.txt 2>&1; say "整體配置：$(grep '最好：' $W/assign5.txt | cut -c9-60)，計畫 $(J)"
  for i in 1 2; do SG_NICE=3 SG_CORES=all python -X utf8 -u perturb.py auto > $W/perturb-auto.txt 2>&1; cat $W/perturb-auto.txt >> $W/perturb-all.txt; say "硬收 $i：$(grep '的解法\|沒有值得' $W/perturb-auto.txt | cut -c9-70)｜$(grep '最後比較' $W/perturb-auto.txt | cut -c9-90)｜計畫 $(J)"; done
  cat $W/plan.txt >> $W/plan-prev.txt; SG_NICE=6 python -X utf8 -u plan.py 1800 35 > $W/plan.txt 2>&1; say "打磨完，計畫 $(J)"
done
say 時間到
