"""Exact per-round field table: python tr.py <scenario> <seed> <genes...>"""
import sys, tempfile, collections
from pathlib import Path
sys.path.insert(0, 'src')
sys.stdout.reconfigure(encoding='utf-8')
import xml.etree.ElementTree as ET
from sanguo._guild_boss.search import Worker, seal_plan, compose_case, IS_BATTLE_END, EXEC_TURN
from sanguo._guild_boss.service import library_path
from sanguo._guild_boss.runner import prepare_profile

C = 'evidence/client-resources/runtime-cache-google-20261031/assets/config/'
CARDS = {int(c.get('ID')): c.get('Name') for c in ET.parse(C + 'CardBaseInfo.xml').getroot().iter('Card')}

def main():
    scenario, seed, genes = sys.argv[1], int(sys.argv[2]), sys.argv[3:]
    out = Path('outputs/mech-tr-' + next(tempfile._get_candidate_names()))
    out.mkdir()
    plan, auth = seal_plan(scenario, out, library_path(None))
    w = Worker(str(plan), str(auth))
    req = compose_case(scenario, genes, seed, 8)
    import os
    p = req["native_replay_json"]["playerinfodown"]
    if os.environ.get("GATE"): p["strategystartturn"] = int(os.environ["GATE"])
    if os.environ.get("SID"): p["strategy"] = dict(p["strategy"], id=int(os.environ["SID"]), level=60)
    e, o, g = w.engine, w.observer, w.gate
    e.restore(o.cold_checkpoint); w._reset_gate(); prepare_profile(e, o, req, g, w.journal)
    steps = 0; last = None; printed = -1
    def show():
        nonlocal printed
        row = o.capture_curve(force=True)
        ui = row['UI_round']
        if ui == printed: return
        printed = ui
        cards = {c['instance']: c for c in row['cards'] if c}
        zones = collections.defaultdict(list)
        for name, places in row['zone_presence'].items():
            c = cards.get(name)
            if not c: continue
            for p in places:
                zones[p['side'], p['zone']].append((p['slot'], CARDS.get(c['card_id'], c['card_id']), c))
        def f(k, wait=False):
            return ' '.join(f"{s}{n}[{c['hp']}/{c['max_hp']} a{c['attack_total']}" + (f" w{c['remaining_wait']}" if wait else '') + ']' for s, n, c in sorted(zones.get(k, []), key=lambda t: t[0]))
        keys = sorted({k[1] for k in zones})
        hand = [z for z in keys if z not in ('field', 'grave', 'deck')]
        print(f"R{ui} wall {row['walls']['down']['hp']} | F: {f(('down', 'field'))} | H: " + ' '.join(f(('down', z), True) for z in hand) + f" | E: {f(('up', 'field'))} | EH: " + ' '.join(f(('up', z), True) for z in hand) + f" | G: {' '.join(n for _, n, _ in zones.get(('down', 'grave'), []))}")
    show()
    while not e._call(IS_BATTLE_END, e.logic):
        steps += 1; g.step(); o.set_step(steps, 'native_execTurn')
        e._call(EXEC_TURN, e.logic); o.flush_host_return()
        turn = o.oracle.read32(e.logic + 0x28, signed=True)
        if turn != last:
            last = turn; show()
    print('steps', steps)

if __name__ == '__main__':
    main()
