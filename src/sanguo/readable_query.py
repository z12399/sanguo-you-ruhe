"""Independent draft query extension; formal query/data and evidence axes stay intact."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from sanguo.native_evidence import NativeEvidenceError, strict_json, verified_bytes, local_path, unknown
from sanguo.query_facade import GameQuery, positive_id

ACCEPTED_MANIFESTS={'dabf62aba1d18d846e2fd044f6201a155f238201ec3d21fca8132def3032b149','ab00122a0cd62afd6d3d4a5c3010a95b12029d46fd210cbca15d063ab94abfaf'}
ACCEPTED_LIBRARY='31ee9c660dfabc1e324d89e23dcdbf4e2c4cb44eb49e5c0cd6c2079c2c0a1e4a'
MODULE_FINGERPRINT={'bytes':len(Path(__file__).read_bytes()),'sha256':sha256(Path(__file__).read_bytes()).hexdigest()}

def expect(ok,reason):
    if not ok:raise NativeEvidenceError(reason)

def row_identity(row):
    return {'attributes':deepcopy(row['attributes']),'ordered_param_nodes':deepcopy(row['ordered_param_nodes'])}

def accepted_review(review,prototype,criteria):
    # C207's independently frozen receipt uses its typed status/12-criteria
    # schema instead of the older verdict string; never synthesize a verdict.
    if prototype!=207:return str(review.get('verdict','')).startswith('accepted_')
    rows=review.get('criteria')
    return (review.get('kind')=='independent_C207_complete_selected48_full_twelve_criteria_acceptance'
        and type(review.get('prototype'))is int and review['prototype']==207
        and review.get('status')=='PASS_FULL_SELECTED48_TWELVE_CRITERIA'
        and review.get('full_selected_scope_accepted')is True
        and isinstance(rows,dict)and isinstance(criteria,dict)and len(rows)==len(criteria)==12
        and set(rows)==set(criteria)
        and all(isinstance(row,dict)and row.get('status')=='accepted_complete_selected_scope'
            and row.get('mechanism_evidence_sufficient')is True and row.get('remaining_blockers')==[]
            for row in rows.values()))

def selected_rows(spec,prototype):
    if prototype!=207:return spec['rows']
    rows=spec['rows'];expect(isinstance(rows,list),'invalid_C207_raw_row_list')
    projected=[]
    for raw in rows:
        expect(isinstance(raw,dict)and 'skill_id'not in raw and 'ordered_param_nodes'not in raw,'unexpected_C207_row_alias')
        text=raw.get('id');attrs=raw.get('attributes');children=raw.get('children')
        expect(type(text)is str and text.isascii()and text.isdecimal()and not text.startswith('0'),'invalid_C207_canonical_ID')
        expect(isinstance(attrs,dict)and raw.get('prototype')=='207'and attrs.get('ID')==text and attrs.get('Prototype')=='207','C207_raw_definition_identity_mismatch')
        expect(isinstance(children,list)and all(isinstance(n,dict)and type(n.get('tag'))is str and isinstance(n.get('attributes'),dict)for n in children),'invalid_C207_raw_children')
        row=deepcopy(raw);row['skill_id']=int(text)
        row['ordered_param_nodes']=[deepcopy(n)for n in children if n['tag'].startswith('param')]
        projected.append(row)
    return projected

class ReadableEvidenceIndex:
    """Only the explicitly selected IDs/rows, two source manifests and exact ELF."""
    def __init__(self,root,bindings,catalog):
        self.root=Path(root).resolve();self.catalog=catalog
        self.ledger=strict_json(verified_bytes(self.root,bindings['ledger']))
        expect(self.ledger.get('kind')=='selected125_Prototype_human_readable_acceptance_ledger','wrong_readable_ledger')
        families=self.ledger['families'];expect(len(families)==125,'readable_ledger_denominator_changed')
        self.families={r['prototype']:r for r in families}
        expect(len(self.families)==125 and all(type(k)is int for k in self.families),'invalid_ledger_family_identity')
        full={k for k,v in self.families.items()if v['full_spec_accepted']is True}
        expect(self.ledger['counts']['full_family_accepted']==len(full),'readable_ledger_count_mismatch')
        self.accepted={};self.skills={}
        for item in bindings['specifications']:
            expect(set(item)=={'prototype','source','configuration_manifests','independent_review'},'unexpected_readable_binding_field')
            prototype=item['prototype'];expect(type(prototype)is int and prototype in full and prototype not in self.accepted,'unaccepted_or_duplicate_readable_family')
            spec=strict_json(verified_bytes(self.root,item['source']))
            review=strict_json(verified_bytes(self.root,item['independent_review']))
            expect(accepted_review(review,prototype,spec.get('criteria')),'independent_complete_scope_review_required')
            proof=spec['acceptance'].get('independent_verdict',spec['acceptance'].get('independent_peer'))
            expect(proof is not None and proof['sha256']==item['independent_review']['sha256'],'independent_review_not_bound_to_this_spec')
            expect(spec.get('prototype')==prototype and spec.get('full_spec_accepted')is True and spec.get('spec_status')=='accepted_full_scope','spec_not_full_selected_accepted')
            expect(len(spec['criteria'])==12 and all(x.get('status')=='Accepted_full_scope' for x in spec['criteria'].values()),'twelve_accepted_criteria_required')
            family=self.families[prototype]
            expect(family['spec_file']==item['source']['file'],'ledger_spec_source_path_mismatch')
            ids=spec['scope']['selected_skill_ids'];rows=selected_rows(spec,prototype)
            expect(all(type(i)is int and 0<i<1<<31 for i in ids)and len(set(ids))==len(ids),'invalid_selected_SkillID_domain')
            expect(set(ids)==set(family['selected_skill_ids'])=={r['skill_id']for r in rows} and len(rows)==len(ids)==spec['scope']['selected_skill_count'],'selected_ID_scope_mismatch')
            manifests={r['sha256']:deepcopy(r)for r in item['configuration_manifests']}
            expect(len(manifests)==len(item['configuration_manifests'])==2 and set(manifests)==ACCEPTED_MANIFESTS,'two_exact_source_manifests_required')
            for r in manifests.values():verified_bytes(self.root,r)
            expect(spec['scope']['manifest']['sha256']in manifests,'spec_primary_manifest_not_bound')
            lib=spec['scope'].get('native_ELF_sha256',spec['scope'].get('library_sha256'))
            expect(lib==ACCEPTED_LIBRARY,'unaccepted_native_library_scope')
            record={'source':deepcopy(item['source']),'independent_review':deepcopy(item['independent_review']),'manifests':manifests,'library_sha256':lib,'spec':spec}
            self.accepted[prototype]=record
            for row in rows:
                identifier=row['skill_id'];expect(identifier not in self.skills,'selected_ID_in_multiple_accepted_families')
                expect(row['attributes'].get('ID')==str(identifier)and row['attributes'].get('Prototype')==str(prototype),'selected_definition_identity_mismatch')
                self.skills[identifier]=(prototype,row)
            # On either supported manifest, match every selected raw attribute and
            # ordered param child. ID/prototype equality alone is insufficient.
            if catalog.provenance['manifest_sha256']in manifests:
                for row in rows:
                    current=catalog.skills.get(str(row['skill_id']))
                    expect(current is not None,'selected_definition_absent_from_catalog')
                    expect(current['attributes']==row['attributes']and [n for n in current['children']if n['tag'].startswith('param')]==row['ordered_param_nodes'],'selected_definition_row_mismatch')
        expect(set(self.accepted)==full,'accepted_ledger_specs_not_fully_bound')

    def _scope(self,record):
        manifest=self.catalog.provenance['manifest_sha256'];library=self.catalog.native['source']['lib_sha256']
        if manifest not in record['manifests']:return unknown('此配置manifest不在兩份已接受來源內；相同ID或Prototype不繼承驗收')
        if library!=record['library_sha256']:return unknown('原生ELF版本不同，不能沿用完整可讀規格驗收')
        return {'configuration_manifest':deepcopy(record['manifests'][manifest]),'native_ELF_sha256':library,'server_equivalence_verified':False,'effective_runtime_skill_vector_verified':False}

    def prototype(self,identifier):
        positive_id(identifier)
        if identifier not in self.accepted:
            family=self.families.get(identifier)
            return unknown('此Prototype未取得完整selected-family可讀規格驗收；factory/exec或局部測試不等於完整',prototype=identifier,ledger_status=family['spec_status']if family else 'outside_selected_125_ledger',accepted_full_family_count=len(self.accepted),total_selected_families=125)
        record=self.accepted[identifier];scope=self._scope(record)
        if scope.get('status')=='Unknown':return {**scope,'prototype':identifier}
        return {'status':'accepted_readable','prototype':identifier,'acceptance_unit':'exact_selected_definition_family','scope':scope,'source':deepcopy(record['source']),'independent_review':deepcopy(record['independent_review']),'specification':deepcopy(record['spec']),'whole_game_verified':False,'formal_rule_status_modified':False}

    def skill(self,identifier):
        positive_id(identifier)
        if identifier not in self.skills:return unknown('此精確SkillID未包含於已接受selected rows；不依同Prototype自動升格',skill_id=identifier)
        prototype,row=self.skills[identifier];record=self.accepted[prototype];scope=self._scope(record)
        if scope.get('status')=='Unknown':return {**scope,'skill_id':identifier,'prototype':prototype}
        current=self.catalog.skill(identifier)
        if current['attributes']!=row['attributes']or [n for n in current['children']if n['tag'].startswith('param')]!=row['ordered_param_nodes']:
            raise NativeEvidenceError('selected_definition_changed_after_query_initialization')
        return {'status':'accepted_readable','skill_id':identifier,'prototype':prototype,'scope':scope,'selected_definition':deepcopy(row),'source':deepcopy(record['source']),'independent_review':deepcopy(record['independent_review']),'criteria':deepcopy(record['spec']['criteria']),'complete_family_spec_query':{'kind':'prototype','identifier':prototype},'all_runtime_combinations_verified':False,'server_or_live_effect_validation':False}

class ReadableGameQuery(GameQuery):
    def __init__(self,catalog,root,bindings_path):
        root=Path(root).resolve();raw=local_path(root,bindings_path).read_bytes();bindings=strict_json(raw)
        expect(set(bindings)=={'schema_version','kind','base_query_bindings','implementation_parent_sources','ledger','specifications','acquisition_override','limits'}and bindings['schema_version']=='1.0-readable-draft'and bindings['kind']=='accepted_readable_query_extension_bindings','unsupported_readable_query_bindings')
        verified_bytes(root,bindings['base_query_bindings'])
        expect(isinstance(bindings['implementation_parent_sources'],list) and [r.get('file') for r in bindings['implementation_parent_sources']]==['src/sanguo/query_facade.py','src/sanguo/native_evidence.py'],'exact_two_parent_sources_required')
        for r in bindings['implementation_parent_sources']:verified_bytes(root,r)
        super().__init__(catalog,root,bindings['base_query_bindings']['file'])
        self.extension_bindings=deepcopy(bindings)
        self.extension_source={'file':bindings_path,'bytes':len(raw),'sha256':sha256(raw).hexdigest()}
        self.readable=ReadableEvidenceIndex(root,bindings,catalog)
        override=bindings['acquisition_override']
        if override is not None:
            value=strict_json(verified_bytes(root,override))
            expect(value.get('kind')in {'saturday_boss_acquisition_source_model_v7','saturday_boss_acquisition_source_model_v8'},'unsupported_current_acquisition_override')
            expect(value['scope'].get('server_equivalence_verified')is False,'server_acquisition_scope_not_supported')
            self.acquisition=value;self.bindings=deepcopy(self.bindings);self.bindings['acquisition']=deepcopy(override)
        self.implementation_sources.append({'file':Path(__file__).resolve().relative_to(root).as_posix(),**MODULE_FINGERPRINT})

    def _envelope(self,payload):
        answer=super()._envelope(payload)
        answer['readable_extension_bindings']=deepcopy(self.extension_source)
        answer['source_resolution']={'base_query_bindings':deepcopy(self.extension_bindings['base_query_bindings']),'acquisition_override':deepcopy(self.extension_bindings['acquisition_override']),'accepted_readable_family_count':len(self.readable.accepted),'total_selected_families':125,'native_subclause_count_unchanged':len(self.layer.subclauses)}
        return answer

    def acquisition_hint(self,card_id):
        result=super().acquisition_hint(card_id);observed=[]
        for label,view in self.acquisition.get('phantom_typed_current_views',{}).items():
            for row in view['typed_reward_rows']:
                reward=row['typed_reward']
                if reward.get('domain')not in {'Card','CardPiece'}or reward.get('card_id')!=card_id:continue
                if not row['active_display_test_gt_zero']or reward.get('count',0)<=0:continue
                observed.append({'view':label,'source':deepcopy(view['source']),'capture_window_utc':deepcopy(view['source_capture_window_utc']),'mode_raw':view['mode_raw'],'reward':deepcopy(reward),'configuration_bindings':deepcopy(row['configuration_bindings']),'prices_yuanbao_signed':deepcopy(view['prices_yuanbao_signed']),'awarded_or_owned':None,'all_future_pool_or_probability':None})
        result['observed_typed_current_view_rewards']=observed
        result['current_view_scope']='採集時點的當期typed列；不表示此刻仍有貨、抽得、免費或全部未來池'
        return result

    def skill(self,skill_id):
        result=super().skill(skill_id)
        if 'configuration'in result:
            result['accepted_readable']=self.readable.skill(skill_id)
            binding=self.acquisition.get('typed_Inscription_SkillConfig_bindings',{}).get(str(skill_id))
            if binding is not None:result['typed_Inscription_display_configuration_binding']=deepcopy(binding)
        return result

    def query(self,kind,identifier,**kwargs):
        expect(kind=='card' or not kwargs,'unexpected_non_card_query_options')
        if kind=='prototype':
            expect(not kwargs,'prototype_query_has_no_star_or_other_options')
            return self._envelope(self.readable.prototype(identifier))
        return super().query(kind,identifier,**kwargs)
