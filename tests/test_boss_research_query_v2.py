"""Version, phase and replay coverage at the portable v2 boundary."""
import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'tools'))
import boss_research_query_v2 as query


class BossResearchQueryV2Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.index = query.load_index()
        cls.manifest = json.loads((ROOT / query.DEFAULT_INDEX).read_bytes())

    def test_fresh_git_base_bytes_with_only_public_files(self):
        # Git's LF v1 blob and the originally retained CRLF file have separate exact pins.
        old = query.v1.load_index()
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            git_files = [query.v1.DEFAULT_INDEX, 'tools/boss_research_query.py'] + [r['file'] for r in old['sources'].values()]
            for name in git_files:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(subprocess.check_output(['git', 'show', 'HEAD:' + name], cwd=ROOT))
            for name in [query.DEFAULT_INDEX, 'tools/boss_research_query_v2.py', *query.SOURCE_FILES.values()]:
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / name, path)
            self.assertEqual(query.file_ref(query.v1.DEFAULT_INDEX, (root / query.v1.DEFAULT_INDEX).read_bytes()), self.manifest['base_index']['repository_LF'])
            self.assertFalse((root / 'outputs').exists())
            self.assertFalse((root / 'src').exists())
            done = subprocess.run([sys.executable, '-I', str(root / 'tools/boss_research_query_v2.py'), '--json', 'target', '1101'],
                                  cwd=root, capture_output=True, encoding='utf-8', check=True)
            result = json.loads(done.stdout)
            self.assertEqual(result['records']['1101.zhangliao.validation.B']['sample']['summary']['n'], 32)
            self.assertEqual(result['target']['execution_order'], ['screening', 'historical-regression', 'validation'])
            source = root / query.SOURCE_FILES['fri_position_result']
            source.write_bytes(source.read_bytes() + b' ')
            with self.assertRaisesRegex(query.v1.ResearchError, '來源漂移'):
                query.load_index(root=root)

    def test_historical_and_fresh_tapes_and_hypothesis_route_do_not_mix(self):
        rows = query.target_query(self.index, '1101')['records']
        self.assertEqual(rows['1101.zhangliao.screening.B']['sample']['seeds'], list(range(9200, 9216)))
        old = rows['1101.zhangliao.historical-regression.B']
        fresh = rows['1101.zhangliao.validation.B']
        self.assertEqual(old['sample']['seeds'], [1046, 1047, 1058, 1059])
        self.assertEqual(old['sample']['historical_selection_roles']['1047'], 'adjacent_historical_seed_for_contiguous_N_minimum')
        self.assertEqual([(c['seed'], c['route']) for c in old['native_observation_coverage']['direct_full_CP']],
                         [(1046, 'hypothesis-loadout'), (1058, 'hypothesis-loadout')])
        self.assertEqual(fresh['sample']['seeds'], list(range(9300, 9332)))
        self.assertEqual([r['seed'] for r in fresh['native_observation_coverage']['direct_full_CP']], [9306])
        control = rows['1101.zhangliao.historical-regression.A']['native_observation_coverage']
        self.assertEqual(control['direct_full_CP'], [])
        self.assertEqual(control['other_epoch_matching_lineup_seed_round_and_subtotal'][0]['replay_id'], '1101.A_historical.seed1046')
        self.assertIsNone(self.index['targets']['1101']['current_round_accepted_configuration'])
        uses = query.card_query(self.index, 'card75')['uses']
        tested = next(x for x in uses if x['record_id'] == '1101.zhangliao.validation.B')
        self.assertEqual((tested['observed']['inscription'], tested['tested']['inscription']), (2050, 2054))

    def test_thursday_validation_and_friday_negative_screen_keep_selected_CP_local(self):
        early, late = (query.target_query(self.index, t)['records'] for t in ('1003', '1013'))
        self.assertEqual([r['seed'] for r in early['1003.thursday.screening.C']['native_observation_coverage']['direct_full_CP']], [9000])
        self.assertEqual(early['1003.thursday.validation.C']['native_observation_coverage']['direct_full_CP'], [])
        self.assertEqual([r['seed'] for r in late['1013.thursday.validation.C']['native_observation_coverage']['direct_full_CP']], [9129])
        self.assertEqual(late['1013.thursday.validation.C']['sample']['summary']['UI40_count'], 0)
        for target, count in [('1004', 1), ('1014', 0)]:
            result = query.target_query(self.index, target)
            self.assertEqual(result['paired_comparisons_v2'][f'{target}.friday_position.screening.B_minus_A']['wins'], count)
            self.assertFalse(any(r['phase'] == 'validation' for r in result['records'].values()))
            first = result['records'][target + '.screening.B']
            second = result['records'][target + '.friday_position.screening.B']
            self.assertNotEqual(first['pairing_id'], second['pairing_id'])
            self.assertNotEqual(first['configuration_id'], second['configuration_id'])
            self.assertEqual(second['sample']['summary']['n'], 15)

    def test_increment_cannot_relabel_regression_CP_as_holdout_or_change_older_index_pin(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'index.json'
            tampered = copy.deepcopy(self.manifest)
            replay = tampered['additions']['selected_replays']['1101.zhangliao.historical-regression.B.seed1058']
            replay['record_id'] = '1101.zhangliao.validation.B'
            replay['execution_route'] = 'normal-owned'
            path.write_text(json.dumps(tampered), encoding='utf-8')
            with self.assertRaisesRegex(query.v1.ResearchError, '重建不符'):
                query.load_index(path)
            tampered = copy.deepcopy(self.manifest)
            tampered['base_index']['repository_LF']['sha256'] = '0' * 64
            path.write_text(json.dumps(tampered), encoding='utf-8')
            with self.assertRaises(query.v1.ResearchError):
                query.load_index(path)


if __name__ == '__main__':
    unittest.main()
