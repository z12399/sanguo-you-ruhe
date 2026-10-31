"""Portable pure FirstBattle boundaries; no native execution or ignored fixture reads."""
import ast
from hashlib import sha256
import importlib
import json
from pathlib import Path
from types import SimpleNamespace
import subprocess,sys,unittest
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
if '--child-no-ignored' in sys.argv:
 blocked=[]
 def guard(event,args):
  if event=='import' and args[0].split('.')[0] in {'unicorn','elftools'}:
   raise AssertionError('Optional VM dependencies must not be imported')
  if event in {'subprocess.Popen','os.system','socket.connect','socket.bind','ctypes.dlopen'}:
   raise AssertionError('Pure child must not create processes, network or native runtime')
  if event=='open' and args and isinstance(args[0],(str,bytes)):
   name=args[0].decode() if isinstance(args[0],bytes) else args[0]
   path=Path(name).resolve()
   if ROOT/'outputs' in path.parents:blocked.append(str(path));raise AssertionError('ignored read forbidden')
   if path.suffix.lower()=='.so':raise AssertionError('Native ELF must not be read')
 sys.addaudithook(guard)
 import sanguo.native_oracle as oracle
 with patch.object(oracle.NativeOracle,'__init__',side_effect=AssertionError('No VM construction')):
  m=importlib.import_module('sanguo.native_firstbattle')
  assert m.SOURCE_SHA256=='abe4e5282e06d5d87414432fae39ce78a16d1abf7b9ec9d0b3979e22b1636da8'
  assert m.XML_SHA256=='aebe7269f3c7a11d365a7711a67da5cfdf98276a5ccf8c99f6741cf57df7d39b'
  assert len(m.MANIFESTS)==2
 assert blocked==[]
 assert not any(name.split('.')[0] in {'unicorn','elftools'} for name in sys.modules)
 print(json.dumps({'formal_import':True,'ignored_reads':0,'VM_constructors':0}));sys.exit(0)
import sanguo.native_firstbattle as module

def fake():
 x=object.__new__(module.NativeFirstBattle)
 x.failure=None;x.started=False;x.logic=None;x.active_replay=None;x.combat_readiness={'passed':True}
 x.firstbattle_tokens={'owned':{}};x.firstbattle_active=None
 x.calls=[]
 def forbid(*a,**k):x.calls.append(a);raise AssertionError('Native call forbidden in puretest')
 x._call=forbid
 return x
class FormalPromotionTests(unittest.TestCase):
 def test_import_without_ignored_or_VM(self):
  completed=subprocess.run([sys.executable,str(Path(__file__).resolve()),'--child-no-ignored'],capture_output=True,text=True,encoding='utf-8',timeout=20)
  self.assertEqual(completed.returncode,0,completed.stderr)
  self.assertEqual(json.loads(completed.stdout),{'formal_import':True,'ignored_reads':0,'VM_constructors':0})
 def test_source_tamper_rejected_before_native(self):
  x=fake();x.provider=SimpleNamespace(read=lambda *a,**k:b'<Replay tampered="1"/>')
  with self.assertRaisesRegex(module.NativeReplayError,'differs from audited XML'):x.load_configured_firstbattle()
  self.assertEqual(x.calls,[]);self.assertIsNotNone(x.failure);self.assertFalse(x.started)
 def test_bad_manifest_rejected_with_parent_constructor_stubbed(self):
  def parent(self,*a,**k):self.provider=SimpleNamespace(manifest_sha256='0'*64)
  with patch.object(module.NativeWireReplayBattle,'__init__',new=parent):
   with self.assertRaisesRegex(module.NativeReplayError,'audited manifest'):module.NativeFirstBattle('not-an-ELF','not-a-repository')
 def test_conditional_policies_fail_before_native(self):
  for route,maxturn,policy in [('actual_FirstBattle_UI_route',80,'preserve_original_empty_list_native_default'),('conditional_ordinary_false_stats',True,'preserve_original_empty_list_native_default'),('conditional_ordinary_false_stats',80,'force_auto')]:
   x=fake()
   with self.assertRaises(module.NativeReplayError):x.initialize_configured_firstbattle('owned',route=route,max_native_turns=maxturn,command_policy=policy)
   self.assertEqual(x.calls,[]);self.assertIsNotNone(x.failure)
  x=fake()
  with self.assertRaises(module.NativeReplayError):x.initialize_configured_firstbattle('foreign',route='conditional_ordinary_false_stats',max_native_turns=80,command_policy='preserve_original_empty_list_native_default')
  self.assertEqual(x.calls,[])
 def test_scope_and_no_runtime_writes(self):
  spec=json.loads((ROOT/'models/native-firstbattle-source-0433-v1.json').read_bytes())
  self.assertFalse(spec['scope']['legacy972_execution_ready_changed']);self.assertFalse(spec['scope']['actual_Login_UI_policy_verified'])
  self.assertEqual(spec['counts']['native_battle_steps'],0);self.assertEqual(spec['counts']['native_battle_ends'],0)
  tree=ast.parse((ROOT/'src/sanguo/native_firstbattle.py').read_text('utf-8'))
  self.assertFalse([n.attr for n in ast.walk(tree) if isinstance(n,ast.Attribute) and n.attr in {'mem_write','reg_write','write32','write64','parse_replay_json','build_wire_body'}])
if __name__=='__main__':unittest.main(verbosity=2)
