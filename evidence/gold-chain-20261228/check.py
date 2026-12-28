"""核對三份結果、關鍵例子與離線對照頁。加 --embed 只更新 HTML 內嵌數值。"""
import json
import re
import sys
import numpy as np
from calc import HERE, clean, money, report, pool, vault, PLATES
from guo import first_cost, guo_report
from one import report_one

HTML = HERE.parents[1]/"docs"/"gold-chain-20261228.html"


def read(path):
    return path.read_text(encoding="utf-8")


def checked(name,obj):
    saved = json.loads(read(HERE/name))
    assert saved == json.loads(json.dumps(obj)),name
    return saved


def display(key,s,gr):
    out = {k:s[k] for k in ("yuan","median","zero","vault")}
    if key.endswith("b"):
        g,n = map(int,key[:-1].split("g"))
        out["box"] = dict(cap=n,**gr["gold"][str(g)]["periods"][str(n)])
        assert abs(out["box"]["yuan"]-s["yuan"]) < 0.001
        prob = money(g,n)
    else:
        prob = np.zeros(int(key[:-1])+1)
        prob[-1] = 1.
    # 同一批元寶若單獨追諸葛果，記下拿到一組和五組的機率。
    b = 10*(len(prob)-1)
    first = first_cost(b,1/8)
    five = np.array([1.])
    for _ in range(5):
        five = np.convolve(five,first)[:b+1]
    out["guo"] = [prob@f.cumsum()[::10] for f in (first,five)]
    for idx,name in [("6","wu"),("1","money"),("2","superpack")]:
        v = s["packs"][idx]
        out[name] = {k:v[k] for k in ("packs","reference","rare6","total_S","bonus","left")}
        if idx!="1":
            out[name]["next"] = v["cards"]["75"]["p_next"]
        if idx=="2":
            out[name]["cheng"] = v["cards"]["166"]["p_next"]
            alt = s["alternatives"]["v6group"]
            out[name]["group"] = [alt["cards"][i]["p_next"] for i in ("75","166")]
    out["wei"] = s["packs"]["5"]["total_S"]
    return clean(out)


def main():
    gr = checked("results.json",report())
    guo = checked("guo.json",guo_report())
    one = checked("one.json",report_one())
    data = {k:display(k,s,gr) for k,s in gr["scenarios"].items()}
    v = data["10k"]["vault"]
    assert abs(v["first_k1"]-.75)<1e-9
    assert abs(v["first_k2"]-21/22)<1e-9 and abs(v["first_k3"]-219/220)<1e-9
    assert abs(v["either"]-(21/22+5*.75)/8)<1e-9
    assert abs(data["10k"]["wu"]["next"]-(1-(1-pool(6,"cards")[75])**200))<1e-9
    assert data["10k"]["guo"][0]==.75/8
    assert data["299g120b"]["guo"][1]==guo["sensitivity"]["8"]["p_five"]
    assert abs(data["299g120b"]["box"]["silver"]-120*200/29)<1e-8
    assert one["single"]["p_six"] < .1 and one["single"]["mean_six"][0]>1.
    assert abs(one["later"]["120"]["gold258"]-one_gold_threshold())<1e-8
    page = read(HTML)
    tag = '<script id="numbers" type="application/json">'
    before,values = page.split(tag)
    raw,after = values.split("</script>",1)
    if "--embed" in sys.argv:
        raw = json.dumps(data,ensure_ascii=False,separators=(",",":"))
        HTML.write_text(before+tag+raw+"</script>"+after,encoding="utf-8",newline="\n")
    assert json.loads(raw)==data
    assert set(re.findall('<option value="([^"]+)"',page))==set(data)
    # 新版首頁依使用者指定的每張金券一萬元寶，與有限次開箱分開。
    wu = pool(6,"cards")[75]
    cy = pool(2,"card_souls")[166]
    assert str(wu) in page and str(cy) in page
    assert round(500/(1-(1-wu)**10)) == 79114
    assert sum(1 for b in PLATES if b&1)==4 and 8400+6450==14850
    six = vault(29900,3)
    assert [round(six[g*100],3) for g in (1,49,99,299)]==[0.995,75.496,153.031,463.077]
    assert round((2990000//500)*10*wu,1)==37.9
    assert round((2990000//2888)*5*cy,2)==361.05
    print(f"定額換算、三份計算、{len(data)} 組分期預算和 HTML 核對通過")


def one_gold_threshold():
    # 獨立驗算。合併銀與元寶，用 120 箱的回券總數直接計算。
    f = np.array([1.])
    for _ in range(120):
        f = np.convolve(f,np.array([20,0,6,0,2,0,0,0,1])/29)
    return f[258-299+120:].sum()


if __name__=="__main__":
    main()
