"""Portable source/namespace gates for rotation CLI; no VM construction or ELF IO."""
from copy import deepcopy
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from sanguo._guild_boss import context,io,runtime,service

GUILD='models/boss-rotation-guild1100-scenario-20261101-v1.json'
SATURDAY='models/boss-rotation-saturday1015-scenario-20261101-v1.json'


class BossRotationCLITests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='rotation-host-',dir=context.ROOT/'outputs')
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)

    def save(self,name,value):
        p=self.root/name
        runtime.save_new(p,value)
        return p

    def plan(self,scenario=GUILD):
        _,request,budget,binding=service.prepare(scenario)
        request=io.compose_file(scenario)
        requestfile=self.save('request.json',request)
        pins=binding['files']+binding['external_formal_dependencies']+[io.ref(service.BINDING)]
        plan={'kind':'root_BossRotation_native_plan_v1','single_worker':True,
              'request':io.ref(requestfile),'source_pins':pins,'budgets':budget,
              'maximum_native_ends':2,'library':{'path':'HOST_ONLY_DO_NOT_OPEN',
                  'bytes':runtime.LIBRARY_BYTES,'sha256':runtime.LIBRARY_SHA}}
        return self.save('plan.json',plan),plan,request

    def test_both_exact_sources_and_three_card_override(self):
        for source,primary,count in [(GUILD,585,1),(SATURDAY,592,3)]:
            with self.subTest(source=source):
                scenario,request,_,_=service.prepare(source,['card47','card260','card192'])
                self.assertEqual(len(request['native_replay_json']['playerinfodown']['card']),3)
                self.assertEqual(scenario['excluded_fields']['card_u16_0x3a']['down'],[0]*3)
                self.assertEqual(len(request['native_replay_json']['playerinfoup']['card']),count)
                self.assertEqual(request['boss_initialization']['expected_card_id'],primary)
                self.assertEqual(len(request['source_refs']),27)

    def test_full_rotation_plan_is_pure_and_recomposition_is_exact(self):
        path,plan,request=self.plan()
        with patch.object(runtime,'verify_library_after_authorization',side_effect=AssertionError('ELF forbidden'))as elf:
            # JSON uses read_bytes; the absent library must never be opened/stat-ed.
            actual_plan,actual_request=runtime.load_plan(path)
            elf.assert_not_called()
        self.assertEqual(actual_plan,plan)
        self.assertEqual(actual_request,request)
        bad=deepcopy(request);bad['native_replay_json']['playerinfoup']['card'][0]['hp']+=1
        with self.assertRaisesRegex(ValueError,'composed_request_changed'):
            runtime.validated_request(bad)

    def test_namespace_and_complete_binding_cannot_be_bypassed(self):
        _,plan,_=self.plan()
        wrong=deepcopy(plan);wrong['kind']='root_Guild1101_native_plan_v1'
        with self.assertRaisesRegex(ValueError,'rotation_namespace_consistency'):
            runtime.load_plan(self.save('wrong-namespace.json',wrong))
        missing=deepcopy(plan);missing['source_pins']=missing['source_pins'][1:]
        with self.assertRaisesRegex(ValueError,'complete_rotation_source_gate'):
            runtime.load_plan(self.save('missing-binding-member.json',missing))

    def test_authorization_namespace_is_bound_without_any_ELF_read(self):
        path,plan,_=self.plan(SATURDAY)
        auth={'kind':'root_authorized_BossRotation_native_v1','allowed':True,
              'plan':io.ref(path),'request':plan['request'],'source_pins':plan['source_pins'],
              'budgets':plan['budgets'],'maximum_native_ends':2,
              'conditional_assumptions_accepted':True}
        permit=runtime.authorize(path,self.save('auth.json',auth))
        runtime.require_permit(permit,permit['request'])
        auth['kind']='root_authorized_Guild1101_native_v1'
        with self.assertRaisesRegex(ValueError,'root_exact_native_authorization_required'):
            runtime.authorize(path,self.save('wrong-auth.json',auth))

    def test_old_primary_hp_flag_is_not_silently_enabled_for_rotations(self):
        with self.assertRaisesRegex(ValueError,'primary_HP_v1_conditional_Auto_only'):
            service.check(GUILD,experimental_primary_hp=True)

    def test_run_builds_new_plan_and_authorization_before_native_dispatch(self):
        calls=[]
        def dispatch(plan,auth,out):
            permit=runtime.authorize(plan,auth)
            calls.append(permit['request']['config_id'])
        out=self.root/'explicit-command'
        with patch('sanguo._guild_boss.runner.run_authorized',side_effect=dispatch),\
             patch('sanguo._guild_boss.report.publish',return_value={'host_only':True}):
            self.assertEqual(service.execute(GUILD,str(out),library='HOST_ONLY_DO_NOT_OPEN'),{'host_only':True})
        self.assertEqual(calls,[1100])
        self.assertEqual(io.read(out/'plan.json')['kind'],'root_BossRotation_native_plan_v1')
        self.assertFalse((out/'native').exists())


if __name__=='__main__':unittest.main()
