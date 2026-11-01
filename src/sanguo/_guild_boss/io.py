"""Pure strict source IO; normal modules/data, no native imports."""
from hashlib import sha256
import json
from pathlib import Path
from .scenario import compose,recorded_baseline,need,canonical
from .context import ROOT,locate,logical
ROSTER='models/owned-roster-current-frozen-profile-20261101.json'
COSTS='evidence/live-player-current-cost-and-ui-limits-20261101.json'
ENEMY='models/guild-boss1101-enemy-index-20261101.json'
BASELINE='models/guild-boss1101-recorded-inputs-20261101.json'
EXPECTED_ENEMY_SHA='1d0d79bf79931725abcd3cf9242ba95172ca70b2b2502a8257b5dd571984943a'
ROTATION_SOURCES='models/boss-rotation-source-refs-20261101-v1.json'
ROTATION_SOURCE_INDEXES={'67d3e4d5bb915483b4dfb4bb1b6c6c28c73008814fd0420245f90f10d39be9d8': {'file': 'models/boss-rotation-source-refs-20261101-v1.json', 'bytes': 5190, 'sha256': 'edaf067a6f771c16643430a0d69ce3b6c75a3f120e37c55b93625c6a75b60c91'}, 'c4317de9f1e0ad6c26fee39076c70dc2edf0290092348e9171b5cb5af075c73b': {'file': 'models/boss-rotation-source-refs-20261102-v2.json', 'bytes': 5800, 'sha256': '93d11965ce8f90a31543d50e2476e482e30796cd999a6d72972b5dc95e5d4acd'}}
def public_path(name):
    path=locate(name)
    need(path.is_file(),'public_source_file_required')
    need(not any('private'in p.lower()for p in path.parts),'private_source_forbidden')
    need(path.suffix.lower()in {'.json','.py','.xml','.txt','.md','.csv','.log','.jsonl','.gz'},'public_text_source_only')
    need(path.name!='capture.public.json','original_opaque_capture_forbidden')
    return path
def ref(name):
    path=public_path(name);raw=path.read_bytes()
    return {'file':logical(name),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
def read(name):
    path=public_path(name)
    need(path.stat().st_size<=20000000,'bounded_public_JSON')
    return strict(path.read_bytes())
def strict(raw):
    def pairs(rows):
        out={}
        for k,v in rows:
            need(k not in out,'duplicate_JSON_key:'+k);out[k]=v
        return out
    def reject(value):raise ValueError('nonfinite_JSON:'+value)
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=reject)

def load_sources(scenario=None):
    rotation=type(scenario)is dict and scenario.get('kind')=='conditional_boss_offline_scenario'
    enemy=ENEMY
    if rotation:
        from .rotation import accepted_enemy_source
        expected=accepted_enemy_source(scenario.get('enemy_index_source'))
        enemy=expected['file']
    refs={'roster':ref(ROSTER),'costs':ref(COSTS),'enemy_index':ref(enemy)}
    if rotation:
        need(refs['enemy_index']==expected,'exact_rotation_enemy_source_pin')
        dependency_pin=ROTATION_SOURCE_INDEXES[expected['sha256']]
        refs['rotation_sources']=ref(dependency_pin['file'])
        need(refs['rotation_sources']==dependency_pin,'exact_rotation_dependency_source_pin')
        dependencies=read(dependency_pin['file'])
        need(dependencies.get('kind')=='boss_rotation_public_exact_source_dependencies','rotation_dependency_kind')
        need(type(dependencies.get('sources'))is dict and dependencies['sources'],'rotation_dependency_sources')
        for key,value in dependencies['sources'].items():
            need(ref(value['file'])==value,'rotation_source_dependency_changed:'+key)
            refs['rotation_'+key]=value
    else:
        need(refs['enemy_index']['bytes']==31957 and refs['enemy_index']['sha256']==EXPECTED_ENEMY_SHA,'frozen_enemy_index001_required')
    roster=read(ROSTER);index=read(enemy)
    costs={r['instance']:r for r in read(COSTS)['snapshot']['state']['cost_source']['owned_card_costs']}
    need(len(costs)==338,'complete_actual338_costs')
    return roster,index,costs,refs

def compose_request(scenario,roster,index,costs,refs):
    if scenario.get('kind')=='conditional_boss_offline_scenario':
        from .rotation import compose_rotation
        request=compose_rotation(scenario,roster,index,costs,refs)
    else:request=compose(scenario,roster,index,costs,refs)
    # A source-derived label may not point at unavailable or changed evidence.
    for row in scenario['attribution'].values():
        for pin in row['source_refs']:
            need(pin in list(refs.values()) + [ref(BASELINE)],'unapproved_attribution_source')
            need(ref(pin['file'])==pin,'attribution_source_pin_changed')
    return request

def compose_file(name):
    scenario=read(name);roster,index,costs,refs=load_sources(scenario)
    request=compose_request(scenario,roster,index,costs,refs)
    request['scenario_file']=ref(name)
    return request
