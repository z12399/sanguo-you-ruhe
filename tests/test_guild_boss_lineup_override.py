"""Host-only lineup regressions; imports normal package modules, never native."""
from copy import deepcopy
from contextlib import redirect_stdout
import io as streamio
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from sanguo import guild_boss
from sanguo._guild_boss import service,io,runtime
from sanguo._guild_boss.context import ROOT
from sanguo._guild_boss.scenario import canonical

BASE='models/guild-boss1101-scenario-example-v1.json'
V2='models/guild-boss1101-scenario-v2-control.json'
SIX=['card1','card2','card3','card5','card7','card245']
SEVEN=['card41','card44','card106','card119','card120','card123','card146']

class GuildLineupOverrideTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        target=ROOT/'outputs/guild-cli-lineup-usability-candidate-20261101/host-cases001'
        target.mkdir(parents=True,exist_ok=True)
        cls.directory=Path(tempfile.mkdtemp(prefix='isolated-',dir=target)).resolve()
        assert cls.directory.is_relative_to(target.resolve())
        cls.next_file=0
        cls.roster,cls.index,cls.costs,cls.refs=io.load_sources()
        cls.inventory={r['instance']:r for r in cls.roster['cards']}
    def save(self,value,label):
        type(self).next_file+=1
        p=self.directory/(str(self.next_file).zfill(3)+'-'+label+'.json')
        with p.open('x',encoding='utf-8',newline='\n')as f:
            json.dump(value,f,ensure_ascii=False,indent=2,allow_nan=False);f.write('\n')
        return p
    def rejected(self,scenario,lineup,code):
        p=self.save(scenario,'rejected')
        with self.assertRaises(ValueError)as e:service.prepare(str(p),lineup)
        self.assertEqual(str(e.exception),code)
    def assert_cards(self,request,aliases):
        self.assertEqual(request['native_replay_json']['playerinfodown']['card'],
                         [self.inventory[a]['observed_current_Card14']for a in aliases])
        self.assertTrue(all(len(c)==14 for c in request['native_replay_json']['playerinfodown']['card']))
    def test_01_three_card_normal_CLI_check(self):
        output=streamio.StringIO()
        with redirect_stdout(output):guild_boss.main(['check','--scenario',BASE,'--lineup','card1','card2','card3'])
        answer=json.loads(output.getvalue())
        self.assertEqual(answer['owned_aliases'],['card1','card2','card3'])
        self.assertEqual(answer['status'],'checked_sources_and_composition_only')
        self.assertEqual((answer['VM'],answer['ELF_reads']),(0,0))
    def test_02_six_actual_instances_exact_cost166(self):
        scenario,request,budget,binding=service.prepare(BASE,SIX)
        self.assertEqual(request['cost'],166)
        self.assertEqual(len(set(c['id']for c in request['native_replay_json']['playerinfodown']['card'])),6)
        self.assertEqual(scenario['constraints']['max_lineup_size'],6)
        self.assertEqual(scenario['excluded_fields']['card_u16_0x3a']['down'],[0]*6)
        self.assert_cards(request,SIX)
    def test_03_effective_derivation_preserves_other_environment(self):
        before=io.read(V2);pin=io.ref(V2);aliases=['card47','card260','card1']
        scenario,request,_,_=service.prepare(V2,aliases)
        expected=deepcopy(before);expected['lineup']=aliases
        expected['excluded_fields']['card_u16_0x3a']['down']=[0]*3
        expected['attribution']['constraints']=scenario['attribution']['constraints']
        self.assertEqual(scenario,expected);self.assertEqual(io.ref(V2),pin)
        note=scenario['attribution']['constraints']['note'];marker='\nCLI --lineup normalization: '
        derivation=json.loads(note.rsplit(marker,1)[1])
        self.assertEqual((derivation['declared_original_length'],derivation['derived_length']),(2,3))
        self.assertEqual(derivation['selected_owned_aliases'],aliases)
        self.assertIn(self.refs['roster'],scenario['attribution']['constraints']['source_refs'])
        self.assertIn('not a live/server zero inference',derivation['basis'])
        self.assert_cards(request,aliases)
    def test_04_original_nonzero_or_noninteger_constraint_rejected(self):
        for value in [1,-1,False,True,0.0,None,'0']:
            with self.subTest(value=repr(value)):
                scenario=io.read(BASE);scenario['excluded_fields']['card_u16_0x3a']['down']=[value,0]
                self.rejected(scenario,['card1','card2','card3'],'explicit_all_zero3a_vector:down')
    def test_05_empty_missing_or_wrong_old_vector_not_allzero_policy(self):
        for value in [[],[0],[0,0,0],None,0,{'zero':0}]:
            with self.subTest(value=repr(value)):
                scenario=io.read(BASE);scenario['excluded_fields']['card_u16_0x3a']['down']=value
                self.rejected(scenario,['card1','card2','card3'],'explicit_all_zero3a_vector:down')
    def test_06_selected_source3a_unknown_or_noninteger_not_zero_filled(self):
        for value in [1,False,0.0,None]:
            with self.subTest(value=repr(value)):
                roster=deepcopy(self.roster);roster['cards'][0]['current_unnamed_u16_at_0x3a']['value']=value
                with patch.object(io,'load_sources',return_value=(roster,self.index,self.costs,self.refs)):
                    self.rejected(io.read(BASE),['card1','card2','card3'],'nonzero_owned3a_not_representable:card1')
    def test_07_unknown_duplicate_or_invalid_alias_rejected(self):
        cases=[(['card1','missing-card'],'owned_instance_lineup_required'),
               (['card1','card1'],'same_owned_instance_cannot_be_duplicated'),
               (['card1',False],'owned_instance_lineup_required'),([], 'explicit_nonempty_alias_lineup')]
        for aliases,code in cases:
            with self.subTest(aliases=aliases):self.rejected(io.read(BASE),aliases,code)
    def test_08_actual_cost_over166_and_separate_size_bound_rejected(self):
        more=SIX+['card4'];scenario=io.read(BASE);scenario['constraints']['max_lineup_size']=7
        self.assertGreater(sum(self.costs[a]['cost']for a in more),166)
        self.rejected(scenario,more,'declared_cost_cap_exceeded')
        self.rejected(io.read(BASE),SEVEN,'declared_lineup_size_exceeded')
        conditional=io.read(BASE);conditional['constraints']['max_lineup_size']=7
        scenario,request,_,_=service.prepare(str(self.save(conditional,'explicit-size7')),SEVEN)
        self.assertEqual(request['cost'],166);self.assertEqual(len(request['owned_instance_order']),7)
        self.assert_cards(request,SEVEN)
    def test_09_enemy_nonzero_or_extra_fields_not_silently_repaired(self):
        for value in [1,False,0.0,None]:
            with self.subTest(value=repr(value)):
                scenario=io.read(BASE);scenario['excluded_fields']['card_u16_0x3a']['up'][0]=value
                self.rejected(scenario,['card1','card2','card3'],'explicit_all_zero3a_vector:up')
        scenario=io.read(BASE);scenario['unapproved_source_override']={}
        self.rejected(scenario,['card1','card2','card3'],'exact_keys_required:scenario')
    def test_10_no_override_and_recorded_keep_existing_boundaries(self):
        scenario,request,_,_=service.prepare(BASE)
        self.assertEqual(scenario,io.read(BASE));self.assert_cards(request,['card1','card2'])
        with self.assertRaises(ValueError)as e:
            service.prepare('models/guild-boss1101-recorded-scenario-v1.json',['card1','card2','card3'])
        self.assertEqual(str(e.exception),'recorded_namespace_does_not_accept_owned_alias_override')
    def test_11_unknown_Card14_is_not_zero_filled(self):
        for missing in [False,True]:
            roster=deepcopy(self.roster)
            if missing:del roster['cards'][0]['observed_current_Card14']['attack']
            else:roster['cards'][0]['observed_current_Card14']['attack']=None
            with self.subTest(missing=missing),patch.object(io,'load_sources',return_value=(roster,self.index,self.costs,self.refs)):
                with self.assertRaises(ValueError)as e:service.prepare(BASE,['card1','card2','card3'])
                self.assertIn(str(e.exception),['exact_keys_required:card1','finite_card_stat:card1.attack'])
    def test_12_runtime_true_recomposition_schema1_and2_no_authorization(self):
        for base,aliases in [(BASE,['card1','card2','card3']),(V2,SIX)]:
            with self.subTest(base=base):
                scenario,prepared,budget,binding=service.prepare(base,aliases)
                effective=self.save(scenario,'effective-scenario');request=io.compose_file(str(effective))
                core=deepcopy(request);core.pop('scenario_file')
                self.assertEqual(canonical(core),canonical(prepared))
                saved_request=self.save(request,'request')
                pins=binding['files']+binding['external_formal_dependencies']+[io.ref(effective),io.ref(base)]
                plan={'kind':'root_Guild1101_native_plan_v1','single_worker':True,
                    'status':'host_only_unauthed_recomposition_fixture','request':io.ref(saved_request),
                    'source_pins':pins,'budgets':budget,'maximum_native_ends':2,
                    'library':{'path':'NO_ELF_OPEN_HOST_ONLY','bytes':runtime.LIBRARY_BYTES,'sha256':runtime.LIBRARY_SHA}}
                planfile=self.save(plan,'UNAUTHORIZED-host-only-plan')
                loaded,actual=runtime.load_plan(str(planfile))
                self.assertEqual(canonical(actual),canonical(request))
                self.assertEqual(actual['excluded_fields']['card_u16_0x3a']['down'],[0]*len(aliases))
                self.assert_cards(actual,aliases)
                bad=deepcopy(request);bad['native_replay_json']['playerinfodown']['card'][0]['hp']+=1
                with self.assertRaises(ValueError)as e:runtime.validated_request(bad)
                self.assertEqual(str(e.exception),'composed_request_changed_from_exact_actual_owned_sources')

if __name__=='__main__':unittest.main()
