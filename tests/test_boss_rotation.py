"""Portable pure host tests; fixture aliases are synthetic, not ownership proof."""
from copy import deepcopy
import unittest
from sanguo._guild_boss import rotation
from sanguo._guild_boss.scenario import ATTRIBUTION_GROUPS


def fake_pin(file):
    return {"file": file, "bytes": 1, "sha256": "0" * 64}


def card14(uid, cid=1, level=1, stars=1):
    return dict(uid=uid, id=cid, level=level, stars=stars, exp=0, bless=0,
                inscription=0, rune=0, skin=0, evolve=0, lucky=0, locked=0,
                attack=100.0, hp=1000.0)


class RotationComposerTests(unittest.TestCase):
    def fixture(self, special=False):
        own = [card14(i) for i in range(1, 339)]
        roster = {"cards": [
            {"instance": "card" + str(i), "observed_current_Card14": c,
             "current_unnamed_u16_at_0x3a": {"value": 0}}
            for i, c in enumerate(own, 1)
        ]}
        costs = {"card" + str(i): {"card": deepcopy(c), "cost": 20}
                 for i, c in enumerate(own, 1)}
        resource, cid, primary, route, producer, mode = (
            ("SpecialBossLevelInfo", 1015, 592, "boss_start", "special_boss_response", 7)
            if special else
            ("GuildBossLevelInfo", 1100, 585, "guild_boss_start", "guild_boss_response", 8)
        )
        enemy = ([card14(0, 592, 150, 5), card14(0, 2, 200, 5), card14(0, 1, 200, 5)]
                 if special else [card14(0, 585, 80, 5)])
        index = {"targets": [{"namespace": resource, "config_id": cid,
                              "Card14": deepcopy(enemy),
                              "bossPos_initial_up_vector_index": 0,
                              "raw_descriptor_must_be_retained": [primary, "host-fixture"]}]}
        refs = {"roster": fake_pin("models/host-roster.json"),
                "costs": fake_pin("evidence/host-costs.json"),
                "enemy_index": deepcopy(rotation.ENEMY_SOURCE),
                "support": fake_pin("evidence/host-rotation-support.json")}
        def bp(side):
            return {"name": "anonymous-" + side, "playerid": 0, "level": 80,
                    "icon": primary, "hp": 45000 if side == "down" else 500000000,
                    "strategystartturn": 7, "serverid": 0,
                    "strategy": {"uid": 0, "id": 1, "level": 60, "exp": 0, "locked": 0}}
        scenario = {
            "schema_version": 3, "kind": "conditional_boss_offline_scenario",
            "scenario_id": "synthetic-pure-test", "resource": resource, "config_id": cid,
            "enemy_index_source": deepcopy(rotation.ENEMY_SOURCE),
            "lineup": ["card1", "card2"], "enemy_card14": deepcopy(enemy),
            "down_bp": bp("down"), "up_bp": bp("up"),
            "response_fields": ({"0x14": 0, "0x18": 1000000000} if special else
                                {"0x14": 0, "0x27c": 500000000, "0x280": 500000000}),
            "expected_primary_card_id": primary, "max_native_turns": 80,
            "random_tape": [1, 100, 50],
            "replay_time": dict.fromkeys(["year", "month", "day", "hour", "minute", "second"], 0),
            "weekday_year_day": {"weekday": 0, "year_day": 0},
            "excluded_fields": {"side_0x60": {"down": 0, "up": 0},
                                "card_u16_0x3a": {"down": [0, 0], "up": [0] * len(enemy)},
                                "dialog_id": 0, "random_position": 0},
            "specialinfo": {"listextracard": [], "listvictoryconditon": []},
            "turnofstrategy": [], "control": "Auto-from-original-ctor-start",
            "constraints": {"cost_cap": 166, "max_lineup_size": 6},
            "scoring": [{"label": "unbonused-100-hypothesis", "damage_per_point": 100,
                         "rounding": "floor_total", "targets": "primary",
                         "amount_basis": "gross_hp_debits", "bonus_multiplier": 1}],
            "budgets": {"wall_seconds": 600, "microsteps": 20000,
                        "events": 200000, "checkpoint_replays": 1},
            "attribution": {k: {"kind": "scenario_assumption", "note": "Explicit host fixture.",
                                 "source_refs": [deepcopy(refs["support"])]}
                            for k in ATTRIBUTION_GROUPS},
            "initialization_route": route, "response_producer": producer,
            "mode_context": {"value": mode, "direct_BattleLogic_argument": False,
                             "label": "explicit-source-label", "source": deepcopy(refs["support"]),
                             "authenticated_current_server_context": False},
        }
        return scenario, roster, index, costs, refs

    def compose(self, values):
        return rotation.compose_rotation(*values)

    def reject(self, change, message=None, special=False):
        values = self.fixture(special)
        change(*values)
        if message:
            with self.assertRaisesRegex(ValueError, message):
                self.compose(values)
        else:
            with self.assertRaises(ValueError):
                self.compose(values)

    def test_both_resource_routes_and_complete_input_are_retained(self):
        for special in [False, True]:
            with self.subTest(special=special):
                values = self.fixture(special)
                before = deepcopy(values)
                result = self.compose(values)
                self.assertEqual(values, before)
                self.assertEqual(result["kind"], rotation.REQUEST_KIND)
                self.assertEqual(result["cost"], 40)
                self.assertEqual(result["native_replay_json"]["playerinfodown"]["card"],
                                 [values[1]["cards"][i]["observed_current_Card14"] for i in [0, 1]])
                self.assertEqual(result["enemy_source_descriptors_retained"], values[2]["targets"][0])
                self.assertEqual(result["boss_initialization"]["producer"], values[0]["response_producer"])
                self.assertEqual(result["controls"], {"down": [1, 1, 0], "up": [1, 1, 0]})
                self.assertEqual(result["maximum_native_ends"], 2)
                self.assertEqual(result["rotation_score_policy"], "unbonused_100_only_rule_unverified")

    def test_missing_unknown_fields_and_wrong_schema_or_target_rejected(self):
        changes = [lambda s, *x: s.pop("control"), lambda s, *x: s.update(extra=0),
                   lambda s, *x: s.update(schema_version=2), lambda s, *x: s.update(schema_version=True),
                   lambda s, *x: s.update(config_id=1101), lambda s, *x: s.update(resource="GuildInstanceLevelInfo")]
        for change in changes:
            self.reject(change)

    def test_source_pin_and_unique_target_are_strict(self):
        self.reject(lambda s, *x: s["enemy_index_source"].update(sha256="1" * 64))
        self.reject(lambda s, r, e, *x: e["targets"].append(deepcopy(e["targets"][0])))

    def test_unknown_duplicate_aliases_and_incomplete_roster_rejected(self):
        self.reject(lambda s, *x: s.update(lineup=["unknown"]))
        self.reject(lambda s, *x: s.update(lineup=["card1", "card1"]))
        self.reject(lambda s, r, *x: r["cards"].pop())

    def test_cost_and_full_card14_join_rejected_if_changed(self):
        self.reject(lambda s, r, e, c, *x: c["card1"]["card"].update(inscription=123))
        self.reject(lambda s, *x: s["constraints"].update(cost_cap=39))
        self.reject(lambda s, *x: s["constraints"].update(max_lineup_size=1))

    def test_owned_nonzero_bool_float_or_unknown3a_rejected(self):
        for value in [1, True, 0.0, None]:
            with self.subTest(value=value):
                self.reject(lambda s, r, *x: r["cards"][0]["current_unnamed_u16_at_0x3a"].update(value=value))

    def test_enemy_identity_level_star_and_all_slots_rejected(self):
        for key, value in [("id", 586), ("level", 81), ("stars", 4)]:
            self.reject(lambda s, *x: s["enemy_card14"][0].update({key: value}))
        self.reject(lambda s, *x: s["enemy_card14"].pop(), special=True)

    def test_nonidentity_enemy_change_requires_explicit_assumption(self):
        values = self.fixture()
        values[0]["enemy_card14"][0]["attack"] = 1510.0
        result = self.compose(values)
        self.assertEqual(result["native_replay_json"]["playerinfoup"]["card"][0]["attack"], 1510.0)
        values[0]["attribution"]["enemy_cards"]["kind"] = "source_derived"
        with self.assertRaisesRegex(ValueError, "requires_explicit_assumption"):
            self.compose(values)

    def test_tuple_exact_shapes_primary_position_and_positive_hp(self):
        self.reject(lambda s, *x: s["response_fields"].update({"0x18": 1}))
        self.reject(lambda s, *x: s["response_fields"].update({"0x27c": 1}), special=True)
        self.reject(lambda s, *x: s["response_fields"].update({"0x18": 0}), special=True)
        self.reject(lambda s, *x: s["response_fields"].update({"0x14": 1}), special=True)
        self.reject(lambda s, *x: s["response_fields"].update({"0x280": True}))

    def test_resource_route_producer_mode_and_mode_source_cannot_be_swapped(self):
        for change in [lambda s, *x: s.update(initialization_route="boss_start"),
                       lambda s, *x: s.update(response_producer="special_boss_response"),
                       lambda s, *x: s["mode_context"].update(value=7),
                       lambda s, *x: s["mode_context"].update(value=True),
                       lambda s, *x: s["mode_context"].update(direct_BattleLogic_argument=True),
                       lambda s, *x: s["mode_context"].update(source=fake_pin("evidence/rogue.json"))]:
            self.reject(change)

    def test_rng_time_and_allzero_excluded_are_exact(self):
        for change in [lambda s, *x: s.update(random_tape=[0]),
                       lambda s, *x: s.update(random_tape=[True]),
                       lambda s, *x: s["replay_time"].update(year=32768),
                       lambda s, *x: s["weekday_year_day"].update(weekday=1),
                       lambda s, *x: s["excluded_fields"]["side_0x60"].update(up=1),
                       lambda s, *x: s["excluded_fields"]["card_u16_0x3a"].update(down=[0]),
                       lambda s, *x: s["excluded_fields"]["card_u16_0x3a"].update(down=[False, 0]),
                       lambda s, *x: s["excluded_fields"].update(dialog_id=1),
                       lambda s, *x: s["excluded_fields"].update(random_position=1)]:
            self.reject(change)

    def test_empty_special_commands_and_auto_required(self):
        self.reject(lambda s, *x: s["specialinfo"]["listextracard"].append({}))
        self.reject(lambda s, *x: s["turnofstrategy"].append(1))
        self.reject(lambda s, *x: s.update(control="manual"))

    def test_original_setMaxTurn_domain_is_not_silently_ignored(self):
        for maximum in (1,180):
            args=self.fixture()
            args[0]['max_native_turns']=maximum
            self.assertEqual(rotation.compose_rotation(*args)['max_native_turns'],maximum)
        for maximum in (0,181,10000,True):
            args=self.fixture()
            args[0]['max_native_turns']=maximum
            with self.assertRaises(ValueError):rotation.compose_rotation(*args)

    def test_runtime_budget_caps_and_full_CP1(self):
        for key, value in [("wall_seconds", 601), ("microsteps", 20001),
                           ("events", 200001), ("checkpoint_replays", 0),
                           ("checkpoint_replays", True)]:
            self.reject(lambda s, *x: s["budgets"].update({key: value}))

    def test_attribution_source_whitelist_and_derived_claim_require_source(self):
        self.reject(lambda s, *x: s["attribution"]["rng"].update(source_refs=[fake_pin("evidence/rogue.json")]))
        self.reject(lambda s, *x: s["attribution"]["rng"].update(kind="source_derived", source_refs=[]))
        self.reject(lambda s, *x: s["attribution"]["rng"].update(kind=[], source_refs=[]))

    def test_score_accepts_explicit_scopes_and_rounding_without_bonus(self):
        values = self.fixture()
        h = deepcopy(values[0]["scoring"][0])
        h.update(label="all-return-rational", targets="all_enemy_including_wall",
                 rounding="rational_only", amount_basis="positive_native_returns", bonus_multiplier=1.0)
        values[0]["scoring"].append(h)
        self.assertEqual(self.compose(values)["scoring_assumption"], values[0]["scoring"])
        for bonus in [1.03, True, 0, -1]:
            self.reject(lambda s, *x: s["scoring"][0].update(bonus_multiplier=bonus))


if __name__ == "__main__":
    unittest.main()
