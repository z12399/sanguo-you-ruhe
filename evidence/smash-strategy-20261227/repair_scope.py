"""核對修葺舊解說與闖天關敵陣。只讀既有資料，不載入戰鬥程式。"""
import argparse
import csv
import hashlib
import json
import re
import runpy
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
base = runpy.run_path(str(HERE / "check.py"))
core = base["XML"]["core"]
rog, smash = base["rog"], base["smash"]
RUN_SHA = "9a274c4478fde8c46ccdfefa3ab63d2b420fa0334137e20b93df236541ac5290"


def extract(path):
    raw = path.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == RUN_SHA
    log = json.loads(raw)["log"]
    battles = [x for x in log if "deck" in x and "lid" in x and 150 <= x["stage"] <= 410]
    assert len(battles) == 265 and sum(x["stage"] <= 265 for x in battles) == 117
    for x in battles:
        if x["sid"] != 12:
            continue
        note = x["why"]
        suffix = note.split("；")[-1]
        close = re.fullmatch(r"兵法用修葺或(.+)差不多", suffix)
        ahead = re.fullmatch(r"兵法不用修葺、改(.+)剩 (\d+)%", suffix)
        assert close or ahead
        # 用原程式的門檻分支，不能從四捨五入的兩個百分比重算門檻。
        yield [str(x["stage"]), str(x["lid"]), str(int(note.startswith("拿第"))),
               re.search(r"原本 (\d+)%", note)[1], (ahead or close)[1], ahead[2] if ahead else ""]


def audit(path=None):
    with (HERE / "repair-scope.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))[1:]
    if path:
        assert rows == list(extract(path))
    assert len(rows) == 51 and sum(int(r[0]) <= 265 for r in rows) == 27
    leaders = [r for r in rows if r[5]]
    assert all(r[2] == "0" for r in leaders)
    assert Counter(int(r[1]) for r in leaders) == {322: 6, 301: 2, 317: 1}
    assert min(a for a, ids in base["pools"].items()
               if any(core(smash[i]) == core(rog[322]) for i in ids)) == 1500
    for start, n, stages in [(80, 13, [280, 285]), (150, 19, [274, 280, 285])]:
        # 按整組敵陣比對，包含編號不同但內容相同的情形。
        targets = {core(smash[i]) for i in base["pools"][start]}
        matched = [r for r in rows if core(rog[int(r[1])]) in targets]
        assert len(matched) == n and [int(r[0]) for r in matched if r[5]] == stages
        print("闖天關區段起點", start, "符合設定的解說", n, "達門檻的地牢關數", stages)
    assert [r[3:] for r in leaders if r[1] == "301"] == [["97", "復生", "92"], ["95", "暈眩", "92"]]
    lvbu = [r for r in rows if r[1] == "303"]
    assert len(lvbu) == 5 and all(r[3] == "100" and not r[5] for r in lvbu)
    teams = base["load"]("evidence/smash-retest-20261226/site-teams.json")
    orig = {t["id"]: (t["sid"], t["gate"], t["rates"][teams["floors"].index(140)]) for t in teams["teams"]}
    assert teams["samples"] == 500 and orig["301"] == (8, 5, 53.8) and orig["303"] == (5, 5, 70.8)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, help="可選。核對 12/27 第 410 關結束時的 run.json 原件")
    audit(parser.parse_args().run)
