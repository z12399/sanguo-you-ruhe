"""接手成對驗證工具的純資料回歸；不建立原生 VM 或 worker。"""
import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest import mock

PATH = Path(__file__).resolve().parents[1] / 'handoff/gpt-20261103/tools/hyp.py'
SPEC = importlib.util.spec_from_file_location('handoff_hyp', PATH)
hyp = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(hyp)


class HypGuardrailTests(unittest.TestCase):
    def check(self, genes, boss='1001'):
        return hyp.preflight(boss, hyp.scenario_path(boss), {'base': tuple(genes)})

    def test_wednesday_abandon_is_not_bonus(self):
        for boss in ('1002', '1012'):
            rules = hyp.target_rules(boss)
            self.assertEqual(rules['abandon_cards'], [36, 65, 72])
            self.assertEqual(rules['special_cards'], [155, 181])
            for gene in ('card228', 'card190@3', 'card156~70'):
                with self.subTest(boss=boss, gene=gene), self.assertRaisesRegex(ValueError, 'boss_abandon'):
                    self.check([gene], boss)

    def test_supported_score_only_and_xml_hits(self):
        rows = [{'card_id': 159, 'force': 0}]
        self.assertEqual(hyp.score_estimate(hyp.target_rules('1001'), rows, 10000)['hits'], 2)
        for boss in ('1002', '1012', '1003', '1013', '1004', '1014', '1005', '1015', '1100', '1101'):
            self.assertIsNone(hyp.score_estimate(hyp.target_rules(boss), rows, 10000))
        self.assertEqual(hyp.target_rules('1100')['special_forces'], [0, 2])

    def test_worker_cap_and_seed_minimum(self):
        self.assertEqual(hyp.settings({}), (list(range(2000, 2015)), 4))
        self.assertEqual(hyp.settings({'HYP_PROCESSES': '6', 'HYP_N': '2'}), ([2000, 2001], 6))
        for env in ({'HYP_PROCESSES': '0'}, {'HYP_PROCESSES': '7'}, {'HYP_N': '1'}, {'HYP_START': '-1'}):
            with self.subTest(env=env), self.assertRaises(ValueError):
                hyp.settings(env)

    def test_effective_gene_metadata_and_user_constraints(self):
        _, rows, _, _ = self.check(['card212@3~80+2240'])
        self.assertEqual((rows['base'][0]['stars'], rows['base'][0]['level'], rows['base'][0]['inscription']), (3, 80, 2240))
        for gene, error in [('card48@4', 'five_star_downgrade'), ('card189@4', 'requires_maxstar'),
                            ('card112~90', 'level_not_reachable'), ('card212+2267', 'unobtainable'),
                            ('card212+2291', 'unobtainable'), ('card87+2253', '銘文階級')]:
            with self.subTest(gene=gene), self.assertRaisesRegex(ValueError, error):
                self.check([gene])
        self.check(['card87~70+2253'])

    def test_new_card_is_resolved_without_starting_search(self):
        with mock.patch.object(hyp.Search, '__init__', side_effect=AssertionError('native start forbidden')):
            _, rows, pool, _ = self.check(['new35@3'])
        self.assertEqual(rows['base'][0]['card_id'], 35)
        self.assertEqual(rows['base'][0]['stars'], 3)
        self.assertEqual(rows['base'][0]['level'], 70)
        self.assertIn('new35', pool)

    def test_gene_metadata_matches_composed_input(self):
        from sanguo._guild_boss.search import compose_case
        genes = ['card212@3~80+2240', 'new75@3~70+2253']
        _, details, _, _ = self.check(genes)
        request = compose_case(hyp.scenario_path('1001'), genes, 2000, 8)
        cards = request['native_replay_json']['playerinfodown']['card']
        for row, card in zip(details['base'], cards):
            for key in ('stars', 'level', 'inscription', 'rune'):
                self.assertEqual(row[key], card[key])
            self.assertEqual(row['card_id'], card['id'])

    def test_invalid_base_is_not_replaced(self):
        with self.assertRaisesRegex(ValueError, '保留原首隊'):
            hyp.preflight('1002', hyp.scenario_path('1002'), {'bad_base': ('card190',), 'later': ('card48',)})

    def test_duplicate_json_keys_and_empty_spec_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'spec.json'
            for source in ('{}', '{"a":["card48"],"a":["card87"]}', '{"a":"card48"}'):
                path.write_text(source, encoding='utf-8')
                with self.subTest(source=source), self.assertRaises(ValueError):
                    hyp.parse_spec(path)

    def summary(self, raw):
        lines = {'base': ('card48',), 'candidate': ('card87',)}
        details = {'base': [{'cost': 20, 'card_id': 12, 'force': 1}],
                   'candidate': [{'cost': 19, 'card_id': 20, 'force': 2}]}
        return hyp.summarize('1100', lines, details, hyp.target_rules('1100'), [2000, 2001], 2, {}, raw)

    def test_errors_are_not_zero_damage_or_valid_comparisons(self):
        raw = [{'lineup': ['card48'], 'seed': 2000, 'primary_known': 100, 'ui_round': 40},
               {'lineup': ['card48'], 'seed': 2001, 'error': 'native_failure'},
               {'lineup': ['card87'], 'seed': 2000, 'primary_known': 110, 'ui_round': 40},
               {'lineup': ['card87'], 'seed': 2001, 'primary_known': 120, 'ui_round': 40}]
        summary = self.summary(raw)
        self.assertEqual(summary['status'], 'incomplete')
        self.assertEqual(summary['lineups']['base']['damage']['mean'], 100)
        self.assertIsNone(summary['lineups']['candidate']['paired_vs_base'])
        self.assertEqual(summary['lineups']['base']['failures'][0]['seed'], 2001)

    def test_pairing_uses_requested_seeds_and_preserves_baseline(self):
        raw = [{'lineup': [gene], 'seed': seed, 'primary_known': score, 'ui_round': 40}
               for gene, seed, score in [('card48', 2000, 100), ('card48', 2001, 300),
                                        ('card87', 2000, 110), ('card87', 2001, 310),
                                        ('card48', 1000, 1000000)]]
        summary = self.summary(raw)
        self.assertEqual(summary['baseline_name'], 'base')
        pair = summary['lineups']['candidate']['paired_vs_base']
        self.assertEqual((pair['mean'], pair['half_width'], pair['wins']), (10, 0, 2))
        self.assertIsNone(summary['lineups']['candidate']['score_estimate'])


if __name__ == '__main__':
    unittest.main()
