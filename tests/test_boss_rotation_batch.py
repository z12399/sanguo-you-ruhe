"""Portable pure regressions for all13 source-bound rotation targets. No VM."""
from copy import deepcopy
from hashlib import sha256
import json
import unittest
from pathlib import Path
from shutil import copyfile
from tempfile import TemporaryDirectory
from unittest.mock import patch

from sanguo._guild_boss import io, rotation, scoring, report, metrics, context
from sanguo._guild_boss.targets import TARGETS, PRIMARY_POSITIONS
from sanguo._guild_boss.observer import Observer, empty_state
from sanguo._guild_boss.scenario import canonical, compose

BASELINES = {
    'models/boss-rotation-guild1100-scenario-20261101-v1.json': '56668b0bba42923714d192aaa21ec2d5996cec9158bcfce5b866fadbf84fdbda',
    'models/boss-rotation-saturday1015-scenario-20261101-v1.json': '97403fe969e9a157621cc907d034353e637ef5f83e23be52557504269144ddef',
    'models/guild-boss1101-scenario-v2-control.json': 'efae541ce3b99a66ce9a4faeb1bde03863d25c9c9adaad20648be95e89f70145',
}
NEW_IDS = (1000,1001,1002,1003,1004,1005,1010,1011,1012,1013,1014)


def fixture(identifier):
    s = io.read(f'models/boss-rotation-special{identifier}-scenario-20261102-v2.json')
    return s, *io.load_sources(s)


class HostObserver(Observer):
    """Only memory/emit boundaries replaced; production bind_originals is exercised."""
    def identity_for(self, pointer):
        name = 'host-' + str(pointer)
        self.state['registry'].setdefault(name, {'pointer':pointer})
        return name
    def card(self, pointer):
        # Deliberately not equal to the initial vector index.
        return {'instance':self.identity_for(pointer),'position':4 if pointer==5970 else -1}
    def emit(self, *args, **kwargs):
        self.events.append((args,kwargs))


