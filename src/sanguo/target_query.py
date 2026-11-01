"""Portable, source-bound focused-target lookup. No battle executor is imported."""

from copy import deepcopy
import csv
from hashlib import sha256
import io
import math
from pathlib import Path
import re

from .native_evidence import NativeEvidenceError, local_path, pointer, strict_json, verified_bytes
from . import target_mechanism_extensions as mechanism_extensions

BINDING = "models/boss-target-query-binding-20261102-v3.json"
IMPLEMENTATIONS = {"src/sanguo/target_query.py", "src/sanguo/target_mechanism_extensions.py", "src/sanguo/query.py",
                   "src/sanguo/native_evidence.py", "src/sanguo/data.py", "src/sanguo/game_catalog.py"}
LEGACY_IMPLEMENTATIONS = {f"src/sanguo/{name}.py" for name in ["manifest_domains", "manifest_readable_query",
    "readable_query", "query_facade", "native_evidence", "readable_ledger", "application_query", "observed_player_inputs"]}
SLOTS = {"scenario", "lineup", "cost", "D_t", "assumptions", "known_primary",
         "conditional_points", "acceptance", "mechanism", "execution_epoch"}
TARGETS = {"GuildBossLevelInfo:1100", "GuildBossLevelInfo:1101"} | {
    f"SpecialBossLevelInfo:{i}" for i in [1000, 1001, 1002, 1003, 1004, 1005, 1010, 1011, 1012, 1013, 1014, 1015]}


def require(ok, reason):
    if not ok:
        raise NativeEvidenceError(reason)


def finite(value):
    if isinstance(value, float):
        require(math.isfinite(value), "target_nonfinite_number")
    elif isinstance(value, dict):
        for item in value.values():
            finite(item)
    elif isinstance(value, list):
        for item in value:
            finite(item)


def identifier(value):
    if isinstance(value, str):
        require(re.fullmatch(r"[1-9][0-9]*", value) is not None, "canonical_positive_decimal_target_required")
        value = int(value)
    require(type(value) is int and 0 < value < 1 << 31, "positive_signed32_target_required")
    return value

PREVIOUS_INDEX = {'file': 'models/boss-target-query-index-20261102-v1.json', 'bytes': 72949, 'sha256': 'ad58140605b26c51886aaa2011c16456956229cf30e36cb52bd10ef413d5afcb'}
PREVIOUS_LEDGER = {'file': 'models/boss-focus-conditional-ledger-20261102-v2.json', 'bytes': 289258, 'sha256': '97cecf3770229a1bcb93a4cdf5bc618d9931bb8631d49cf4d64d182841b00ada'}
EXECUTED_V7 = {'file': 'models/boss-rotation-cli-binding-v7.json', 'bytes': 37484, 'sha256': 'fd6c6666425c2c8afe2ac2f6ef1adfae4cab2053080debabd795612a860109b1'}

"""Source fragment inserted into target_query.py; never imported on its own."""

import json

NATIVE_TARGETS = {f"SpecialBossLevelInfo:{i}" for i in (1000,1001,1002,1003,1004,1005,1010,1011,1012,1013,1014)}
BASELINE_CONDITIONAL = {"GuildBossLevelInfo:1100","GuildBossLevelInfo:1101","SpecialBossLevelInfo:1015"}
ACCEPTANCE_AXES = ["owned_process_terminal_exit0","frozen_request_sources_exact","true_main_and_CP_terminal",
    "whole_cold_config_restore","all_eight_semantics_equal","original_decoder_stream_complete",
    "Card14_BP_RNG_clock_commands_readbacks","unique_original_primary_vector_identity",
    "combined_budget_and_no_unsupported_failure","derived_reports_refs_and_projection_equal","review_complete"]


