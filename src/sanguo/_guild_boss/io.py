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

def load_sources():
    refs={'roster':ref(ROSTER),'costs':ref(COSTS),'enemy_index':ref(ENEMY)}
    need(refs['enemy_index']['bytes']==31957 and refs['enemy_index']['sha256']==EXPECTED_ENEMY_SHA,'frozen_enemy_index001_required')
    roster=read(ROSTER);index=read(ENEMY)
    costs={r['instance']:r for r in read(COSTS)['snapshot']['state']['cost_source']['owned_card_costs']}
    need(len(costs)==338,'complete_actual338_costs')
    return roster,index,costs,refs

def compose_file(name):
    scenario=read(name);roster,index,costs,refs=load_sources()
    request=compose(scenario,roster,index,costs,refs)
    # A source-derived label may not point at unavailable or changed evidence.
    for row in scenario['attribution'].values():
        for pin in row['source_refs']:
            need(pin in list(refs.values()) + [ref(BASELINE)],'unapproved_attribution_source')
            need(ref(pin['file'])==pin,'attribution_source_pin_changed')
    request['scenario_file']=ref(name)
    return request
