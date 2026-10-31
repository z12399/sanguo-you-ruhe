from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import unittest

from sanguo.native_oracle import NativeOracleError
from sanguo.native_rog_state_v2 import NativeRogStateV2,validate_rog_fixture
from test_native_rog_state import fixture


ROOT=Path(__file__).resolve().parents[1]
SOURCE={'kind':'synthetic_offline_fixture','description':'Explicit zero-slot Rog state fixture; not an account or server response'}


class RogZeroSlotBoundaryTests(unittest.TestCase):
    def test_raw_slots_keep0_but_negative_and_large_id_have_no_sentinel_fallback(self):
        value=fixture();value['decks'][2]['card_ids']=[58,0,220,0,58,220,58,0]
        value['decks'][2]['strategy_id']=0
        self.assertEqual(validate_rog_fixture(value),value)
        for field,bad in [('card',-1),('card',1<<31),('card',(1<<32)+58),('strategy',-1),('strategy',1<<31)]:
            row=deepcopy(value)
            if field=='card':row['decks'][2]['card_ids'][1]=bad
            else:row['decks'][2]['strategy_id']=bad
            with self.subTest(field=field,bad=bad),self.assertRaises(NativeOracleError):validate_rog_fixture(row)


@unittest.skipUnless(os.environ.get('SANGUO_NATIVE_LIBRARY') and importlib.util.find_spec('unicorn')
                     and importlib.util.find_spec('elftools'),'Frozen ELF and native dependencies required')
class NativeRogZeroSlotTests(unittest.TestCase):
    def test_original_wire_getter_preserves_raw8_slots_and_compacts_only_for_battle(self):
        output=Path(os.environ['SANGUO_ROG_ZERO_CAPTURE']) if os.environ.get('SANGUO_ROG_ZERO_CAPTURE') else None
        if output:output.mkdir(parents=True,exist_ok=False)
        for profile,manifest in [('packaged','evidence/client-resources/game-google-0.43.3/manifest.json'),
                                 ('cache_candidate','evidence/client-resources/runtime-cache-google-20261031/manifest.json')]:
            b=NativeRogStateV2(os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=ROOT/manifest)
            b.load_combat_config();cards=[]
            for identifier in [220,58]:
                value={'uid':0,'id':identifier,'attack':123.5,'hp':456.75,'level':50,'exp':456,'stars':3,
                       'locked':0,'bless':2,'lucky':3,'evolve':2,'inscription':0,'rune':0,'skin':0}
                cards.append(b.create_player_card(value,input_source={'kind':'synthetic','description':'Explicit synthetic UID0 full Card'}))
            point=b.checkpoint();results=[]
            cases=[[58,220,58,220,58,220,58,0],[0,58,0,220,0,58,0,220],[0]*8,[]]
            for raw in cases:
                b.restore(point);payload=fixture(cards);payload['decks'][2].update(card_ids=raw,strategy_id=0,strategy_start_turn=0)
                body=b.create_rog_fixture('rog_get',payload,header_field_c=37,result_code=0,input_source=SOURCE)
                parsed=b.parse_rog_body('rog_get',body,input_source=SOURCE)
                self.assertEqual(parsed['state']['decks'][2]['card_ids'],raw)
                self.assertEqual(parsed['state']['decks'][2]['strategy_id'],0)
                self.assertTrue(parsed['complete_roundtrip_equal'])
                current=b.resolve_current_deck(parsed['id']);active=[v for v in raw if v>0]
                self.assertEqual(current['raw_slot_ids'],raw)
                self.assertEqual(current['active_card_ids'],active)
                self.assertEqual([v['0x8'] for v in current['cards']],active)
                self.assertEqual(current['empty_slot_indices'],[i for i,v in enumerate(raw) if v==0])
                self.assertEqual(current['strategy'],{'uid':0,'id':0,'level':0,'field_10':0,'field_14':0})
                self.assertFalse(current['strategy_enabled']);self.assertTrue(current['source_unchanged'])
                cp=b.checkpoint();first=b.resolve_current_deck(parsed['id']);b.restore(cp)
                self.assertEqual(first,b.resolve_current_deck(parsed['id']))
                results.append({'raw_slot_ids':raw,'parsed':parsed,'resolved':current,
                                'query_checkpoint_replay_equal':True,'body_sha256':sha256(body).hexdigest()})
            if output:
                raw=(json.dumps({'status':'passed','profile':profile,'cases':results,'receipt':b.receipt(),
                    'source_sha256':sha256((ROOT/'src/sanguo/native_rog_state_v2.py').read_bytes()).hexdigest(),
                    'test_sha256':sha256(Path(__file__).read_bytes()).hexdigest()},ensure_ascii=False,indent=2)+'\n').encode('utf8')
                with (output/(profile+'-zero-slots.json.gz')).open('xb') as stream:stream.write(gzip.compress(raw,mtime=0))


if __name__=='__main__':unittest.main()