def accepted_native_rows(cohort):
    require(type(cohort)is dict and type(cohort.get("schema_version"))is int and cohort["schema_version"]==1 and cohort.get("kind")=="saved_native_cohort_typed_acceptance_v1","native_cohort_kind")
    require(cohort.get("required_acceptance_axes")==ACCEPTANCE_AXES,"native_acceptance_axes_contract")
    rows=cohort.get("targets")
    require(type(rows)is list and len(rows)==11 and all(type(r)is dict for r in rows),"native_cohort_exact11_rows")
    require({r.get("target_key")for r in rows}==NATIVE_TARGETS,"native_cohort_exact11_identities")
    accepted=[]
    for i,row in enumerate(rows):
        require(row.get("classification")in {"accepted_conditional","pending_review","rejected"},"native_classification_required")
        axes=row.get("acceptance_axes")
        require(type(axes)is dict and set(axes)==set(ACCEPTANCE_AXES)and all(type(v)is bool for v in axes.values()),"native_axes_exact_typed_bools")
        if row["classification"]!="accepted_conditional":continue
        require(all(axes.values()),"native_acceptance_requires_all_axes")
        require(row.get("execution_binding")==EXECUTED_V7,"native_execution_epoch_must_be_exact_v7")
        owner=row["owner_terminal"]
        require(type(owner.get("returncode"))is int and owner["returncode"]==0 and owner.get("exit_identity_verified")is True,"native_owned_terminal_required")
        frozen=row["frozen_inputs"]
        require(frozen.get("canonical_body_exact")is True and frozen.get("runtime_encoded_exact")is True and frozen.get("metadata_only_rebase")==["scenario_file"],"native_frozen_body_and_locator_required")
        ends=row["native_ends"]
        require(type(ends.get("main"))is int and ends["main"]==1 and type(ends.get("CP"))is int and ends["CP"]==1 and ends.get("original_terminal_each")is True,"native_main_whole_CP_ends_required")
        cp=row["whole_CP"]
        require(all(cp.get(k)is True for k in ("compressed_all_bytes_equal","decompressed_all_bytes_equal","all8_typed_equal"))and cp.get("all_guest_end_memory_bytes_compared")is False,"native_whole_semantics_not_all_guest_memory")
        streams=row["streams"]
        require(type(streams.get("whole_CP_first_difference_before_decision_count"))is int and streams["whole_CP_first_difference_before_decision_count"]==1
                and streams.get("whole_CP_first_difference_before_decision")is None and streams.get("generic_failure_null_is_CP_verdict")is False
                and streams.get("four_original_streams_preserved")is True,"native_journal_and_stream_verdict_required")
        primary=row["primary"]
        require(primary.get("pointer_binding_verified_not_exported")is True and primary.get("adds_and_spawns_excluded_from_primary")is True,"native_original_primary_identity_required")
        require(row["budget"].get("no_unsupported_failure_reported")is True,"native_no_unsupported_failure_required")
        derived=row["derived"]
        require(all(derived.get(k)is True for k in ("metrics_exact","curve_JSON_and_CSV_exact","conditional_score_exact","full_assumptions_exact","full_curve_envelope_exact","full_summary_exact")),"native_derived_artifacts_exact_required")
        scope=row["scope"]
        require(scope.get("certified_gross")is None and scope.get("server_score")is None and scope.get("formal_input_accepted")is False and scope.get("whole_game_verified")is False,"native_no_formal_gross_server_promotion")
        base=row["BASE"]
        require(base.get("observation")in {"empty","nonempty"}and type(base.get("count"))is int and base["count"]>=0,"native_BASE_domain_required")
        if base["observation"]=="empty":
            require(base["count"]==0 and base.get("known_settled_candidate")is None,"native_empty_BASE_must_be_Unknown_not_zero")
        else:
            require(base["count"]>0 and type(base.get("known_settled_candidate"))is int and base["known_settled_candidate"]>=0,"native_nonempty_BASE_known_quantity_required")
        accepted.append((i,row))
    keys={r["target_key"]for _,r in accepted}
    require(type(cohort.get("accepted_target_keys"))is list and len(cohort["accepted_target_keys"])==len(keys)and set(cohort["accepted_target_keys"])==keys,"native_cohort_accepted_list_mismatch")
    return accepted


