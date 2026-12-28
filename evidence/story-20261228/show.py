"""印定稿隊的卡名、星級、等級、銘文、統率（不需要手機）。"""
from nh import *
W=[226,145,213,224,187,298,211,229]
print(cost(W), len({cid(x) for x in W})==len(W)); [print(desc(x)) for x in W]
