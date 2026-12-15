#!/bin/sh
# 用法: sh ins.sh <關名> '<陣容JSON>' 銘1 銘2 ...  → 第20、30關代表評估
H=$(cd "$(dirname "$0")" && pwd); N=$1; LU=$2; shift 2
IO=$(printf '"%s",' "$@"); IO="[${IO%,}]"
for st in 20 30; do
  L=$([ $st = 20 ] && echo "[51,52,53,54,55,56,57,58,59,60]" || echo "[100,101,102,103,104,105,106,107,108,109,110,111,112]")
  echo "{\"stage\":$st,\"cap\":${CAP:-130},\"level_ids\":$L,\"seeds\":20,\"sids\":[16],\"lineup\":$LU,\"ins_offer\":$IO}" > "$H/live-20261215/$N-ins-$st.json"
  echo "=== 第 $st 關 ==="; sh "$H/pe.sh" $N-$st "$H/live-20261215/$N-ins-$st.json"
done 2>&1 | tee "$H/live-20261215/$N-ins.txt"
