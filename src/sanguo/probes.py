"""Evaluate one explicitly selected, sourced skill formula without simulating battle."""

from copy import deepcopy
from typing import Any, Mapping

from .data import validate_dataset
from .formulas import decimal, evaluate


class ProbeError(ValueError):
    """A conditional formula calculation has insufficient or ambiguous evidence."""


def evaluate_formula_claim(dataset: dict, claim_id: str, variables: Mapping[str, Any],
                           *, precision: int = 50) -> dict:
    """Evaluate a selected initial_damage_expression claim as conditional arithmetic.

    A Reported screenshot formula can be checked without upgrading its evidence
    status. This function neither selects a target nor calculates applied damage,
    chains, shield interaction or a winner. Unknown scope remains visibly unknown.
    """
    errors = validate_dataset(dataset)
    if errors:
        raise ProbeError("資料未通過檢查：" + "; ".join(errors))
    if not isinstance(claim_id, str) or not claim_id:
        raise ProbeError("必須明確提供一個斷言 ID；不自動選取最新版本。")
    assertions = {r["id"]: r for kind in ("claims", "rules") for r in dataset[kind]}
    claims = {r["id"]: r for r in dataset["claims"]}
    selected = claims.get(claim_id)
    if selected is None:
        raise ProbeError("找不到指定技能公式斷言：" + claim_id)
    if selected["field"] != "initial_damage_expression":
        raise ProbeError("只支援 initial_damage_expression，其他技能步驟尚未接入。")
    entities = {r["id"]: r for r in dataset["entities"]}
    sources = {r["id"]: r for r in dataset["sources"]}
    if entities.get(selected["subject_id"], {}).get("entity_type") != "skill":
        raise ProbeError("公式必須屬於已登記的技能實體。")

    checked: dict[str, dict] = {}
    pending = [claim_id]
    while pending:
        current_id = pending.pop()
        if current_id in checked:
            continue
        current = assertions[current_id]
        if current["status"] not in ("Reported", "Verified") or current["value"] is None:
            raise ProbeError("公式或前提尚無可採用來源：" + current_id)
        if not current["source_ids"]:
            raise ProbeError("公式或前提缺少來源：" + current_id)
        if current["conflicts_with"] or any(
            current_id in other["conflicts_with"] for other in assertions.values()
        ):
            raise ProbeError("公式或前提有未解衝突：" + current_id)
        if current["scope"] != selected["scope"]:
            raise ProbeError("公式與前提的版本範圍不一致：" + current_id)
        for source_id in current["source_ids"]:
            source_scope = sources[source_id]["scope"]
            contradictory = [
                key for key, value in current["scope"].items()
                if value is not None and source_scope[key] is not None
                and value != source_scope[key]
            ]
            if contradictory:
                raise ProbeError("來源範圍與公式或前提矛盾：" + source_id
                                 + " → " + current_id + " (" + ", ".join(contradictory) + ")")
        checked[current_id] = current
        pending.extend(current.get("depends_on", []))

    if not isinstance(variables, Mapping) or any(
        not isinstance(name, str) or not name.strip() for name in variables
    ):
        raise ProbeError("變數必須是非空名稱對應明確數值的物件。")
    # Validate every supplied value, including unused values, so a misspelled
    # float input cannot silently evade the numerical-input contract.
    normalized = {name: decimal(value) for name, value in variables.items()}
    result = evaluate(selected["value"], normalized, precision=precision)
    source_ids = sorted({source_id for r in checked.values() for source_id in r["source_ids"]})
    source_scopes = [{"id": source_id, "scope": deepcopy(sources[source_id]["scope"]),
                      "unknown_scope_fields": [key for key, value in sources[source_id]["scope"].items()
                                               if value is None]}
                     for source_id in source_ids]
    unknown_scope_fields = [key for key, value in selected["scope"].items() if value is None]
    dependency_ids = sorted(set(checked) - {claim_id})
    return {
        "domain": "conditional_calculation",
        "calculation_status": "calculated",
        "claim_id": claim_id,
        "subject_id": selected["subject_id"],
        "field": selected["field"],
        "value": str(result),
        "inputs": {name: str(value) for name, value in normalized.items()},
        "expression": deepcopy(selected["value"]),
        "precision": precision,
        "status": selected["status"],
        "source_ids": source_ids,
        "source_scopes": source_scopes,
        "scope": deepcopy(selected["scope"]),
        "unknown_scope_fields": unknown_scope_fields,
        "scope_warning": ("公式或原始來源仍有未知範圍；未將 null 補成通用或現行版本。"
                          if unknown_scope_fields or any(r["unknown_scope_fields"] for r in source_scopes)
                          else None),
        "dependency_ids": dependency_ids,
        "dependencies": [{key: deepcopy(checked[dependency_id][key])
                          for key in ("id", "field", "value", "status", "scope")}
                         for dependency_id in dependency_ids],
        "claim_notes": selected["notes"],
        "real_battle_validated": False,
        "warning": "僅計算指定來源公式與輸入的條件結果；不代表實戰傷害或現行版本已驗證。",
        "excluded_mechanics": ["目標與同血量排序", "連鎖與倍率解讀", "傷害減免及護盾",
                               "未明示取整", "技能觸發與結算順序", "戰鬥勝負"],
    }
