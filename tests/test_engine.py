import unittest
from decimal import Inexact, Rounded, ROUND_CEILING, ROUND_FLOOR, localcontext

from sanguo.engine import Engine, EngineError, UnverifiedRulesError, require_verified_rules, synthetic_demo


class EngineTests(unittest.TestCase):
    def test_seeded_replay_trace_causality_and_metrics(self):
        one, two = synthetic_demo(7), synthetic_demo(7)
        self.assertEqual(one, two)
        self.assertEqual(one["status"], "completed")
        self.assertEqual(one["domain"], "synthetic")
        self.assertIsNone(one["battle_outcome"])
        self.assertEqual(one["events"][1]["parent_id"], one["events"][0]["id"])
        damage = one["events"][0]["details"]["damage"]
        self.assertEqual(one["metrics"]["synthetic-a"]["damage_dealt"], damage)
        self.assertEqual(one["metrics"]["synthetic-b"]["damage_received"], damage)
        self.assertEqual(one["metrics"]["synthetic-b"]["healing_received"], "2")

    def test_explicit_time_priority_tie_order(self):
        engine = Engine(1)
        engine.register("test", lambda runtime, event: {})
        for time, priority, tie in [(2, 0, 0), (1, 20, 0), (1, 10, 2), (1, 10, 1)]:
            engine.schedule("test", time=time, priority=priority, tie_order=tie)
        result = engine.run()
        keys = [(e["time"], e["priority"], e["tie_order"]) for e in result["events"]]
        self.assertEqual(keys, [(1, 10, 1), (1, 10, 2), (1, 20, 0), (2, 0, 0)])

    def test_ambiguous_order_and_unstarted_parent_rejected(self):
        engine = Engine(1)
        engine.register("test", lambda runtime, event: {})
        event_id = engine.schedule("test", time=1, priority=0, tie_order=0)
        with self.assertRaises(EngineError):
            engine.schedule("test", time=1, priority=0, tie_order=0)
        with self.assertRaises(EngineError):
            engine.schedule("test", time=0, priority=0, tie_order=0, parent_id=event_id)

    def test_causal_reversal_is_failed_and_retains_trace(self):
        engine = Engine(1)
        def reverse(runtime, event):
            runtime.schedule("test", time=0, priority=0, tie_order=1)
        engine.register("test", reverse)
        engine.schedule("test", time=1, priority=0, tie_order=0)
        result = engine.run()
        self.assertEqual(result["status"], "failed")
        self.assertEqual(result["events"][0]["outcome"], "failed")
        self.assertIn("EngineError", result["reason"])

    def test_loop_limit_does_not_claim_draw_or_victory(self):
        engine = Engine(1, max_events=3)
        def loop(runtime, event):
            runtime.schedule("loop", time=event.time + 1, priority=0, tie_order=0)
        engine.register("loop", loop)
        engine.schedule("loop", time=0, priority=0, tie_order=0)
        result = engine.run()
        self.assertEqual(result["status"], "incomplete")
        self.assertEqual(result["reason"], "event_limit")
        self.assertIsNone(result["battle_outcome"])
        self.assertEqual(len(result["events"]), 3)
        self.assertEqual(result["pending_events"], 1)

    def test_no_official_simulation_bypass(self):
        for label in ["official", "game", "verified"]:
            with self.assertRaises(UnverifiedRulesError):
                Engine(1, label=label)
        with self.assertRaises(UnverifiedRulesError):
            require_verified_rules({}, [])
        with self.assertRaises(UnverifiedRulesError):
            require_verified_rules({"damage": "Reported"}, ["damage"])
        with self.assertRaises(UnverifiedRulesError):
            require_verified_rules({}, ["damage"])
        require_verified_rules({"damage": "Verified"}, ["damage"])

    def test_payload_snapshot_and_invalid_metric(self):
        engine = Engine(1)
        engine.register("test", lambda runtime, event: {"seen": event.payload["amount"]})
        payload = {"amount": "3"}
        engine.schedule("test", time=1, priority=0, tie_order=0, payload=payload)
        payload["amount"] = "999"
        self.assertEqual(engine.run()["events"][0]["details"]["seen"], "3")
        with self.assertRaises(EngineError):
            engine.metric("a", "damage_dealt", "-1")
        with self.assertRaises(EngineError):
            engine.metric("a", "skill_triggers", "0.5")

    def test_metric_precision_is_independent_of_ambient_context(self):
        def accumulate():
            engine = Engine(1)
            for _ in range(3):
                engine.metric("a", "damage_dealt", "0." + "3" * 60)
            engine.metric("a", "damage_received", "1e50")
            return engine.run()["metrics"]
        expected = accumulate()
        for rounding in (ROUND_FLOOR, ROUND_CEILING):
            with self.subTest(rounding=rounding), localcontext() as ambient:
                ambient.prec = 2
                ambient.rounding = rounding
                ambient.Emin = -1
                ambient.Emax = 1
                ambient.traps[Inexact] = True
                ambient.traps[Rounded] = True
                self.assertEqual(accumulate(), expected)


if __name__ == "__main__":
    unittest.main()
