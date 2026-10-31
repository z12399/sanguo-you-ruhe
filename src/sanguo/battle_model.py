"""Executable, inspectable battle hypotheses. No claim of a calibrated adapter.

Each generated card has its own identity. Skills operate on battle state rather
than on a list of observations. The scenario owns numerical inputs and policy
choices; every run returns the effective policies and reproducible event trace.
"""

from collections import defaultdict, deque
from copy import deepcopy
from dataclasses import dataclass, field
from fractions import Fraction
import random
import struct

from .model_ir import IRValidationError, STATUSES, validate_condition, validate_effect, validate_number, validate_skill
from .native_conditions import NativeConditionError, evaluate as evaluate_native_condition


class ModelError(ValueError):
    pass


class ModelLimit(ModelError):
    pass


DEFAULT_RULES = {
    "round_limit": 40, "board_size": 5, "hand_limit": 5,
    "draw_per_round": 1, "initial_hand_count": 0,
    "first_side": "player", "turn_structure": "full_round",
    "countdown_tick": "before_entry", "entry_delay_offset": 0,
    "new_unit_acts": True, "rounding": "floor",
    "probability_over_one": "clamp", "action_order": "left_to_right",
    "aura_hp_adjustment": "add_delta", "compact_board": True,
    "max_events": 20000, "max_units": 1000,
    "death_order": "field_order", "snapshot_actions": True,
    "revive_destination": "hand_or_deck", "queue_policy": "native_priority",
    "skill_tie_order": "declared",
}

OPS = {
    "sequence", "damage", "heal", "stat_gain", "aura", "summon",
    "copy_card", "copy_stats", "devour", "execute", "revive",
    "return_to_hand", "copy_skill", "status", "cleanse", "confuse",
    "chain_damage", "sacrifice_damage", "prevent_death", "wall_redirect",
    "modifier", "lifesteal", "splash", "extra_attack", "reflect", "hasten",
    "noop",
}
PASSIVES = {"aura", "modifier", "prevent_death", "wall_redirect",
            "lifesteal", "splash", "extra_attack", "reflect"}
SIDES = ("player", "enemy")


def merge(base, override):
    result = deepcopy(base)
    for key, value in (override or {}).items():
        result[key] = merge(result[key], value) if isinstance(value, dict) and isinstance(result.get(key), dict) else deepcopy(value)
    return result


def ratio(value):
    if isinstance(value, bool):
        raise ModelError("Boolean is not a numerical model input")
    try:
        return Fraction(str(value))
    except (ValueError, ZeroDivisionError) as exc:
        raise ModelError(f"Invalid rational input: {value!r}") from exc


@dataclass
class Unit:
    id: str
    template_id: str
    side: str
    name: str
    faction: str
    attack: int
    hp: int
    max_hp: int
    base_attack: int
    base_hp: int
    remaining: int
    skills: list
    origin: dict
    zone: str = "deck"
    entered_round: int = -1
    statuses: dict = field(default_factory=dict)
    counters: dict = field(default_factory=dict)
    aura_attack: int = 0
    aura_hp: int = 0
    slot: int = -1
    turn_attack_bonus: int = 0
    native_identity: dict = field(default_factory=dict)


