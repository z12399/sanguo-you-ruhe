"""Additive report projection; no native results claimed by synthetic files."""
from pathlib import Path
from copy import deepcopy
import json,unittest,uuid
from sanguo._guild_boss import context,report,runtime,primary_hp_native as N


class ReportTests(unittest.TestCase):
    def fixture(self,amount):
        out=context.ROOT/'outputs'/('primary-hp-report-host-'+uuid.uuid4().hex)
        (out/'native').mkdir(parents=True)
        p=out/'native/primary-hp-measure.public.json'
        runtime.save_new(p,{'status':'Unknown'if amount is None else'source_and_native_coverage_closed_selected_positive_domain',
            'certified_selected_primary_available_HP_damage':amount,'scope':'HOST SYNTHETIC; not native evidence'})
        return out,{'experimental_primary_hp':{'profile':deepcopy(N.PROFILE),'measurement':runtime.ref(p),'whole_sidecar_CP_equal':True}}
    def test_normal_result_has_no_new_output(self):
        self.assertIsNone(report.experimental_primary_hp_summary(Path('not-read'),{}))
    def test_measurement_value_and_scope_explicit(self):
        out,r=self.fixture(1000);v=report.experimental_primary_hp_summary(out,r)
        self.assertEqual(v['certified_selected_primary_available_HP_damage'],1000)
        self.assertEqual(v['measurement_file'],r['experimental_primary_hp']['measurement'])
        self.assertTrue(v['old_metrics_None_unchanged']);self.assertIsNone(v['server_score_formula'])
    def test_unknown_and_file_tamper(self):
        out,r=self.fixture(None);self.assertIsNone(report.experimental_primary_hp_summary(out,r)['certified_selected_primary_available_HP_damage'])
        r['experimental_primary_hp']['measurement']['sha256']='0'*64
        with self.assertRaisesRegex(ValueError,'measure_changed'):report.experimental_primary_hp_summary(out,r)


if __name__=='__main__':unittest.main()
