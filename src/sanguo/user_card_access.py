"""Source-pinned personal acquisition constraints; not combat/server legality.

Preparation location outputs/<batch>/ and future src/sanguo/ both have repo
at parents[2]. Import does no IO; only explicit Profile construction reads data.
"""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import argparse
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
MODEL_REF = {'file': 'models/user-card-access-20261101-v2.json', 'bytes': 34148, 'sha256': '0ff893be12eb92295638ad927f71b9adb843404046f55963f3a17f76d5df1f0c'}
REPORT_REF = {'file': 'evidence/user-card-access-report-20261101-v2.json', 'bytes': 3898, 'sha256': '2ec9cd89725c3c53df804ae3b191d9c758e9378c7eb4f2c7eed7ea5d53ff6abb'}
PRIMARY_REFS = {
 'runtime_manifest':{'file':'evidence/client-resources/runtime-cache-google-20261031/manifest.json','bytes':31908,'sha256':'ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf'},
 'guide':{'file':'evidence/client-resources/runtime-cache-google-20261031/assets/config/CardGuide.xml','bytes':4565,'sha256':'ac5f880154ceae855e14223b45a38ddb8c212941a6ab0e0a94c1bd37504e48d0'},
 'cards':{'file':'evidence/client-resources/runtime-cache-google-20261031/assets/config/CardBaseInfo.xml','bytes':487862,'sha256':'6d51e248e11e1810af4cb87c1cb88550e2aebcde26be93e18ed1000cae540764'},
 'owned':{'file':'models/owned-roster-current-frozen-profile-20261101.json','bytes':996140,'sha256':'14ef48a56fd3101eb9e701f0f9f816310cd9d9cfd584af6f1d0a6e81b94b34ec'}}
COUNTRY = {'魏':0,'蜀':1,'吳':2,'群雄':3}


class AccessProfileError(ValueError):
    pass


def need(condition,message):
    if not condition:raise AccessProfileError(message)


def integer(value):
    return type(value)is int and 1<=value<(1<<31)


def strict_json(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,'duplicate JSON key')
            result[key]=value
        return result
    try:return json.loads(raw.decode('utf-8'),object_pairs_hook=pairs,
        parse_constant=lambda x:(_ for _ in ()).throw(AccessProfileError('nonfinite JSON')))
    except (UnicodeDecodeError,json.JSONDecodeError)as error:raise AccessProfileError('invalid UTF8 JSON')from error


def tables_from_sources(primary):
    manifest=strict_json(primary['runtime_manifest'])
    need(manifest.get('kind')=='runtime_cache_overlay_candidate','wrong configuration manifest kind')
    for name in ('guide','cards'):
        expected=PRIMARY_REFS[name]
        matches=[r for r in manifest['members']if r['path']==expected['file']]
        need(len(matches)==1 and matches[0]['bytes']==expected['bytes'] and matches[0]['sha256']==expected['sha256'],
             'configuration member manifest binding mismatch')
    try:
        cardroot=ET.fromstring(primary['cards']);guideroot=ET.fromstring(primary['guide'])
    except ET.ParseError as error:raise AccessProfileError('invalid primary XML')from error
    cardnodes=[n for n in cardroot if n.tag=='Card']
    cards={int(n.get('ID')):{'attributes':dict(n.attrib),'node_path':f'/{cardroot.tag}[1]/Card[{i}]'}
           for i,n in enumerate(cardnodes,1)}
    need(len(cards)==len(cardnodes),'duplicate primary CardID')
    guide=[int(n.get('id'))for n in guideroot if n.tag=='Card']
    need(len(guide)==len(set(guide))==243 and all(id in cards for id in guide),'Guide identity/domain mismatch')
    owned=strict_json(primary['owned'])
    need(len(owned['cards'])==338,'frozen owned scope mismatch')
    owner_index={}
    for i,row in enumerate(owned['cards']):
        card=row['observed_current_Card14'];id=card['id']
        owner_index.setdefault(id,[]).append({'instance':row['instance'],'model_json_pointer':f'/cards/{i}',
            'level':card['level'],'stars':card['stars']})
    return {'cards':cards,'guide':guide,'owned_index':owner_index,'owned_profile':deepcopy(owned['profile']),
            'owned_window':deepcopy(owned['source_window_utc'])}


