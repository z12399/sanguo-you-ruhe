"""探地牢助手的離線回歸測試。只讀本機設定，使用暫存目錄，不連手機。"""
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

_tmp = tempfile.TemporaryDirectory(prefix='dungeon-check-')
os.environ.update(SG_FAKE='1', SG_NOBROWSER='1', SG_WORK=_tmp.name,
                  SG_ADB=str(Path(_tmp.name) / 'no-phone.exe'))
sys.path.insert(0, str(Path(__file__).resolve().parent / 'engine'))
import rogsim

if rogsim.WORK != Path(_tmp.name) or not rogsim.FAKE:
    raise RuntimeError('請在獨立的 Python 行程執行測試')
native_run = rogsim.run
import server as app

R, job, know, picks = app.R, app.job, app.know, app.picks
TEAM = (('于吉', ''), ('关羽', ''))
POINT = (306, 320)
ITEM = (POINT, TEAM, 6)


def tearDownModule():
    _tmp.cleanup()


class Assistant(unittest.TestCase):
    def setUp(self):
        R.see()
        job.TL.bg = False
        app.S = app.new()
        app.UNDO.clear()
        app.LASTJ[0] = app._R[0] = None
        app.BG.on = False
        (Path(_tmp.name) / 'know-v2.json').unlink(missing_ok=True)
        app.K = know.Know()
        app.BG.K = app.K

    def fight(self):
        team = dict(team=list(map(list, TEAM)), sid=6, p=.75)
        app.S.update(stage=333, phase='fight', owned=list(map(list, TEAM)), team=team,
                     last=team, rec=dict(best=team, alt=[]), foe=306)

    def test_remove_card_and_undo(self):
        self.fight()
        app.act(dict(act='edit', owned=[['关羽', '']]))
        state = app.view()
        self.assertEqual(state['phase'], 'foe')
        self.assertIsNone(state['team'])
        self.assertIsNone(state['rec'])
        self.assertEqual(state['last']['team'], [['关羽', '']])
        with self.assertRaises(ValueError):
            app.act(dict(act='win'))
        app.act(dict(act='undo'))
        self.assertTrue(app.valid_team(app.S['team']))
        app.act(dict(act='win'))
        self.assertEqual((app.S['stage'], app.S['phase']), (334, 'ins'))
        app.act(dict(act='edit', owned=[['关羽', '']]))
        self.assertEqual(app.S['last']['team'], [['关羽', '']])

    def test_changed_inscription_and_stage(self):
        self.fight()
        ins = next(i for i in R.IID if R.IID[i] not in app.B.C[R.CID['关羽']])
        app.act(dict(act='edit', owned=[['于吉', ''], ['关羽', ins]]))
        self.assertIsNone(app.S['rec'])
        self.assertIsNone(app.S['foe'])
        self.assertEqual(app.S['last']['team'][1][1], ins)
        app.act(dict(act='edit', stage=301))
        self.assertIsNone(app.S['last'])
        self.assertEqual(app.S['phase'], 'card')

    def test_reject_stale_team_and_multiple_tactics(self):
        self.fight()
        self.assertFalse(app.valid_team(dict(team=TEAM, sid=99)))
        app.S['owned'].pop()
        with self.assertRaises(ValueError):
            app.act(dict(act='win'))
        self.assertEqual(app.S['stage'], 333)

    def test_reset_and_refresh_are_distinct(self):
        self.fight()
        app.act(dict(act='lose'))
        app.act(dict(act='reset'))
        with self.assertRaises(ValueError):
            app.act(dict(act='reset'))
        app.act(dict(act='refresh'))
        with self.assertRaises(ValueError):
            app.act(dict(act='refresh'))
        self.assertEqual(app.S['left'], dict(reset=9, refresh=9))
        self.assertEqual(app.S['used'], dict(reset=1, refresh=1))

    def test_edit_after_loss_does_not_give_free_retry(self):
        self.fight()
        app.act(dict(act='lose'))
        app.act(dict(act='edit', owned=[['于吉', '']], left=dict(reset=0, refresh=1)))
        with self.assertRaises(ValueError):
            app.act(dict(act='reset'))
        with self.assertRaises(ValueError):
            app.act(dict(act='foe', lid=306))
        with self.assertRaises(ValueError):
            app.act(dict(act='refresh'))
        self.assertEqual((app.S['phase'], app.S['left']['refresh']), ('lost', 1))
        app.act(dict(act='edit', left=dict(reset=1, refresh=1)))
        app.act(dict(act='reset'))
        self.assertEqual((app.S['phase'], app.S['left']['reset']), ('foe', 0))

    def test_candidates_and_stale_calculation(self):
        options = app.cand()[:20]
        app.act(dict(act='opts', opts=options))
        with self.assertRaises(ValueError):
            app.act(dict(act='take8', cards=options[:7] + [app.cand()[20]]))
        with patch.object(job, 'NOW', object()), self.assertRaises(ValueError):
            app.act(dict(act='opts', opts=[]))
        with patch.object(job, 'start') as start, patch.object(app.open8, 'solve', return_value=dict(rows=[])):
            app.compute()
            j, go = start.call_args.args
            app.S['opts'] = []
            with self.assertRaisesRegex(ValueError, '輸入已更新'):
                go(j)
        self.assertIsNone(app.S['rec'])

    def test_same_seed_and_persistence(self):
        def results(jobs, n, **kw):
            return [dict(win=n-2, n=n, left_down=3, left_up=2) for _ in jobs]
        with patch.object(R, 'run', side_effect=results) as call:
            db = app.K
            db.rate([ITEM, ITEM], 100, 71)
            db.rate([ITEM], 700, 71)
            db.rate([ITEM], 700, 71)
            self.assertEqual(call.call_count, 2)
            self.assertEqual(db.T[POINT][(TEAM, 6)][:2], [698, 700])
            first = db.audit_seed(POINT)
            db.save()
            other = know.Know()
            self.assertNotEqual(other.audit_seed(POINT), first)
            other.rate([ITEM], 700, 71)
            self.assertEqual(call.call_count, 2)
            other.rate([ITEM], 700, 72)
            self.assertEqual(other.T[POINT][(TEAM, 6)][:2], [1396, 1400])
            self.assertFalse((R.WORK / 'know.json').exists())

    def test_concurrent_identical_samples(self):
        barrier = threading.Barrier(2)
        def same(*a, **k):
            barrier.wait(timeout=3)
            return [dict(win=698, n=700, left_down=3, left_up=2)]
        with patch.object(R, 'run', side_effect=same), job.pool(2) as pool:
            list(pool.map(lambda _: app.K.rate([ITEM], 700, 71), range(2)))
        self.assertEqual(app.K.T[POINT][(TEAM, 6)][:2], [698, 700])

    def test_visible_enemy_isolated_from_background(self):
        slots = tuple(min(x) for x in R.slot_ids(205))
        blind = R.variants(205)
        R.see(205, slots)
        try:
            with job.pool(1) as pool:
                self.assertLess(len(pool.submit(R.enemy_versions, 205).result()), len(blind))
            job.TL.bg = True
            with job.pool(1) as pool:
                self.assertEqual(len(pool.submit(R.enemy_versions, 205).result()), len(blind))
            with self.assertRaises(ValueError):
                app.K.rate([ITEM], 1)
            private = know.Know()
            private.save(True)
            self.assertFalse(private.F.exists())
        finally:
            R.see()
            job.TL.bg = False

    def test_final_comparison_uses_new_sample(self):
        app.K.record(POINT, (TEAM, 6), 40, 700, 700, 1.)
        def score(jobs, n, seed0, **kw):
            return [dict(win=n//2 if n == 700 else n, n=n, left_down=3, left_up=2) for _ in jobs]
        with patch.object(R, 'run', side_effect=score):
            j = job.Job('foe', '複驗', picks.FOE_STEPS)
            j.want = True
            r = picks.lineup(j, app.K, dict(TEAM), 320, 306, why=False)
        self.assertEqual((r['best']['n'], r['best']['p']), (700, .5))
        self.assertEqual(r['panel'], dict(used=64, total=64))

    def test_enemy_coverage_and_total(self):
        for lid in app.boot()['foes']:
            with self.subTest(lid=lid):
                panel = R.variants(lid)
                self.assertEqual(sum(w for _, w in panel), 1)
                split = dict(R.allocation(lid, (), 700, 101))
                self.assertEqual(set(split), set(range(len(panel))))
                self.assertEqual(sum(split.values()), 700)
                for i, (_, p) in enumerate(panel):
                    self.assertLess(abs(split[i] - p * 700), 1)
        self.assertEqual(len(R.variants(306)), 64)
        self.assertNotEqual(set(dict(R.allocation(306, (), 8, 101))), set(dict(R.allocation(306, (), 8, 102))))

    def test_native_payload(self):
        def reply(tag, payload, jobs_n):
            lines = [line.split('\t') for line in payload.decode().splitlines()]
            self.assertEqual(len(lines), 64)
            self.assertEqual(len(set(row[0] for row in lines)), 64)
            self.assertEqual(len(set(row[-1] for row in lines)), 64)
            self.assertTrue(all(json.loads(row[-1].replace('@TAPE@', '0'))['playerinfodown']['strategy']['id'] == 6 for row in lines))
            return 'rc=0', '\n'.join('\t'.join([k, '-', n, n, n, '0'] + ['1'] * 5 + ['1' * int(n)])
                                     for _, n, k, *_ in lines)
        with patch.object(R, '_call', side_effect=reply):
            result, = native_run([(R.deck(TEAM), 6, 0, 320, 306)], 700)
        self.assertEqual((result['got'], result['win'], result['n']), (700, 700, 700))

    def test_route_stops_at_first_gap(self):
        ids = R.level_ids(333)
        self.assertEqual(len(ids), 39)
        for i, lid in enumerate(ids):
            if i in (23, 24):
                r = picks.route(app.K, dict(TEAM), 333, app.S['left'])
                self.assertEqual(r['gap']['known'], i)
                self.assertFalse(r['curve'])
                self.assertIsNone(r['chance'])
            app.K.record((lid, 355), (TEAM, 6), 71, 700, 700, 1.)
        r = picks.route(app.K, dict(TEAM), 333, app.S['left'])
        self.assertEqual(r['upto'], 355)
        self.assertEqual(r['gap']['stage'], 356)
        self.assertEqual(r['chance'], 1.)
        self.assertIsNone(picks.route(app.K, dict(TEAM), 421, app.S['left'])['chance'])

    def test_301_requires_all_39_enemies(self):
        ids = R.level_ids(301)
        for i, lid in enumerate(ids):
            if i in (23, 24, 38):
                r = picks.route(app.K, dict(TEAM), 301, app.S['left'])
                self.assertEqual(r['gap']['known'], i)
                self.assertSetEqual(set(r['gap']['missing']), set(ids[i:]))
                self.assertIsNone(r['upto'])
                self.assertIsNone(r['decision'])
                self.assertEqual(r['sections'][0]['avg'], 1.)
            app.K.record((lid, 320), (TEAM, 6), 72, 700, 700, 0.)
        self.assertEqual(picks.route(app.K, dict(TEAM), 301, app.S['left'])['upto'], 320)

    def test_hidden_slot_and_invalid_inputs(self):
        self.fight()
        app.S.update(phase='foe', team=None, rec=None, foe=None)
        with self.assertRaises(ValueError):
            app.act(dict(act='foe', lid=306, slots=[min(x) for x in R.slot_ids(306)]))
        with self.assertRaises(ValueError):
            app.act(dict(act='edit', owned=[]))
        self.assertEqual(len(app.S['owned']), 2)
        app.act(dict(act='edit', stage=334))
        with self.assertRaises(ValueError):
            app.act(dict(act='takeins', ins=app.cand()[0], to='于吉'))

    def test_old_save_and_config_change(self):
        self.fight()
        app.S['owned'].pop()
        app.reconcile()
        self.assertEqual(app.S['last']['team'], [['于吉', '']])
        self.assertIsNone(app.S['team'])
        app.K.record(POINT, (TEAM, 6), 31, 700, 700, 0.)
        app.K.save()
        with patch.object(R, 'CONFIG_ID', 'updated'):
            self.assertFalse(know.Know().T)

    def test_partial_variants_are_not_complete(self):
        app.K.record(POINT, (TEAM, 6), 31, 60, 60, 0.)
        self.assertFalse(app.K.best(POINT, dict(TEAM), covered=True)[1])
        app.K.record(POINT, (TEAM, 6), 31, 700, 700, 0.)
        self.assertEqual(app.K.best(POINT, dict(TEAM), covered=True)[1], TEAM)

    def test_retry_model(self):
        self.assertEqual(picks.reach([[1., 0.]], 1, 0), .5)
        self.assertEqual(picks.reach([[1., 0.]], 0, 1), .75)
        self.assertEqual(picks.reach([[.5], [.5]], 0, 0), .25)
        self.assertEqual(picks.reach([[.5], [.5]], 1, 0), .5)
        self.assertIsNone(picks.reach([], 5, 5))
        self.assertEqual(picks.reach([[.5]], 0, 1), .5)  # 同樣對手，刷新不能抵一次重置
        chance, policy = picks.forecast([[1., 0.]], 0, 1)
        route = dict(decision=dict(policy, goal=350))
        self.assertEqual(picks.advise(route, .1)['do'], 'refresh')
        self.assertEqual(picks.advise(route, .8)['do'], 'fight')


if __name__ == '__main__':
    unittest.main()
