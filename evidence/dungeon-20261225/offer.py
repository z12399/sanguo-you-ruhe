"""每一段會出現哪些銘文。獨立成一個檔，auto.py 和 target.py 都要用，免得互相匯入。"""
import rogsim as R


def off_names(stage):
    """這一段會出現的銘文：{畫面上認得的字（去掉六階以上的 !、#、*）: 正式名稱}。"""
    tier = {4} if stage <= 20 else {5} if stage <= 50 else {5, 6} if stage <= 200 else {5, 6, 7} if stage <= 400 else {6, 7, 8}
    # 第 2～20 關前：這週 80 個選項全是四階，和活動說明相同。第 202 關前第一次看到「#」（2026-12-26）；第 302～400 關 400 個裡沒有「*」；第 401 關後五階不再出現、開始有「*」（2026-12-27，第 404 關前的絕刃*）
    return {R.INAME[i].rstrip('!#*+'): R.INAME[i] for i, r in R.INS.items() if r in tier and i in R.INAME}
