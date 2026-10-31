import unittest
from copy import deepcopy

from sanguo.battle_model import Battle, ModelError, simulate, label_number


def card(name, attack=5, hp=100, wait=0, skills=None):
    return {"name":name,"faction":"魏","attack":attack,"hp":hp,"wait":wait,"skills":skills or []}


def skill(name, trigger, effect):
    return {"id":name,"name":name,"trigger":trigger,"effect":effect}


def fixture(cards=None, player=None, enemy=None, **rules):
    return {"id":"mechanism-fixture","domain":"hypothesis","assumptions":[],
            "rules":{"round_limit":4,**rules},
            "cards":cards or {"a":card("a"),"b":card("b")},
            "sides":{"player":{"wall_hp":10000,"deck":player or ["a"]},
                     "enemy":{"wall_hp":10000,"deck":enemy or ["b"]}}}


class BattleModelTests(unittest.TestCase):
    def test_old_hand_ticks_new_draw_does_not(self):
        s=fixture({"a":card("a",wait=3),"b":card("b",attack=0,wait=9)})
        r=simulate(s)
        entry=next(e for e in r["events"] if e["type"]=="entry" and e["side"]=="player")
        self.assertEqual(entry["round"],4)
        first=next(x for x in r["states"] if x["round"]==1 and x["phase"]=="round_end")
        self.assertEqual(first["player"]["hand"][0]["remaining"],3)

    def test_no_opposite_target_hits_wall(self):
        r=simulate(fixture(round_limit=1))
        self.assertEqual(r["outcome"]["wall_hp"]["enemy"],9995)
        self.assertEqual(r["outcome"]["wall_hp"]["player"],10000)
        self.assertEqual(r["metrics"]["sides"]["enemy"]["damage"],5)

    def test_active_and_attack_interleave_per_card(self):
        cards={"a":card("a",skills=[skill("magic","active",{"op":"damage","target":"all_enemies","amount":2})]),"b":card("b",attack=0)}
        r=simulate(fixture(cards,round_limit=2))
        turn=[e for e in r["events"] if e["turn_internal"]==3]
        kinds=[e["type"] for e in turn]
        self.assertLess(kinds.index("skill"),kinds.index("damage"))

    def test_same_seed_replays_every_event(self):
        c={"a":card("a",skills=[skill("random","active",{"op":"confuse","target":"random_enemy","chance":"0.5"})]),"b":card("b")}
        s=fixture(c)
        self.assertEqual(simulate(s,seed=27),simulate(s,seed=27))

    def test_cap_and_ignore_cap_are_distinct(self):
        c={"a":card("a",attack=5000),"b":card("b",attack=0,hp=10000,skills=[skill("cap","modifier",{"op":"modifier","physical_cap":1000})])}
        s=fixture(c,round_limit=2)
        r=simulate(s); hits=[e for e in r["events"] if e["type"]=="damage" and e["side"]=="player"]
        self.assertEqual(hits[-1]["details"]["amount"],1000)
        c["a"]["skills"].append(skill("bypass","modifier",{"op":"modifier","ignore_physical_cap":True}))
        r=simulate(s);hits=[e for e in r["events"] if e["type"]=="damage" and e["side"]=="player"]
        self.assertEqual(hits[-1]["details"]["amount"],5000)

    def test_magic_alias_and_vulnerability(self):
        c={"a":card("a",attack=0,skills=[skill("m","active",{"op":"damage","target":"all_enemies","kind":"magic","amount":10})]),"b":card("b",attack=0,skills=[skill("v","modifier",{"op":"modifier","magic_vulnerability":"2"})])}
        r=simulate(fixture(c,round_limit=2))
        hit=next(e for e in r["events"] if e["type"]=="damage" and e["side"]=="player")
        self.assertEqual(hit["details"]["damage_type"],"magical")
        self.assertEqual(hit["details"]["amount"],30)

    def test_summon_capacity_and_distinct_origins(self):
        c={"a":card("a",skills=[skill("s","entry",{"op":"summon","card":"minion","count":8})]),"b":card("b",attack=0),"minion":card("minion",attack=0)}
        r=simulate(fixture(c,round_limit=1))
        board=r["states"][-1]["player"]["board"]
        self.assertEqual(len(board),5)
        self.assertEqual(len({u["id"] for u in board}),5)
        self.assertTrue(all(u["origin"]["kind"]=="summon" for u in board[1:]))

    def test_newly_summoned_card_acts_in_same_turn(self):
        c={"a":card("a",attack=0,skills=[skill("s","active",{"op":"summon","card":"minion"})]),"b":card("b",attack=0,wait=9),"minion":card("minion",attack=7)}
        r=simulate(fixture(c,round_limit=1))
        self.assertEqual(r["metrics"]["sides"]["player"]["wall_damage"],7)

    def test_hasten_can_make_drawn_card_enter_this_phase(self):
        c={"a":card("a",wait=1,skills=[skill("h","entry",{"op":"hasten","target":"slowest_ally_hand","amount":3})]),"c":card("c",wait=3),"b":card("b",attack=0,wait=9)}
        r=simulate(fixture(c,player=["a","c"],round_limit=2))
        self.assertEqual([u["name"] for u in r["states"][-1]["player"]["board"]],["a","c"])

    def test_copy_has_one_one_and_excludes_uncopyable_skill(self):
        c={"a":card("a",wait=1,skills=[skill("copy","entry",{"op":"copy_card","target":"random_enemy"})]),"b":card("b",attack=0,skills=[skill("s","active",{"op":"summon","cards":["m"],"copyable":False})]),"m":card("m",attack=0)}
        r=simulate(fixture(c,round_limit=2),seed=0)
        copies=[u for st in r["states"] for u in st["player"]["board"] if u["origin"]["kind"]=="copy"]
        self.assertTrue(copies)
        self.assertEqual(copies[0]["attack"],1)
        self.assertEqual(copies[0]["hp"],1)
        copied_id=copies[0]["id"]
        self.assertFalse(any(e["type"]=="skill" and e["actor"]==copied_id and e["details"]["skill_id"]=="s" for e in r["events"]))

    def test_revive_returns_to_hand_and_preserves_parent_identity(self):
        c={"a":card("a",attack=0,hp=2,wait=1),"rev":card("rev",attack=0,hp=100,wait=3,skills=[skill("r","entry",{"op":"revive","target":"random_ally_grave"})]),"b":card("b",attack=5)}
        r=simulate(fixture(c,player=["a","rev"],round_limit=5))
        revived=next(e for e in r["events"] if e["type"]=="revive")
        self.assertEqual(revived["details"]["destination"],"hand_or_deck")
        self.assertNotEqual(revived["target"],revived["details"]["previous_id"])
        self.assertTrue(any(u["id"]==revived["target"] for st in r["states"] for u in st["player"]["hand"]))

    def test_unlimited_devour_not_accidentally_five_times_capped(self):
        c={"a":card("a",attack=1,hp=2,wait=1,skills=[skill("d","entry",{"op":"devour","target":"random_enemy","ratio":"0.8"})]),"b":card("b",attack=0,hp=1000)}
        r=simulate(fixture(c,round_limit=2))
        event=next(e for e in r["events"] if e["type"]=="devour")
        self.assertEqual(event["details"]["hp_after"],802)

    def test_percent_damage_uses_target_max_hp_or_tiangang_basis(self):
        c={"a":card("a",attack=0,skills=[skill("percent","active",{"op":"damage","target":"all_enemies","kind":"true","percent_coefficient":"0.2"})]),"b":card("b",attack=0,hp=1000000000,skills=[skill("body","modifier",{"op":"modifier","percent_damage_cap_base":7000})])}
        r=simulate(fixture(c,round_limit=2))
        hit=next(e for e in r["events"] if e["type"]=="damage" and e["side"]=="player")
        self.assertEqual(hit["details"]["amount"],1400)

    def test_status_resolution_changes_execute_and_devour_immunity(self):
        c={"a":card("a",attack=0,hp=500,wait=1,skills=[skill("eat","entry",{"op":"devour","target":"random_enemy","ratio":"0.8"})]),"b":card("b",attack=0,hp=10,skills=[skill("aura","entry",{"op":"status","kind":"haoqi","target":"self","duration":None})])}
        s=fixture(c,round_limit=2)
        s["semantic_resolutions"]={"status.haoqi":{"mode":"implemented","assumption_id":"packaged-status","effect":{"op":"modifier","status_immunities":["devour"]}}}
        r=simulate(s)
        self.assertTrue(any(e["type"]=="effect_immune" for e in r["events"]))
        s["semantic_resolutions"]["status.haoqi"]={"mode":"inactive_ablation","assumption_id":"ablation"}
        r=simulate(s)
        self.assertTrue(any(e["type"]=="devour" for e in r["events"]))

    def test_constructor_immunity_precedes_any_entry_skill(self):
        c={"a":card("a",skills=[skill("eat","entry",{"op":"devour","target":"random_ally","ratio":"1"})]),"protected":card("protected"),"b":card("b",attack=0,wait=9)}
        c["protected"]["initial_statuses"]=["haoqi"]
        s=fixture(c,player=["a","protected"],initial_hand_count=2,round_limit=1)
        s["semantic_resolutions"]={"status.haoqi":{"mode":"implemented","assumption_id":"native-constructor","effect":{"op":"modifier","status_immunities":["devour"]}}}
        r=simulate(s)
        self.assertEqual(len(r["states"][-1]["player"]["board"]),2)
        self.assertTrue(any(e["type"]=="effect_immune" for e in r["events"]))

    def test_aura_removed_on_death(self):
        c={"a":card("a",hp=10,attack=0,skills=[skill("aura","aura",{"op":"aura","hp":50})]),"x":card("x",attack=0,hp=100),"b":card("b",attack=100)}
        r=simulate(fixture(c,player=["a","x"],round_limit=2))
        changes=[e for e in r["events"] if e["type"]=="aura_change"]
        self.assertTrue(changes)
        self.assertEqual(r["status"],"completed")

    def test_unknown_semantics_cannot_silently_run(self):
        s=fixture();s["unresolved_semantics"]=[{"id":"status.unknown"}]
        with self.assertRaisesRegex(ModelError,"explicit resolution"):simulate(s)
        s["semantic_resolutions"]={"status.unknown":{"mode":"inactive_ablation","assumption_id":"explicit-experiment"}}
        r=simulate(s)
        self.assertIn("explicit-experiment",r["assumption_ids"])

    def test_unrecognised_op_is_rejected(self):
        s=fixture();s["cards"]["a"]["skills"]=[skill("missing","active",{"op":"guess"})]
        with self.assertRaises(ModelError):simulate(s)

    def test_domain_cannot_be_promoted_by_input_flag(self):
        s=fixture();s["domain"]="verified"
        with self.assertRaises(ModelError):simulate(s)

    def test_strategy_does_not_require_an_allied_card(self):
        s=fixture({"a":card("a",wait=9),"b":card("b",wait=0,attack=0)},round_limit=2)
        s["sides"]["player"]["strategy"]={"id":"lightning","first_round":2,"cooldown":3,"effect":{"op":"damage","target":"all_enemies","kind":"magic","amount":17}}
        r=simulate(s)
        hit=next(e for e in r["events"] if e["type"]=="damage")
        self.assertEqual(hit["actor"],"strategy:player")
        self.assertEqual(hit["details"]["amount"],17)

    def test_event_limit_is_incomplete_not_a_draw(self):
        r=simulate(fixture(max_events=2))
        self.assertEqual(r["status"],"incomplete")
        self.assertIsNone(r["outcome"]["winner"])

    def test_same_batch_aura_then_devour_matches_independent_arithmetic(self):
        c={"tong":card("tong",attack=1189,hp=7775,skills=[skill("eat","entry",{"op":"devour","target":"random_ally","ratio":"1.25","gain_cap_mode":"per_gain","cap_parameter":5})]),"pang":card("pang",attack=3265,hp=10585,skills=[skill("aura","aura",{"op":"aura","hp":1000})]),"b":card("b",attack=0,wait=9)}
        r=simulate(fixture(c,player=["tong","pang"],round_limit=1,initial_hand_count=2))
        event=next(e for e in r["events"] if e["type"]=="devour")
        self.assertEqual(event["details"]["attack_after"],5270)
        unit=r["states"][-1]["player"]["board"][0]
        self.assertEqual(unit["hp"],22256)

    def test_skill_cooldown_skips_one_owner_action(self):
        c={"a":card("a",attack=0,skills=[skill("pojun","active",{"op":"damage","target":"all_enemies","kind":"true","amount":1,"cooldown":1})]),"b":card("b",attack=0,hp=1000)}
        r=simulate(fixture(c,round_limit=4))
        rounds=[e["round"] for e in r["events"] if e["type"]=="skill" and e["details"].get("skill_id")=="pojun"]
        self.assertEqual(rounds,[1,3])
        r=simulate(fixture(c,round_limit=7,turn_structure="alternating"))
        rounds=[e["round"] for e in r["events"] if e["type"]=="skill" and e["details"].get("skill_id")=="pojun"]
        self.assertEqual(rounds,[1,5])

    def test_ordinary_heal_cannot_rescue_lethal_target(self):
        c={"a":card("a",attack=10),"b":card("b",attack=0,hp=5,skills=[skill("heal","on_hit",{"op":"heal","target":"self","amount":10})])}
        r=simulate(fixture(c,round_limit=2))
        self.assertEqual(r["states"][-1]["enemy"]["board"],[])
        self.assertEqual(r["metrics"]["sides"]["player"]["kills"],1)

    def test_fake_die_blocks_devour_gain(self):
        c={"a":card("a",attack=0,hp=100,wait=1,skills=[skill("eat","entry",{"op":"devour","target":"random_enemy","ratio":"1"})]),"b":card("b",attack=0,hp=500,skills=[skill("fake","modifier",{"op":"prevent_death","heal":200})])}
        r=simulate(fixture(c,round_limit=2))
        self.assertTrue(any(e["type"]=="devour_blocked" for e in r["events"]))
        self.assertEqual(r["states"][-1]["player"]["board"][0]["max_hp"],100)
        self.assertEqual(r["metrics"]["sides"]["player"]["kills"],0)

    def test_attack_after_heal_fires_once_on_wall_and_once_with_splash(self):
        heal=skill("heal","after_attack",{"op":"heal","target":"self","amount":10})
        c={"a":card("a",attack=1,skills=[heal,skill("splash","modifier",{"op":"splash","radius":1})]),"b":card("b",attack=0)}
        r=simulate(fixture(c,round_limit=2))
        events=[e for e in r["events"] if e["type"]=="skill" and e["details"].get("skill_id")=="heal"]
        self.assertEqual(len(events),2)
        self.assertEqual([e["round"] for e in events],[1,2])

    def test_ui_projection_does_not_change_internal_integer_hp(self):
        self.assertEqual(label_number(1000001000),1000001024)
        c={"a":card("a",attack=0,hp=1000001000),"b":card("b",attack=0)}
        unit=simulate(fixture(c,round_limit=1))["states"][-1]["player"]["board"][0]
        self.assertEqual(unit["hp"],1000001000)
        self.assertEqual(unit["display_hp"],1000001024)

    def test_linear_chain_uses_one_longest_contiguous_direction(self):
        c={"a":card("a",attack=0),"b":card("b",attack=0,hp=100000)}
        battle=Battle(fixture(c),0,True)
        source=battle.decks["player"][0];battle._enter(source);battle.drain()
        for _ in range(5):battle._enter(battle._new("b","enemy",{"kind":"fixture"}))
        battle.drain()
        battle.effect(source,{"op":"chain_damage","target":"random_enemy","kind":"true","amount":500,"chain_mode":"linear_increment","chain_increment":"3","chain_targets":"longer_contiguous_side"})
        battle.drain()
        hits=[e for e in battle.events if e["type"]=="damage"]
        amounts=[e["details"]["amount"] for e in hits]
        self.assertEqual(amounts,[500+1500*i for i in range(len(hits))])
        self.assertLess(len(hits),5)

    def test_overrides_do_not_mutate_source(self):
        s=fixture();before=deepcopy(s)
        r=simulate(s,overrides={"rules":{"round_limit":1}})
        self.assertEqual(s,before)
        self.assertEqual(r["outcome"]["rounds"],1)


if __name__=="__main__":unittest.main()
