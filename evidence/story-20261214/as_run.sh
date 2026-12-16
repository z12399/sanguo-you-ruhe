# as_run.sh：跑 as/*.json 全部（手機原生），每關輸出到 o-as/
cd /e/sanguo-you-ruhe; S=evidence/story-20261214; mkdir -p $S/o-as
for f in $S/as/a*.json; do t=$(basename $f .json); O=$S/o-as/$t; rm -rf $O
 MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8 E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe $S/export_story.py $f $O >/dev/null 2>&1
 ADB="/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb -s R5CT120ZJLY" MSYS_NO_PATHCONV=1 sh tools/phone-native/run_phone.sh $O -j 7 >/dev/null 2>&1
 echo "##### $t"; PYTHONIOENCODING=utf-8 python evidence/tower-20261213/sumtower.py $O | grep "%"
done
