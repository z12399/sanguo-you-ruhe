"""Portable pure-host tests. No native dispatch, ELF or disk allow=true grant."""
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest import mock
from hashlib import sha256
import gzip,json,os,uuid,unittest
from sanguo._guild_boss import context,io,report,runtime,service

V1='models/guild-boss1101-scenario-example-v1.json'
REC='models/guild-boss1101-recorded-scenario-v1.json'
CONTROL='models/guild-boss1101-scenario-v2-control.json'
ODD='models/guild-boss1101-scenario-v2-odd-T.json'
RAM_AUTH_OBSERVATIONS=[]

class InertAuthFile:
    def __init__(self,path,raw):self.path,self.raw=path,raw;self.reads=0
    def __fspath__(self):return str(self.path)
    def read_bytes(self):self.reads+=1;return self.raw
    def stat(self):return SimpleNamespace(st_size=len(self.raw))

class GuildBossTParameterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        requested=os.environ.get('SANGUO_HOST_QA_OUTPUT')
        cls.fixtures=Path(requested).resolve()if requested else(context.ROOT/'outputs'/('guild-T-host-'+uuid.uuid4().hex)).resolve()
        if not cls.fixtures.is_relative_to((context.ROOT/'outputs').resolve()):raise ValueError('host_fixtures_outputs_only')
        cls.fixtures.mkdir(parents=True,exist_ok=False);cls.case_no=0
    def mutated(self,change,base=ODD):
        s=io.read(base);change(s);real=io.read
        with mock.patch.object(io,'read',side_effect=lambda n:deepcopy(s)if n=='RAM-scenario.json'else real(n)):
            return service.prepare('RAM-scenario.json')
    def fixture(self,source=ODD):
        type(self).case_no+=1;d=self.fixtures/('case'+str(type(self).case_no));d.mkdir()
        scenario=d/'scenario.json';runtime.save_new(scenario,io.read(source))
        if source==REC:
            _,req,b,_=service.prepare(str(scenario))
        else:
            req=io.compose_file(str(scenario));b=req['budgets']
        request=d/'request.json';runtime.save_new(request,req)
        binding=service.check_sources();plan={'kind':'root_Guild1101_native_plan_v1','schema_version':1,
            'single_worker':True,'status':'HOST_TEST_ONLY_NOT_NATIVE_AUTHORIZED','request':runtime.ref(request),
            'source_pins':binding['files']+binding['external_formal_dependencies']+[io.ref(service.BINDING),io.ref(scenario)],
            'budgets':b,'maximum_native_ends':2,
            'library':{'path':str(d/'NO_ELF_CREATED_OR_OPENED.so'),'bytes':runtime.LIBRARY_BYTES,'sha256':runtime.LIBRARY_SHA}}
        planpath=d/'plan.json';runtime.save_new(planpath,plan)
        return d,planpath,request,plan,req
    def with_RAM_auth(self,planpath,plan,request,alter=None,expect_error=None):
        """Only io.public_path for this ONE auth locator returns virtual bytes.

        All plan/request/source reads/ref hashes and real gate bodies stay real.
        The fake ELF and nonexistent auth on disk make this an inert host case.
        """
        path=planpath.parent/'RAM_ONLY_AUTH_NEVER_CREATED.json'
        self.assertFalse(path.exists());self.assertFalse(Path(plan['library']['path']).exists())
        auth={'kind':'root_authorized_Guild1101_native_v1','allowed':True,
              'authorization_basis':'TEST_ONLY_INERT_RAM_FIXTURE_NO_DISK_GRANT',
              'plan':runtime.ref(planpath),'request':plan['request'],'source_pins':plan['source_pins'],
              'budgets':plan['budgets'],'maximum_native_ends':2,'conditional_assumptions_accepted':True}
        if alter:alter(auth)
        raw=(json.dumps(auth,ensure_ascii=False,indent=2)+'\n').encode('utf8');virtual=InertAuthFile(path,raw)
        real=io.public_path;lookups=[]
        def only_auth(name):
            p=Path(os.fspath(name)).resolve()
            if p==path:lookups.append(str(path.relative_to(context.ROOT)));return virtual
            return real(name)
        with mock.patch.object(io,'public_path',side_effect=only_auth):
            if expect_error:
                with self.assertRaisesRegex(ValueError,expect_error):runtime.authorize(planpath,path)
            else:
                permit=runtime.authorize(planpath,path)
                self.assertIs(permit['_seal'],runtime._PERMIT_SEAL)
                self.assertEqual(permit['request'],request)
                runtime.require_permit(permit,request)
        self.assertFalse(path.exists())
        RAM_AUTH_OBSERVATIONS.append({'single_virtual_IO_locator':path.relative_to(context.ROOT).as_posix(),
            'real_authorize_called':True,'real_load_plan_called_by_authorize':True,
            'real_require_permit_called':expect_error is None,'virtual_ref_and_read_lookups':len(lookups),
            'RAM_byte_reads':virtual.reads,'on_disk_authorization_created':False,'ELF_created':False,
            'expected_rejection':expect_error})
    def test_full_compose_check_T_control_and_odd(self):
        for p,T in [(CONTROL,131274920),(ODD,131274919)]:
            with self.subTest(T=T):
                _,r,b,bind=service.prepare(p)
                self.assertEqual(r['schema_version'],2)
                self.assertIs(type(r['boss_initialization']['response_fields']['0x27c']),int)
                self.assertEqual(r['boss_initialization']['response_fields']['0x27c'],T)
                ans=service.check(p);self.assertEqual(ans['shared_current_hp'],T)
                self.assertEqual((ans['VM'],ans['ELF_reads']),(0,0));self.assertIsNone(ans['server_score'])
    def test_all_other_inputs_between_T_cases_exact(self):
        a=service.prepare(CONTROL)[1];b=service.prepare(ODD)[1]
        self.assertEqual(a['native_replay_json'],b['native_replay_json'])
        self.assertEqual(a['native_replay_json']['playerinfodown']['card'],
                         [next(x for x in io.read(io.ROSTER)['cards']if x['instance']==alias)['observed_current_Card14']for alias in ['card1','card2']])
        for k in a:
            if k in {'scenario_sha256','boss_initialization','attribution'}:continue
            self.assertEqual(a[k],b[k],k)
        aa=deepcopy(a['boss_initialization']);bb=deepcopy(b['boss_initialization']);aa['response_fields']['0x27c']=bb['response_fields']['0x27c']
        self.assertEqual(aa,bb)
        aa=deepcopy(a['attribution']);bb=deepcopy(b['attribution']);aa.pop('shared_current_hp');bb.pop('shared_current_hp');self.assertEqual(aa,bb)
    def test_schema1_request_semantics_and_fixed_tuple(self):
        ans=service.check(V1);self.assertNotIn('shared_current_hp',ans)
        _,r,_,_=service.prepare(V1);self.assertEqual(r['schema_version'],1)
        self.assertEqual(r['boss_initialization']['response_fields'],{'0x14':0,'0x27c':131274920,'0x280':500000000})
        with self.assertRaisesRegex(ValueError,'fixed_source_scenario_tuple'):
            self.mutated(lambda s:s['response_fields'].update({'0x27c':131274919}),base=V1)
    def test_schema1_whole_request_matches_formal_published_golden(self):
        package=context.ROOT/'evidence/guild-boss1101-cli-runs-20261101/conditional-inputs-and-results.json.gz'
        saved=json.loads(gzip.decompress(package.read_bytes()))
        member=next(x for x in saved['files']if x['key']=='request');raw=member['text'].encode('utf8')
        self.assertEqual((len(raw),sha256(raw).hexdigest()),(member['bytes'],member['sha256']))
        original=json.loads(raw);original.pop('scenario_file')
        # Only the saved effective-scenario locator is absent from prepare();
        # every actual input, hash, source ref, attribution and limitation stays.
        self.assertEqual(service.prepare(V1)[1],original)
    def test_literal_boundaries_and_explicit_zero(self):
        for T in [0,1,500000000]:
            with self.subTest(T=T):
                r=self.mutated(lambda s:s['response_fields'].update({'0x27c':T}))[1]
                m=report.shared_hp_metadata(r);self.assertEqual(m['requested_T_signed32'],T)
                self.assertEqual(m['zero_natural_terminal_behavior'],'Unknown')
                self.assertEqual(m['fixed_birth_HP_third'],500000000)
    def test_T_type_and_range_rejections(self):
        for bad in [True,False,'131274919',131274919.0,-1,500000001,2147483648,-2147483649,None]:
            with self.subTest(T=bad),self.assertRaises(ValueError):
                self.mutated(lambda s:s['response_fields'].update({'0x27c':bad}))
        with self.assertRaises(ValueError):self.mutated(lambda s:s['response_fields'].pop('0x27c'))
    def test_attribution_required_independent_and_not_old_response(self):
        changes=[lambda s:s['attribution'].pop('shared_current_hp'),
                 lambda s:s['attribution']['shared_current_hp'].update(kind='source_derived'),
                 lambda s:s['attribution']['shared_current_hp'].update(note=''),
                 lambda s:s['attribution']['shared_current_hp'].update(extra=1),
                 lambda s:s['attribution'].update(shared_current_hp='not a typed attribution')]
        for change in changes:
            with self.subTest(change=str(change)),self.assertRaises(ValueError):self.mutated(change)
        r=self.mutated(lambda s:s['attribution']['shared_current_hp'].update(kind='user_provided',note='User explicitly supplied this conditional current shared HP.'))[1]
        self.assertEqual(r['attribution']['tuple']['kind'],'scenario_assumption')
        self.assertEqual(r['attribution']['shared_current_hp']['kind'],'user_provided')
    def test_schema2_other_tuple_and_namespace_not_expanded(self):
        changes=[lambda s:s['response_fields'].update({'0x14':1}),lambda s:s['response_fields'].update({'0x280':499999999}),
                 lambda s:s['up_bp'].update(hp=131274919),lambda s:s.update(config_id=1100),
                 lambda s:s.update(resource='GuildInstanceLevelInfo'),lambda s:s.update(expected_primary_card_id=587)]
        for change in changes:
            with self.subTest(change=str(change)),self.assertRaises(ValueError):self.mutated(change)
    def test_recorded_exact_request_no_owned_or_T_override(self):
        _,r,_,_=service.prepare(REC)
        self.assertEqual(r['recorded_inputs_exact'],io.read(io.BASELINE));self.assertIsNone(r['cross_namespace_UID_mapping'])
        self.assertEqual(r['schema_version'],1);self.assertIsNone(report.shared_hp_metadata(r))
        with self.assertRaisesRegex(ValueError,'namespace'):service.prepare(REC,['card1'])
        with self.assertRaises(ValueError):self.mutated(lambda s:s.update(response_fields={'0x27c':131274919}),base=REC)
        with self.assertRaises(ValueError):self.mutated(lambda s:s.update(schema_version=2),base=REC)
    def test_actual_load_plan_authorize_and_permit_both_Ts(self):
        for source in [CONTROL,ODD]:
            with self.subTest(source=source):
                _,p,_,plan,req=self.fixture(source)
                pp,rr=runtime.load_plan(p);self.assertEqual((pp,rr),(plan,req));self.with_RAM_auth(p,plan,req)
    def test_actual_recorded_load_plan_authorize_and_permit(self):
        _,p,_,plan,req=self.fixture(REC)
        self.assertEqual(runtime.load_plan(p),(plan,req));self.with_RAM_auth(p,plan,req)
    def test_authorize_real_negative_budget_and_denial(self):
        d,p,_,plan,req=self.fixture()
        self.with_RAM_auth(p,plan,req,alter=lambda a:a.update(budgets={**a['budgets'],'events':1}),expect_error='exact_budget_authorization')
        denied=d/'denied-auth.json';runtime.save_new(denied,{'kind':'host_reviewer_denial_fixture','allowed':False})
        with self.assertRaisesRegex(ValueError,'exact_native_authorization'):runtime.authorize(p,denied)
    def test_runtime_recomposes_T_request_and_catches_tamper(self):
        d,p,_,plan,req=self.fixture();bad=deepcopy(req);bad['boss_initialization']['response_fields']['0x27c']+=1
        r=d/'changed-request.json';runtime.save_new(r,bad);changed=deepcopy(plan);changed['request']=runtime.ref(r)
        newplan=d/'changed-plan.json';runtime.save_new(newplan,changed)
        with self.assertRaisesRegex(ValueError,'changed_from_exact_actual_owned_sources'):runtime.load_plan(newplan)
    def test_schema2_metadata_does_not_certify_gross_or_score(self):
        r=service.prepare(ODD)[1];m=report.shared_hp_metadata(r)
        self.assertEqual(m['requested_T_signed32'],131274919);self.assertIsNone(m['server_score_formula']);self.assertIsNone(m['server_legality'])
        self.assertIs(m['setup_clamp_is_damage'],False)
        self.assertIsNone(report.shared_hp_metadata(service.prepare(V1)[1]))
        # Original projection keeps explicit unknown gross/score even with empty APIs.
        state={'events':[],'registry':{'boss':{'role':'primary','initial':{'hp':500000000},'last':{'hp':131274919}}},
               'curve':[{'UI_round':0,'cards':[{'instance':'boss','hp':131274919}]}]}
        from sanguo._guild_boss import metrics
        measured=metrics.measure(state,io.read('models/guild-boss1101-score-hypotheses-v1.json'))
        self.assertIsNone(measured['original_primary_gross_available_HP_damage'])
        for row in report.project_curve(measured,state):self.assertIsNone(row['certified_gross']);self.assertIsNone(row['server_score'])
    def test_same_runtime_caps_sourcebinding_and_no_fallback(self):
        for field,value in [('wall_seconds',601),('microsteps',20001),('events',200001),('checkpoint_replays',0)]:
            with self.subTest(field=field),self.assertRaises(ValueError):self.mutated(lambda s:s['budgets'].update({field:value}))
        b=service.check_sources()
        legacy=io.read('models/boss-rotation-cli-binding-v7.json')
        active={pin['file']for pin in b['files']}
        self.assertEqual(len(active),len(b['files']))
        self.assertTrue({pin['file']for pin in legacy['files']}<=active)
        self.assertIn('src/sanguo/_guild_boss/targets.py',active)
        self.assertEqual(b['parent_binding'],io.ref('models/boss-rotation-cli-binding-v8.json'))
        self.assertEqual(io.read('models/boss-rotation-cli-binding-v8.json')['parent_binding'],io.ref('models/boss-rotation-cli-binding-v7.json'))
        self.assertEqual(legacy['parent_binding'],io.ref('models/boss-rotation-cli-binding-v6.json'))
        self.assertEqual(service.BINDING,'models/boss-rotation-cli-binding-v9.json')
    def test_JSON_duplicates_nonfinite_and_schema_bool_rejected(self):
        for b in [b'{"T":1,"T":2}',b'{"T":NaN}']:
            with self.assertRaises(ValueError):io.strict(b)
        with self.assertRaises(ValueError):self.mutated(lambda s:s.update(schema_version=True))

if __name__=='__main__':unittest.main(verbosity=2)
