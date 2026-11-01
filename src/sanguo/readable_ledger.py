"""Exact-pin selected125 ledger materialization; full historical files stay intact.

Only the ledger's storage format changes. Family acceptance still requires the
existing query's exact specification/independent-review domain validation.
"""
from copy import deepcopy
from hashlib import sha256
import json
from pathlib import Path

from sanguo.native_evidence import strict_json,verified_bytes,NativeEvidenceError

FULL='selected125_Prototype_human_readable_acceptance_ledger'
DELTA='selected125_Prototype_acceptance_ledger_delta'
CRITERIA={'version_and_selected_ID_scope','constructor_and_initialization',
    'trigger_and_queue_order','conditions_and_ConditionStar','targets_and_source_identity',
    'all_selected_params_and_numeric_policy','duration_expiry_reentry_and_stacking',
    'resistance_bypass_dispel_and_cross_effects','randomness_and_candidate_order',
    'native_differential_branch_cases','complete_battle_and_checkpoint_regression',
    'independent_full_scope_review'}
IMMUTABLE={'prototype','selected_skill_row_count','selected_skill_ids','native_constructor_classes',
    'names_are_not_semantics','parameter_shapes','parameter_literal_domains',
    'Condition_literals','ConditionStar_literals','Summon_literals'}
PROTECTED={'kind','schema_version','scope','acceptance_unit','counts','schema','families'}

def require(ok,message):
    if not ok:raise NativeEvidenceError(message)

def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')

def digest(value):return sha256(canonical(value)).hexdigest()

def counts_for(families):
    require(type(families)is list and len(families)==125,'ledger_selected125_required')
    require(all(type(row)is dict and type(row.get('prototype'))is int and row['prototype']>0 for row in families),'typed_ledger_family_rows')
    require(len({r['prototype']for r in families})==125,'unique_ledger_Prototype_required')
    for row in families:
        require(type(row.get('full_spec_accepted'))is bool,'typed_ledger_acceptance_flag')
        if row['full_spec_accepted']:
            require(row.get('spec_status')=='accepted_full_scope','accepted_flag_status_mismatch')
            criteria=row.get('criteria')
            require(type(criteria)is dict and set(criteria)==CRITERIA,'twelve_ledger_criteria_required')
            require(all(type(c)is dict and c.get('status')=='Accepted_full_scope'
                and c.get('remaining')==[] and type(c.get('source_refs'))is list and c['source_refs']
                for c in criteria.values()),'accepted_criteria_cannot_remain_unknown_or_sourceless')
        else:
            require(row.get('spec_status')in {'not_audited','draft_partial','ready_for_full_peer'},'unaccepted_flag_status_mismatch')
    accepted=sum(row['full_spec_accepted']for row in families)
    not_audited=sum(row['spec_status']=='not_audited'for row in families)
    return {'full_family_accepted':accepted,'total_selected_families':125,
        'draft_partial':125-accepted-not_audited,'not_audited_under_this_new_checklist':not_audited}

def load_acceptance_ledger(root,reference,*,max_depth=125):
    root=Path(root).resolve()
    require(type(max_depth)is int and 1<=max_depth<=125,'bounded_ledger_delta_depth')
    active=set()
    def walk(pin,depth):
        require(depth<=max_depth,'ledger_delta_depth_exceeded')
        require(type(pin)is dict and set(pin)=={'file','bytes','sha256'},'exact_ledger_reference_required')
        raw=verified_bytes(root,pin)
        identity=(pin['file'],pin['sha256'])
        require(identity not in active,'ledger_delta_cycle')
        active.add(identity)
        try:
            value=strict_json(raw)
            require(type(value)is dict,'typed_ledger_required')
            if value.get('kind')==FULL:
                require(canonical(value.get('counts'))==canonical(counts_for(value.get('families'))),'full_ledger_counts_not_derived')
                return value
            require(value.get('kind')==DELTA and value.get('schema_version')=='1.0-delta','supported_ledger_format_required')
            require(set(value)=={'kind','schema_version','parent','family_updates','metadata_updates',
                'expected_counts','materialized_sha256'},'exact_ledger_delta_fields_required')
            parent=deepcopy(walk(value['parent'],depth+1))
            updates=value['family_updates']
            require(type(updates)is list and 1<=len(updates)<=125,'nonempty_bounded_ledger_updates')
            by_id={row['prototype']:i for i,row in enumerate(parent['families'])}
            seen=set()
            for update in updates:
                require(type(update)is dict and set(update)=={'prototype','before_sha256','after'},'exact_family_update_fields')
                identifier=update['prototype']
                require(type(identifier)is int and identifier in by_id and identifier not in seen,'existing_unique_Prototype_update')
                seen.add(identifier)
                old=parent['families'][by_id[identifier]]
                require(update['before_sha256']==digest(old),'exact_previous_family_required')
                new=strict_json(verified_bytes(root,update['after']))
                require(type(new)is dict and all(key in new and key in old for key in IMMUTABLE)
                    and canonical({key:new[key]for key in IMMUTABLE})==canonical({key:old[key]for key in IMMUTABLE}),
                    'selected_family_identity_and_scope_immutable')
                require(old.get('full_spec_accepted')is not True or canonical(new)==canonical(old),
                    'already_accepted_family_row_immutable')
                parent['families'][by_id[identifier]]=new
            metadata=value['metadata_updates']
            require(type(metadata)is dict and not(PROTECTED&set(metadata)),'protected_ledger_global_fields')
            parent.update(deepcopy(metadata))
            parent['counts']=counts_for(parent['families'])
            require(canonical(value['expected_counts'])==canonical(parent['counts']),'declared_delta_counts_not_derived')
            require(value['materialized_sha256']==digest(parent),'exact_materialized_ledger_required')
            return parent
        finally:active.remove(identity)
    return walk(reference,1)
