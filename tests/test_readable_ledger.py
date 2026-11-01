from copy import deepcopy
from pathlib import Path
from hashlib import sha256
import json,tempfile,unittest
from sanguo import readable_ledger as L

ROOT=Path(__file__).resolve().parents[1]

def pin(path):
    raw=path.read_bytes()
    return {'file':path.relative_to(ROOT).as_posix(),'bytes':len(raw),'sha256':sha256(raw).hexdigest()}

class SparseLedgerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(prefix='ledger-host-',dir=ROOT/'outputs')
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.parent_path=ROOT/'models/prototype-readable-acceptance-20261101-v10.json'
        self.parent=json.loads(self.parent_path.read_bytes())
        self.original=next(x for x in self.parent['families']if x['prototype']==235)
        self.family=deepcopy(self.original)
        self.family.update(spec_status='draft_partial',full_spec_accepted=False)

    def save(self,name,value):
        p=self.root/name
        p.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
        return pin(p)

    def delta(self):
        after=self.save('family.json',self.family)
        materialized=deepcopy(self.parent)
        i=next(i for i,x in enumerate(materialized['families'])if x['prototype']==235)
        materialized['families'][i]=deepcopy(self.family)
        materialized['counts']=L.counts_for(materialized['families'])
        return {'kind':L.DELTA,'schema_version':'1.0-delta','parent':pin(self.parent_path),
            'family_updates':[{'prototype':235,'before_sha256':L.digest(self.original),'after':after}],
            'metadata_updates':{},'expected_counts':materialized['counts'],
            'materialized_sha256':L.digest(materialized)},materialized

    def load(self,value,**kwargs):
        return L.load_acceptance_ledger(ROOT,self.save('delta.json',value),**kwargs)

    def test_complete_historical_parent_is_unchanged(self):
        self.assertEqual(L.load_acceptance_ledger(ROOT,pin(self.parent_path)),self.parent)

    def test_sparse_draft_preserves_other124_families_and_ten_count(self):
        delta,expected=self.delta();actual=self.load(delta)
        self.assertEqual(actual,expected)
        self.assertEqual(actual['counts']['full_family_accepted'],10)
        self.assertEqual(actual['counts']['draft_partial'],1)
        for old,new in zip(self.parent['families'],actual['families']):
            if old['prototype']!=235:self.assertEqual(L.canonical(old),L.canonical(new))

    def test_claiming_eleven_without_acceptance_is_rejected(self):
        delta,_=self.delta();delta['expected_counts']['full_family_accepted']=11
        with self.assertRaisesRegex(L.NativeEvidenceError,'counts_not_derived'):self.load(delta)

    def test_full_true_with_unknown_native_criteria_cannot_be_counted(self):
        self.family.update(full_spec_accepted=True,spec_status='accepted_full_scope')
        with self.assertRaisesRegex(L.NativeEvidenceError,'criteria_cannot_remain_unknown'):self.delta()

    def test_before_family_hash_cannot_be_swapped(self):
        delta,_=self.delta();delta['family_updates'][0]['before_sha256']='0'*64
        with self.assertRaisesRegex(L.NativeEvidenceError,'previous_family_required'):self.load(delta)

    def test_two_updates_to_same_family_are_rejected(self):
        delta,_=self.delta();delta['family_updates']*=2
        with self.assertRaisesRegex(L.NativeEvidenceError,'existing_unique'):self.load(delta)

    def test_family_selection_cannot_be_changed(self):
        delta,_=self.delta()
        self.family['selected_skill_ids'].append(99)
        delta['family_updates'][0]['after']=self.save('wrong-selection.json',self.family)
        with self.assertRaisesRegex(L.NativeEvidenceError,'scope_immutable'):self.load(delta)

    def test_selected_Prototype_cannot_be_bool(self):
        delta,_=self.delta();delta['family_updates'][0]['prototype']=True
        with self.assertRaisesRegex(L.NativeEvidenceError,'existing_unique'):self.load(delta)

    def test_selected_skill_ID_integer_cannot_be_float(self):
        delta,_=self.delta()
        self.family['selected_skill_ids'][0]=float(self.family['selected_skill_ids'][0])
        delta['family_updates'][0]['after']=self.save('wrong-ID-type.json',self.family)
        with self.assertRaisesRegex(L.NativeEvidenceError,'scope_immutable'):self.load(delta)

    def test_selected_row_count_integer_cannot_be_float(self):
        delta,_=self.delta()
        self.family['selected_skill_row_count']=float(self.family['selected_skill_row_count'])
        delta['family_updates'][0]['after']=self.save('wrong-count-type.json',self.family)
        with self.assertRaisesRegex(L.NativeEvidenceError,'scope_immutable'):self.load(delta)

    def test_nested_parameter_row_count_integer_cannot_be_float(self):
        delta,_=self.delta()
        self.family['parameter_shapes'][0]['row_count']=float(self.family['parameter_shapes'][0]['row_count'])
        delta['family_updates'][0]['after']=self.save('wrong-nested-type.json',self.family)
        with self.assertRaisesRegex(L.NativeEvidenceError,'scope_immutable'):self.load(delta)

    def test_independent_review_NA_cannot_be_counted_as_full(self):
        self.family.update(full_spec_accepted=True,spec_status='accepted_full_scope')
        for criterion in self.family['criteria'].values():
            criterion.update(status='Accepted_full_scope',remaining=[],source_refs=[pin(self.parent_path)])
        self.family['criteria']['independent_full_scope_review']['status']='Not_applicable_with_proof'
        with self.assertRaisesRegex(L.NativeEvidenceError,'criteria_cannot_remain_unknown'):self.delta()

    def test_derived_counts_cannot_replace_integer_with_float(self):
        delta,_=self.delta();delta['expected_counts']['full_family_accepted']=10.0
        with self.assertRaisesRegex(L.NativeEvidenceError,'counts_not_derived'):self.load(delta)

    def test_all_existing_accepted_families_keep_complete_rows(self):
        accepted=[row for row in self.parent['families']if row['full_spec_accepted']]
        self.assertEqual(len(accepted),10)
        for old in accepted:
            delta,_=self.delta();changed=deepcopy(old)
            changed['acceptance_warning']='changed accepted metadata'
            delta['family_updates']=[{'prototype':old['prototype'],'before_sha256':L.digest(old),
                'after':self.save('accepted-%s-changed.json'%old['prototype'],changed)}]
            with self.subTest(prototype=old['prototype']),self.assertRaisesRegex(L.NativeEvidenceError,'accepted_family_row_immutable'):
                self.load(delta)

    def test_global_denominator_scope_and_kind_are_not_patchable(self):
        for key in ['families','scope','counts','kind','schema']:
            delta,_=self.delta();delta['metadata_updates'][key]={}
            with self.subTest(key=key),self.assertRaisesRegex(L.NativeEvidenceError,'protected_ledger_global'):self.load(delta)

    def test_changed_parent_or_replacement_bytes_are_rejected(self):
        for field in ['parent','after']:
            delta,_=self.delta()
            ref=delta['parent']if field=='parent'else delta['family_updates'][0]['after']
            ref['sha256']='0'*64
            with self.subTest(field=field),self.assertRaises(L.NativeEvidenceError):self.load(delta)

    def test_materialized_semantics_hash_is_required(self):
        delta,_=self.delta();delta['materialized_sha256']='0'*64
        with self.assertRaisesRegex(L.NativeEvidenceError,'materialized_ledger_required'):self.load(delta)

    def test_nested_depth_is_bounded(self):
        delta,_=self.delta()
        with self.assertRaisesRegex(L.NativeEvidenceError,'depth_exceeded'):self.load(delta,max_depth=1)
        for depth in [0,126,True]:
            with self.subTest(depth=depth),self.assertRaises(L.NativeEvidenceError):self.load(delta,max_depth=depth)

if __name__=='__main__':unittest.main(verbosity=2)
