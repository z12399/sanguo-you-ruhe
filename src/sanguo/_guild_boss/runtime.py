"""Pure exact-pin gate, deadlines and exclusive raw-first journal for Guild runner."""
from copy import deepcopy
from datetime import datetime,timezone
from hashlib import sha256
import gzip
import json
import os
from pathlib import Path
import time

from . import io as pure
from .scenario import need,canonical,integer

from .context import ROOT
HERE=ROOT/'outputs'
LIBRARY_SHA='31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a'
LIBRARY_BYTES=19307264
_PERMIT_SEAL=object()


def now():return datetime.now(timezone.utc).isoformat()


def ref(path):
    return pure.ref(path)


def checked(pin):
    from .scenario import pin as validate_pin
    validate_pin(pin,'runtime_source')
    path=pure.public_path(pin['file'])
    need(ref(path)==pin,'exact_source_changed:'+pin['file'])
    return path


def encoded(value):return (json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')


def save_new(path,value,compressed=False):
    raw=encoded(value)
    if compressed:raw=gzip.compress(raw,mtime=0)
    with Path(path).open('xb')as f:
        need(f.write(raw)==len(raw),'short_exclusive_write');f.flush();os.fsync(f.fileno())
    return ref(path)


class Journal:
    def __init__(self,out):
        self.out=Path(out);self.count=0
        self.path=self.out/'raw-progress.public.jsonl'
        self.stream=self.path.open('xb')
    def save(self,stage,value):
        raw=(json.dumps({'ordinal':self.count,'stage':stage,'unaccepted_raw':True,'value':value},ensure_ascii=False,separators=(',',':'),allow_nan=False)+'\n').encode('utf-8')
        need(self.stream.write(raw)==len(raw),'short_raw_journal_write');self.stream.flush();self.count+=1
    def close(self):self.stream.close()


class Gate:
    def __init__(self,budgets):
        self.budgets=deepcopy(budgets);self.started=time.monotonic();self.end=self.started+budgets['wall_seconds']
        self.steps=0;self.events=0
    def check(self):
        need(self.steps<=self.budgets['microsteps'],'combined_main_CP_microstep_budget')
        need(self.events<=self.budgets['events'],'combined_main_CP_event_budget')
        if time.monotonic()>=self.end:raise TimeoutError('whole_native_case_including_cold_raw_CP_acceptance_deadline')
    def step(self):self.steps+=1;self.check()
    def event(self):self.events+=1;self.check()


def validated_request(value):
    if value.get('kind')in {'conditional_Guild_native_request_draft','conditional_BossRotation_native_request_v1'}:
        expected=pure.compose_file(value['scenario_file']['file'])
        need(canonical(value)==canonical(expected),'composed_request_changed_from_exact_actual_owned_sources')
    elif value.get('kind')=='recorded_Guild1101_calibration_request_draft':
        from .scenario import recorded_baseline
        source=checked(value['source_ref'])
        expected=recorded_baseline(pure.strict(source.read_bytes()),value['source_ref'],value['scoring_assumption'])
        need(canonical(value)==canonical(expected),'recorded_baseline_request_changed')
    else:raise ValueError('unsupported_Guild_request_kind')
    return value


def load_plan(path):
    plan=pure.read(path)
    need(plan.get('kind')in {'root_Guild1101_native_plan_v1','root_Guild1101_primary_hp_plan_v1','root_BossRotation_native_plan_v1'},'exact_Guild1101_plan_kind')
    experimental=plan.get('kind')=='root_Guild1101_primary_hp_plan_v1'
    rotation=plan.get('kind')=='root_BossRotation_native_plan_v1'
    if experimental:
        from .primary_hp_native import validate_profile
        validate_profile(plan.get('experimental_profile'))
        from .service import check_sources,BINDING
        bound=check_sources()
        need(all(p in plan['source_pins']for p in bound['files']+bound['external_formal_dependencies']+[pure.ref(BINDING)]),'complete_v4_primary_HP_source_gate')
    else:need('experimental_profile'not in plan,'experimental_profile_requires_new_plan_namespace')
    if rotation:
        from .service import check_sources,BINDING
        bound=check_sources()
        need(all(p in plan['source_pins']for p in bound['files']+bound['external_formal_dependencies']+[pure.ref(BINDING)]),'complete_rotation_source_gate')
    need(plan.get('single_worker')is True,'single_worker_plan')
    need(type(plan['source_pins'])is list and plan['source_pins'],'nonempty_exact_source_pins')
    for p in plan['source_pins']:checked(p)
    request=validated_request(pure.strict(checked(plan['request']).read_bytes()))
    need(rotation==(request['kind']=='conditional_BossRotation_native_request_v1'),'plan_request_rotation_namespace_consistency')
    if experimental:need(request['kind']=='conditional_Guild_native_request_draft'and request['control']=='Auto-from-original-ctor-start','primary_HP_v1_conditional_Auto_only')
    b=plan['budgets'];need(set(b)=={'wall_seconds','microsteps','events','checkpoint_replays'},'exact_runtime_budget_keys')
    integer(b['wall_seconds'],'wall_seconds',1,600);integer(b['microsteps'],'microsteps',1,20000)
    integer(b['events'],'events',1,200000);integer(b['checkpoint_replays'],'checkpoint_replays',0,1)
    need(plan['maximum_native_ends']==1+b['checkpoint_replays'],'exact_main_plus_CP_end_bound')
    if experimental:need(b['checkpoint_replays']==1 and plan['maximum_native_ends']==2,'primary_HP_full_cold_CP_required_before_native')
    if request['kind']in {'conditional_Guild_native_request_draft','conditional_BossRotation_native_request_v1'}:need(request['budgets']==b,'plan_request_budget_consistency')
    if rotation:need(b['checkpoint_replays']==1 and plan['maximum_native_ends']==2,'rotation_full_cold_CP_required_before_native')
    lib=plan['library']
    need(lib['bytes']==LIBRARY_BYTES and lib['sha256']==LIBRARY_SHA and type(lib['path'])is str,'fixed_original_library_metadata_only_in_pure_check')
    # Deliberately no open/stat/hash of the ELF in this pure stage.
    return plan,request


def authorize(plan_path,auth_path):
    plan,request=load_plan(plan_path);auth=pure.read(auth_path)
    expected_kind='root_authorized_Guild1101_primary_hp_v1'if plan['kind']=='root_Guild1101_primary_hp_plan_v1'else'root_authorized_Guild1101_native_v1'
    if plan['kind']=='root_BossRotation_native_plan_v1':expected_kind='root_authorized_BossRotation_native_v1'
    need(auth.get('kind')==expected_kind and auth.get('allowed')is True,'root_exact_native_authorization_required')
    if plan['kind']=='root_Guild1101_primary_hp_plan_v1':need(auth.get('experimental_profile')==plan['experimental_profile'],'exact_primary_HP_profile_authorization')
    need(auth.get('plan')==ref(plan_path)and auth.get('request')==plan['request']and auth.get('source_pins')==plan['source_pins'],'exact_plan_request_sources_authorization')
    need(auth.get('budgets')==plan['budgets']and auth.get('maximum_native_ends')==plan['maximum_native_ends'],'exact_budget_authorization')
    need(auth.get('conditional_assumptions_accepted')is True,'explicit_conditional_assumptions_accepted')
    return {'kind':'validated_root_Guild1101_native_permit','_seal':_PERMIT_SEAL,'plan':plan,'request':request,
            'plan_ref':ref(plan_path),'auth_ref':ref(auth_path)}


def require_permit(permit,request):
    need(type(permit)is dict and permit.get('kind')=='validated_root_Guild1101_native_permit'and permit.get('_seal')is _PERMIT_SEAL,'validated_root_permit_required_before_native_import')
    need(canonical(permit['request'])==canonical(request),'permit_exact_request')
    checked(permit['plan_ref']);checked(permit['auth_ref'])
    for p in permit['plan']['source_pins']:checked(p)


def verify_library_after_authorization(permit):
    path=Path(permit['plan']['library']['path'])
    raw=path.read_bytes()
    need(len(raw)==LIBRARY_BYTES and sha256(raw).hexdigest()==LIBRARY_SHA,'authorized_original_ELF_changed')
    return path
