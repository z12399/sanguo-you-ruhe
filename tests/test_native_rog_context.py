from copy import deepcopy
import gzip
from hashlib import sha256
import importlib.util
import json
import os
from pathlib import Path
import unittest

from sanguo.native_oracle import NativeOracleError
from sanguo.native_rog_context import NativeRogContext,validate_context_capture,DECODER_SHA256,LAYOUT_SHA256,LIBRARY_SHA256


ROOT=Path(__file__).resolve().parents[1]
SOURCE={"kind":"synthetic_offline_fixture","description":"Explicit synthetic numeric Common/progress fixture; not server state"}


def capture(progress=0,base=50,step=5):
    state={"server_response_received_verified":False,"progression":{"progress_raw":progress},
           "common":{"status":"observed_selected_client_values","selected_values":{"RogPlayerLevel":base,"RogPlayerLevelUp":step}}}
    return {"kind":"live_Rog_client_cache_snapshot","status":"completed","state":state,
        "sources":{"decoder_sha256":DECODER_SHA256,"layout_evidence_sha256":LAYOUT_SHA256,"frozen_library_sha256":LIBRARY_SHA256},
        "public_state_sha256":sha256(json.dumps(state,sort_keys=True,separators=(',',':')).encode()).hexdigest()}


class RogContextInputTests(unittest.TestCase):
    def test_explicit_source_hashes_and_no_missing_default_fields(self):
        self.assertEqual(validate_context_capture(capture(),SOURCE)['RogPlayerLevel'],50)
        for mutation in ['source','status','fingerprint','private','Common','field','step','server']:
            row=capture();source=SOURCE
            if mutation=='source':source={}
            if mutation=='status':row['status']='torn'
            if mutation=='fingerprint':row['public_state_sha256']='0'*64
            if mutation=='private':row['private_diagnostics']={}
            if mutation=='Common':row=capture();row['state']['common']['selected_values']=None
            if mutation=='field':del row['state']['common']['selected_values']['RogPlayerLevel']
            if mutation=='step':row=capture(step=0)
            if mutation=='server':row['state']['server_response_received_verified']=True
            if mutation in {'Common','field','server'}:row['public_state_sha256']=sha256(json.dumps(row['state'],sort_keys=True,separators=(',',':')).encode()).hexdigest()
            with self.subTest(mutation=mutation),self.assertRaises(NativeOracleError):validate_context_capture(row,source)

    def test_signed32_domain_and_bool_are_not_coerced(self):
        for values in [(True,50,5),(-1,50,5),(1<<31,50,5),(0,0,5),(0,91,5),(0,50,-1),(0,50,True)]:
            with self.subTest(values=values),self.assertRaises(NativeOracleError):validate_context_capture(capture(*values),SOURCE)


@unittest.skipUnless(os.environ.get('SANGUO_NATIVE_LIBRARY') and importlib.util.find_spec('unicorn') and importlib.util.find_spec('elftools'),
                     'Frozen ELF and native dependencies required')
class NativeRogContextTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.output=Path(os.environ['SANGUO_ROG_CONTEXT_CAPTURE']) if os.environ.get('SANGUO_ROG_CONTEXT_CAPTURE') else None
        if cls.output:cls.output.mkdir(parents=True,exist_ok=False)
        cls.sessions=[]
        for name,manifest in [('packaged','evidence/client-resources/game-google-0.43.3/manifest.json'),
                              ('cache_candidate','evidence/client-resources/runtime-cache-google-20261031/manifest.json')]:
            b=NativeRogContext(os.environ['SANGUO_NATIVE_LIBRARY'],ROOT,manifest=ROOT/manifest)
            table=b.load_role_exp()
            cls.sessions.append((name,b,b.checkpoint()))
            cls.save(name+'-RoleExp',{'status':'passed','RoleExp':table,'receipt':b.receipt(),
                'source_sha256':sha256((ROOT/'src/sanguo/native_rog_context.py').read_bytes()).hexdigest(),
                'test_source_sha256':sha256(Path(__file__).read_bytes()).hexdigest()})

    @classmethod
    def save(cls,name,value):
        if cls.output:
            raw=(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n').encode('utf8')
            with (cls.output/(name+'.json.gz')).open('xb') as f:f.write(gzip.compress(raw,mtime=0))

    def test_original_three_getters_boundaries_cap_and_signed_overflow(self):
        cases=[(0,50,5,50),(4,50,5,50),(5,50,5,51),(199,50,5,89),(200,50,5,90),(10000,50,5,90),
               (0,1,1,1),(88,1,1,89),(89,1,1,90),(0,90,7,90),(7,90,7,90),
               (2147483647,50,1,-2147483599)]
        for profile,b,cp in self.sessions:
            b.restore(cp);results=[]
            self.assertEqual(b.rog_role_exp['row_count'],90)
            for progress,base,step,level in cases:
                result=b.project_context(capture(progress,base,step),input_source=SOURCE)
                self.assertEqual(result['native']['player_level'],level)
                self.assertEqual(result['RoleExp_index'],max(0,min(level,89)))
                self.assertEqual(result['native']['wall_hp'],result['RoleExp_row']['hp'])
                self.assertEqual(result['native']['max_cost'],result['RoleExp_row']['cost'])
                self.assertFalse(result['DerivedVerified']);self.assertFalse(result['full_CommonConfig_Load_executed'])
                self.assertEqual({r['offset'] for r in result['native_common_reads']},{'0x268','0x280','0x2a0'})
                self.assertEqual({r['getter'] for r in result['native_common_reads']},{'player_level','wall_hp','max_cost'})
                if level==50:self.assertEqual((result['native']['max_cost'],result['native']['wall_hp']),(124,18800))
                if level<0:self.assertEqual((result['native']['max_cost'],result['native']['wall_hp']),(22,1500))
                results.append(result)
            self.save(profile+'-boundaries',{'status':'passed','cases':results,'receipt':b.receipt(),
                'integer_extreme_scope':'Synthetic raw API input; no reachable UI/server progress claimed'})

    def test_two_attributed_public_cache_inputs_and_checkpoint(self):
        for profile,b,cp in self.sessions:
            b.restore(cp);rows=[]
            for run in ['001','002']:
                p=ROOT/('outputs/continuous-model-20261031/rog-live-initial'+run+'/cache.public.json')
                if not p.exists():
                    self.skipTest('Root-owned public cache capture not present; synthetic regressions remain independent')
                raw=p.read_bytes();envelope=json.loads(raw.decode('utf8'));row=envelope['snapshot']
                source={'kind':'observed_client_cache_projection','description':'Root-owned already saved public read-only cache; module performs no account access',
                        'file':p.relative_to(ROOT).as_posix(),'file_sha256':sha256(raw).hexdigest()}
                result=b.project_context(row,input_source=source)
                self.assertEqual(result['native'],{'player_level':50,'wall_hp':18800,'max_cost':124})
                self.assertTrue(result['source']['progress_zero_may_be_constructor_default'])
                self.assertFalse(result['server_response_received_verified'])
                rows.append(result)
            point=b.checkpoint()
            first=b.project_context(capture(5),input_source=SOURCE)
            b.restore(point);self.assertEqual(first,b.project_context(capture(5),input_source=SOURCE))
            self.save(profile+'-public-caches-and-CP',{'status':'passed','public_cache_results':rows,'checkpoint_result':first,
                         'checkpoint_replay_equal':True,'scope':'No live read; conditional on provided Common and frozen RoleExp only'})

    def test_real_unprojected_Common_read_is_rejected_and_restore_is_required(self):
        for profile,b,cp in self.sessions:
            b.restore(cp);source=validate_context_capture(capture(),SOURCE)
            b._prepare_common_projection(source);point=b.checkpoint()
            with self.assertRaisesRegex(NativeOracleError,'unprojected'):
                # Original Rog item-type helper reads26c. It is intentionally
                # outside this two-field context projection; no replacement.
                b._observed_getter('negative_getRogItemType',0xA1FC8C,0)
            self.assertIsNotNone(b.failure)
            self.assertEqual(b.rog_context_denied_reads[-1],{'getter':'negative_getRogItemType','offset':'0x26c','bytes':4,'pc_va':'0xa1fcb8'})
            with self.assertRaises(NativeOracleError):b.project_context(capture(),input_source=SOURCE)
            failed=deepcopy(b.failure)
            denied=deepcopy(b.rog_context_denied_reads)
            b.restore(point);accepted=b.project_context(capture(),input_source=SOURCE)
            self.assertEqual(accepted['native']['player_level'],50)
            self.save(profile+'-unprojected-read-negative',{'status':'passed','original_helper_va':'0xa1fc8c',
                        'failure':failed,'denied_reads':denied,'restored_context':accepted,'scope':'Original native disallowed-member read, no fake observer callback invocation'})


if __name__=='__main__':unittest.main()
