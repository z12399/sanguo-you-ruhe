"""Explicit, safe numerical building blocks; these are not game formulas."""

from decimal import (
    Context, Decimal, DecimalException, DivisionByZero, InvalidOperation, Overflow,
    ROUND_CEILING, ROUND_DOWN, ROUND_FLOOR,
    ROUND_HALF_EVEN, ROUND_HALF_UP, localcontext,
)
from typing import Any, Mapping


class FormulaError(ValueError):
    """An expression is unknown, malformed, or outside the supported domain."""


ROUNDING = {
    "floor": ROUND_FLOOR, "ceiling": ROUND_CEILING, "toward_zero": ROUND_DOWN,
    "half_even": ROUND_HALF_EVEN, "half_up": ROUND_HALF_UP,
}


def working_context(precision: int = 50) -> Context:
    """Return a fresh context independent of ambient and DefaultContext settings.

    HALF_EVEN applies only to finite working precision. Game-visible rounding
    remains an explicit expression node. Exponent bounds exceed the supported
    input/output domain; invalid arithmetic, division by zero and overflow trap.
    """
    if type(precision) is not int or not 16 <= precision <= 200:
        raise FormulaError("工作精度必須介於 16 與 200。")
    return Context(
        prec=precision, rounding=ROUND_HALF_EVEN, Emin=-999, Emax=999,
        capitals=1, clamp=0, flags=[], traps=[InvalidOperation, DivisionByZero, Overflow],
    )


def decimal(value: Any) -> Decimal:
    """Reject nulls, booleans and floats instead of guessing a numerical value."""
    if isinstance(value, bool) or not isinstance(value, (str, int, Decimal)):
        raise FormulaError("數值必須是十進位字串、整數或 Decimal；未知值不能代入。")
    if len(str(value)) > 256:
        raise FormulaError("數值表示過長。")
    try:
        result = Decimal(value)
    except DecimalException as exc:
        raise FormulaError("無效的十進位數值。") from exc
    if not result.is_finite() or (result and abs(result.adjusted()) > 100):
        raise FormulaError("數值必須有限且在支援範圍內。")
    return result


def _round(value: Decimal, places: Any, mode: Any) -> Decimal:
    if type(places) is not int or not -9 <= places <= 12 or not isinstance(mode, str) or mode not in ROUNDING:
        raise FormulaError("取整必須指定 places（-9 到 12）與支援的 mode。")
    return value.quantize(Decimal(1).scaleb(-places), rounding=ROUNDING[mode])


def evaluate(expression: Any, variables: Mapping[str, Any] | None = None,
             *, precision: int = 50) -> Decimal:
    """Evaluate a restricted JSON expression without Python eval or executable code.

    Working precision is explicit and is not a claim about the game's rounding.
    Formula output rounding must be represented by a ``round`` node.
    """
    context = working_context(precision)
    if variables is None:
        variables = {}
    elif not isinstance(variables, Mapping):
        raise FormulaError("變數必須是名稱對應數值的物件。")
    visited = 0

    def visit(node: Any, depth: int = 0) -> Decimal:
        nonlocal visited
        visited += 1
        if depth > 32 or visited > 2048:
            raise FormulaError("公式超過大小或巢狀深度限制。")
        if not isinstance(node, dict):
            return decimal(node)
        if set(node) == {"var"}:
            name = node["var"]
            if not isinstance(name, str) or name not in variables:
                raise FormulaError(f"缺少變數：{name!r}")
            return decimal(variables[name])
        if node.get("op") == "round":
            if set(node) != {"op", "value", "places", "mode"}:
                raise FormulaError("round 欄位不完整或含未支援欄位。")
            return _round(visit(node["value"], depth + 1), node["places"], node["mode"])
        if set(node) != {"op", "args"} or not isinstance(node["args"], list):
            raise FormulaError("公式節點需為 var、round 或 op/args。")
        op = node["op"]
        if not isinstance(op, str) or op not in {"add", "subtract", "multiply", "divide", "min", "max"}:
            raise FormulaError(f"未支援的運算：{op!r}")
        args = [visit(arg, depth + 1) for arg in node["args"]]
        if op in {"subtract", "divide"} and len(args) != 2:
            raise FormulaError("subtract/divide 必須有兩個參數。")
        if not args:
            raise FormulaError("運算參數不能為空。")
        if op == "add":
            result = sum(args, Decimal(0))
        elif op == "subtract":
            result = args[0] - args[1]
        elif op == "multiply":
            result = Decimal(1)
            for arg in args:
                result *= arg
        elif op == "divide":
            result = args[0] / args[1]
        elif op == "min":
            result = min(args)
        else:
            result = max(args)
        return decimal(result)

    try:
        with localcontext(context):
            return visit(expression)
    except (DecimalException, TypeError) as exc:
        raise FormulaError(f"公式無法計算：{exc}") from exc


def apply_pipeline(base: Any, stages: list[dict], variables: Mapping[str, Any] | None = None,
                   *, precision: int = 50) -> Decimal:
    """Apply stages in the supplied order; never assume stacking or rounding rules."""
    if not isinstance(stages, list) or len(stages) > 128:
        raise FormulaError("數值管線必須是至多 128 個步驟的清單。")
    current = evaluate(base, variables, precision=precision)
    for stage in stages:
        if not isinstance(stage, dict):
            raise FormulaError("管線步驟必須是物件。")
        op = stage.get("op")
        if not isinstance(op, str):
            raise FormulaError("管線運算名稱必須是字串。")
        if op == "round" and set(stage) == {"op", "places", "mode"}:
            expression = {**stage, "value": current}
        elif op in {"add", "subtract", "multiply", "divide", "min", "max"} and set(stage) == {"op", "value"}:
            expression = {"op": op, "args": [current, stage["value"]]}
        else:
            raise FormulaError("管線步驟必須明確指定運算及參數。")
        current = evaluate(expression, variables, precision=precision)
    return current