def validate_document(model,report,tables):
    """Second structural gate after byte hashes; separately testable in pure tests."""
    need(type(model)is dict and model.get('kind')=='personal_acquisition_and_development_search_constraints','wrong access model')
    need(model.get('sources')==PRIMARY_REFS and report.get('sources')==PRIMARY_REFS,'full source refs mismatch')
    need(model.get('user_report')==REPORT_REF,'user report ref mismatch')
    need(report.get('classification')=='使用者提供' and report.get('mapping_is_separate_from_reported_difficulty')is True,'difficulty authority mismatch')
    need(report.get('VIP_upgrade_or_money_purchase_authorized')is False,'no purchase authority may be invented')
    guide=tables['guide'];positions={id:i for i,id in enumerate(guide,1)}
    def rowcheck(row):
        id=row.get('card_id');need(integer(id)and id in positions,'typed known Guide CardID required')
        native=tables['cards'][id]
        need(row.get('client_raw_name')==native['attributes']['Name']and
             type(row.get('base_country_raw'))is int and row['base_country_raw']==int(native['attributes']['shili']), 'name/country mismatch')
        need(type(row.get('guide_ordinal_1based'))is int and row['guide_ordinal_1based']==positions[id],'Guide ordinal mismatch')
        need(row.get('raw_type')==native['attributes']['type'],'raw role type mismatch')
        need(row.get('card_source')=={'member':'assets/config/CardBaseInfo.xml','node_path':native['node_path']},'Card source node mismatch')
        need(row.get('current_owned')==tables['owned_index'].get(id,[]),'owned source refs mismatch')
        need(isinstance(row.get('battle_usable'),str)and row['battle_usable'].startswith('Unknown'),'acquisition must not approve combat role')
    rare=model.get('rare_tiers');raw=report.get('original_named_tiers')
    need(type(rare)is list and type(raw)is list and len(rare)==len(raw)==13,'all13 named tiers required')
    expected_ids=[35,62,64,65,69,70,75,79,154,153,156,155,157]
    need([r.get('card_id')for r in rare]==expected_ids,'named tier identity mismatch')
    for row,original in zip(rare,raw):
        rowcheck(row)
        need(type(row.get('user_tier'))is int and row['user_tier']in {1,2,3},'typed tier required')
        need((row.get('user_name'),row.get('user_faction'),row['user_tier'])==
             (original.get('name'),original.get('faction'),original.get('tier')),'original user name/country/tier mismatch')
        need(row['base_country_raw']==COUNTRY[row['user_faction']],'user/config country mismatch')
    need([r['user_tier']for r in rare]==[1]*7+[2]*4+[3]*2,'tier distribution mismatch')
    song=rare[5]
    need(song['user_name']=='宋喬'and song['identity_mapping']=='unique_context_candidate_pending_identity_confirmation', 'Song70 must stay pending')
    interval=model.get('unavailable_interval',{})
    need((interval.get('bound_start_card_id'),interval.get('bound_end_card_id'),interval.get('guide_start_ordinal'),
          interval.get('guide_end_ordinal'),interval.get('inclusive'))==(158,142,88,119,True),'exact Guide interval required')
    need(type(interval.get('cards'))is list and [r.get('card_id')for r in interval['cards']]==guide[87:119], 'Guide interval rows mismatch')
    for row in interval['cards']:rowcheck(row)
    vip=model.get('VIP6',{});targets=vip.get('targets')
    need(type(targets)is list and len(targets)==4 and vip.get('price_yuanbao')==2888,'specific VIP6 source scope required')
    need([r.get('card_id')for r in targets]==[163,168,166,173], 'VIP known IDs differ from ChengYu clarification')
    need([(r.get('user_name'),r.get('user_faction'))for r in targets]==[(r['name'],r['faction'])for r in report['original_VIP_names']], 'VIP original names changed')
    for row in targets:
        if row['card_id']is not None:rowcheck(row)
        else:
            need(row.get('identity_mapping')=='Unknown'and row.get('display_name')is None,'unresolved identity cannot be resolved')
            need(all(q.get('status')=='question_candidate_not_bound'for q in row.get('candidate_only',[])), 'question provenance cannot bind inputs')
    need(vip.get('known_target_count')==4 and vip.get('unresolved_target_count')==0,'VIP counts mismatch')
    need(vip.get('previous_cache_difference_ids')==[65,69,79,154]and vip.get('previous_difference_is_this_new_four')is False,'historical four mixed with new four')
    need(all(vip.get(k)is None for k in ['guaranteed_drop','drop_rates','new_card_level_or_star']),'odds/development must remain unknown')
    default=model.get('default',{})
    need(default.get('guide_only')is True and default.get('not_game_Rare_attribute')is True and
         default.get('guide_listing_does_not_create_player_usable_card')is True,'ordinary/role separation required')
    need(str(default.get('outside_guide')).startswith('Unknown'),'outside Guide cannot default ordinary')
    need(model['current_owned_special_examples']==[{'card_id':155,'instances':['card260']},{'card_id':157,'instances':['card214']}], 'held155/157 must not be removed')
    need('Unresolved names stay Unknown'in model['priority_rules'][4]and 'Filter combat role'in model['priority_rules'][5], 'unresolved/role rules required')
    need(model.get('counts')=={'guide_entries':243,'named_rare':13,'tier1':7,'tier2':4,'tier3':2,
        'interval':32,'default_remaining_guide_entries_before_role_filter':198,
        'VIP6_resolved':4,'VIP6_unresolved':0},'declared source counts mismatch')
    return True


