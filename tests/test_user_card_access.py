"""Current source-preparation tests; no native/runtime/game access."""
from contextlib import redirect_stderr, redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
import unittest
from sanguo import user_card_access as api


class AccessProfileTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.profile=api.Profile()

    def test_chengyu166_user_clarification_is_conditional_and_not_owned(self):
        no=self.profile.query(166,False)
        yes=self.profile.query(166,True)
        self.assertEqual(no['user_acquisition_layer']['kind'],'currently_unobtainable')
        self.assertEqual(yes['user_acquisition_layer']['kind'],'conditional_VIP6')
        self.assertEqual(yes['identity']['original_user_name'],'程昱')
        self.assertEqual(yes['identity']['config_name'],'程昱')
        self.assertEqual(yes['identity']['country_raw'],0)
        self.assertEqual(yes['identity']['guide_ordinal_1based'],96)
        self.assertEqual(yes['current_owned']['rows'],[])
        self.assertIsNone(yes['role_and_legality']['battle_usable'])

    def test_vip163_explicit_switch(self):
        self.assertEqual(self.profile.query(163,False)['user_acquisition_layer']['kind'],'currently_unobtainable')
        enabled=self.profile.query(163,True)
        self.assertEqual(enabled['user_acquisition_layer']['kind'],'conditional_VIP6')
        self.assertFalse(enabled['user_acquisition_layer']['current_offer_verified'])
        self.assertIsNone(enabled['user_acquisition_layer']['drop_rates'])
        self.assertFalse(enabled['VIP_upgrade_or_purchase_authorized'])

    def test_question_candidate172_does_not_bind(self):
        self.assertNotIn(172,self.profile.vip)
        self.assertEqual(set(self.profile.vip),{163,168,166,173})
        self.assertEqual(self.profile.query(172,True)['user_acquisition_layer']['kind'],'currently_unobtainable')
        self.assertEqual(self.profile.model['VIP6']['targets'][2]['card_id'],166)
        self.assertEqual(self.profile.query(65,True)['user_acquisition_layer']['kind'],'rare_1')

    def test_guide_interval158_and_non_numeric_members(self):
        self.assertEqual(self.profile.query(158)['user_acquisition_layer']['kind'],'currently_unobtainable')
        self.assertEqual(self.profile.query(142)['user_acquisition_layer']['kind'],'currently_unobtainable')
        self.assertNotIn(157,self.profile.unavailable)
        self.assertEqual(len(self.profile.unavailable),32)
        self.assertEqual(self.profile.tables['guide'][87:119],[r['card_id']for r in self.profile.model['unavailable_interval']['cards']])

    def test_zhenji_original_name_and_tier(self):
        answer=self.profile.query(35)
        self.assertEqual(answer['user_acquisition_layer']['kind'],'rare_1')
        self.assertEqual(answer['identity']['original_user_name'],'真姬')
        self.assertEqual(answer['identity']['config_name'],'甄姬')

    def test_77_random_summon_does_not_permit_direct_acquisition(self):
        for vip in (False,True):
            layer=self.profile.query(77,vip)['user_acquisition_layer']
            self.assertEqual(layer['kind'],'currently_unobtainable')
            self.assertIn('Hua Hun',layer['condition'])
            self.assertIsNone(layer['drop_rates'])

    def test_ordinary111_owned_refs_not_combat_permission(self):
        answer=self.profile.query(111)
        self.assertEqual(answer['user_acquisition_layer']['kind'],'ordinary')
        self.assertEqual([r['instance']for r in answer['current_owned']['rows']],['card69','card181'])
        self.assertEqual(answer['current_owned']['source'],api.PRIMARY_REFS['owned'])
        self.assertEqual(answer['role_and_legality']['status'],'Unknown')
        self.assertIsNone(answer['role_and_legality']['value'])
        self.assertIsNone(answer['role_and_legality']['battle_usable'])

    def test_held155_157_remain_available_at_original_profile(self):
        for id,alias in [(155,'card260'),(157,'card214')]:
            answer=self.profile.query(id)
            self.assertEqual(answer['user_acquisition_layer']['kind'],'rare_3')
            self.assertEqual(answer['current_owned']['rows'][0],{'instance':alias,
                'model_json_pointer':'/cards/'+str(int(alias[4:])-1),'level':80,'stars':1})
            self.assertTrue(answer['current_owned']['offline_source_bound_existing_inputs_available'])
            self.assertIsNone(answer['current_owned']['additional_level_or_stars_assumed'])

    def test_song70_identity_pending_visible_and_not_acquisition_input(self):
        answer=self.profile.query(70)
        self.assertEqual(answer['identity']['original_user_name'],'宋喬')
        self.assertEqual(answer['identity']['config_name'],'宋朝')
        self.assertEqual(answer['identity']['confidence'],'unique_context_candidate_pending_identity_confirmation')
        self.assertTrue(answer['identity']['requires_identity_confirmation'])
        self.assertFalse(answer['identity']['additional_acquisition_input_permitted_from_this_mapping'])

    def test_outside_guide586_unknown_not_ordinary(self):
        answer=self.profile.query(586,True)
        self.assertEqual(answer['user_acquisition_layer']['kind'],'Unknown')
        self.assertIsNone(answer['identity']['guide_ordinal_1based'])
        self.assertEqual(answer['identity']['confidence'],'Unknown')
        self.assertIsNone(answer['role_and_legality']['server_legal'])

    def test_all13_names_country_sources_and_owned_exact(self):
        expected=[(35,0,1),(62,3,1),(64,0,1),(65,3,1),(69,2,1),(70,3,1),(75,3,1),
            (79,1,2),(154,2,2),(153,3,2),(156,0,2),(155,1,3),(157,3,3)]
        actual=[(r['card_id'],r['base_country_raw'],r['user_tier'])for r in self.profile.model['rare_tiers']]
        self.assertEqual(actual,expected)
        for row in self.profile.model['rare_tiers']:
            self.assertEqual(row['client_raw_name'],self.profile.tables['cards'][row['card_id']]['attributes']['Name'])
            self.assertEqual(row['current_owned'],self.profile.tables['owned_index'].get(row['card_id'],[]))
            self.assertEqual(row['card_source']['node_path'],self.profile.tables['cards'][row['card_id']]['node_path'])

    def test_query_rejects_bool_as_int_and_nonbool_vip(self):
        for value in [True,False,0,-1,1<<31,35.0,'35',None]:
            with self.subTest(value=value),self.assertRaises(api.AccessProfileError):self.profile.query(value)
        for value in [0,1,None,'true']:
            with self.subTest(vip=value),self.assertRaises(api.AccessProfileError):self.profile.query(35,value)

    def test_source_hash_rejects_changed_model_and_primary(self):
        for target in [api.MODEL_REF['file'],api.PRIMARY_REFS['guide']['file'],api.PRIMARY_REFS['owned']['file']]:
            def changed(path):
                raw=path.read_bytes()
                return raw+b' 'if path==api.ROOT/target else raw
            with self.subTest(target=target),self.assertRaisesRegex(api.AccessProfileError,'source fingerprint mismatch'):
                api.Profile(read_bytes=changed)

    def test_wrong_interval_end_or_order_rejected(self):
        for kind in ['end','order','numeric']:
            model=deepcopy(self.profile.model)
            if kind=='end':model['unavailable_interval']['guide_end_ordinal']=120
            elif kind=='order':model['unavailable_interval']['cards'].reverse()
            else:model['unavailable_interval']['cards'][0]['card_id']=157
            with self.subTest(kind=kind),self.assertRaises(api.AccessProfileError):
                api.validate_document(model,self.profile.report,self.profile.tables)

    def test_rare_name_country_ordinal_and_owned_tamper_rejected(self):
        cases=[('client_raw_name','曹操'),('base_country_raw',True),('guide_ordinal_1based',1),('current_owned',[])]
        for key,value in cases:
            model=deepcopy(self.profile.model);model['rare_tiers'][11][key]=value
            with self.subTest(key=key),self.assertRaises(api.AccessProfileError):
                api.validate_document(model,self.profile.report,self.profile.tables)

    def test_manifest_member_tamper_rejected(self):
        primary={k:(api.ROOT/v['file']).read_bytes()for k,v in api.PRIMARY_REFS.items()}
        manifest=api.strict_json(primary['runtime_manifest'])
        row=next(r for r in manifest['members']if r['path']==api.PRIMARY_REFS['guide']['file'])
        row['sha256']='0'*64
        import json
        primary['runtime_manifest']=json.dumps(manifest).encode('utf-8')
        with self.assertRaisesRegex(api.AccessProfileError,'manifest binding mismatch'):api.tables_from_sources(primary)

    def test_engine_generation_is_separate_root_interpretation(self):
        answer=self.profile.query(158)
        scope=answer['application_scope']
        self.assertEqual(scope['input_stage'],'starting_deck_or_additional_development')
        self.assertIn('not_explicit_user_statement',scope['interpretation_authority'])
        self.assertIn('verified original producer/pool',scope['engine_generated_units'])
        self.assertTrue(scope['unknown_summon_pool_not_inferred'])
        self.assertFalse(answer['input_Card14_constructed'])

    def test_returned_output_cannot_mutate_source_profile(self):
        answer=self.profile.query(155);answer['current_owned']['rows'].clear()
        answer['source_refs']['primary']['owned']['sha256']='0'*64
        self.assertEqual(self.profile.query(155)['current_owned']['rows'][0]['instance'],'card260')
        self.assertEqual(self.profile.query(155)['source_refs']['primary'],api.PRIMARY_REFS)

    def test_strict_json_rejects_duplicate_nonfinite(self):
        for raw in [b'{"x":1,"x":2}',b'{"x":NaN}',b'\xff']:
            with self.subTest(raw=raw),self.assertRaises(api.AccessProfileError):api.strict_json(raw)

    def test_cli_function_uses_same_rules_and_error_code2(self):
        out=StringIO()
        with redirect_stdout(out):self.assertEqual(api.main(['163','--vip6']),0)
        self.assertEqual(api.strict_json(out.getvalue().encode('utf-8'))['user_acquisition_layer']['kind'],'conditional_VIP6')
        with redirect_stderr(StringIO()),self.assertRaises(SystemExit)as error:api.main(['0'])
        self.assertEqual(error.exception.code,2)


if __name__=='__main__':unittest.main()
