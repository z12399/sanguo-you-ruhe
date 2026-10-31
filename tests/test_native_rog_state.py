from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import unittest

from sanguo.native_oracle import NativeOracleError
from sanguo.native_rog_state import NativeRogState, STATE_MESSAGES, validate_rog_fixture


ROOT=Path(__file__).resolve().parents[1]
SOURCE={"kind":"synthetic_offline_fixture","description":"Complete artificial Rog mode response; no account source"}
CARD_SOURCE={"kind":"synthetic","description":"Anonymous artificial Card JSON for original Rog pool"}


def fixture(cards=()):
    decks=[{"name":"synthetic deck "+str(i),"field_18":i,"card_ids":[],
            "strategy_id":0,"strategy_start_turn":2+i} for i in range(6)]
    decks[2]["card_ids"]=[58,220]
    decks[2]["strategy_id"]=1
    return {"fields":{"0x0":11,"0x4":22,"0x8":49,"0xc":99,"0x20":2,"0x24":3,
                      "0x28":0,"0x2c":1,"0x30":1,"0x44":0},
            "dates":{"0x10":[2026,10,31,12,13,14,5,303],"0x34":[2026,11,1,1,2,3,6,304]},
            "cards":list(cards),"vector_60":[1,2,3],"vector_78":[2000,2201],"decks":decks,
            "current_deck_index":2}


class RogStateBoundaryTests(unittest.TestCase):
    def test_all_fields_dates_and_six_decks_are_required(self):
        row=fixture()
        self.assertEqual(validate_rog_fixture(row),row)
        for key in row:
            value=deepcopy(row);del value[key]
            with self.subTest(key=key),self.assertRaises(NativeOracleError):validate_rog_fixture(value)
        for date in ([2026,10,31,0,0,0], [2026,10,31,0,0,0,0,32768]):
            value=deepcopy(row);value["dates"]["0x10"]=date
            with self.assertRaises(NativeOracleError):validate_rog_fixture(value)
        value=deepcopy(row);value["decks"].pop()
        with self.assertRaises(NativeOracleError):validate_rog_fixture(value)

    def test_no_server_transition_or_unknown_index_default(self):
        for index in (-1,6,True,0.0):
            row=fixture();row["current_deck_index"]=index
            with self.subTest(index=index),self.assertRaises(NativeOracleError):validate_rog_fixture(row)
        state=NativeRogState.__new__(NativeRogState)
        with self.assertRaisesRegex(NativeOracleError,"response"):
            state.advance_without_response(win=True)


@unittest.skipUnless(os.environ.get("SANGUO_NATIVE_LIBRARY") and importlib.util.find_spec("unicorn")
                     and importlib.util.find_spec("elftools"),"Frozen ELF and native dependencies required")
class NativeRogStateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sessions=[]
        for name,manifest in [("packaged","evidence/client-resources/game-google-0.43.3/manifest.json"),
                              ("cache_candidate","evidence/client-resources/runtime-cache-google-20261031/manifest.json")]:
            battle=NativeRogState(os.environ["SANGUO_NATIVE_LIBRARY"],ROOT,manifest=ROOT/manifest)
            battle.load_combat_config()
            cards=[]
            for uid,identifier in enumerate([220,58],1):
                payload={"uid":uid,"id":identifier,"attack":123.5+uid,"hp":456.75+uid,"level":70,
                         "exp":456+uid,"stars":3,"locked":uid,"bless":2,"lucky":3,"evolve":2,
                         "inscription":2000 if identifier==220 else 0,"rune":6708 if identifier==220 else 0,"skin":0}
                cards.append(battle.create_player_card(payload,input_source=CARD_SOURCE))
            cls.sessions.append((name,battle,battle.checkpoint(),fixture(cards)))
        cls.capture=Path(os.environ["SANGUO_ROG_CAPTURE"]) if os.environ.get("SANGUO_ROG_CAPTURE") else None
        if cls.capture:cls.capture.mkdir(parents=True,exist_ok=False)

    def save(self,name,data,body=None):
        if self.capture:
            raw=(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode("utf8")
            with (self.capture/(name+".json.gz")).open("xb") as f:f.write(gzip.compress(raw,mtime=0))
            if body is not None:
                with (self.capture/(name+".body.bin")).open("xb") as f:f.write(body)

    def test_six_original_response_writers_parsers_and_assignment(self):
        for profile,battle,point,payload in self.sessions:
            for kind in STATE_MESSAGES:
                with self.subTest(profile=profile,kind=kind):
                    battle.restore(point)
                    body=battle.create_rog_fixture(kind,payload,header_field_c=37,result_code=0,input_source=SOURCE)
                    expected=battle.rog_fixture_writers[-1]["native_state"]
                    parsed=battle.parse_rog_body(kind,body,input_source=SOURCE)
                    self.assertEqual(parsed["state"],expected)
                    self.assertEqual(parsed["native_consumed"],len(body))
                    self.assertTrue(parsed["complete_roundtrip_equal"])
                    self.assertEqual(parsed["state"]["dates"],payload["dates"])
                    self.assertEqual([r["0x8"] for r in parsed["state"]["cards"]],[220,58])
                    self.assertEqual(parsed["state"]["cards"][0]["0x28"],6708)
                    self.assertEqual(parsed["state"]["cards"][0]["0x30"],2)
                    cp=battle.checkpoint()
                    first=battle.accept_state(parsed["id"])
                    battle.restore(cp)
                    self.assertEqual(first,battle.accept_state(parsed["id"]))
                    current=battle.resolve_current_deck(parsed["id"])
                    self.assertEqual([r["0x8"] for r in current["cards"]],[58,220])
                    self.assertEqual(current["cards"],list(reversed(parsed["state"]["cards"])))
                    self.assertTrue(current["full64_pool_cards_equal"])
                    self.assertEqual(current["strategy"]["id"],1)
                    self.assertEqual(current["strategy_start_turn"],4)
                    self.assertTrue(current["source_unchanged"])
                    self.assertIsNone(current["wall_hp"])
                    self.assertIsNone(current["max_cost"])
                    self.save(profile+"-"+kind,{"status":"passed","parsed":parsed,"assigned":first,
                        "resolved":current,"assignment_checkpoint_replay_equal":True,"receipt":battle.receipt()},body)

    def test_response_replacement_does_not_predict_floor_lives_or_cost(self):
        for profile,battle,point,payload in self.sessions:
            battle.restore(point)
            firstbody=battle.create_rog_fixture("rog_get",payload,header_field_c=1,result_code=0,input_source=SOURCE)
            initial=battle.parse_rog_body("rog_get",firstbody,input_source=SOURCE)
            battle.accept_state(initial["id"])
            changed=deepcopy(payload);changed["fields"]["0x8"]=50;changed["fields"]["0x28"]=1
            changed["fields"]["0x44"]=1;changed["cards"].reverse();changed["dates"]["0x34"][7]=305
            nextbody=battle.create_rog_fixture("rog_reset",changed,header_field_c=2,result_code=0,input_source=SOURCE)
            later=battle.parse_rog_body("rog_reset",nextbody,input_source=SOURCE)
            result=battle.accept_state(later["id"])
            self.assertEqual(result["before"],initial["state"])
            self.assertEqual(result["after"],later["state"])
            self.assertFalse(result["host_predicted_server_transition"])
            self.save(profile+"-state-replacement",{"status":"passed","initial":initial,"replacement":result,
                        "scope":"Arbitrary explicit second response, not a claim that reset produces these values"})

    def test_truncated_tail_wrong_kind_error_and_missing_selected_card_fail_closed(self):
        for profile,battle,point,payload in self.sessions:
            battle.restore(point)
            body=battle.create_rog_fixture("rog_get",payload,header_field_c=0,result_code=0,input_source=SOURCE)
            baseline=battle.checkpoint()
            negatives=[]
            for name,kind,data in [("truncated","rog_get",body[:-1]),("tail","rog_get",body+b"x"),
                                   ("wrong_kind","rog_reset",body)]:
                battle.restore(baseline)
                with self.assertRaises(NativeOracleError) as raised:
                    battle.parse_rog_body(kind,data,input_source=SOURCE)
                self.assertIsNotNone(battle.failure)
                negatives.append({"case":name,"rejected":True,"error":str(raised.exception),"body_sha256":sha256(data).hexdigest()})
            battle.restore(point)
            bad=battle.create_rog_fixture("rog_get",payload,header_field_c=0,result_code=1,input_source=SOURCE)
            with self.assertRaisesRegex(NativeOracleError,"result code"):
                battle.parse_rog_body("rog_get",bad,input_source=SOURCE)
            negatives.append({"case":"nonzero_result","rejected":True})
            battle.restore(point)
            absent=deepcopy(payload);absent["decks"][2]["card_ids"]=[4]
            data=battle.create_rog_fixture("rog_get",absent,header_field_c=0,result_code=0,input_source=SOURCE)
            parsed=battle.parse_rog_body("rog_get",data,input_source=SOURCE)
            with self.assertRaisesRegex(NativeOracleError,"omitted"):
                battle.resolve_current_deck(parsed["id"])
            negatives.append({"case":"missing_selected_pool_card","parse_preserved":True,"operational_getter_rejected":True})
            self.save(profile+"-negatives",{"status":"passed","cases":negatives})


if __name__=="__main__":unittest.main()
