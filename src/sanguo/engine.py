"""Generic deterministic event kernel. No actual game rules are installed."""

from collections import defaultdict
from copy import deepcopy
from dataclasses import dataclass, field
from decimal import Decimal, localcontext
import heapq
import json
import random
from typing import Any, Callable, Mapping

from .formulas import decimal, working_context


class EngineError(ValueError):
    pass


class UnverifiedRulesError(EngineError):
    pass


def require_verified_rules(statuses: Mapping[str, str], required_ids: list[str]) -> None:
    """A minimal status guard, not a substitute for scope/evidence validation."""
    if not required_ids:
        raise UnverifiedRulesError("必須明確列出必要規則，不能以空清單通過驗證。")
    missing = [rule_id for rule_id in required_ids if statuses.get(rule_id) != "Verified"]
    if missing:
        raise UnverifiedRulesError("尚未驗證的必要規則：" + ", ".join(missing))


@dataclass(order=True, frozen=True)
class Event:
    time: int
    priority: int
    tie_order: int
    id: str = field(compare=False)
    kind: str = field(compare=False)
    payload: dict = field(compare=False)
    parent_id: str | None = field(compare=False, default=None)


METRICS = {
    "damage_dealt", "damage_received", "healing_done", "healing_received",
    "shield_given", "shield_absorbed", "skill_triggers",
}