class Battle:
    def __init__(self, scenario, seed, trace):
        if type(seed) is not int:
            raise ModelError("seed must be an integer")
        if scenario.get("domain") != "hypothesis":
            raise ModelError("This executable model accepts only domain=hypothesis")
        self.scenario = deepcopy(scenario)
        self.rules = merge(DEFAULT_RULES, scenario.get("rules", {}))
        self.seed, self.rng, self.keep_trace = seed, random.Random(seed), trace
        self.templates = scenario.get("cards", {})
        self._validate()
        self.units = {}
        self.decks, self.hands, self.boards, self.graves = ({s: [] for s in SIDES} for _ in range(4))
        self.wall = {s: scenario["sides"][s]["wall_hp"] for s in SIDES}
        self.metrics = {"sides": {s: {"damage": 0, "wall_damage": 0, "boss_damage":0,"friendly_damage":0,"healing": 0, "kills": 0} for s in SIDES}, "units": {}}
        self.events, self.states = [], []
        self.event_count = self.round = self.turn_internal = 0
        self.phase, self.parent = "initial", None
        self.current_side = self.rules["first_side"]
        self._resolving_death = self._refreshing = False
        self._winner = self._end_reason = None
        self.last = {}
        self.queues = {k: deque() for k in ("conjure", "passive", "damage", "move", "summon")}
        self._draining = False
        self.pending_deaths = set()
        self.strategy_actors = {}
        for side in SIDES:
            self.strategy_actors[side] = Unit("strategy:"+side, "strategy", side, "strategy", "", 0, self.wall[side], self.wall[side], 0, self.wall[side], 0, [], {"kind":"strategy"}, zone="strategy")
            self.metrics["units"]["strategy:"+side] = {"template_id":"strategy","side":side,"damage":0,"healing":0,"kills":0}
            for template in scenario["sides"][side]["deck"]:
                self.decks[side].append(self._new(template, side, {"kind": "deck"}))
            for _ in range(self.rules["initial_hand_count"]):
                self._draw(side)
        self.snapshot("initial")

    def _validate(self):
        r = self.rules
        extra_rules = set(r) - set(DEFAULT_RULES)
        if extra_rules:
            raise ModelError(f"Unsupported rule keys: {sorted(extra_rules)}")
        for key, allowed in {"skill_tie_order": {"declared", "reverse"},
                             "action_order": {"left_to_right"}, "death_order": {"field_order"},
                             "queue_policy": {"native_priority"}, "revive_destination": {"hand_or_deck", "deck", "field"},
                             "probability_over_one": {"clamp", "reject"}}.items():
            if r[key] not in allowed:
                raise ModelError(f"Unsupported {key}: {r[key]!r}")
        for key in ("round_limit", "board_size", "hand_limit", "max_events", "max_units"):
            if type(r[key]) is not int or r[key] <= 0:
                raise ModelError(f"{key} must be positive integer")
        for key in ("draw_per_round", "initial_hand_count"):
            if type(r[key]) is not int or r[key] < 0:
                raise ModelError(f"{key} must be nonnegative integer")
        if r["first_side"] not in SIDES or r["turn_structure"] not in {"full_round", "alternating"}:
            raise ModelError("Invalid side or turn structure")
        if r["rounding"] not in {"floor", "ceil", "nearest", "truncate"}:
            raise ModelError("Unsupported rounding policy")
        if r["countdown_tick"] not in {"before_entry", "after_entry"}:
            raise ModelError("Unsupported countdown policy")
        if r["aura_hp_adjustment"] not in {"add_delta", "clamp_current", "preserve_ratio"}:
            raise ModelError("Unsupported aura HP policy")
        unsupported = []
        def effect_check(effect, card):
            if not isinstance(effect, dict) or effect.get("op") not in OPS:
                unsupported.append({"card": card, "effect": effect})
                return
            if effect["op"] == "noop" and not effect.get("assumption_id"):
                raise ModelError("Explicit inactive effect needs an assumption_id")
            for child in effect.get("effects", []):
                effect_check(child, card)
        for key, card in self.templates.items():
            for stat in ("attack", "hp", "wait"):
                if type(card.get(stat)) is not int or card[stat] < (1 if stat == "hp" else 0):
                    raise ModelError(f"Invalid {key}.{stat}")
            for skill in card.get("skills", []):
                effect_check(skill.get("effect"), key)
                try:
                    validate_skill(skill, f"cards.{key}.{skill.get('id')}")
                except IRValidationError as exc:
                    raise ModelError(str(exc)) from exc
            for status in card.get("initial_statuses", []):
                kind = status if isinstance(status, str) else status.get("kind")
                if kind not in STATUSES:
                    raise ModelError(f"Unsupported initial status {kind!r}")
        if unsupported:
            raise ModelError("Unsupported effects: " + repr(unsupported))
        resolutions = self.scenario.get("semantic_resolutions", {})
        for name, resolution in resolutions.items():
            if resolution.get("mode") == "implemented":
                try:
                    validate_effect(resolution.get("effect"), "semantic_resolutions." + name)
                except IRValidationError as exc:
                    raise ModelError(str(exc)) from exc
                if resolution["effect"]["op"] != "modifier":
                    raise ModelError("Implemented status resolution needs a modifier effect")
        for unresolved in self.scenario.get("unresolved_semantics", []):
            resolution = resolutions.get(unresolved["id"], {})
            if resolution.get("mode") not in {"implemented", "inactive_ablation"} or not resolution.get("assumption_id"):
                raise ModelError("Unresolved semantic requires an explicit resolution: " + unresolved["id"])
        for side in SIDES:
            spec = self.scenario.get("sides", {}).get(side, {})
            if type(spec.get("wall_hp")) is not int or spec["wall_hp"] <= 0:
                raise ModelError("Both sides need a positive wall_hp")
            for key in spec.get("deck", []):
                if key not in self.templates:
                    raise ModelError(f"Unknown card template {key}")
            strategy = spec.get("strategy")
            if strategy is not None:
                try:
                    validate_effect(strategy.get("effect"), side + ".strategy")
                except (IRValidationError, AttributeError) as exc:
                    raise ModelError(str(exc)) from exc
                if type(strategy.get("cooldown", 1)) is not int or strategy.get("cooldown", 1) <= 0:
                    raise ModelError("Strategy cooldown must be a positive integer")

    def other(self, side):
        return "enemy" if side == "player" else "player"

    def enqueue(self, kind, callback):
        parent = self.parent
        def execute():
            old = self.parent
            self.parent = parent
            try: callback()
            finally: self.parent = old
        self.queues[kind].append(execute)

    def drain(self):
        if self._draining: return
        self._draining = True
        try:
            while any(self.queues.values()):
                for queue in self.queues.values():
                    if queue:
                        callback = queue.popleft(); callback(); break
                if self._winner is not None: break
        finally: self._draining = False

    def integer(self, value):
        value = ratio(value)
        q, rem = divmod(value.numerator, value.denominator)
        mode = self.rules["rounding"]
        return q if mode == "floor" else q + bool(rem) if mode == "ceil" else (int(value) if mode == "truncate" else q + (2 * rem >= value.denominator))

    def amount(self, value, source=None, target=None):
        try:
            validate_number(value)
        except IRValidationError as exc:
            raise ModelError(str(exc)) from exc
        if isinstance(value, dict):
            if "stat" in value:
                path = value["stat"]
                owner, _, attr = path.partition(".")
                obj = source if owner == "source" else target if owner == "target" else self.last if owner == "last" else None
                if obj is None:
                    raise ModelError(f"Unavailable stat {path}")
                if isinstance(obj, dict) and attr not in obj:
                    raise ModelError(f"Unavailable stat {path}")
                val = obj[attr] if isinstance(obj, dict) else getattr(obj, attr)
            elif "op" in value:
                vals = [self.amount(v, source, target) for v in value.get("args", [])]
                op = value["op"]
                if not vals:
                    raise ModelError("Empty arithmetic expression")
                if op == "add": val = sum(vals)
                elif op == "multiply":
                    val = Fraction(1)
                    for v in vals: val *= v
                elif op == "min": val = min(vals)
                elif op == "max": val = max(vals)
                elif op == "subtract" and len(vals) == 2: val = vals[0] - vals[1]
                elif op == "divide" and len(vals) == 2:
                    if vals[1] == 0: raise ModelError("Division by zero in model expression")
                    val = vals[0] / vals[1]
                elif op == "truncate" and len(vals) == 1: val = int(vals[0])
                elif op == "int32" and len(vals) == 1:
                    val = int(vals[0]) & 0xFFFFFFFF
                    if val >= 0x80000000: val -= 0x100000000
                elif op == "float32" and len(vals) == 1:
                    try: val = Fraction.from_float(struct.unpack("<f", struct.pack("<f", float(vals[0])))[0])
                    except (OverflowError, ValueError) as exc: raise ModelError("Float32 expression outside finite range") from exc
                else: raise ModelError(f"Unsupported arithmetic {op}")
            else:
                val = value["value"]
            val = ratio(val) * ratio(value.get("multiply", 1)) + ratio(value.get("add", 0))
            if "cap" in value: val = min(val, self.amount(value["cap"], source, target))
            if "min" in value: val = max(val, self.amount(value["min"], source, target))
            return val
        return ratio(value)

    def chance(self, p):
        p = ratio(p)
        if p > 1 and self.rules["probability_over_one"] != "clamp":
            raise ModelError("Probability above one requires explicit clamp policy")
        return p >= 1 or p > 0 and self.rng.randrange(p.denominator) < p.numerator

    def emit(self, kind, actor=None, target=None, **details):
        self.event_count += 1
        if self.event_count > self.rules["max_events"]:
            raise ModelLimit("event_limit")
        event = {"id": f"B{self.event_count:06d}", "round": self.round,
                 "turn_internal": self.turn_internal, "phase": self.phase,
                 "type": kind, "actor": actor.id if isinstance(actor, Unit) else actor,
                 "target": target.id if isinstance(target, Unit) else target,
                 "side": actor.side if isinstance(actor, Unit) else None,
                 "caused_by": self.parent, "details": details}
        if self.keep_trace:
            self.events.append(event)
        return event["id"]

    def _new(self, template, side, origin, *, attack=None, hp=None, skills=None):
        if len(self.units) >= self.rules["max_units"]:
            raise ModelLimit("unit_limit")
        c = self.templates[template]
        copied_skills=deepcopy(c.get("skills", []) if skills is None else skills)
        indexed=list(enumerate(copied_skills))
        indexed.sort(key=lambda pair:(pair[1].get("priority",0),pair[0] if self.rules["skill_tie_order"]=="declared" else -pair[0]))
        unit = Unit(f"U{len(self.units)+1:05d}", template, side, c["name"], c.get("faction", ""),
                    c["attack"] if attack is None else attack, c["hp"] if hp is None else hp,
                    c["hp"] if hp is None else hp, c["attack"], c["hp"],
                    max(0, c["wait"] + self.rules["entry_delay_offset"]),
                    [s for _,s in indexed], deepcopy(origin))
        self.units[unit.id] = unit
        unit.native_identity = {**deepcopy(c.get("native_identity", {})), "id": unit.id}
        self.metrics["units"][unit.id] = {"template_id": template, "side": side, "damage": 0, "healing": 0, "kills": 0}
        for status in c.get("initial_statuses",[]):
            kind=status if isinstance(status,str) else status["kind"]
            unit.statuses[kind]={"remaining":-1,"negative":False,"source_id":unit.id,"constructor":True}
        return unit

    def _alive(self, side):
        return [u for u in self.boards[side] if u.zone == "board" and u.hp > 0]

    def _draw(self, side):
        if self.decks[side] and len(self.hands[side]) < self.rules["hand_limit"]:
            u = self.decks[side].pop(0)
            u.zone = "hand"
            self.hands[side].append(u)
            self.emit("draw", u, remaining=u.remaining)

    def _condition(self, source, cond=None, target=None, damage_kind=None):
        try:
            validate_condition(cond)
        except IRValidationError as exc:
            raise ModelError(str(exc)) from exc
        if not cond: return True
        if isinstance(cond, list): return all(self._condition(source, c, target, damage_kind) for c in cond)
        if cond.get("damage_kind") not in {None, damage_kind}:
            return False
        if "native_requirements" in cond:
            try:
                checked = evaluate_native_condition(cond["native_requirements"], source.native_identity,
                    [unit.native_identity for unit in self._alive(source.side)])
            except NativeConditionError as exc:
                raise ModelError(f"Incomplete native condition identity: {exc}") from exc
            if checked["passed"] is not True:
                return False
        allies = [u for u in self._alive(source.side) if u.id != source.id]
        req = cond.get("min_allies_faction")
        if req and sum(u.faction == req["faction"] for u in allies) < req["count"]: return False
        if cond.get("ally_template") and not any(u.template_id == cond["ally_template"] for u in allies): return False
        if cond.get("ally_name") and not any(u.name == cond["ally_name"] for u in allies): return False
        if cond.get("require_allied_summon") and not any(u.origin.get("source_id") == source.id for u in allies): return False
        if "hp_below_fraction" in cond and source.hp >= source.max_hp * ratio(cond["hp_below_fraction"]): return False
        if cond.get("target_hp_below_source_hp") and (target is None or target.hp >= source.hp): return False
        if cond.get("has_status") and cond["has_status"] not in source.statuses: return False
        return True

    def targets(self, source, selector, effect=None):
        e = effect or {}
        allies, enemies = self._alive(source.side), self._alive(self.other(source.side))
        selector = selector or "self"
        if isinstance(selector, dict):
            e = {**e, **selector}; selector = selector.get("kind", selector.get("type", "self"))
        if selector in {"self", "source"}: return [source]
        if selector in {"all_enemies", "all_enemy"}: result = enemies
        elif selector in {"all_allies", "all_ally"}: result = allies
        elif selector in {"all_other_allies", "allies_except_self"}: result = [u for u in allies if u.id != source.id]
        elif selector in {"random_enemy", "random_enemies", "three_random_enemies", "four_random_enemies", "random_enemy_below_self_hp"}:
            if selector == "random_enemy_below_self_hp": enemies = [u for u in enemies if u.hp < source.hp]
            count = 3 if selector == "three_random_enemies" else 4 if selector == "four_random_enemies" else 1
            result = self.rng.sample(enemies, min(len(enemies), e.get("count", count)))
        elif selector in {"random_ally", "random_allies"}:
            pool = [u for u in allies if not e.get("exclude_self", True) or u.id != source.id]
            result = self.rng.sample(pool, min(len(pool), e.get("count", 1)))
        elif selector == "random_wounded_allies":
            pool = [u for u in allies if u.hp < u.max_hp]
            result = self.rng.sample(pool, min(len(pool), e.get("count", 1)))
        elif selector in {"lowest_hp_enemy", "highest_hp_enemy"}:
            result = sorted(enemies, key=lambda u: (u.hp, u.slot), reverse=selector.startswith("highest"))[:e.get("count", 1)]
        elif selector in {"highest_hp_ally", "lowest_hp_ally"}:
            pool = [u for u in allies if not e.get("exclude_self", False) or u.id != source.id]
            result = sorted(pool, key=lambda u: (u.hp, -u.slot), reverse=selector.startswith("highest"))[:e.get("count", 1)]
        elif selector in {"opposite", "opposite_enemy"}:
            result = [u for u in enemies if u.slot == source.slot]
        elif selector in {"all_graveyard_allies", "random_graveyard_ally", "random_ally_grave", "dead_ally"}:
            pool = [u for u in self.graves[source.side] if "soul_lock" not in u.statuses and u.id != source.id]
            result = pool if selector == "all_graveyard_allies" else self.rng.sample(pool, min(len(pool), e.get("count", 1)))
        elif selector in {"slowest_hand_ally", "highest_wait_ally", "slowest_ally_hand"}:
            result = sorted(self.hands[source.side], key=lambda u: u.remaining, reverse=True)[:e.get("count", 1)]
        elif selector in {"fastest_hand_ally", "lowest_wait_ally"}:
            result = sorted(self.hands[source.side], key=lambda u: u.remaining)[:e.get("count", 1)]
        elif selector == "last_targets":
            result = [self.units[i] for i in self.last.get("targets", []) if self.units[i].zone == "board"]
        else: raise ModelError(f"Unsupported target selector {selector}")
        if e.get("faction"): result = [u for u in result if u.faction == e["faction"]]
        if e.get("exclude_self"): result = [u for u in result if u.id != source.id]
        return result

    def _effects(self, unit, op):
        return [s["effect"] for s in unit.skills if s.get("effect", {}).get("op") == op and self._condition(unit, s.get("condition")) and self._condition(unit, s["effect"].get("condition"))]

    def _mods(self, unit):
        out = {}
        effects = self._effects(unit, "modifier")
        for status in unit.statuses:
            resolved = self.scenario.get("semantic_resolutions",{}).get("status."+status,{})
            if resolved.get("mode")=="implemented":
                effects.append(resolved.get("effect",{}))
        for e in effects:
            for key, value in e.items():
                if key in {"op", "condition", "target", "chance"}: continue
                if isinstance(value, list):out[key]=list(dict.fromkeys(out.get(key,[])+value))
                elif isinstance(value, (bool, dict)) or key=="on_hit_status": out[key] = value
                elif key in {"physical_cap", "physical_damage_cap"}: out[key] = min(out.get(key, value), value)
                else: out[key] = out.get(key, 0) + ratio(value)
        return out

    def trigger(self, unit, name, **context):
        for s in list(unit.skills):
            triggers = s.get("trigger", "")
            if name not in (triggers if isinstance(triggers, list) else [triggers]): continue
            if s["effect"]["op"] in PASSIVES: continue
            if not self._condition(unit, s.get("condition"), context.get("target"), context.get("damage_type")): continue
            if not self.chance(s.get("chance", 1)): continue
            if s.get("once_per_entry") and unit.counters.get(s["id"]): continue
            cooldown=s.get("cooldown",s["effect"].get("cooldown",0))
            cooldown_key="last_cast:"+s.get("id",s.get("name",name))
            action_index=unit.counters.get("owner_actions",0)
            if name=="active" and cooldown_key in unit.counters and action_index-unit.counters[cooldown_key]<=cooldown:
                continue
            if name=="active":unit.counters[cooldown_key]=action_index
            unit.counters[s.get("id", s.get("name", name))] = unit.counters.get(s.get("id", s.get("name", name)), 0) + 1
            def perform(skill=s, ctx=context):
                old = self.parent
                self.parent = self.emit("skill", unit, skill_id=skill.get("id"), skill_name=skill.get("name"), trigger=name, source_claim_id=skill.get("source_claim_id"))
                try: self.effect(unit, skill["effect"], {**ctx,"skill_id":skill.get("id")})
                finally: self.parent = old
            if name == "active":
                perform(); self.drain()
            else:
                queue_kind=s.get("execution_queue", "summon" if name=="entry" and s["effect"]["op"]!="status" else "passive")
                self.enqueue(queue_kind, perform)
            if self._winner is not None: break

    def _refresh_auras(self):
        if self._refreshing: return
        self._refreshing = True
        try:
            desired = defaultdict(lambda: [0, 0])
            for side in SIDES:
                for owner in self._alive(side):
                    for e in self._effects(owner, "aura"):
                        for u in self.targets(owner, e.get("target", "all_allies"), e):
                            desired[u.id][0] += self.integer(self.amount(e.get("attack", 0), owner, u))
                            desired[u.id][1] += self.integer(self.amount(e.get("hp", e.get("max_hp", 0)), owner, u))
            for side in SIDES:
                for u in list(self.boards[side]):
                    a, h = desired[u.id]
                    da, dh = a-u.aura_attack, h-u.aura_hp
                    if not (da or dh): continue
                    oldmax, oldhp = u.max_hp, u.hp
                    u.attack += da; u.max_hp = max(1, u.max_hp+dh)
                    policy = self.rules["aura_hp_adjustment"]
                    u.hp = min(u.max_hp, u.hp+dh) if policy == "add_delta" else min(u.hp, u.max_hp) if policy == "clamp_current" else self.integer(Fraction(u.hp*u.max_hp, oldmax))
                    u.aura_attack, u.aura_hp = a, h
                    self.emit("aura_change", u, attack_delta=da, max_hp_before=oldmax, max_hp_after=u.max_hp, hp_before=oldhp, hp_after=u.hp)
        finally: self._refreshing = False

    def _enter(self, unit, *, callback_only=False):
        side = unit.side
        if not callback_only:
            if not self._place(unit):return False
        self._refresh_auras()
        self.trigger(unit, "entry")
        self._settle_deaths()
        self.snapshot("entry")
        return True

    def _place(self, unit):
        side=unit.side
        if len(self.boards[side])>=self.rules["board_size"]:return False
        if unit in self.hands[side]:self.hands[side].remove(unit)
        used={u.slot for u in self.boards[side]}
        unit.slot=next(i for i in range(self.rules["board_size"]) if i not in used)
        unit.zone,unit.entered_round="board",self.round
        self.boards[side].append(unit);self.boards[side].sort(key=lambda u:u.slot)
        self.emit("entry",unit,template_id=unit.template_id,slot=unit.slot,attack=unit.attack,hp=unit.hp,origin=unit.origin)
        self.snapshot("entry_before_effects")
        return True

    def _positions(self, side):
        for i, u in enumerate(self.boards[side]): u.slot = i

    def _settle_deaths(self):
        for side in SIDES:
            for unit in list(self.boards[side]):
                if unit.hp <= 0 and unit.id not in self.pending_deaths:
                    self.pending_deaths.add(unit.id)
                    self.enqueue("move", lambda u=unit: self._move_dead(u))
        self._check_winner()

    def _move_dead(self, unit):
        self.pending_deaths.discard(unit.id)
        if unit.zone != "board" or unit.hp > 0:
            return
        self.boards[unit.side].remove(unit)
        unit.zone = "banished" if unit.origin.get("death_destination") == "dissipated" else "graveyard"
        unit.slot = -1
        if unit.zone == "graveyard":
            self.graves[unit.side].append(unit)
        self.emit("death", unit, origin=unit.origin, destination=unit.zone)
        self._refresh_auras()
        if unit.zone == "graveyard":
            self.trigger(unit, "death")
        for enemy in list(self._alive(self.other(unit.side))):
            self.trigger(enemy, "enemy_death", dead=unit)
        for ally in list(self._alive(unit.side)):
            self.trigger(ally, "ally_death", dead=unit)
        for child in list(self._alive(unit.side)):
            if child.origin.get("source_id") == unit.id and child.origin.get("despawn_with_source"):
                child.hp = 0
                self.emit("despawn", unit, child)
        self._settle_deaths()

    def _check_winner(self):
        if self._winner is not None: return
        lost = [s for s in SIDES if self.wall[s] <= 0]
        if lost:
            self._winner = "draw" if len(lost) == 2 else self.other(lost[0])
            self._end_reason = "wall_destroyed"

    def _queue_damage(self, source, target, amount, kind, **flags):
        self.enqueue("damage", lambda: self._damage(source, target, amount, kind, **flags))

    def _heal(self, source, target, value):
        if target.zone!="board" or target.hp<=0:
            self.emit("heal_rejected",source,target,reason="not_living_on_field")
            return
        before = target.hp
        target.hp = min(target.max_hp, target.hp + max(0, value))
        amount = target.hp-before
        self.metrics["sides"][source.side]["healing"] += amount
        self.metrics["units"][source.id]["healing"] += amount
        self.emit("heal", source, target, amount=amount, hp_before=before, hp_after=target.hp)

    def _wall_hit(self, source, side, amount, damage_type="physical", **flags):
        redirectors = [u for u in self._alive(side) if self._effects(u, "wall_redirect")]
        if redirectors:
            target = redirectors[0]
            self.emit("wall_redirect", source, target, wall_side=side, amount=amount)
            return self._damage(source, target, amount, damage_type, **flags)
        amount = max(0, amount)
        before = self.wall[side]; self.wall[side] = max(0, before-amount)
        actual = before-self.wall[side]
        self.metrics["sides"][source.side]["damage"] += actual
        self.metrics["sides"][source.side]["wall_damage"] += actual
        self.metrics["units"][source.id]["damage"] += actual
        self.last["damage"] = actual
        self.emit("wall_damage", source, side, damage_type=damage_type, requested=amount, amount=actual, hp_before=before, hp_after=self.wall[side])
        self._check_winner()
        return actual

    def _damage(self, source, target, amount, damage_type="physical", **flags):
        if target.zone != "board" or target.hp <= 0: return 0
        m, sm = self._mods(target), self._mods(source)
        value = max(Fraction(0), ratio(amount))
        if damage_type == "magical":
            if m.get("magic_immune") or "magic_immune" in target.statuses:
                self.emit("immune", source, target, damage_type=damage_type); return 0
            value *= ratio(m.get("magic_vulnerability_multiplier", 1)) * (1 + ratio(m.get("magic_vulnerability", 0)))
            value = max(0, value-ratio(m.get("magic_reduction", 0)))
        if damage_type == "physical":
            if not (flags.get("ignore_evade") or sm.get("ignore_evade")) and self.chance(m.get("evade_chance", 0)):
                self.emit("evade", source, target); return 0
            if not (flags.get("ignore_reduction") or sm.get("ignore_physical_reduction")):
                value = max(0, value-ratio(m.get("physical_reduction", m.get("flat_physical_reduction", 0))))
            if not (flags.get("ignore_cap") or sm.get("ignore_physical_cap")):
                # Each passive owns its chance. Aggregating the smallest cap
                # before rolling would silently make probabilistic caps certain.
                for passive in self._effects(target, "modifier"):
                    cap = passive.get("physical_cap", passive.get("physical_damage_cap"))
                    if cap is not None and self.chance(passive.get("physical_cap_chance", 1)):
                        value = min(value, ratio(cap))
        value = self.integer(value)
        before = target.hp
        if value >= before:
            for e in self._effects(target, "prevent_death"):
                key = e.get("id", "prevent_death")
                if target.counters.get(key, 0) >= e.get("uses", e.get("uses_per_entry", 1)): continue
                target.counters[key] = target.counters.get(key, 0)+1
                target.hp = min(target.max_hp, max(1, self.integer(self.amount(e.get("heal", e.get("amount", 1)), target))))
                target.statuses["death_protected"] = {"remaining": e.get("duration", 1), "negative": False}
                # The lethal hit occurs first; the native fake-die reaction then
                # restores HP. Preserve both events and actual damage credit.
                self.metrics["sides"][source.side]["damage"] += before
                self.metrics["units"][source.id]["damage"] += before
                self.last["damage"] = before
                self.emit("damage",source,target,damage_type=damage_type,requested=amount,amount=before,hp_before=before,hp_after=0)
                self.emit("prevent_death", target, hp_before=0, hp_after=target.hp)
                return before
        if "death_protected" in target.statuses: value = min(value, max(0, target.hp-1))
        target.hp -= value
        if flags.get("soul_lock") and value > 0:
            target.statuses["soul_lock"] = {"remaining": -1, "negative": True}
        actual = min(before, value)
        self.metrics["sides"][source.side]["damage"] += actual
        if target.side==source.side:self.metrics["sides"][source.side]["friendly_damage"]+=actual
        elif self.templates[target.template_id].get("role")=="boss":self.metrics["sides"][source.side]["boss_damage"]+=actual
        self.metrics["units"][source.id]["damage"] += actual
        self.last["damage"] = actual
        self.emit("damage", source, target, damage_type=damage_type, requested=amount, amount=actual, hp_before=before, hp_after=target.hp)
        if target.hp <= 0:
            self.metrics["sides"][source.side]["kills"] += 1
            self.metrics["units"][source.id]["kills"] += 1
            self._move_dead(target)
        if damage_type == "physical":
            for e in self._effects(target, "reflect"):
                reflected = self.integer(ratio(e.get("ratio", e.get("multiply", "0.85")))*actual)
                self._queue_damage(target, source, reflected, e.get("damage_type", e.get("kind", "true")))
            self.trigger(target, "on_hit", source=source, target=source, damage=actual, damage_type=damage_type)
        self._settle_deaths()
        return actual

    def _attack(self, source, *, extra=False):
        if source.zone != "board" or source.hp <= 0 or self._winner is not None: return
        mods = self._mods(source)
        amount = Fraction(source.attack)
        amount += ratio(mods.get("attack_on_hit_bonus", 0))
        bonus = mods.get("attack_multiplier_per_faction_ally")
        if bonus:
            count = min(bonus.get("max_allies", 999), sum(u.id != source.id and u.faction == bonus["faction"] for u in self._alive(source.side)))
            amount *= 1 + count*ratio(bonus["increment"])
        if mods.get("attack_per_missing_hp_percent"):
            missing_percent = self.integer(100*Fraction(source.max_hp-max(0, source.hp), source.max_hp))
            amount += missing_percent*ratio(mods["attack_per_missing_hp_percent"])
        proc = mods.get("attack_chance_multiplier")
        if proc and self.chance(proc["chance"]): amount *= ratio(proc["multiply"])
        if self.chance(mods.get("crit_chance", 0)): amount *= ratio(mods.get("crit_multiplier", 2))
        enemy_side = self.other(source.side)
        if "confused" in source.statuses:
            pool = [u for u in self._alive(source.side) if u.id != source.id]
            target = self.rng.choice(pool+[None])
            enemy_side = source.side
            self.emit("confused_attack", source, target)
        else:
            target = next((u for u in self._alive(enemy_side) if u.slot == source.slot), None)
        if target is not None:
            for passive in self._effects(source, "modifier"):
                critical = passive.get("critical_bonus_one_turn")
                if critical and self.chance(critical["chance"]):
                    bonus = self.integer(source.attack*ratio(critical["ratio"]))
                    source.attack += bonus
                    source.turn_attack_bonus += bonus
                    amount += bonus
                    self.emit("critical_attack_bonus", source, target, bonus=bonus, attack_after=source.attack)
        if target and mods.get("attack_multiplier_vs_defenses"):
            defenses = self._mods(target)
            if any(defenses.get(k) for k in ("physical_cap", "physical_reduction", "evade_chance")):
                amount *= ratio(mods["attack_multiplier_vs_defenses"])
        value = max(0, self.integer(amount))
        total_attack_damage=0
        if target:
            targets = [target]
            for e in self._effects(source, "splash"):
                if not self.chance(e.get("chance", 1)): continue
                targets.extend(u for u in self._alive(enemy_side) if u.id != target.id and abs(u.slot-target.slot) <= e.get("radius", 1))
            seen = set()
            for victim in targets:
                if victim.id in seen: continue
                seen.add(victim.id)
                lock = mods.get("on_hit_status") == "soul_lock" or any(e.get("soul_lock") for e in self._effects(source, "extra_attack"))
                actual = self._damage(source, victim, value, soul_lock=lock)
                total_attack_damage+=actual
                for e in self._effects(source, "lifesteal"):
                    if source.zone == "board": self._heal(source, source, self.integer(actual*ratio(e.get("ratio", e.get("multiply", "0.85")))))
                self.drain()
        else: total_attack_damage=self._wall_hit(source, enemy_side, value)
        self.trigger(source,"after_attack",target=target,damage=total_attack_damage)
        self.drain()
        if not extra and source.zone == "board":
            if (target is not None or not mods.get("extra_attack_requires_opposite")) and self.chance(mods.get("extra_attack_chance", 0)):
                for _ in range(int(mods.get("extra_attacks", 1))): self._attack(source, extra=True)
            for e in self._effects(source, "extra_attack"):
                if e.get("require_opposite") and target is None:
                    continue
                if self.chance(e.get("chance", 1)):
                    for _ in range(e.get("count", 1)): self._attack(source, extra=True)

    def effect(self, source, e, context=None):
        try:
            validate_effect(e)
        except IRValidationError as exc:
            raise ModelError(str(exc)) from exc
        context = context or {}
        if not self._condition(source, e.get("condition"), context.get("target"), context.get("damage_type")): return
        if not self.chance(e.get("chance", 1)): return
        op = e["op"]
        if op in PASSIVES: return
        if op == "sequence":
            for child in e.get("effects", []): self.effect(source, child, context)
            return
        if op == "noop":
            self.emit("explicit_inactive_assumption", source, assumption_id=e["assumption_id"]); return
        if op == "hasten":
            for u in self.targets(source, e.get("target", "slowest_hand_ally"), e):
                before = u.remaining;u.remaining = max(0, u.remaining-self.integer(e.get("amount", 3)))
                self.emit("hasten", source, u, before=before, after=u.remaining)
                if u.remaining==0 and u.zone=="hand" and len(self.boards[u.side])<self.rules["board_size"]:
                    self._enter(u)
            return
        if op == "summon":
            candidates = e.get("cards", e.get("card", e.get("template_id")))
            candidates = candidates if isinstance(candidates, list) else [candidates]
            for _ in range(e.get("count", 1)):
                if len(self.boards[source.side]) >= self.rules["board_size"]: break
                tid = self.rng.choice(candidates)
                if tid not in self.templates: raise ModelError(f"Missing summoned template {tid}")
                maximum = e.get("max_matching_per_source")
                if maximum is not None and sum(u.template_id == tid and u.origin.get("source_id") == source.id for u in self._alive(source.side)) >= maximum:
                    self.emit("summon_limit", source, template_id=tid, maximum=maximum)
                    continue
                u = self._new(tid, source.side, {"kind": "summon", "source_id": source.id, "despawn_with_source": e.get("despawn_with_source", False), "death_destination": e.get("death_destination")})
                self.emit("summon", source, u, template_id=tid)
                self._place(u)
                self.enqueue("conjure", lambda summoned=u: self._enter(summoned,callback_only=True))
            return
        if op == "return_to_hand":
            if len(self.hands[source.side]) < self.rules["hand_limit"]:
                u = self._new(source.template_id, source.side, {"kind": "rebirth", "source_id": source.id}, skills=source.skills)
                u.zone = "hand";self.hands[source.side].append(u)
                self.emit("return_to_hand", source, u, remaining=u.remaining)
            return
        if op == "sacrifice_damage":
            spent = self.integer(max(0, source.hp)*ratio(e.get("fraction", e.get("hp_fraction", e.get("ratio", "0.99")))))
            source.hp -= spent;self.last["hp_spent"] = spent
            targets = self.targets(source, e.get("target", "random_enemy"), e)
            amount = min(e.get("cap", 6000), self.integer(spent*ratio(e.get("multiply", e.get("damage_multiplier", "1.2")))))
            self.emit("sacrifice", source, amount=spent, hp_after=source.hp)
            for u in targets:self._queue_damage(source, u, amount, normalized_kind(e))
            self._settle_deaths();return
        if op == "copy_skill":
            for selector in e.get("targets", [e.get("target", "random_enemy")]):
                for u in self.targets(source, selector, e):
                    skills = [s for s in u.skills if s.get("trigger") == "active" and s.get("copyable", True) and s["effect"].get("copyable", True) and s["effect"]["op"] != "copy_skill"]
                    if skills:
                        s = self.rng.choice(skills)
                        self.emit("copy_skill", source, u, skill_id=s.get("id"))
                        if self._condition(source, s.get("condition")) and self.chance(s.get("chance", 1)):
                            self.effect(source, s["effect"], context)
            return
        default_target = "random_graveyard_ally" if op == "revive" else "random_enemy" if op in {"damage", "execute", "confuse", "chain_damage", "copy_card", "devour"} else "self"
        select_effect = {**e, "exclude_self": True} if op == "copy_stats" else e
        targets = self.targets(source, e.get("target", default_target), select_effect)
        self.last["targets"] = [t.id for t in targets]
        if op == "chain_damage" and targets:
            first = targets[0]
            if e.get("chain_targets")=="longer_contiguous_side":
                by_slot={u.slot:u for u in self._alive(first.side)}
                paths=[]
                for step in (1,-1):
                    path=[first];position=first.slot+step
                    while position in by_slot:
                        path.append(by_slot[position]);position+=step
                    paths.append(path)
                targets=paths[1] if len(paths[1])>len(paths[0]) else paths[0]
            else:targets = [first]+[u for u in self._alive(first.side) if u.id != first.id]
        last_damage = None
        initial_chain_damage=None
        for index, target in enumerate(list(targets)):
            amount = self.integer(self.amount(e.get("amount", 0), source, target))
            if op == "damage":
                if "percent_coefficient" in e:
                    basis=self._mods(target).get("percent_damage_cap_base",target.max_hp)
                    amount=self.integer(ratio(basis)*ratio(e["percent_coefficient"]))
                self._queue_damage(source, target, amount, normalized_kind(e), ignore_reduction=e.get("ignore_reduction", False), ignore_cap=e.get("ignore_cap", False))
            elif op == "chain_damage":
                if initial_chain_damage is None:initial_chain_damage=amount
                if e.get("chain_mode")=="linear_increment":
                    amount=initial_chain_damage+self.integer(initial_chain_damage*index*ratio(e.get("chain_increment","3")))
                elif index and last_damage is not None: amount = self.integer(last_damage*ratio(e.get("chain_multiplier", e.get("multiplier", e.get("multiply", "3")))))
                last_damage = amount
                self._queue_damage(source, target, amount, normalized_kind(e, "true"))
            elif op == "heal": self._heal(source, target, amount)
            elif op == "stat_gain":
                attack = self.integer(self.amount(e.get("attack", 0), source, target))
                hp = self.integer(self.amount(e.get("hp", e.get("max_hp", 0)), source, target))
                if e.get("steal_attack_from"):
                    for donor in self.targets(source, e["steal_attack_from"]):
                        stolen=self.integer(donor.attack*ratio(e.get("ratio",1)));donor.attack=max(0,donor.attack-stolen);attack+=stolen
                        self.emit("steal_attack",source,donor,amount=stolen)
                if e.get("hp_per_ally_star"):
                    for ally in self._alive(source.side):
                        if ally.template_id==e["ally_template"]:
                            stars=self.templates[ally.template_id].get("stars")
                            if stars is None:raise ModelError("hp_per_ally_star needs known/modelled template stars")
                            hp+=stars*e["hp_per_ally_star"]
                target.attack += attack;target.max_hp = max(1, target.max_hp+hp);target.hp += hp
                self.emit("stat_gain", source, target, attack=attack, hp=hp, attack_after=target.attack, hp_after=target.hp)
            elif op in {"status", "confuse"}:
                kind = "confused" if op == "confuse" else e.get("kind", e.get("status"))
                if not kind: raise ModelError("Status needs kind")
                if kind in self._mods(target).get("status_immunities",[]):
                    self.emit("status_immune",source,target,status=kind);continue
                duration=e.get("duration",1)
                target.statuses[kind] = {"remaining": -1 if duration is None else duration, "negative": e.get("negative", kind not in {"haoqi","tiangang","magic_immune"}), "value": e.get("value"), "source_id": source.id}
                self.emit("status", source, target, status=kind, duration=e.get("duration", 1))
            elif op == "cleanse":
                removed = [k for k,v in target.statuses.items() if v.get("negative") and k not in e.get("except", e.get("exclude_kinds", ["damage_amplification"]))]
                for k in removed:del target.statuses[k]
                self.emit("cleanse", source, target, removed=removed)
            elif op == "execute":
                if "execute" in self._mods(target).get("status_immunities",[]):
                    self.emit("effect_immune",source,target,effect=op);continue
                if e.get("below_source_hp", True) and target.hp >= source.hp:continue
                self._damage(source,target,target.max_hp,"true")
                self.emit("execute",source,target,success=target.zone in {"graveyard","banished"})
            elif op in {"copy_stats", "devour"}:
                if target.id == source.id:continue
                if op=="devour" and "devour" in self._mods(target).get("status_immunities",[]):
                    self.emit("effect_immune",source,target,effect=op);continue
                mul = ratio(e.get("multiply", e.get("ratio", 1)))
                atk, hp = self.integer(target.attack*mul), self.integer(target.hp*mul)
                if op=="devour":
                    self._damage(source,target,target.max_hp,"true")
                    if target.zone not in {"graveyard","banished"}:
                        self.emit("devour_blocked",source,target,reason="target_survived_execution")
                        continue
                declared_cap = e.get("cap_multiple", e.get("self_cap_multiplier"))
                cap = ratio(declared_cap) if declared_cap is not None else None
                if op == "copy_stats":
                    source.attack = min(self.integer(source.base_attack*cap), max(source.attack, atk)) if cap is not None else max(source.attack, atk)
                    delta = max(0, (min(self.integer(source.base_hp*cap), hp) if cap is not None else hp)-source.max_hp)
                else:
                    if e.get("gain_cap_mode")=="per_gain":
                        parameter=ratio(e.get("cap_parameter",declared_cap if declared_cap is not None else 99))
                        atk=min(atk,self.integer((parameter-1)*source.base_attack))
                        hp=min(hp,self.integer((parameter-1)*source.base_hp))
                        source.attack+=atk;delta=hp
                    else:
                        source.attack = min(self.integer(source.base_attack*cap), source.attack+atk) if cap is not None else source.attack+atk
                        delta = max(0, (min(self.integer(source.base_hp*cap), source.max_hp+hp) if cap is not None else source.max_hp+hp)-source.max_hp)
                source.max_hp += delta;source.hp += delta
                self.emit(op, source, target, attack_after=source.attack, hp_after=source.hp, max_hp_after=source.max_hp)
                self._settle_deaths()
            elif op == "copy_card":
                if len(self.boards[source.side]) >= self.rules["board_size"]:break
                skills = [s for s in target.skills if s.get("copyable", True) and s["effect"].get("copyable",True)]
                if not e.get("copy_skills", True): skills = []
                u = self._new(target.template_id, source.side, {"kind": "copy", "source_id": source.id, "copied_from_id": target.id}, attack=e.get("attack", 1), hp=e.get("hp", 1), skills=skills)
                self.emit("copy_card", source, u, copied_from_id=target.id);self._place(u)
                self.enqueue("conjure",lambda copied=u:self._enter(copied,callback_only=True))
            elif op == "revive":
                if target not in self.graves[source.side]:continue
                self.graves[source.side].remove(target);target.zone="revived_from"
                u = self._new(target.template_id, source.side, {"kind": "revive", "source_id": source.id, "previous_id": target.id}, skills=target.skills)
                if e.get("hp_fraction"):u.hp=max(1,self.integer(u.max_hp*ratio(e["hp_fraction"])))
                destination=e.get("destination",self.rules["revive_destination"])
                self.emit("revive", source, u, previous_id=target.id,destination=destination)
                if destination=="field":self._enter(u)
                elif destination=="hand_or_deck":
                    if len(self.hands[source.side])<self.rules["hand_limit"]:
                        u.zone="hand";self.hands[source.side].append(u)
                    else:u.zone="deck";self.decks[source.side].insert(0,u)
                elif destination=="deck":u.zone="deck";self.decks[source.side].insert(0,u)
                else:raise ModelError("Unknown revive destination")
            else: raise ModelError(f"Unimplemented effect {op}")

    def snapshot(self, phase):
        if phase not in {"initial", "round_end"} and not self.rules["snapshot_actions"]: return
        def state(side):
            return {"wall_hp": self.wall[side],
                    "hand": [{"id":u.id,"template_id":u.template_id,"remaining":u.remaining} for u in self.hands[side]],
                    "board": [{"id":u.id,"template_id":u.template_id,"name":u.name,"slot":u.slot,"attack":u.attack,"hp":u.hp,"max_hp":u.max_hp,"display_hp":label_number(u.hp),"display_attack":label_number(u.attack),"statuses":deepcopy(u.statuses),"origin":deepcopy(u.origin),"native_identity":deepcopy(u.native_identity)} for u in self.boards[side]],
                    "graveyard": [{"id":u.id,"template_id":u.template_id} for u in self.graves[side]]}
        self.states.append({"round":self.round,"turn_internal":self.turn_internal,"phase":phase,"player":state("player"),"enemy":state("enemy")})

    def _turn(self, side):
        self.current_side = side;self.turn_internal += 1;self.phase="draw"
        self.emit("turn_start", side=side)
        if self.rules["countdown_tick"] == "before_entry":
            for u in self.hands[side]:u.remaining=max(0,u.remaining-1)
        for _ in range(self.rules["draw_per_round"]):self._draw(side)
        self.phase="entry"
        ready=[u for u in self.hands[side] if u.remaining<=0]
        for unit in ready:
            if not self._enter(unit):break
        self.drain()
        if self._winner is not None:return
        self.phase="round_start"
        for u in list(self._alive(side)):self.trigger(u,"round_start")
        self.drain()
        self.phase="strategy"
        strategy=self.scenario["sides"][side].get("strategy")
        first=strategy.get("first_round",strategy.get("initial_wait",0)) if strategy else 0
        if strategy and self.round >= first and (self.round-first) % strategy.get("cooldown",1)==0:
            self.emit("strategy",self.strategy_actors[side],strategy_id=strategy.get("id"))
            self.effect(self.strategy_actors[side], strategy["effect"])
            self.drain()
        self.phase="action"
        acted = set()
        while True:
            u = next((u for u in self._alive(side) if u.id not in acted), None)
            if u is None:
                break
            acted.add(u.id)
            u.counters["owner_actions"]=u.counters.get("owner_actions",0)+1
            if not self.rules["new_unit_acts"] and u.entered_round == self.round:
                continue
            if any(k in u.statuses for k in ("stun", "frozen", "skip_turn")):
                self.emit("disabled", u, statuses=list(u.statuses))
                continue
            if "sealed" not in u.statuses:
                self.trigger(u, "active")
            self._attack(u)
            self.drain()
            if u.turn_attack_bonus:
                u.attack -= u.turn_attack_bonus
                self.emit("clear_turn_attack_bonus", u, amount=u.turn_attack_bonus, attack_after=u.attack)
                u.turn_attack_bonus = 0
            self.snapshot("action")
            if self._winner is not None:
                return
        self.phase="turn_end"
        for u in list(self._alive(side)):
            self.trigger(u,"round_end")
            for k,v in list(u.statuses.items()):
                if v["remaining"]>0:
                    v["remaining"]-=1
                    if v["remaining"]==0:del u.statuses[k]
        if self.rules["countdown_tick"] == "after_entry":
            for u in self.hands[side]:u.remaining=max(0,u.remaining-1)
        self.drain();self._settle_deaths();self.drain()
        if self.rules["compact_board"]:
            for s in SIDES:self._positions(s)
        self.snapshot("turn_end")

    def run(self):
        status, reason="completed",None
        order=[self.rules["first_side"],self.other(self.rules["first_side"])]
        try:
            for round_no in range(1,self.rules["round_limit"]+1):
                self.round=round_no
                sides=order if self.rules["turn_structure"]=="full_round" else [order[(round_no-1)%2]]
                for side in sides:
                    self._turn(side)
                    if self._winner is not None:break
                self.snapshot("round_end")
                if self._winner is not None:break
            if self._winner is None:self._end_reason="round_limit"
        except ModelLimit as exc:status,reason="incomplete",str(exc)
        except (ModelError,KeyError,TypeError,ValueError,AttributeError) as exc:status,reason="failed",f"{type(exc).__name__}: {exc}"
        return {"domain":"hypothesis","scenario_id":self.scenario.get("id"),"scope":deepcopy(self.scenario.get("scope",{})),
                "seed":self.seed,"status":status,"reason":reason,
                "outcome":{"winner":self._winner,"reason":self._end_reason or reason,"rounds":self.round,"wall_hp":deepcopy(self.wall)},
                "metrics":deepcopy(self.metrics),"events":self.events,"states":self.states,
                "assumption_ids":[a["id"] for a in self.scenario.get("assumptions",[])]+[v["assumption_id"] for v in self.scenario.get("semantic_resolutions",{}).values()]+["engine-rule:"+k for k in DEFAULT_RULES if k not in self.scenario.get("rules",{})],
                "effective_rules":deepcopy(self.rules),"unsupported_effects":[],
                "warnings":["Executable hypothesis; conditional results are not calibrated game predictions."]+deepcopy(self.scenario.get("warnings",[]))}


def normalized_kind(effect, default="magical"):
    kind=effect.get("damage_type",effect.get("kind",default))
    return "magical" if kind=="magic" else kind


def label_number(value):
    """Packaged CLabelNumber int -> float32 -> integer display projection."""
    try:return int(struct.unpack("f",struct.pack("f",value))[0])
    except (OverflowError,ValueError):raise ModelError("UI number projection outside float32 range")



def simulate(scenario, *, seed=0, overrides=None, trace=True):
    """Run an explicit hypothesis; overrides recursively replace scenario fields."""
    return Battle(merge(scenario,overrides),seed,trace).run()
