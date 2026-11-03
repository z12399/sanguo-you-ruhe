"""Read-only, portable queries over public boss research receipts (stdlib only)."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import statistics
import sys
from pathlib import Path, PurePosixPath

DEFAULT_INDEX = "models/boss-research-index-20261103-v1.json"
TARGETS = {str(n) for n in range(1000, 1006)} | {str(n) for n in range(1010, 1016)} | {"1100", "1101"}
MEASURE = {"quantity": "known_positive_native_return_subtotal", "unit": "HP_damage", "object": "original_primary", "denominator": None}
PHASES = {"selection": "screening", "factorial": "screening", "mechanism": "screening", "validation": "validation"}
GENE = re.compile(r"^(card[1-9][0-9]*)(?:@([1-9][0-9]*))?(?:~([1-9][0-9]*))?(?:\+([0-9]+))?$")


class ResearchError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ResearchError(message)


def json_pointer(value, pointer):
    """RFC 6901 selection; a missing field is an error, never a factual zero."""
    require(isinstance(pointer, str) and (pointer == "" or pointer.startswith("/")), "JSON pointer格式不正確")
    if not pointer:
        return value
    for encoded in pointer[1:].split("/"):
        require(re.search(r"~(?![01])", encoded) is None, f"JSON pointer跳脫不正確：{pointer}")
        key = encoded.replace("~1", "/").replace("~0", "~")
        if isinstance(value, list):
            require(re.fullmatch(r"0|[1-9][0-9]*", key) is not None, f"JSON pointer陣列索引不正確：{pointer}")
            require(int(key) < len(value), f"JSON pointer不存在：{pointer}")
            value = value[int(key)]
        else:
            require(isinstance(value, dict) and key in value, f"JSON pointer不存在：{pointer}")
            value = value[key]
    return value


def public_path(root, filename):
    require(isinstance(filename, str) and "\\" not in filename and ":" not in filename, "來源必須是公開儲存庫相對路徑")
    path = PurePosixPath(filename)
    require(not path.is_absolute() and path.parts and path.parts[0] in {"docs", "evidence", "models"}, "來源只允許docs/evidence/models")
    require(".." not in path.parts and "." not in path.parts, "來源不可跳出儲存庫")
    resolved = (root / filename).resolve()
    require(resolved.is_relative_to(root.resolve()), "來源解析後跳出儲存庫")
    return resolved


def read_sources(index, root):
    documents = {}
    for name, ref in index["sources"].items():
        path = public_path(root, ref["file"])
        try:
            data = path.read_bytes()
        except OSError as error:
            raise ResearchError(f"來源缺失：{ref['file']}") from error
        require(len(data) == ref["bytes"] and hashlib.sha256(data).hexdigest() == ref["sha256"], f"來源漂移：{ref['file']}")
        text = data.decode("utf-8-sig")
        documents[name] = json.loads(text) if path.suffix == ".json" else text
    return documents


def selected(documents, origin):
    require(origin["source"] in documents, "未登錄的來源")
    require(not isinstance(documents[origin["source"]], str), "JSON pointer不可用於文字檔")
    return json_pointer(documents[origin["source"]], origin["pointer"])


def canonical_configuration(source_cards, layout, observed):
    require(layout in {"hyp_cards", "guild1100_cards"}, "未知配裝格式")
    cards, changes = [], []
    for i, card in enumerate(source_cards, 1):
        match = GENE.fullmatch(card["gene"])
        require(match is not None, f"不支援的持有基因：{card['gene']}")
        alias = match[1]
        require(alias in observed, f"缺少持有基準：{alias}")
        before = observed[alias]
        row = {"slot": card["slot"] if layout == "hyp_cards" else card["slot_1_based"],
               "gene": card["gene"], "alias": alias, "card_id": card["card_id"], "name": card["name"],
               "stars": card["stars"] if layout == "hyp_cards" else card["tested_stars"],
               "level": card["level"], "inscription": card["inscription"] if layout == "hyp_cards" else card["inscription_id"],
               "rune": card.get("rune"), "cost": card["cost"]}
        require(row["slot"] == i and row["card_id"] == before["card_id"], "配序或alias/CardID綁定不一致")
        for field in ("stars", "level", "inscription", "cost"):
            require(type(row[field]) is int and row[field] >= 0, f"配裝欄位無效：{field}")
        expected = {"stars": int(match[2]) if match[2] else before["stars"],
                    "level": int(match[3]) if match[3] else before["level"],
                    "inscription": int(match[4]) if match[4] else before["inscription"]}
        require(all(row[k] == v for k, v in expected.items()), f"基因與明示配裝不一致：{card['gene']}")
        for field in ("stars", "level", "inscription", "rune"):
            if row[field] is not None and row[field] != before[field]:
                changes.append({"alias": alias, "card_id": row["card_id"], "field": field, "observed": before[field], "hypothetical": row[field]})
        cards.append(row)
    require(1 <= len(cards) <= 8 and len({c["card_id"] for c in cards}) == len(cards), "牌數或CardID重複不合法")
    cost = sum(c["cost"] for c in cards)
    require(cost <= 166, "統率超過本輪166上限")
    return {"cards": cards, "cost": cost, "observed_vs_hypothetical_changes": changes,
            "configuration_scope": "hypothetical_loadout" if changes else "observed_loadout",
            "unreported_fields": [f"{c['alias']}.rune" for c in cards if c["rune"] is None]}


def configuration_source(documents, cfg):
    origin, group, family = cfg["origin"], cfg["source_group"], cfg["family"]
    doc, pointer = documents[origin["source"]], origin["pointer"]
    cards = selected(documents, origin)
    if family == "hyp_epochs":
        require(doc["boss"] == 1001 and pointer == f"/epochs/{origin['epoch']}/lineups/{group}/lineup", "配裝不屬於此週二實驗")
    elif family == "guild1100":
        require(doc["kind"] == "guild1100_mechanism_hypotheses_preregistration" and doc["scope"]["config_id"] == 1100, "配裝不屬於董白來源")
        parent = json_pointer(doc, pointer.rsplit("/", 1)[0])
        require(re.fullmatch(r"/new_variants/[0-9]+/cards", pointer) is not None and parent["name"].split("_")[0] == group, "董白配裝group不一致")
        require(parent["lineup"] == [c["gene"] for c in cards], "董白基因與完整配裝不一致")
    elif family == "saturday":
        require(doc["kind"] == "saturday_mechanism_preregistration", "配裝不屬於週六來源")
        parent = json_pointer(doc, pointer.rsplit("/", 1)[0])
        require(re.fullmatch(r"/proposed_lineups/[0-9]+/details", pointer) is not None and parent["name"].split("_")[0] == group, "週六配裝group不一致")
        require(parent["genes"] == [c["gene"] for c in cards], "週六基因與完整配裝不一致")
    elif family == "friday":
        require(doc["id"] == "friday-prereg-20261103", "配裝不屬於週五來源")
        source_name = pointer.rsplit("/", 1)[-1]
        require(pointer == "/pure_preflight/1004/lineups/" + source_name and source_name.split("_")[0] == group, "週五配裝group不一致")
        require(doc["candidate_spec"][source_name] == [c["gene"] for c in cards], "週五基因與完整配裝不一致")
    elif family == "wednesday":
        require(doc["id"] == "wednesday-result-20261103" and pointer == f"/lineups/{group}/cards", "配裝不屬於此週三group")
    elif family == "guild1101_historical":
        require(doc["kind"] == "guild1101_historical_tail_diagnostic_result" and pointer == "/lineup/cards" and group == "A_historical", "配裝不屬於張遼歷史診斷")
        require(doc["lineup"]["genes"] == [c["gene"] for c in cards], "張遼歷史基因與完整配裝不一致")
    else:
        raise ResearchError("未知配裝來源家族")
    return cards


def result_payload(documents, record):
    """Explicit adapters bind target, phase and damage fields; arbitrary pointers are not metric aliases."""
    origin = record["origin"]
    doc = documents[origin["source"]]
    target, group, epoch, layout = record["target_id"], origin["group"], origin["epoch"], origin["layout"]
    require(record["measure"] == MEASURE, "度量、單位、原王範圍或分母不符")
    require(record["phase"] == PHASES.get(epoch), "篩選與新種子驗證階段不符")
    if layout == "hyp_epochs":
        require(str(doc["boss"]) == target and target == "1001", "結果指向其他目標")
        expected = f"/epochs/{epoch}/lineups/{group}"
        block = json_pointer(doc, f"/epochs/{epoch}"); row = json_pointer(doc, expected)
        seeds = block["seeds"]; damage = [r["primary_known"] for r in row["per_seed"]]
        rounds = [r["ui_round"] for r in row["per_seed"]]
        require([r["seed"] for r in row["per_seed"]] == seeds, "逐帶順序與共用seed不一致")
        require(row["completed"] == row["expected"] == len(seeds) and row["failures"] == [], "不完整對局不可合併")
        round40 = sum(r >= 40 for r in rounds); source_cost = row["cost"]
    elif layout == "guild1100":
        require(target == "1100" and doc["kind"] == "guild1100_independent_paired_result_and_full_raw_review", "結果指向其他目標")
        expected = f"/datasets/{epoch}/statistics/{group}"
        block = json_pointer(doc, f"/datasets/{epoch}"); row = json_pointer(doc, expected)
        seeds, damage, rounds = block["seeds"], block["per_seed_primary_known"][group], None
        round40, source_cost = row["round40_count"], row["cost"]
    elif layout == "saturday":
        require(target in {"1005", "1015"} and doc["kind"] == "saturday_independent_paired_results_and_selected_full_raw_review", "結果指向其他目標")
        expected = f"/datasets/{target}/{epoch}/statistics/{group}"
        block = json_pointer(doc, f"/datasets/{target}/{epoch}"); row = json_pointer(doc, expected)
        seeds, damage, rounds = block["seeds"], block["per_seed_primary_known"][group], block["per_seed_end_UI_round"][group]
        round40, source_cost = row["round40_count"], row["cost"]
    elif layout == "friday":
        require(target in {"1004", "1014"} and epoch == "selection" and doc["kind"] == "friday_paired_screen_and_three_selected_full_raw_review", "結果指向其他目標或階段")
        expected = f"/datasets/{target}/lineups/{group}"
        block = json_pointer(doc, f"/datasets/{target}"); row = json_pointer(doc, expected)
        seeds, damage, rounds = block["seeds"], row["per_seed_primary_known"], row["per_seed_UI_round"]
        round40, source_cost = row["reached_UI40_count"], row["cost"]
    elif layout == "wednesday":
        require(target in {"1002", "1012"} and epoch == "selection" and doc["id"] == "wednesday-result-20261103", "結果指向其他目標或階段")
        expected = f"/development/{target}/statistics/{group}"
        block = json_pointer(doc, f"/development/{target}"); row = json_pointer(doc, expected)
        seeds, damage, rounds = block["seeds"], block["per_seed_primary_known"][group], block["per_seed_UI_round"][group]
        round40, source_cost = row["round40_count"], doc["lineups"][group]["cost"]
    else:
        raise ResearchError("未知結果格式")
    require(origin["pointer"] == expected, "結果JSON pointer與精確target/epoch/group不符")
    require(seeds and all(type(s) is int for s in seeds) and len(set(seeds)) == len(seeds), "seed缺失或重複")
    require(len(damage) == len(seeds) and all(type(v) is int and v >= 0 for v in damage), "原王逐帶傷害缺失或單位不符")
    require(type(round40) is int and 0 <= round40 <= len(seeds), "UI40樣本分母不符")
    if rounds is not None:
        require(len(rounds) == len(seeds) and all(type(v) is int and 0 <= v <= 40 for v in rounds), "UI回合資料缺失或混入native turn")
        require(round40 == sum(v >= 40 for v in rounds), "UI40計數與逐帶不符")
    ordered = sorted(damage)
    source_n = row["damage"]["n"] if layout == "hyp_epochs" else row["n"]
    require(type(source_n) is int and source_n == len(seeds), "來源樣本分母與逐帶不符")
    summary = {"n": len(seeds), "mean": statistics.mean(damage), "min": min(damage), "p10_order_statistic": ordered[len(seeds) // 10],
               "median_standard": statistics.median(damage), "max": max(damage), "UI40_count": round40,
               "UI40_fraction": round40 / len(seeds), "mean_end_UI_round": statistics.mean(rounds) if rounds is not None else None}
    reported = row["damage"]["mean"] if layout == "hyp_epochs" else row["mean"]
    require(math.isclose(reported, summary["mean"], abs_tol=0.500001), "來源摘要均值與逐帶不符")
    return {"seeds": seeds, "original_primary_damage": damage, "end_UI_rounds": rounds, "summary": summary, "cost": source_cost,
            "source_reported_mean": reported, "extra_independent_samples_from_CP": 0}


def cp_payload(documents, item):
    row = selected(documents, item["origin"]); layout = item["origin"]["layout"]
    doc = documents[item["origin"]["source"]]
    if layout == "guild1100_B":
        require(doc["kind"] == "guild1100_independent_paired_result_and_full_raw_review" and item["origin"]["pointer"] == "/B_full_native_review", "董白B的CP來源不符")
        target, group, seed = "1100", "B", row["seed"]
        damage, round_number = row["primary_known"], row["terminal_UI_round"]
        equal = row["main_CP_decompressed_bytes_equal"]
    elif layout == "guild1100_D":
        require(doc["kind"] == "independent_hypothesis_full_cold_CP_native_review" and item["origin"]["pointer"] == "/runs/D", "董白D的CP來源不符")
        target, group, seed = "1100", "D", row["seed"]
        damage, round_number = row["primary_known"], row["UI_terminal_round"]
        equal = row["main_CP_decompressed_bytes_equal"]
    elif layout == "saturday":
        require(doc["kind"] == "saturday_independent_paired_results_and_selected_full_raw_review", "週六CP來源不符")
        target, group, seed = str(row["boss"]), row["group"], row["seed"]
        damage, round_number = row["primary_known"], row["UI_terminal_round"]
        equal = row["main_CP_decompressed_bytes_equal"]
        require(row["independent_new_seed_samples_added"] == 0, "選後CP不是新增獨立樣本")
    elif layout == "friday":
        require(doc["kind"] == "friday_paired_screen_and_three_selected_full_raw_review", "週五CP來源不符")
        target, group, seed = str(row["target"]), row["group"], row["seed"]
        damage, round_number = row["primary_known"], math.ceil(row["terminal"]["turn_internal"] / 2)
        equal = row["main_CP_decompressed_bytes_equal"]
        require(row["selected_after_screening"] is True, "診斷選取範圍不符")
    elif layout == "wednesday":
        require(doc["id"] == "wednesday-result-20261103", "週三CP來源不符")
        target, group, seed = str(row["boss"]), row["group"], row["seed"]
        damage, round_number = row["original_boss_known_positive_returns"], row["UI_terminal"]
        equal = row["main_CP_decompressed_bytes_equal"]
        require(row["independent_new_seed_samples_added"] == 0, "選後CP不是新增獨立樣本")
    elif layout == "guild1101_historical":
        require(doc["kind"] == "guild1101_historical_tail_diagnostic_result", "張遼歷史CP來源不符")
        target, group, seed = "1101", "A_historical", row["seed"]
        verification = row["verification"]
        damage = verification["checks"]["raw_primary_card_damage_subtract_total"]
        round_number = math.ceil(verification["terminal_flags"]["turn_internal"] / 2)
        equal = verification["checks"]["raw_decompressed_bytes_equal"]
        require(verification["checks"]["round_curve_equal_to_historical_fast"] is True, "歷史重播輸入不符")
    else:
        raise ResearchError("未知CP格式")
    require(equal is True, "完整coldCP未通過")
    require(target == item["target_id"] and group == item["group"], "CP綁定其他目標或配置")
    return {"seed": seed, "known_original_primary": damage, "UI_terminal_round": round_number,
            "main_CP_observed_bytes_equal": True, "extra_independent_samples": 0,
            "coverage": "only_this_exact_target_configuration_and_seed",
            "quantity": "positive_HP_subtraction_total" if layout == "guild1101_historical" else MEASURE["quantity"],
            "unit": "HP_damage", "object": "original_primary", "denominator": None}


def validate(index, documents):
    require(index["schema_version"] == 1 and set(index["targets"]) == TARGETS, "索引版本或14目標集合不符")
    roster = selected(documents, index["observed_roster_origin"])
    source_observed = {r["instance"]: {"card_id": r["observed_current_Card14"]["id"], **{k: r["observed_current_Card14"][k] for k in ("stars", "level", "inscription", "rune")}} for r in roster}
    observed = index["observed_cards"]
    require(all(alias in source_observed and value == source_observed[alias] for alias, value in observed.items()), "持有基準漂移或alias混用CardID")
    for key, cfg in index["configurations"].items():
        computed = canonical_configuration(configuration_source(documents, cfg), cfg["origin"]["layout"], observed)
        require(cfg["configuration"] == computed, f"自含配裝與來源不一致：{key}")
    for target_id, target in index["targets"].items():
        require(target["target_id"] == target_id, "目標ID不一致")
        context = target["context"]
        require(context["source"] in documents, "目標狀態缺少來源")
        content = documents[context["source"]]
        if "pointer" in context:
            require(json_pointer(content, context["pointer"]) == context["value"], "目標狀態來源不一致")
        else:
            require(isinstance(content, str) and context["text_anchor"] in content, "目標文字來源定位失效")
        if target_id in {"1000", "1010"}:
            require(target["status"] == "user-fixed" and not any(r["target_id"] == target_id for r in index["records"].values()), "週一使用者定案不得改為本輪新驗證")
    experiments = {}
    for key, record in index["records"].items():
        require(record["target_id"] in TARGETS and record["configuration_id"] in index["configurations"], "結果的目標或配置不存在")
        require(record["sample"] == result_payload(documents, record), f"自含結果與來源不一致：{key}")
        cfg = index["configurations"][record["configuration_id"]]
        require(cfg["family"] == record["origin"]["layout"], "結果與配裝不屬同一研究來源家族")
        require(cfg["source_group"] == record["origin"]["group"], "結果與配裝group不一致")
        require(cfg["configuration"]["cost"] == record["sample"]["cost"], "結果與配裝成本不一致")
        identity = (record["target_id"], record["origin"]["source"], record["origin"]["epoch"], record["phase"])
        require(record["pairing_id"] == ":".join(identity), "共用seed配對跨越實驗或目標")
        if identity in experiments:
            require(experiments[identity] == record["sample"]["seeds"], "同實驗各配置沒有相同種子")
        experiments[identity] = record["sample"]["seeds"]
    for identity, seeds in experiments.items():
        if identity[-1] == "validation":
            screening = [s for k, s in experiments.items() if k[:2] == identity[:2] and k[-1] == "screening"]
            require(screening and all(not set(seeds) & set(s) for s in screening), "驗證種子已用於篩選或沒有對應篩選epoch")
    for key, cp in index["selected_replays"].items():
        require(cp["observation"] == cp_payload(documents, cp), f"CP快照與來源或樣本計數不一致：{key}")
        require(cp["configuration_id"] in index["configurations"], "CP配置不存在")
        require(index["configurations"][cp["configuration_id"]]["source_group"] == cp["group"], "CP配置group不一致")
        if cp["record_id"] is not None:
            require(cp["record_id"] in index["records"], "CP對應樣本不存在")
            record = index["records"][cp["record_id"]]
            require(record["target_id"] == cp["target_id"] and record["configuration_id"] == cp["configuration_id"], "CP指向其他target/configuration")
            require(cp["observation"]["seed"] in record["sample"]["seeds"], "CP種子不在對應實驗")
            position = record["sample"]["seeds"].index(cp["observation"]["seed"])
            require(record["sample"]["original_primary_damage"][position] == cp["observation"]["known_original_primary"], "CP傷害不符合精確種子")
        else:
            require(cp["origin"]["layout"] == "guild1101_historical" and cp["phase"] == "historical-diagnostic", "無來源實驗的CP不可冒充新驗證")
    for target_id, target in index["targets"].items():
        cfg = target["current_round_accepted_configuration"]
        if cfg is not None:
            matches = [key for key, r in index["records"].items() if r["target_id"] == target_id and r["configuration_id"] == cfg and r["phase"] == "validation"]
            require(matches and any(cp["record_id"] in matches for cp in index["selected_replays"].values()), "目前採用配置缺少新種子結果或精確選定CP")
            selection = target["acceptance_origin"]
            group = index["configurations"][cfg]["source_group"]
            if "pointer" in selection:
                require(selected(documents, selection) == group, "目前採用配置不符來源決策")
            else:
                text = documents[selection["source"]]
                require(isinstance(text, str) and selection["text_anchor"] in text and f"{target_id} 採 {group}" in selection["text_anchor"], "目前採用配置文字來源不符")
    return index


def load_index(path=None, root=None):
    root = Path(root) if root else Path(__file__).resolve().parents[1]
    path = Path(path) if path else root / DEFAULT_INDEX
    try:
        index = json.loads(path.read_text(encoding="utf-8-sig"))
        return validate(index, read_sources(index, root))
    except ResearchError:
        raise
    except (KeyError, TypeError, ValueError, OSError, UnicodeError) as error:
        raise ResearchError(f"索引或必要來源欄位無效：{error}") from error


def coverage_for_record(index, record_id):
    seeds = index["records"][record_id]["sample"]["seeds"]
    replayed = sorted({r["observation"]["seed"] for r in index["selected_replays"].values() if r["record_id"] == record_id})
    return {"normal_full_CP_seeds": replayed, "fast_only_seeds": [s for s in seeds if s not in replayed],
            "all_tested_seeds_have_full_CP": len(replayed) == len(seeds), "new_independent_samples_from_CP": 0}


def target_query(index, target_id):
    require(target_id in index["targets"], f"未知目標：{target_id}")
    records = {k: {**r, "native_observation_coverage": coverage_for_record(index, k)} for k, r in index["records"].items() if r["target_id"] == target_id}
    replays = {k: r for k, r in index["selected_replays"].items() if r["target_id"] == target_id}
    configs = {r["configuration_id"] for r in list(records.values()) + list(replays.values())}
    return {"target": index["targets"][target_id], "records": records, "selected_replays": replays,
            "configurations": {k: index["configurations"][k] for k in sorted(configs)},
            "sources": index["sources"], "observed_roster_origin": index["observed_roster_origin"],
            "unknown": {"server_score": None, "certified_gross": None}, "limitations": index["limitations"]}


def card_query(index, selector):
    if re.fullmatch(r"card[1-9][0-9]*", selector):
        kind, value = "owned_alias", selector
        predicate = lambda row: row["alias"] == value
    elif re.fullmatch(r"CardID:[1-9][0-9]*", selector):
        kind, value = "CardID", int(selector.split(":")[1])
        predicate = lambda row: row["card_id"] == value
    else:
        raise ResearchError("請用持有alias如card212，或明示圖鑑CardID:35；裸數字不作猜測")
    uses = []
    for record_id, record in index["records"].items():
        cfg = index["configurations"][record["configuration_id"]]["configuration"]
        for card in cfg["cards"]:
            if predicate(card):
                uses.append({"record_id": record_id, "target_id": record["target_id"], "phase": record["phase"],
                             "pairing_id": record["pairing_id"], "configuration_id": record["configuration_id"], "tested": card,
                             "observed": index["observed_cards"][card["alias"]], "changes": [c for c in cfg["observed_vs_hypothetical_changes"] if c["alias"] == card["alias"]],
                             "n": record["sample"]["summary"]["n"], "team_mean_original_primary_damage": record["sample"]["summary"]["mean"],
                             "measure": record["measure"], "result_origin": record["origin"],
                             "configuration_origin": index["configurations"][record["configuration_id"]]["origin"],
                             "team_metric_is_not_individual_card_contribution": True,
                             "selected_CP_seeds_only": coverage_for_record(index, record_id)["normal_full_CP_seeds"],
                             "fast_only_sample_count": len(coverage_for_record(index, record_id)["fast_only_seeds"])})
    diagnostic_uses = []
    for key, replay in index["selected_replays"].items():
        if replay["record_id"] is not None:
            continue
        cfg = index["configurations"][replay["configuration_id"]]["configuration"]
        diagnostic_uses.extend({"replay_id": key, "target_id": replay["target_id"], "phase": replay["phase"], "tested": card,
                                "observed": index["observed_cards"][card["alias"]], "observation": replay["observation"]} for card in cfg["cards"] if predicate(card))
    return {"selector_type": kind, "selector": value, "uses": uses, "historical_diagnostics": diagnostic_uses,
            "sources": index["sources"], "observed_roster_origin": index["observed_roster_origin"],
            "warning": "整隊均值不等於此卡個別貢獻；不同配置的假設裝備不改寫持有基準。"}


def render(result, command):
    if command == "list":
        return "\n".join(f"{x['target_id']} {x['label']}｜{x['status']}｜{x['note']}" for x in result["targets"])
    if command == "card":
        lines = [f"{result['selector_type']} {result['selector']}", result["warning"]]
        for use in result["uses"]:
            card = use["tested"]
            lines.append(f"{use['record_id']}｜{card['name']} 第{card['slot']}位 {card['stars']}星 Lv{card['level']} 銘文{card['inscription']}｜n={use['n']} 整隊均值{use['team_mean_original_primary_damage']:,.1f}｜假設變更{json.dumps(use['changes'], ensure_ascii=False)}｜僅CP種子{use['selected_CP_seeds_only']}")
        lines.extend(f"{d['replay_id']}｜歷史選後診斷 seed{d['observation']['seed']}；新增獨立樣本0" for d in result["historical_diagnostics"])
        if not result["uses"] and not result["historical_diagnostics"]:
            lines.append("本索引沒有此卡的已納入實驗；不代表全專案未使用。")
        return "\n".join(lines)
    target = result["target"]
    lines = [f"{target['target_id']} {target['label']}｜{target['status']}", target["note"], "傷害單位HP，僅原王本體；積分與完整gross未知。"]
    for key, record in result["records"].items():
        stats = record["sample"]["summary"]
        coverage = record["native_observation_coverage"]
        lines.append(f"{key}｜{record['phase']}｜{stats['n']}條帶 平均{stats['mean']:,.1f} P10 {stats['p10_order_statistic']:,} 中位{stats['median_standard']:,.1f} UI40 {stats['UI40_count']}/{stats['n']}｜完整CP種子{coverage['normal_full_CP_seeds']}，其餘{len(coverage['fast_only_seeds'])}條僅fast")
    for key, cp in result["selected_replays"].items():
        o = cp["observation"]
        lines.append(f"{key}｜僅此配置seed{o['seed']}正常main/coldCP一致，已知傷害{o['known_original_primary']:,}；新增獨立樣本0。")
    for key, cfg in result["configurations"].items():
        lines.append(f"{key}（成本{cfg['configuration']['cost']}）：")
        lines.extend(f"  {c['slot']}. {c['name']} {c['gene']}／CardID{c['card_id']} {c['stars']}星 Lv{c['level']} 銘文{c['inscription']}" for c in cfg["configuration"]["cards"])
        if cfg["configuration"]["observed_vs_hypothetical_changes"]:
            lines.append("  明示假設：" + json.dumps(cfg["configuration"]["observed_vs_hypothetical_changes"], ensure_ascii=False))
    return "\n".join(lines)


def main(argv=None):
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="只讀公開魔王研究索引；來源漂移或指標不符即拒絕")
    parser.add_argument("--index", type=Path, help="索引JSON；來源仍限制在本儲存庫公開目錄")
    parser.add_argument("--json", action="store_true", help="輸出結構化JSON")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("list")
    commands.add_parser("target").add_argument("target_id")
    commands.add_parser("card").add_argument("selector")
    args = parser.parse_args(argv)
    try:
        index = load_index(args.index)
        result = {"targets": list(index["targets"].values()), "sources": index["sources"]} if args.command == "list" else target_query(index, args.target_id) if args.command == "target" else card_query(index, args.selector)
        print(json.dumps(result, ensure_ascii=False, indent=2) if args.json else render(result, args.command))
        return 0
    except ResearchError as error:
        print(f"研究查詢拒絕：{error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