class Profile:
    def __init__(self,*,root=None,read_bytes=None):
        self.root=Path(root if root is not None else ROOT).resolve()
        self._reader=read_bytes if read_bytes is not None else lambda p:p.read_bytes()
        def read(record):
            need(type(record)is dict and set(record)=={'file','bytes','sha256'}and type(record['bytes'])is int and record['bytes']>=0
                 and type(record['sha256'])is str and re.fullmatch('[0-9a-f]{64}',record['sha256'])is not None,'typed full reference required')
            given=Path(record['file']);need(not given.is_absolute()and '..'not in given.parts,'contained source path required')
            path=(self.root/given).resolve();need(path.is_relative_to(self.root),'source escapes root')
            raw=self._reader(path);need(type(raw)is bytes,'reader must return exact bytes')
            need(len(raw)==record['bytes']and sha256(raw).hexdigest()==record['sha256'],'source fingerprint mismatch: '+record['file'])
            return raw
        self.model=strict_json(read(MODEL_REF));self.report=strict_json(read(REPORT_REF))
        primary={key:read(row)for key,row in PRIMARY_REFS.items()}
        self.tables=tables_from_sources(primary);validate_document(self.model,self.report,self.tables)
        self.rare={r['card_id']:r for r in self.model['rare_tiers']}
        self.unavailable={r['card_id']for r in self.model['unavailable_interval']['cards']}
        # Only this top-level field is executable. NEVER traverse candidate_only.
        self.vip={r['card_id']:r for r in self.model['VIP6']['targets']if type(r['card_id'])is int}

    def query(self,card_id,vip6=False):
        need(integer(card_id),'card_id must be a positive signed32 int, never bool')
        need(type(vip6)is bool,'vip6 must be an explicit bool')
        rare=self.rare.get(card_id);entry=None
        # Dated exception outside the frozen 2026-11-01 Guide interval.
        if card_id==77:
            kind='currently_unobtainable'
            condition='2026-12-17 user clarification (docs/user-card-access.md): no direct acquisition. Random Hua Hun summon only, odds unknown.'
        elif vip6 and card_id in self.vip:
            kind='conditional_VIP6';entry=self.vip[card_id];condition='VIP6 scenario enabled; exact user-reported2888 offer candidate, current stock/odds Unknown'
        elif card_id in self.unavailable:
            kind='currently_unobtainable';condition='user-reported Guide88..119, except exact known VIP6 IDs in enabled scenario'
        elif rare:
            kind='rare_'+str(rare['user_tier']);entry=rare;condition=rare['tier_evidence']
        elif card_id in self.tables['guide']:
            kind='ordinary';condition='user default within Guide; combat role still unverified'
        else:
            kind='Unknown';condition='outside frozen Guide or undefined ID; no ordinary default'
        config=self.tables['cards'].get(card_id);owned=deepcopy(self.tables['owned_index'].get(card_id,[]))
        pending=bool(entry and entry['identity_mapping']=='unique_context_candidate_pending_identity_confirmation')
        return {'card_id':card_id,'vip6_scenario_enabled':vip6,
            'user_acquisition_layer':{'kind':kind,'numeric_tier':rare['user_tier']if rare else None,
                'condition':condition,'authority':'user_provided','drop_rates':None,'current_offer_verified':False},
            'identity':{'config_name':config['attributes']['Name']if config else None,
                'country_raw':int(config['attributes']['shili'])if config else None,
                'guide_ordinal_1based':self.tables['guide'].index(card_id)+1 if card_id in self.tables['guide']else None,
                'original_user_name':entry['user_name']if entry else None,
                'confidence':entry['identity_mapping']if entry else'Guide_interval_or_default_not_a_user_name_binding'if card_id in self.tables['guide']else'Unknown',
                'requires_identity_confirmation':pending,
                'additional_acquisition_input_permitted_from_this_mapping':False if pending or kind=='Unknown'else None},
            'current_owned':{'source':deepcopy(PRIMARY_REFS['owned']),'rows':owned,
                'frozen_window':deepcopy(self.tables['owned_window']),'frozen_native_profile':deepcopy(self.tables['owned_profile']),
                'existing_original_profile_not_removed_by_future_access_tier':True,
                'offline_source_bound_existing_inputs_available':bool(owned),'additional_level_or_stars_assumed':None},
            'role_and_legality':{'status':'Unknown','value':None,'server_legal':None,'battle_usable':None,
                'guide_listing_is_not_battle_permission':True,'raw_type':config['attributes']['type']if config else None},
            'application_scope':{'input_stage':'starting_deck_or_additional_development',
                'engine_generated_units':'governed separately by verified original producer/pool, not converted into owned/acquirable',
                'interpretation_authority':'root_researcher_interpretation_not_explicit_user_statement',
                'unknown_summon_pool_not_inferred':True},
            'source_refs':{'model':deepcopy(MODEL_REF),'report':deepcopy(REPORT_REF),'primary':deepcopy(PRIMARY_REFS)},
            'original_rule_provenance':'frozen personal constraints, not a native/drop-rate model',
            'input_Card14_constructed':False,'VIP_upgrade_or_purchase_authorized':False}


def query(card_id,vip6=False):
    return Profile().query(card_id,vip6)


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('card_id',type=int);parser.add_argument('--vip6',action='store_true')
    args=parser.parse_args(argv)
    try:answer=query(args.card_id,args.vip6)
    except AccessProfileError as error:parser.error(str(error))
    print(json.dumps(answer,ensure_ascii=False,indent=2,allow_nan=False))
    return 0


if __name__=='__main__':raise SystemExit(main())
