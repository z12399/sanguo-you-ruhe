"""Pure formal import and saved native codec receipts; no VM or ignored files required."""
import ast,json,struct,unittest
from hashlib import sha256
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'src'))
from sanguo import native_card_evolve as mod
from sanguo.native_player import NativePlayerBattle
from sanguo.native_response import NativeResponseBattle
from sanguo.native_oracle import NativeOracleError
FIXTURE=R/'models/native-card-evolve-fixtures-0433-v1.json'
FIXTURE_SHA='9c52a56ef333c12d3ed0071d12ddce8a1c651ef8ff4a0b00b73663a36cc6165f'
MODULE=R/'src/sanguo/native_card_evolve.py'
SOURCE=R/'models/native-card-evolve-source-0433-v1.json'
STATIC=R/'evidence/native-card-evolve-source-0433-20261101.json'
RUN=R/'evidence/native-card-evolve-codec-0433-20261101.json'
PEER=R/'evidence/native-card-evolve-full-review-20261101.json'

def load(p):return json.loads(p.read_bytes())
def embedded(item):
 raw=item['utf8_bytes'].encode('utf-8')
 assert (len(raw),sha256(raw).hexdigest())==(item['source']['bytes'],item['source']['sha256'])
 return json.loads(raw)

class DefinitionTests(unittest.TestCase):
 def test_formal_source_pins_and_MRO(self):
  f=load(FIXTURE);p=embedded(f['original_preregistration']);b=MODULE.read_bytes()
  self.assertEqual((len(b),sha256(b).hexdigest()),(p['module']['bytes'],p['module']['sha256']));self.assertEqual(mod.SOURCE_SHA256,p['module']['sha256'])
  for row in p['freeze_before_run']:
   data=(R/row['file']).read_bytes();self.assertEqual((len(data),sha256(data).hexdigest()),(row['bytes'],row['sha256']))
  self.assertEqual(p['native_positive_exchange_records'],4);self.assertEqual(p['negative_records_expected'],20)
  self.assertTrue(issubclass(mod.NativeEvolveExchange,NativePlayerBattle));self.assertTrue(issubclass(mod.NativeEvolveExchange,NativeResponseBattle))
  self.assertEqual((mod.TYPES['request']['command'],mod.TYPES['response']['command']),(238,239));self.assertEqual(len(mod.MANIFESTS),2)
 def test_exact_source_attribution_and_integer_domains(self):
  for x in [{},{'kind':'external','source_ref':'x'},{'kind':'synthetic_offline_fixture','source_ref':''},{'kind':'synthetic_offline_fixture','source_ref':'x','ignored':1}]:
   with self.assertRaises(NativeOracleError):mod.source(x)
  for x in [True,-1,1<<64]:
   with self.assertRaises(NativeOracleError):mod.integer(x,0,(1<<64)-1,'UID')
 def test_different_UID_is_not_an_added_rejection(self):
  o=object.__new__(mod.NativeEvolveExchange);o.failure=None;o.started=False;o.logic=None;o.combat_readiness={'passed':True};o.evolve_requests={'r':{'snapshot':{'request_card_uid':1}}};o.evolve_responses={'s':{'snapshot':{'Card14':{'uid':2}}}};o.evolve_inspections=[]
  v=o.inspect_exchange('r','s',source_relation={'kind':'synthetic_offline_fixture','source_ref':'pure assertion oftwo distinct sources'})
  self.assertFalse(v['UID_values_equal']);self.assertFalse(v['native_request_response_UID_equality_guard']);self.assertIsNone(v['player_legal']);self.assertFalse(v['inventory_or_Cocos_callback_executed'])
 def test_no_native_effect_override_or_BattleCard_state_write(self):
  tree=ast.parse(MODULE.read_text('utf-8'))
  self.assertFalse([n for n in ast.walk(tree)if isinstance(n,ast.Attribute)and n.attr in {'override','reg_write','make_stub'}])
  self.assertNotIn('0x9da80c',MODULE.read_text('utf-8').lower());self.assertEqual((mod.TYPES['request']['wire_bytes'],mod.TYPES['response']['wire_bytes']),(32,84))

class SavedCodecTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.fixture=load(FIXTURE);cls.plan=embedded(cls.fixture['original_preregistration']);cls.summary=embedded(cls.fixture['original_summary']);cls.inputs=embedded(cls.fixture['original_manual_inputs'])['cases'];cls.captures=[(x,embedded(x['capture']))for x in cls.fixture['saved_cases']]
 def test_complete_two_profile_fixture_readbacks_and_body_order(self):
  self.assertEqual(self.summary['status'],'passed_bounded_original_codec_getter');self.assertIsNone(self.summary['failure']);self.assertEqual(len(self.summary['profiles']),2);self.assertEqual(len(self.captures),4)
  for item,c in self.captures:
   expected=next(x for x in self.inputs if x['id']==c['case']);v=c['first']['exchange'];req,resp=v['request'],v['response']
   self.assertEqual((req['command'],resp['command']),(238,239));self.assertEqual(resp['Card14'],expected['Card14']);self.assertEqual(resp['Card_u16_3a'],expected['Card_u16_3a']);self.assertEqual(resp['Pill_raw'],expected['Pill_raw']);self.assertEqual(resp['raw_scalar_14'],expected['raw_scalar_14']);self.assertEqual(resp['native_getMaxLevel'],expected['expected_getMaxLevel'])
   self.assertTrue(req['complete_original_roundtrip_equal']and resp['complete_original_roundtrip_equal']);self.assertEqual((req['native_bytes_consumed'],resp['native_bytes_consumed']),(32,84));self.assertFalse(v['native_request_response_UID_equality_guard']);self.assertEqual(v['UID_values_equal'],expected['expected_UID_equal'])
   request=bytes.fromhex(item['native_writer_bodies']['request']['hex_bytes']);response=bytes.fromhex(item['native_writer_bodies']['response']['hex_bytes'])
   self.assertEqual(struct.unpack('<6iQ',request),(238,*[expected['request_header'][hex(n)]for n in [12,16,20,24,28]],expected['request_card_uid']))
   self.assertEqual(struct.unpack_from('<3i',response),(239,expected['response_header']['0xc'],0))
   fields=['uid','id','attack','hp','level','exp','stars','locked','bless','lucky','inscription','rune','skin','evolve','Card_u16_3a']
   decoded=dict(zip(fields,struct.unpack_from('<Qi2f3iH6iH',response,12)))
   self.assertEqual({k:decoded[k]for k in fields[:-1]},expected['Card14']);self.assertEqual(decoded['Card_u16_3a'],expected['Card_u16_3a']);self.assertEqual(struct.unpack_from('<3i',response,72),(expected['Pill_raw']['id'],expected['Pill_raw']['count'],expected['raw_scalar_14']))
 def test_payload_tail_scope_and_no_Common_or_battle_claim(self):
  self.assertEqual((self.summary['new_battle_ends'],self.summary['new_battle_initializations'],self.summary['native_callbacks_or_inventory_updates']),(0,0,0))
  for item,c in self.captures:
   receipt=c['first']['receipt'];value=c['first']['exchange'];r=value['response'];self.assertEqual((r['Card_payload_bytes'],r['Card_object_stride']),(60,64));self.assertTrue(r['untransmitted_tail4_unchanged']);self.assertEqual(r['native_parser_tail_write_events'],0);self.assertFalse(r['tail4_exported']);self.assertIsNone(value['player_legal']);self.assertFalse(value['inventory_or_Cocos_callback_executed']);self.assertNotIn('CommonConfig.xml',receipt['loaded']);self.assertTrue(receipt['combat_dependency_readiness']['passed']);self.assertFalse(receipt['native_evolve_codec']['CommonConfig_Load_executed'])
 def test_one_complete_extracted_source_checkpoint_pair(self):
  pairs=[c for _,c in self.captures if c['checkpoint_equal']is not None];self.assertEqual(len(pairs),1);self.assertTrue(pairs[0]['checkpoint_equal']);self.assertEqual(pairs[0]['first'],pairs[0]['checkpoint_second'])
  self.assertEqual([p['checkpoint_pairs']for p in self.summary['profiles']],[1,0])
 def test_twenty_negative_records_failclosed_and_no_resume(self):
  rows=[r for p in self.summary['profiles']for r in p['negative_cases']];self.assertEqual(len(rows),20)
  for p in self.summary['profiles']:self.assertEqual([r['case']for r in p['negative_cases']],self.plan['negative_cases'])
  for row in rows:self.assertTrue(row['failed_closed']and row['no_usable_request_or_response_tokens']and row['resume_without_restore_rejected']);self.assertFalse(row['battle_logic_created'])
 def test_portable_fixture_and_frozen_artifacts_unchanged(self):
  self.assertEqual(sha256(FIXTURE.read_bytes()).hexdigest(),FIXTURE_SHA);self.assertEqual(json.loads(RUN.read_bytes()),self.summary)
  spec=load(SOURCE);self.assertEqual(spec['source_epochs']['actual_native_module'],self.plan['module']);self.assertEqual(spec['source_epochs']['manual_inputs_before_VM'],self.fixture['original_manual_inputs']['source']);self.assertEqual(spec['counts']['main_native_exchanges'],4);self.assertFalse(spec['acceptance_axes']['complete_player_legality_model'])
  self.assertEqual(sha256(STATIC.read_bytes()).hexdigest(),self.plan['source_static']['sha256']);self.assertEqual(load(PEER)['status'],'pass_no_blocker_in_declared_domain')
  for item,c in self.captures:
   for kind,n in [('request',32),('response',84)]:
    record=item['native_writer_bodies'][kind];b=bytes.fromhex(record['hex_bytes']);self.assertEqual((len(b),sha256(b).hexdigest()),(n,record['source']['sha256']));self.assertEqual(sha256(b).hexdigest(),c[kind+'_body_sha256'])
if __name__=='__main__':unittest.main(verbosity=2)
