"""檔案和手機的位置，還有開機檢查：少了什麼就用白話說，不要丟一串英文錯誤。"""
import importlib.util, os, shutil, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
LIVE = Path(os.environ.get('SG_LIVE') or 'E:/sanguo-you-ruhe/outputs/live-config-20261225/config')      # 從實機抓的設定檔；遊戲改版後重抓，改這個環境變數
WORK = Path(os.environ.get('SG_WORK') or 'E:/sanguo-you-ruhe/outputs/phone-native/dungeon')               # 這一輪的紀錄、隊庫、計畫都在這裡，和舊的推關程式（rog）分開
EXP = REPO / 'evidence/client-resources/game-google-0.43.3/assets/config/ExpConfig.xml'
ADB = [os.environ.get('SG_ADB') or 'C:/Users/DefaultUser/AppData/Local/Android/Sdk/platform-tools/adb.exe', '-s', os.environ.get('SG_PHONE') or 'R5CT120ZJLY']
DEST = '/data/local/tmp/sg/dungeon'
LIB = Path(os.environ.get('SG_LIB') or 'E:/sanguo-you-ruhe-local/apk-resources/native-static-20261031-2m6aobg0/libMyGame.so')      # 遊戲戰鬥程式的備份（和手機上的一模一樣），手機上的不見了才用


def missing():
    """回傳開不起來的原因（空的就是沒問題）。手機沒接不算，網頁上會說。"""
    bad = []
    if sys.version_info < (3, 10): bad.append('Python 太舊：現在是 %s，要 3.10 以上' % sys.version.split()[0])
    if not importlib.util.find_spec('numpy'): bad.append('這個 Python 沒有 NumPy。請開命令列執行：python -m pip install numpy')
    x = [n for n in ('CardBaseInfo.xml', 'CardSkill.xml', 'Inscription.xml', 'CardPool.xml', 'RogInfo.xml') if not (LIVE / n).is_file()]
    if x: bad.append('找不到遊戲設定檔 %s，應該要在 %s' % ('、'.join(x), LIVE))
    if not EXP.is_file(): bad.append('找不到等級表 %s。整個專案資料夾要在一起，不能只複製 tools/dungeon' % EXP)
    if not shutil.which(ADB[0]): bad.append('找不到連手機的程式 ADB：%s' % ADB[0])
    try: WORK.mkdir(parents=True, exist_ok=True)
    except OSError as e: bad.append('存進度的資料夾建不起來：%s（%s）' % (WORK, e))
    return bad
