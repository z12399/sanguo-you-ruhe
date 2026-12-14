# runs.sh TAG  （SPEC = evidence/story-20261214/TAG.json）
cd /e/sanguo-you-ruhe; O=evidence/story-20261214/o-$1; rm -rf $O
MSYS_NO_PATHCONV=1 PYTHONPATH=src PYTHONIOENCODING=utf-8 E:/sanguo-you-ruhe-local/venv-native/Scripts/python.exe evidence/story-20261214/export_story.py evidence/story-20261214/$1.json $O | tail -2
ADB="/c/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb -s R5CT120ZJLY" MSYS_NO_PATHCONV=1 sh tools/phone-native/run_phone.sh $O -j 7 2>&1 | tail -1
PYTHONIOENCODING=utf-8 python evidence/tower-20261213/sumtower.py $O