def native_result_contract(row,result,prepared):
    key=row["target_key"];cid=int(key.split(":")[1]);p=result["provenance"]
    originals=p["original_artifacts"]
    require(type(originals)is dict and set(originals)=={"summary","curve","conditional_score","assumptions"},"native_original_artifact_ref_set")
    docs={"summary":{k:v for k,v in result.items()if k not in {"curve_data","conditional_score_data","assumptions_data","provenance"}},
          "curve":result["curve_data"],"conditional_score":result["conditional_score_data"],"assumptions":result["assumptions_data"]}
    for field,value in docs.items():
        source=originals[field]
        require(type(source)is dict and set(source)=={"file","bytes","sha256"}and type(source["file"])is str
                and type(source["bytes"])is int and source["bytes"]>0 and type(source["sha256"])is str
                and re.fullmatch('[0-9a-f]{64}',source["sha256"])is not None,"native_original_artifact_exact_ref")
        # These original files were written with runtime.encoded. Reconstruct the
        # full original bytes without following their ignored-output locators.
        raw=(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf-8')
        require(len(raw)==source["bytes"]and sha256(raw).hexdigest()==source["sha256"],"native_embedded_source_fingerprint_mismatch:"+field)
    require(originals["summary"]==row["derived"]["summary"],"native_summary_source_not_peer_bound")
    require(originals["curve"]==result["curve"]and originals["conditional_score"]==result["conditional_score_file"]and originals["assumptions"]==result["assumptions"],"native_embedded_source_ref_not_original_summary_bound")
    require(result.get("server_score_formula")is None,"native_server_formula_must_remain_Unknown")
    require(result.get("resource")=="SpecialBossLevelInfo"and type(result.get("config_id"))is int and result["config_id"]==cid and p.get("target_key")==key,"native_result_target_mismatch")
    require(result.get("status")=="native_terminal_and_CP_complete"and result.get("whole_CP_observed_semantics_equal")is True,"native_result_report_not_complete")
    require(p.get("execution_epoch")==EXECUTED_V7 and p.get("input_scenario")==prepared["slots"]["scenario"]["selection"]["source"]
            and p.get("input_scenario")==row["frozen_inputs"]["original_scenario"],"native_result_scenario_epoch_mismatch")
    require(p["original_artifacts"]["summary"]==row["derived"]["summary"],"native_result_peer_summary_join_mismatch")
    require(p.get("effective_scenario")==row["frozen_inputs"]["effective_scenario"]and p.get("actual_full_request")==row["frozen_inputs"]["actual_request"],"native_result_peer_request_join_mismatch")
    require(p.get("request_equal_frozen_prepare_except_effective_locator")is True and p.get("input_effective_canonical_equal")is True,"native_result_body_rebase_mismatch")
    order=p.get("frozen_lineup")
    require(type(order)is list and len(order)==6 and len(set(order))==6 and all(type(v)is str and re.fullmatch(r"card[1-9][0-9]*",v)for v in order)
            and type(p.get("frozen_cost"))is int and p["frozen_cost"]==123,"native_result_full_six_cost_required")
    require(p.get("input_expected_primary_CardID")==row["primary"]["CardID"]and p.get("input_primary_original_up_vector_index")==row["primary"]["original_initial_vector_index"],"native_result_primary_binding_mismatch")
    require(type(result["curve_data"].get("rows"))is list and result["curve_data"]["rows"],"native_result_complete_curve_required")
    base=row["BASE"];quantity=result.get("primary_known_quantities")
    require(result["conditional_score_data"].get("primary_comparison_interval")==row.get("conditional_points_hypothesis_interval"),"native_result_peer_score_projection_mismatch")
    if base["observation"]=="empty":
        require(quantity is None,"native_empty_primary_summary_must_remain_null")
    else:
        require(type(quantity)is dict and type(quantity.get("base_calls"))is int and quantity["base_calls"]==base["count"]
                and type(quantity.get("known_settled_candidate_subtotal"))is int and quantity["known_settled_candidate_subtotal"]==base["known_settled_candidate"],"native_known_primary_not_exact_source")
    require(result.get("certified_primary_gross")is None and result.get("certified_all_enemy_gross")is None,"native_result_no_gross_upgrade")


def native_case(row,result_ref,cohort_ref,index,prepared,runtime_sha):
    def selected(source,path):return {"selection":{"source":deepcopy(source),"pointer":path}}
    def empty(reason):return {"status":"Unknown","value":None,"reason":reason}
    slots=deepcopy(prepared["slots"])
    slots.update(cost=selected(result_ref,"/provenance/frozen_cost"),D_t=selected(result_ref,"/curve_data/rows"),
                 assumptions=selected(result_ref,"/assumptions_data"),acceptance=selected(cohort_ref,f"/targets/{index}/classification"),
                 mechanism=selected(result_ref,"/provenance"),execution_epoch=selected(EXECUTED_V7,""))
    is_empty=row["BASE"]["observation"]=="empty"
    if is_empty:
        slots["known_primary"]=empty("Independent review observed no original-primary BASE transactions; no source quantity/pointer or server-zero is fabricated.")
        slots["conditional_points"]=empty("No observed original-primary BASE quantity; no numeric score projection is promoted from an empty domain.")
    else:
        slots["known_primary"]=selected(result_ref,"/primary_known_quantities/known_settled_candidate_subtotal")
        slots["conditional_points"]=selected(result_ref,"/conditional_score_data/primary_comparison_interval")
    return {"case_id":f"special{row['target_key'].split(':')[1]}-held-six-v7-reviewed","target_key":row["target_key"],"kind":"baseline",
            "execution_status":"reviewed_main_full_CP","comparison_scope":"complete_six_card_comparison","manifest_sha256":runtime_sha,
            "scenario_role":"frozen_scenario_or_recorded_training_reference","slots":slots,
            "known_primary_quantity_semantics":"Unknown"if is_empty else"known_primary_settled_candidate_not_certified_gross"}


def root_acceptance_contract(adoption,peer_ref,accepted,results):
    require(type(adoption)is dict and type(adoption.get("schema_version"))is int and adoption["schema_version"]==1 and adoption.get("kind")=="root_adopted_conditional_native_cohort","native_root_adoption_kind")
    require(adoption.get("peer_review")==peer_ref and adoption.get("execution_binding")==EXECUTED_V7,"native_root_peer_execution_pair")
    keys={row["target_key"]for _,row in accepted}
    declared=adoption.get("accepted_target_keys")
    require(type(declared)is list and len(declared)==len(keys)and set(declared)==keys,"native_root_peer_accepted_set_mismatch")
    rows=adoption.get("targets")
    require(type(rows)is list and len(rows)==len(keys)and all(type(row)is dict for row in rows)and {row.get("target_key")for row in rows}==keys,"native_root_exact_accepted_rows")
    rootrows={row["target_key"]:row for row in rows}
    for i,peer in accepted:
        row=rootrows[peer["target_key"]]
        public,result=results[peer["target_key"]]
        require(row.get("classification")=="accepted_conditional"and row.get("root_checks_all_passed")is True,"native_root_acceptance_required")
        require(row.get("public_result")==public and row.get("peer_selection")=={"source":peer_ref,"pointer":f"/targets/{i}"},"native_root_public_result_peer_selection_mismatch")
        require(row.get("source_scenario")==peer["frozen_inputs"]["original_scenario"]and row.get("actual_request")==peer["frozen_inputs"]["actual_request"]and row.get("effective_scenario")==peer["frozen_inputs"]["effective_scenario"],"native_root_peer_input_join_mismatch")
        require(row.get("original_primary")==peer["primary"]and row.get("primary_BASE_observation")==peer["BASE"]["observation"],"native_root_peer_primary_join_mismatch")
        require(row.get("known_primary_quantities")==result.get("primary_known_quantities")and row.get("conditional_points_hypothesis_interval")==peer.get("conditional_points_hypothesis_interval"),"native_root_peer_quantity_join_mismatch")
        require(row.get("formal_server_input_accepted")is False and row.get("certified_gross")is None and row.get("server_score_formula")is None,"native_root_no_formal_server_gross_upgrade")
        review=row.get("root_recheck")
        require(type(review)is dict and set(review)=={"file","bytes","sha256"}and type(review["file"])is str and review["file"].startswith("outputs/")
                and type(review["bytes"])is int and review["bytes"]>0 and type(review["sha256"])is str and re.fullmatch('[0-9a-f]{64}',review["sha256"])is not None,"native_root_recheck_exact_metadata_required")
    counts=adoption.get("counts")
    require(type(counts)is dict and counts.get("baseline_conditional_target_keys")==sorted(BASELINE_CONDITIONAL)
            and all(type(counts.get(k))is int for k in ("new_conditional_targets","conditional_union","formal","total"))
            and counts["new_conditional_targets"]==len(keys)and counts["conditional_union"]==3+len(keys)and counts["formal"]==0 and counts["total"]==14,"native_root_counts_mismatch")


def successor_projection(previous_index,previous_ledger,cohort,cohort_ref,results,root_ref,root_adoption):
    """Pure materialization; IO verification belongs to the provider/generator caller."""
    accepted=accepted_native_rows(cohort)
    accepted_keys={r["target_key"]for _,r in accepted}
    require({r["target_key"]for r in previous_ledger["targets"]if r["conditional_CLI_reproducible"]}==BASELINE_CONDITIONAL,"native_predecessor_baseline3_changed")
    require(set(results)==accepted_keys,"native_results_must_match_accepted_targets_exactly")
    require(len(previous_index["cases"])==21,"native_predecessor21_cases_required")
    ledger=deepcopy(previous_ledger)
    ledger["counts"]["conditional_CLI_reproducible"]=3+len(accepted_keys)
    historical_fields=("status","next_targets_pending_not_counted","prepared_update","root_acceptance_scope")
    ledger["inherited_v2_scope_not_current"]={field:deepcopy(previous_ledger[field])for field in historical_fields}
    ledger["status"]=f"conditional{3+len(accepted_keys)}_selected_inputs_accepted_formal0_pending_new{11-len(accepted_keys)}"
    ledger["next_targets_pending_not_counted"]=[key for key in previous_ledger["next_targets_pending_not_counted"]if key not in accepted_keys]
    ledger["prepared_update"]={"parent_ledger":deepcopy(PREVIOUS_LEDGER),"profile":"runtime_candidate","prepared_targets_total":11,
        "accepted_native_targets":len(accepted_keys),"prepared_pending_acceptance":11-len(accepted_keys),"conditional_count_change":len(accepted_keys),
        "formal_count_change":0,"new_native_runs_by_codegen":0,"executed_binding":deepcopy(EXECUTED_V7),
        "reviewed_cohort":deepcopy(cohort_ref),"root_adoption":deepcopy(root_ref),
        "meaning":"Current selected-input main/wholeCP acceptance only. Original prepared statements are preserved in inherited_v2_scope_not_current and per-field historical_before_native_acceptance; server input/legal/score verification remains separate."}
    ledger["root_acceptance_scope"]={"formal":0,"conditional":3+len(accepted_keys),"total":14,"new_accepted_targets":len(accepted_keys),
        "pending_new_prepared_targets":11-len(accepted_keys),"C":"11/125","A_H":"0/8","server_score":None,"certified_gross":None,
        "formal_server_input_accepted":False,"scope":"Only the jointly peer/root reviewed frozen v7 input cases; raw profiles and all formal/server booleans remain unchanged."}
    cases=[]
    runtime_sha=previous_ledger["source_pins"]["runtime_candidate_manifest"]["sha256"]
    for i,row in accepted:
        prepared=[c for c in previous_index["cases"]if c["target_key"]==row["target_key"]and c["kind"]=="prepared"]
        require(len(prepared)==1,"native_original_prepared_case_required")
        ref,result=results[row["target_key"]]
        native_result_contract(row,result,prepared[0])
        cases.append(native_case(row,ref,cohort_ref,i,prepared[0],runtime_sha))
        target=next(r for r in ledger["targets"]if r["target_key"]==row["target_key"])
        require(target["formal_focused_input_accepted"]is False and target["conditional_CLI_reproducible"]is False,"native_only_prepared_target_promotion")
        target.update(conditional_CLI_reproducible=True,conditional_status="one_frozen_v7_normal_main_whole_CP_independently_accepted",
                      remaining_conditional_blockers=[],last_native_result={"source":deepcopy(ref),"pointer":""},
                      reviewed_native_cohort={"source":deepcopy(cohort_ref),"pointer":f"/targets/{i}"})
        root_index=next(j for j,r in enumerate(root_adoption["targets"])if r["target_key"]==row["target_key"])
        peer_selection={"source":deepcopy(cohort_ref),"pointer":f"/targets/{i}"}
        root_selection={"source":deepcopy(root_ref),"pointer":f"/targets/{root_index}"}
        for field in ("enemy_Card14","enemy_BP_strategy","tuple","limit","route","RNG_clock_control_own_input","special_cards_summons"):
            value=target["input_fields"][field]
            before=deepcopy(value)
            value["historical_before_native_acceptance"]=before
            value.update(state="selected_runtime_candidate_input_native_main_wholeCP_accepted",missing=[],
                         native_acceptance_selections=[deepcopy(peer_selection),deepcopy(root_selection)])
            value.pop("shared_pending_group",None)
    ledger["native_cohort_successor"]={"predecessor_ledger":deepcopy(PREVIOUS_LEDGER),"predecessor_index":deepcopy(PREVIOUS_INDEX),
        "reviewed_cohort":deepcopy(cohort_ref),"root_adoption":deepcopy(root_ref),"execution_binding":deepcopy(EXECUTED_V7),"accepted_target_keys":[r["target_key"]for _,r in accepted],
        "pending_or_rejected_target_keys":[r["target_key"]for r in cohort["targets"]if r["classification"]!="accepted_conditional"],
        "inherited_v2_root_fields_are_historical":True,"raw_profiles_and_formal_booleans_preserved":True,
        "formal_input_accepted":False,"server_gross_score_or_legality_promoted":False}
    return ledger,cases,accepted


def _native_successor(self,index):
    value=index["successor"]
    require(type(value)is dict and set(value)=={"predecessor_index","predecessor_ledger","execution_binding","reviewed_cohort","root_adoption","results"},"native_successor_shape")
    require(value["predecessor_index"]==PREVIOUS_INDEX and value["predecessor_ledger"]==PREVIOUS_LEDGER and value["execution_binding"]==EXECUTED_V7,"native_successor_exact_predecessors")
    previous_index=self._json(value["predecessor_index"]);previous_ledger=self._json(value["predecessor_ledger"])
    cohort=self._json(value["reviewed_cohort"])
    self._bytes(value["execution_binding"])
    require(type(value["results"])is list and all(type(r)is dict and set(r)=={"target_key","source"}for r in value["results"]),"native_successor_result_refs")
    results={}
    for row in value["results"]:
        require(row["target_key"]not in results,"native_duplicate_result_target")
        results[row["target_key"]]=(row["source"],self._json(row["source"]))
    adoption=self._json(value["root_adoption"])
    root_acceptance_contract(adoption,value["reviewed_cohort"],accepted_native_rows(cohort),results)
    ledger,cases,accepted=successor_projection(previous_index,previous_ledger,cohort,value["reviewed_cohort"],results,value["root_adoption"],adoption)
    require(self.ledger==ledger,"native_ledger_drift_outside_accepted_projection")
    require(index["cases"]==previous_index["cases"]+cases,"native_case_prefix_or_materialization_changed")
    require(index["profiles"]==previous_index["profiles"]and index["library"]==previous_index["library"]and index["current_decisions"]==previous_index["current_decisions"],"native_legacy_profile_library_decision_drift")
    self.native_rows={row["target_key"]:(i,row)for i,row in accepted}
    self.native_empty_case_ids={case["case_id"]for case in cases if case["known_primary_quantity_semantics"]=="Unknown"}
    return 3+len(accepted)


MECHANISM_BASE = {'index': {'file': 'models/boss-target-query-index-20261102-v2.json', 'bytes': 82500, 'sha256': 'e0e6c8fde71eb1ebca3a2335f5cdbcc92480cb255355b35298e5fb1641f5632c'}, 'binding': {'file': 'models/boss-target-query-binding-20261102-v2.json', 'bytes': 1052, 'sha256': '52dc577719e914247c7f2c97e710a6dfb70a7dcef67e9d10fb1b19b9ae5090c2'}, 'ledger': {'file': 'models/boss-focus-conditional-ledger-20261102-v3.json', 'bytes': 327991, 'sha256': '8801a84833b7a7e97c29d4a2e11fd4ceddbf6960edd99313c5979b607faf7dd3'}}


def _mechanism_extensions(self,index,binding):
    """Validate the unchanged32/v7 base, then separately adopted experiment batches."""
    trust=binding["mechanism_extension_trust"]
    require(type(trust)is dict and set(trust)=={"base","root_adoptions","execution_bindings"}
            and trust["base"]==MECHANISM_BASE,"mechanism_trust_base_required")
    for field in ("root_adoptions","execution_bindings"):
        require(type(trust[field])is list and 1<=len(trust[field])<=68 and all(type(x)is dict for x in trust[field])and len({(x.get("file"),x.get("sha256"))for x in trust[field]})==len(trust[field]),"mechanism_trust_ref_list")
        for source in trust[field]:self._json(source)
    base=self._json(MECHANISM_BASE["index"])
    require(index["ledger"]==MECHANISM_BASE["ledger"],"mechanism_whole_ledger_ref_changed")
    conditional_count=_native_successor(self,base)
    previous_ids={c["case_id"]for c in self._json(PREVIOUS_INDEX)["cases"]}
    self.native_reviewed_case_ids={c["case_id"]for c in base["cases"]if c["case_id"]not in previous_ids}
    for field in ("profiles","library","current_decisions","limits","counts","successor"):
        require(index[field]==base[field],"mechanism_base_field_changed:"+field)
    value=index["mechanism_extensions"]
    require(type(value)is dict and set(value)=={"registry"},"mechanism_extension_index_shape")
    try:
        projected=mechanism_extensions.materialize_registry(self.root,value["registry"],expected_base=MECHANISM_BASE,
            trusted_root_refs=trust["root_adoptions"],expected_execution_refs=trust["execution_bindings"])
    except mechanism_extensions.ExtensionError as exc:
        raise NativeEvidenceError(str(exc)) from exc
    require(index["cases"]==projected["cases"],"mechanism_case_prefix_or_projection_changed")
    require(self.ledger==projected["ledger"]and index["counts"]==projected["counts"],"mechanism_ledger_or_counts_changed")
    self.mechanism_measurements=projected["measurement_metadata"]
    self.native_empty_case_ids.update(c["case_id"]for c in projected["new_cases"]if c["known_primary_quantity_semantics"]=="Unknown")
    return conditional_count


class TargetQuery:
    """A declared index joins existing artifacts; recursive historical refs are not followed."""

    def __init__(self, root, binding_path=BINDING):
        try:
            self._initialize(root, binding_path)
        except (KeyError, TypeError, IndexError) as exc:
            raise NativeEvidenceError("invalid_target_source_shape") from exc

    def _initialize(self, root, binding_path):
        self.root = Path(root).resolve()
        self.cache = {}
        path = local_path(self.root, binding_path)
        require(path.is_relative_to(self.root / "models"), "formal_target_binding_in_models_required")
        raw = path.read_bytes()
        self.binding_ref = {"file": binding_path, "bytes": len(raw), "sha256": sha256(raw).hexdigest()}
        binding = strict_json(raw)
        finite(binding)
        require(isinstance(binding, dict) and set(binding) == {"schema_version", "kind", "index", "implementation_sources", "legacy_application_binding", "mechanism_extension_trust"}
                and binding["schema_version"] == 1 and binding["kind"] == "boss_target_query_binding", "unsupported_target_binding")
        pins = binding["implementation_sources"]
        require(isinstance(pins, list) and len(pins) == len(IMPLEMENTATIONS)
                and {p.get("file") for p in pins if isinstance(p, dict)} == IMPLEMENTATIONS,
                "target_implementation_pin_set")
        for pin in pins:
            self._bytes(pin)
        active = next(p for p in pins if p["file"] == "src/sanguo/target_query.py")
        require(sha256(Path(__file__).read_bytes()).hexdigest() == active["sha256"], "active_target_module_fingerprint_mismatch")
        helper = next(p for p in pins if p["file"] == "src/sanguo/target_mechanism_extensions.py")
        require(sha256(Path(mechanism_extensions.__file__).read_bytes()).hexdigest() == helper["sha256"], "active_mechanism_helper_fingerprint_mismatch")
        legacy = self._json(binding["legacy_application_binding"])
        require(legacy.get("kind") == "observed_player_inputs_application_bindings", "target_legacy_binding_kind")
        require(isinstance(legacy["implementation_sources"], list) and len(legacy["implementation_sources"]) == 8
                and {p.get("file") for p in legacy["implementation_sources"] if isinstance(p, dict)} == LEGACY_IMPLEMENTATIONS,
                "target_legacy_implementation_pin_set")
        for pin in legacy["implementation_sources"]:
            self._bytes(pin)
        self.index = self._json(binding["index"])
        index = self.index
        require(isinstance(index, dict) and set(index) == {"schema_version", "kind", "ledger", "profiles", "cases", "current_decisions", "limits", "counts", "current_entrypoint", "library", "successor", "mechanism_extensions"}
                and index["schema_version"] == 3 and index["kind"] == "boss_target_query_index", "unsupported_target_index")
        self.ledger = self._json(index["ledger"])
        conditional_count = _mechanism_extensions(self,index,binding)
        self.library = self._slot(index["library"])
        require(isinstance(self.library["value"], str) and re.fullmatch('[0-9a-f]{64}', self.library["value"]) is not None,
                "target_frozen_library_scope_required")
        rows = self.ledger["targets"]
        require(isinstance(rows, list) and len(rows) == 14 and {r["target_key"] for r in rows} == TARGETS,
                "target_ledger_exact14_required")
        require(all(type(r["config_id"]) is int and type(r["formal_focused_input_accepted"]) is bool
                    and type(r["conditional_CLI_reproducible"]) is bool
                    and r["target_key"] == f'{r["resource"]}:{r["config_id"]}' for r in rows), "target_ledger_typed_identity")
        require(len({r["config_id"] for r in rows}) == 14, "ambiguous_numeric_target")
        counts = {"formal": sum(r["formal_focused_input_accepted"] for r in rows),
                  "conditional": sum(r["conditional_CLI_reproducible"] for r in rows), "total": len(rows)}
        require(isinstance(index["counts"], dict) and all(type(v) is int for v in index["counts"].values())
                and counts == index["counts"] == {"formal": 0, "conditional": conditional_count, "total": 14}, "target_count_epoch_mismatch")
        require(self.ledger["counts"]["formal_focused_inputs_closed"] == counts["formal"]
                and self.ledger["counts"]["conditional_CLI_reproducible"] == counts["conditional"], "target_ledger_counts_mismatch")
        self.profiles = {}
        expected_profiles = {"packaged": self.ledger["source_pins"]["packaged_manifest"],
                             "runtime_candidate": self.ledger["source_pins"]["runtime_candidate_manifest"]}
        for profile in index["profiles"]:
            require(set(profile) == {"profile", "manifest"} and profile["profile"] in {"packaged", "runtime_candidate"}, "target_profile_shape")
            require(profile["manifest"] == expected_profiles[profile["profile"]], "target_profile_ledger_manifest_pair_mismatch")
            self._json(profile["manifest"])
            require(profile["profile"] not in self.profiles, "duplicate_target_profile")
            self.profiles[profile["profile"]] = profile["manifest"]
        require(set(self.profiles) == {"packaged", "runtime_candidate"}, "both_target_profiles_required")
        cases = index["cases"]
        require(isinstance(cases, list) and len(cases) <= 100, "bounded_target_cases_required")
        ids = set()
        covered = set()
        self.cases = []
        for case in cases:
            require(set(case) == {"case_id", "target_key", "kind", "execution_status", "comparison_scope", "manifest_sha256", "scenario_role", "slots", "known_primary_quantity_semantics"}, "target_case_shape")
            require(isinstance(case["case_id"], str) and case["case_id"] and case["case_id"] not in ids, "duplicate_target_case")
            require(case["target_key"] in TARGETS and case["manifest_sha256"] in {r["sha256"] for r in self.profiles.values()}, "target_case_identity_or_manifest")
            require(case["kind"] in {"baseline", "comparison", "mechanism", "source_analysis", "prepared", "failed_or_negative"}, "target_case_kind")
            require(case["execution_status"] in {"reviewed_main_full_CP", "source_only", "prepared_not_executed", "failed_preserved"}, "target_case_execution_status")
            require((case["kind"] != "source_analysis" or case["execution_status"] == "source_only")
                    and (case["kind"] != "prepared" or case["execution_status"] == "prepared_not_executed"), "target_case_kind_execution_mismatch")
            require(case["comparison_scope"] in {"complete_six_card_comparison", "partial_chain_probe", "source_only", "recorded_training_scope", "prepared_scenario"}, "target_comparison_scope")
            require(set(case["slots"]) == SLOTS, "target_case_slots_required")
            values = {k: self._slot(v) for k, v in case["slots"].items()}
            scope, kind, status = case["comparison_scope"], case["kind"], case["execution_status"]
            allowed_pairs = {
                "complete_six_card_comparison": {(k, "reviewed_main_full_CP") for k in {"baseline", "comparison", "mechanism", "failed_or_negative"}},
                "partial_chain_probe": {(k, "reviewed_main_full_CP") for k in {"comparison", "mechanism", "failed_or_negative"}} | {("failed_or_negative", "failed_preserved")},
                "source_only": {("source_analysis", "source_only")},
                "prepared_scenario": {("prepared", "prepared_not_executed")},
                "recorded_training_scope": {("baseline", "reviewed_main_full_CP")},
            }
            require((kind, status) in allowed_pairs[scope], "target_scope_kind_execution_mismatch")
            lineup = values["lineup"]["value"]
            def unique_lineup(value):
                return isinstance(value, list) and bool(value) and all(isinstance(v, str) and re.fullmatch(r"card[1-9][0-9]*", v) for v in value) and len(set(value)) == len(value)
            if scope == "complete_six_card_comparison":
                require(unique_lineup(lineup) and len(lineup) == 6, "target_full_six_unique_lineup_required")
            elif scope == "partial_chain_probe":
                require(unique_lineup(lineup) and len(lineup) < 6, "target_partial_unique_lineup_required")
            elif scope == "source_only":
                require(lineup is None, "source_only_lineup_not_observed")
            elif scope == "prepared_scenario" and lineup is not None:
                require(unique_lineup(lineup), "prepared_unique_lineup_required")
            if case["execution_status"] != "reviewed_main_full_CP":
                require(values["D_t"]["value"] is None and values["known_primary"]["value"] is None
                        and values["conditional_points"]["value"] is None, "unexecuted_case_must_not_claim_metrics")
                require(case["known_primary_quantity_semantics"] == "Unknown", "unexecuted_case_quantity_semantics_unknown")
            else:
                require(values["D_t"]["value"] is not None and values["acceptance"]["value"] is not None, "reviewed_case_curve_acceptance_required")
                if case["case_id"] in self.native_empty_case_ids:
                    require(case["known_primary_quantity_semantics"] == "Unknown" and values["known_primary"]["value"] is None
                            and values["conditional_points"]["value"] is None,"native_empty_case_quantity_not_Unknown")
                else:
                    require(case["known_primary_quantity_semantics"] == "known_primary_settled_candidate_not_certified_gross"
                            and isinstance(case["slots"]["known_primary"].get("selection"), dict)
                            and re.fullmatch(r"/primary_known_quantities/known_settled_candidate_subtotal|/comparison/cases/[0-9]+/known_primary_settled_candidate",
                                             case["slots"]["known_primary"]["selection"]["pointer"]) is not None,
                            "target_known_primary_source_semantics_mismatch")
                covered.add(case["target_key"])
            self.cases.append((deepcopy(case), values))
            ids.add(case["case_id"])
        require(covered == {r["target_key"] for r in rows if r["conditional_CLI_reproducible"]}, "conditional_target_case_coverage_mismatch")
        require(set(index["current_decisions"]) <= TARGETS, "unknown_current_decision_target")
        self.decisions = {k: self._slot(v) for k, v in index["current_decisions"].items()}
        entry = index["current_entrypoint"]
        if isinstance(entry, dict) and set(entry) == {"binding_path", "code_source", "scope"}:
            path = local_path(self.root, entry["binding_path"])
            require(path.is_relative_to(self.root / "models"), "entrypoint_binding_path_in_models_required")
            require(entry["code_source"]["file"] == "src/sanguo/_guild_boss/service.py", "entrypoint_service_source_required")
            code = self._bytes(entry["code_source"]).decode("utf-8")
            require(re.search(r'BINDING\s*=\s*[\'"]' + re.escape(entry["binding_path"]) + r'[\'"]', code) is not None,
                    "entrypoint_binding_not_declared_by_source")
            self.entrypoint = deepcopy(entry)
        else:
            self.entrypoint = self._slot(entry)
        self.binding = binding

    def _bytes(self, ref):
        require(isinstance(ref, dict) and set(ref) == {"file", "bytes", "sha256"}, "exact_target_SourceRef_required")
        require(isinstance(ref["file"], str) and ref["file"].split("/")[0] in {"src", "models", "evidence", "data"}, "portable_formal_target_source_required")
        require(local_path(self.root, ref["file"]).is_relative_to(self.root / ref["file"].split("/")[0]), "target_source_symlink_escape")
        require(not any("private" in p.lower() for p in Path(ref["file"]).parts), "private_target_source_forbidden")
        raw = verified_bytes(self.root, ref)
        return raw

    def _json(self, ref):
        key = (ref.get("file"), ref.get("sha256")) if isinstance(ref, dict) else None
        if key not in self.cache:
            value = strict_json(self._bytes(ref))
            finite(value)
            self.cache[key] = value
        else:
            self._bytes(ref)  # still reject a mismatched byte count on a cached selection
        return self.cache[key]

    def _slot(self, slot):
        require(isinstance(slot, dict), "typed_target_slot_required")
        if set(slot) == {"status", "value", "reason"}:
            require(slot["status"] == "Unknown" and slot["value"] is None and isinstance(slot["reason"], str) and slot["reason"], "explicit_target_unknown_required")
            return deepcopy(slot)
        require(set(slot) == {"selection"}, "target_slot_selection_required")
        sel = slot["selection"]
        require(isinstance(sel, dict) and set(sel) in ({"source", "pointer"}, {"source", "pointer", "adapter", "case"}), "target_selection_shape")
        require(isinstance(sel["pointer"], str), "target_pointer_required")
        if "adapter" not in sel:
            doc = self._json(sel["source"])
            value = doc if sel["pointer"] == "" else pointer(doc, sel["pointer"])
        else:
            require(sel["adapter"] == "mainline_curve_csv_v1" and sel["pointer"] == ""
                    and sel["case"] in {"growth", "survival-output", "early-burst"}, "unsupported_target_adapter")
            reader = csv.DictReader(io.StringIO(self._bytes(sel["source"]).decode("utf-8")))
            columns = ["case", "UI_round", "known_settled_candidate_cumulative", "known_positive_return_lower_bound_cumulative", "terminated_before_this_UI", "last_observed_UI"]
            require(reader.fieldnames == columns, "target_curve_csv_header_mismatch")
            value = []
            for row in reader:
                require(set(row) == set(columns) and all(isinstance(v, str) for v in row.values()), "target_curve_csv_row_shape")
                if row["case"] != sel["case"]:
                    continue
                item = {"case": row["case"]}
                for field in columns[1:]:
                    if field == "terminated_before_this_UI":
                        require(row[field] in {"True", "False"}, "target_curve_boolean_required")
                        item[field] = row[field] == "True"
                    else:
                        require(re.fullmatch(r"0|[1-9][0-9]*", row[field]) is not None, "target_curve_nonnegative_integer_required")
                        item[field] = int(row[field])
                value.append(item)
            require(value and len(value) <= 181 and all(a["UI_round"] < b["UI_round"] for a, b in zip(value, value[1:])), "target_curve_order_or_case_missing")
        return {"status": "source_bound", "value": deepcopy(value), "source": deepcopy(sel)}

    def query(self, config_id, *, manifest):
        config_id = identifier(config_id)
        selected = Path(manifest)
        selected = selected.resolve() if selected.is_absolute() else (self.root / selected).resolve()
        profiles = [(k, r) for k, r in self.profiles.items() if local_path(self.root, r["file"]) == selected]
        require(len(profiles) == 1, "unsupported_target_manifest")
        profile, manifest_ref = profiles[0]
        self._bytes(manifest_ref)
        found = [(i, r) for i, r in enumerate(self.ledger["targets"]) if r["config_id"] == config_id]
        require(len(found) == 1, "target_not_in_focused_ledger")
        i, row = found[0]
        gaps = []
        for domain, field in row["input_fields"].items():
            for message in field.get("missing", []):
                gaps.append({"domain": domain, "blocking_axis": "score_calibration" if domain == "score" else "conditional",
                             "message": message, "source": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}/input_fields/{domain}"}})
        if not row["formal_focused_input_accepted"]:
            gaps.append({"domain": "formal_input", "blocking_axis": "formal", "message": "Final live Card/BP/overrides/context and server legality are not accepted; conditional assumptions do not replace blackbox closure.", "source": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}/formal_focused_input_accepted"}})
        if not any(g["domain"] == "score" for g in gaps):
            gaps.append({"domain": "score", "blocking_axis": "score_calibration", "message": "Server gross, aggregation, rounding and score formula remain Unknown; named conditional hypotheses are separate.", "source": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}/input_fields/score"}})
        cases = []
        for case, slots in self.cases:
            if case["target_key"] != row["target_key"]:
                continue
            item = {k: deepcopy(v) for k, v in case.items() if k != "slots"}
            item.update(deepcopy(slots))
            if case["case_id"] in self.mechanism_measurements:
                measurement=self.mechanism_measurements[case["case_id"]]
                item["accepted_measurement_scope"]={"BASE":deepcopy(measurement["BASE"]),
                    "selection":deepcopy(measurement["root_selection"]),"peer_selection":deepcopy(measurement["peer_selection"]),
                    "case_specific_predicates":deepcopy(measurement["case_specific_predicates"]),
                    "secondary_attribution":{"donor_identity":None,"queued_wall_producer":None,"status":"Unknown_not_directly_observed"},
                    "D_t_policy":"Complete original curve retained; observed known subtotal, net HP, gross and conditional scores remain separate."}
                item["preregistration"]=self._slot({"selection":{"source":deepcopy(measurement["preregistration"]),"pointer":""}})
            elif case["case_id"] in self.native_reviewed_case_ids:
                native_index,native_row=self.native_rows[case["target_key"]]
                item["accepted_measurement_scope"]={"BASE":deepcopy(native_row["BASE"]),
                    "selection":{"source":deepcopy(self.index["successor"]["reviewed_cohort"]),"pointer":f"/targets/{native_index}"},
                    "D_t_policy":"Source curve rows retained exactly. Empty observed BASE does not establish numeric original-primary damage or server zero."}
            item["applicable_to_selected_manifest"] = case["manifest_sha256"] == manifest_ref["sha256"]
            item["server_score"] = {"status": "Unknown", "value": None, "reason": "server_formula_not_calibrated"}
            cases.append(item)
        result = {"identity": {"target_key": row["target_key"], "resource": row["resource"], "config_id": config_id,
                               "raw_name": row["name_by_source_profile"][profile], "source_profile": profile},
                  "coverage": {"global_any_declared_profile": deepcopy(self.index["counts"]),
                               "formal_input_accepted": row["formal_focused_input_accepted"],
                               "conditional_reproducible_any_profile": row["conditional_CLI_reproducible"],
                               "selected_profile_has_reviewed_case": any(c["applicable_to_selected_manifest"] and c["execution_status"] == "reviewed_main_full_CP" for c in cases),
                               "ledger_selection": {"source": deepcopy(self.index["ledger"]), "pointer": f"/targets/{i}"}},
                  "input_gaps": gaps, "cases": cases,
                  "scenario_state": "reviewed_case_indexed" if any(c["execution_status"] == "reviewed_main_full_CP" for c in cases) else "prepared_not_executed" if cases else "ledger_pending_not_executed",
                  "current_entrypoint": deepcopy(self.entrypoint),
                  "current_decision": deepcopy(self.decisions.get(row["target_key"], {"status": "Unknown", "value": None, "reason": "no_current_decision_indexed"})),
                  "limits": deepcopy(self.index["limits"])}
        return {"schema_version": 1, "kind": "boss_target_query_result", "configuration": {"source_profile": profile, "manifest": deepcopy(manifest_ref),
                    "library": deepcopy(self.library), "source_scope": self.ledger["source_scope"]},
                "target_query_binding": deepcopy(self.binding_ref), "target_index": deepcopy(self.binding["index"]),
                "implementation_sources": deepcopy(self.binding["implementation_sources"]), "result": result,
                "whole_game_verified": False, "formal_status_modified": False}