class Engine:
    """Caller supplies every ordering decision and event handler.

    Time units, priorities and tie order have no predefined game meaning.
    The kernel operates only in synthetic/hypothesis domains until a verified
    game adapter is implemented. A game domain is deliberately refused.
    """

    def __init__(self, seed: int, *, max_events: int = 10_000, label: str = "synthetic"):
        if type(seed) is not int or type(max_events) is not int or max_events <= 0:
            raise EngineError("seed 必須是整數，max_events 必須是正整數。")
        if label not in {"synthetic", "hypothesis"}:
            raise UnverifiedRulesError("尚無已驗證的遊戲規則轉接器；不能啟動正式遊戲模擬。")
        self.seed = seed
        self.max_events = max_events
        self.label = label
        self.rng = random.Random(seed)
        self._queue: list[Event] = []
        self._keys: set[tuple[int, int, int]] = set()
        self._events: dict[str, Event] = {}
        self._handlers: dict[str, Callable[[Engine, Event], dict | None]] = {}
        self._current: Event | None = None
        self._running = False
        self._finished = False
        self.trace: list[dict] = []
        self._metrics: dict[str, dict[str, Decimal]] = defaultdict(lambda: defaultdict(Decimal))

    def register(self, kind: str, handler: Callable[["Engine", Event], dict | None]) -> None:
        if not isinstance(kind, str) or not kind or kind in self._handlers or not callable(handler):
            raise EngineError("事件名稱必須唯一且處理函數必須可呼叫。")
        self._handlers[kind] = handler

    def schedule(self, kind: str, *, time: int, priority: int, tie_order: int,
                 payload: dict | None = None, parent_id: str | None = None) -> str:
        if self._finished:
            raise EngineError("已完成的引擎不能繼續排程。")
        if any(type(value) is not int for value in (time, priority, tie_order)) or time < 0:
            raise EngineError("time、priority、tie_order 必須是整數且 time 不得為負。")
        if kind not in self._handlers:
            raise EngineError(f"事件尚未註冊處理函數：{kind}")
        key = (time, priority, tie_order)
        if key in self._keys:
            raise EngineError("事件排序鍵重複；必須提供明確的同時事件先後順序。")
        if self._current and key <= (self._current.time, self._current.priority, self._current.tie_order):
            raise EngineError("新事件不能排在目前事件之前或使用相同排序鍵。")
        if parent_id is None and self._current:
            parent_id = self._current.id
        if parent_id is not None and parent_id not in self._events:
            raise EngineError("parent_id 必須引用已存在的事件。")
        if parent_id is not None and not any(record["id"] == parent_id for record in self.trace):
            raise EngineError("父事件必須已開始處理，不能引用尚未發生的事件。")
        payload = {} if payload is None else payload
        if not isinstance(payload, dict):
            raise EngineError("事件 payload 必須是 JSON 物件。")
        try:
            json.dumps(payload, allow_nan=False)
        except (TypeError, ValueError) as exc:
            raise EngineError("事件 payload 必須可表示為有限 JSON 資料。") from exc
        event_id = f"E{len(self._events) + 1:06d}"
        event = Event(time, priority, tie_order, event_id, kind, deepcopy(payload), parent_id)
        self._keys.add(key)
        self._events[event_id] = event
        heapq.heappush(self._queue, event)
        return event_id

    def metric(self, unit_id: str, metric: str, amount: Any) -> None:
        if not isinstance(unit_id, str) or not unit_id or metric not in METRICS:
            raise EngineError("武將識別碼或統計欄位無效。")
        with localcontext(working_context()):
            quantity = decimal(amount)
            if quantity < 0 or (metric == "skill_triggers" and quantity != quantity.to_integral_value()):
                raise EngineError("統計增量不得為負，觸發次數必須是整數。")
            self._metrics[unit_id][metric] += quantity

    def run(self) -> dict:
        if self._running or self._finished:
            raise EngineError("同一引擎只能執行一次；重播請建立同種子的新引擎。")
        self._running = True
        status, reason = "completed", None
        try:
            while self._queue and len(self.trace) < self.max_events:
                event = heapq.heappop(self._queue)
                self._current = event
                record = {
                    "id": event.id, "parent_id": event.parent_id, "kind": event.kind,
                    "time": event.time, "priority": event.priority, "tie_order": event.tie_order,
                    "payload": deepcopy(event.payload), "outcome": "processing", "details": {},
                }
                self.trace.append(record)
                details = self._handlers[event.kind](self, event)
                if details is not None:
                    if not isinstance(details, dict):
                        raise EngineError("事件處理函數必須回傳 JSON 物件或 None。")
                    json.dumps(details, allow_nan=False)
                    record["details"] = deepcopy(details)
                record["outcome"] = "processed"
            if self._queue:
                status, reason = "incomplete", "event_limit"
        except Exception as exc:
            if self.trace:
                self.trace[-1]["outcome"] = "failed"
            status, reason = "failed", f"{type(exc).__name__}: {exc}"
        finally:
            self._current = None
            self._running = False
            self._finished = True
        return {
            "domain": self.label,
            "warning": "此結果僅驗證軟體／指定假設，不代表《三國又如何》實際戰鬥。",
            "seed": self.seed, "status": status, "reason": reason,
            "battle_outcome": None, "pending_events": len(self._queue),
            "events": deepcopy(self.trace),
            "metrics": {unit: {key: str(value) for key, value in sorted(values.items())}
                        for unit, values in sorted(self._metrics.items())},
        }


def synthetic_demo(seed: int = 7) -> dict:
    """A hand-checkable artificial hit/heal fixture, with no real card or game formula."""
    engine = Engine(seed)

    def hit(runtime: Engine, event: Event) -> dict:
        amount = runtime.rng.choice([3, 5])
        runtime.metric("synthetic-a", "damage_dealt", amount)
        runtime.metric("synthetic-b", "damage_received", amount)
        runtime.metric("synthetic-a", "skill_triggers", 1)
        runtime.schedule("heal", time=event.time, priority=20, tie_order=0,
                         payload={"amount": "2"})
        return {"target": "synthetic-b", "damage": str(amount),
                "rng_candidates": [3, 5], "formula": "software fixture only"}

    def heal(runtime: Engine, event: Event) -> dict:
        runtime.metric("synthetic-b", "healing_done", event.payload["amount"])
        runtime.metric("synthetic-b", "healing_received", event.payload["amount"])
        return {"target": "synthetic-b", "healing": event.payload["amount"]}

    engine.register("hit", hit)
    engine.register("heal", heal)
    engine.schedule("hit", time=1, priority=10, tie_order=0, payload={})
    return engine.run()