class BossRotationBatchTests(unittest.TestCase):
    def test_registry_exact_scope_and_integer_domains(self):
        self.assertEqual(set(TARGETS), {('GuildBossLevelInfo',1100)} |
                         {('SpecialBossLevelInfo',x)for x in (*range(1000,1006),*range(1010,1016))})
        self.assertEqual({k for k,v in PRIMARY_POSITIONS.items()if v==1},
                         {('SpecialBossLevelInfo',1003),('SpecialBossLevelInfo',1013)})
        for resource,cid in [('GuildBossLevelInfo',1101),('GuildInstanceLevelInfo',1100),
                             ('SpecialBossLevelInfo',True),('SpecialBossLevelInfo',1000.0)]:
            with self.assertRaises(ValueError):
                from sanguo._guild_boss.targets import target_tuple
                target_tuple(resource,cid)

    def test_all_eleven_real_inputs_compile_and_preserve_full_tuple_and_cards(self):
        for identifier in NEW_IDS:
            with self.subTest(identifier=identifier):
                s,r,e,c,refs=fixture(identifier)
                before=deepcopy((s,r,e,c,refs))
                request=io.compose_request(s,r,e,c,refs)
                self.assertEqual((s,r,e,c,refs),before)
                pos=PRIMARY_POSITIONS[('SpecialBossLevelInfo',identifier)]
                self.assertEqual(request['boss_initialization']['response_fields'],s['response_fields'])
                self.assertEqual(request['native_replay_json']['playerinfoup']['card'],s['enemy_card14'])
                self.assertEqual(request['native_replay_json']['playerinfodown']['card'],
                                 [next(x for x in r['cards']if x['instance']==a)['observed_current_Card14']for a in s['lineup']])
                self.assertEqual(request['boss_initialization']['expected_card_id'],s['enemy_card14'][pos]['id'])
                self.assertEqual(request['max_native_turns'],80)
                self.assertEqual(request['cost'],123)
                self.assertTrue(scoring.rotation_request(request))
                self.assertEqual(report.rotation_metadata(request)['config_id'],identifier)
                self.assertEqual(scoring.eligibility(request)['k_range'],[0,0])

    def test_1003_1013_keep_guard68_then_primary597_and_index1(self):
        for identifier in (1003,1013):
            s,r,e,c,refs=fixture(identifier)
            request=rotation.compose_rotation(s,r,e,c,refs)
            self.assertEqual([x['id']for x in request['native_replay_json']['playerinfoup']['card']],[68,597])
            self.assertEqual(request['boss_initialization']['response_fields']['0x14'],1)
            for bad in (0,True):
                changed=deepcopy(s);changed['response_fields']['0x14']=bad
                with self.assertRaises(ValueError):rotation.compose_rotation(changed,r,e,c,refs)
            changed=deepcopy(s);changed['enemy_card14'].reverse()
            with self.assertRaises(ValueError):rotation.compose_rotation(changed,r,e,c,refs)

    def test_source_primary_metadata_must_match_registry(self):
        s,r,e,c,refs=fixture(1003)
        for value in (0,True,'1.0',None):
            bad=deepcopy(e)
            next(x for x in bad['targets']if x['namespace']==s['resource']and x['config_id']==1003)['bossPos_initial_up_vector_index']=value
            with self.assertRaises(ValueError):rotation.compose_rotation(s,r,bad,c,refs)

    def test_1010_primary583_is_not_display_icon582(self):
        s,r,e,c,refs=fixture(1010)
        self.assertEqual(s['up_bp']['icon'],582)
        self.assertEqual(s['expected_primary_card_id'],583)
        changed=deepcopy(s);changed['expected_primary_card_id']=582
        with self.assertRaises(ValueError):rotation.compose_rotation(changed,r,e,c,refs)

    def test_source_version_hashes_and_legacy_target_domain_are_strict(self):
        s,r,e,c,refs=fixture(1000)
        bad=deepcopy(s);bad['enemy_index_source']['sha256']='0'*64
        with self.assertRaises(ValueError):rotation.compose_rotation(bad,r,e,c,refs)
        bad=deepcopy(s);bad['enemy_index_source']=deepcopy(rotation.LEGACY_ENEMY_SOURCE)
        with self.assertRaisesRegex(ValueError,'target_not_in_legacy_rotation_epoch'):
            rotation.compose_rotation(bad,r,e,c,refs)
        duplicate=deepcopy(e);duplicate['targets'].append(deepcopy(next(x for x in e['targets']if x['config_id']==1000)))
        with self.assertRaisesRegex(ValueError,'one_rotation_source_target'):
            rotation.compose_rotation(s,r,duplicate,c,refs)

    def test_dependency_index_itself_is_exact_pinned(self):
        s,r,e,c,refs=fixture(1000)
        expected=(r,e,c,refs)
        dep=io.ROTATION_SOURCE_INDEXES[s['enemy_index_source']['sha256']]
        dependencies=io.read(dep['file'])
        names={io.ROSTER,io.COSTS,s['enemy_index_source']['file'],dep['file']}
        names.update(row['file']for row in dependencies['sources'].values())
        original_pins={name:io.ref(name)for name in sorted(names)}
        # Copy every input read by load_sources; never tamper with repository files.
        with TemporaryDirectory(prefix='sanguo-rotation-dependency-')as temporary:
            root=Path(temporary).resolve()
            for name in sorted(names):
                destination=root/name
                destination.parent.mkdir(parents=True,exist_ok=True)
                copyfile(context.locate(name),destination)
            # Redirect only IO roots. The real locate/ref/load_sources gates run.
            with patch.object(context,'ROOT',root),patch.object(context,'PAYLOAD_ROOT',root),patch.object(io,'ROOT',root):
                self.assertEqual({name:io.ref(name)for name in sorted(names)},original_pins)
                self.assertEqual(io.load_sources(s),expected)
                path=context.locate(dep['file'])
                self.assertEqual(path,root/dep['file'])
                self.assertTrue(path.is_relative_to(root))
                path.write_bytes(path.read_bytes()+b'\n')
                with self.assertRaisesRegex(ValueError,'exact_rotation_dependency_source_pin'):
                    io.load_sources(s)
        self.assertEqual({name:io.ref(name)for name in sorted(names)},original_pins)
        self.assertEqual(io.load_sources(s),expected)

    def test_unapproved_attribution_and_wrong_route_mode_remain_rejected(self):
        s,r,e,c,refs=fixture(1000)
        bad=deepcopy(s);bad['attribution']['tuple']['source_refs'].append({'file':'models/not-allowlisted.json','bytes':1,'sha256':'0'*64})
        with self.assertRaisesRegex(ValueError,'unapproved_rotation_attribution_source'):rotation.compose_rotation(bad,r,e,c,refs)
        for key,value in [('response_producer','guild_boss_response'),('initialization_route','guild_boss_start')]:
            bad=deepcopy(s);bad[key]=value
            with self.assertRaises(ValueError):rotation.compose_rotation(bad,r,e,c,refs)

    def test_old_two_index_entries_are_whole_exact(self):
        old=io.read(rotation.LEGACY_ENEMY_SOURCE['file'])
        new=io.read(rotation.ENEMY_SOURCE['file'])
        self.assertEqual(new['targets'][:2],old['targets'])
        self.assertEqual(len(new['targets']),13)

    def test_three_old_request_canonical_bodies_are_exact_no_metadata_removed(self):
        for name,expected in BASELINES.items():
            with self.subTest(name=name):
                s=io.read(name);r,e,c,refs=io.load_sources(s)
                request=io.compose_request(s,r,e,c,refs)
                self.assertEqual(sha256(canonical(request)).hexdigest(),expected)

    def test_unique_primary_role_metrics_excludes_guard_even_when_position_differs(self):
        from types import SimpleNamespace
        observer=HostObserver.__new__(HostObserver)
        observer.battle=SimpleNamespace(logic=999)
        # Observer.state reads the battle's checkpointed attribute.
        from sanguo._guild_boss.observer import STATE
        setattr(observer.battle,STATE,empty_state());observer.events=[];observer.primary_hp_tap=None
        Observer.bind_originals(observer,[10],[680,5970],{'down':100,'up':200},1)
        state=observer.state
        self.assertEqual(state['primary_pointer'],5970)
        self.assertEqual(state['registry']['host-5970']['role'],'primary')
        self.assertEqual(state['registry']['host-680']['role'],'add')
        self.assertEqual(observer.card(5970)['position'],4)
        events=[]
        for i,(name,loss)in enumerate([('host-680',200),('host-5970',7)]):
            start=1+i*3
            events += [dict(id=start,kind='api_entry',api='receiveDamage',target_before={'instance':name,'hp':1000},UI_round=1,step=i,turn_internal=1,request_signed32=loss,caller_resolution={},parent_skill_stack=[],parent_API_stack=[]),
                       dict(id=start+1,kind='hp_store',target_instance=name,base_api_entry_id=start,hp_before=1000,hp_after=1000-loss,source_store_kind='card_damage_subtract'),
                       dict(id=start+2,kind='api_return',entry_id=start,target_after={'hp':1000-loss},native_return_signed32=loss)]
        state['events']=events
        state['curve']=[{'UI_round':1,'cards':[{'instance':'host-680','hp':800},{'instance':'host-5970','hp':993}]}]
        for name in ('host-680','host-5970'):
            state['registry'][name]['initial']={'hp':1000};state['registry'][name]['last']={'hp':800 if name=='host-680'else 993}
        result=metrics.measure(state,[])
        self.assertEqual(result['by_role']['primary']['known_settled_candidate_subtotal'],7)
        self.assertEqual(result['by_role']['add']['known_settled_candidate_subtotal'],200)
        curve=report.project_curve(result,state)
        self.assertEqual(curve[-1]['known_settled_candidate_cumulative'],7)
        self.assertEqual(curve[-1]['last_recorded_primary_HP_in_UI_round'],993)


if __name__=='__main__':unittest.main()
