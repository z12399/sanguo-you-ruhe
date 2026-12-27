"""每一段會出現哪些銘文。獨立成一個檔，auto.py 和 target.py 都要用，免得互相匯入。"""
import rogsim as R


def off_names(stage):
    """這一段會出現的銘文：{畫面上認得的字（去掉六階以上的 !、#、*）: 正式名稱}。"""
    tier = {3, 4} if stage <= 20 else {5} if stage <= 50 else {5, 6} if stage <= 200 else {5, 6, 7}      # 第 202 關前第一次看到「女緣#」（2026-12-26 13:50）
    if stage > 300: tier |= {8}                             # 第 300 關後會不會出「*」還不知道，先認得就好
    return {R.INAME[i].rstrip('!#*+'): R.INAME[i] for i, r in R.INS.items() if r in tier and i in R.INAME}
