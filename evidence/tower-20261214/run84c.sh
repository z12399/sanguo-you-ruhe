# 每種召喚目標各自匯出（設定檔副本不同）：random（原樣）、呂綺玲 5★Lv60／Lv70、諸葛果 5★Lv70、魔呂布（強度驗證）
set -e
cd /e/sanguo-you-ruhe
export MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8
PY=E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe
python evidence/tower-20261214/mk84c.py evidence/tower-20261214/v84c.json $1
for t in "rand" "lqL60 77 5 60" "lqL70 77 5 70" "zgg70 155 5 70" "lvbu 702 5 60"; do
  set -- $t; O=evidence/tower-20261214/o84c-$1; rm -rf $O
  $PY evidence/tower-20261213/export_tower.py evidence/tower-20261214/v84c.json $O | tail -1
  [ "$1" != rand ] && python evidence/tower-20261214/patch_huahun.py $O $2 $3 $4
  ADB="/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb -s R5CT120ZJLY" sh tools/phone-native/run_phone.sh $O -j 7 2>&1 | tail -1
  echo "=== $1"; python evidence/tower-20261213/sumtower.py $O
done
