"""Offline lineup search: fast native main pass, one reused cold config.

A search result is a conditional ranking input, not an accepted run. Owned
finalists must be re-run through the normal `guild_boss run` main+CP. Genes with
another inscription or an assumed new card exist only in this search; the cards
on the account are never changed and no live action happens here.
"""
from copy import deepcopy
from functools import lru_cache
import json
from pathlib import Path
import random
import re
import sys
import time
import xml.etree.ElementTree as ET

from . import io
from .context import ROOT,new_output
from .metrics import measure
from .runner import build_battle,prepare_profile
from .runtime import Gate,authorize
from .service import apply_owned_lineup_override,check_sources,library_path,BINDING

# Original BattleLogic::isBattleEnd; same call _run_pass uses as the terminal gate.
IS_BATTLE_END=0x9D70A4
EXEC_TURN=0x9D7424
INSCRIPTION_CONFLICT=0xA3B26C
TAPE_LENGTH=256
CONFIG='evidence/client-resources/runtime-cache-google-20261031/assets/config/'
ACCESS='models/user-card-access-20261101-v2.json'
# User-provided 2026-11-02: rare7+, these five rare6 and all runes are unobtainable.
UNOBTAINABLE_RARE6={2267,2268,2269,2272,2273}
INSCRIPTION_RARE_COST=[0,0,1,1,2,2,3,3,0]
ASSUMED_NEW={'level':70,'stars':5,'evolve':5}
# User-provided 2026-11-02: 70 is easy, 80 last resort, 90 unreachable; evolve per level gate.
LEVEL_EVOLVE={60:4,70:5,80:6}


class NullJournal:
    """Search keeps no per-step raw; finalists get the full raw journal instead."""
    def save(self,stage,value):pass
    def close(self):pass


def tape(seed):
    """Seed 0 keeps the scenario tape; others are reproducible 1..100 bytes."""
    if seed==0:return None
    generator=random.Random(seed)
    return [generator.randint(1,100)for _ in range(TAPE_LENGTH)]


def split_gene(gene):
    """`card212`, `card212+2253` (other inscription), `new35+2253` (assumed copy), `card212@3` (assumed star)."""
    match=re.fullmatch(r'((?:card|new)\d+)(?:@[1-9])?(?:~\d+)?(?:\+(\d+))?',gene)
    if match is None:raise ValueError('bad_lineup_gene:'+gene)
    return match.group(1),int(match.group(2))if match.group(2)else None


def with_inscription(gene,inscription):
    """Replace only the `+inscription` part; keep `@stars` and `~level` annotations."""
    split_gene(gene)
    return re.sub(r'\+\d+$','',gene)+'+'+str(inscription)


def gene_stars(gene):
    match=re.search(r'@(\d)',gene)
    return int(match.group(1))if match else None


def gene_level(gene):
    """`card112~70` assumes that level; the panel follows the native formula."""
    match=re.search(r'~(\d+)',gene)
    return int(match.group(1))if match else None


@lru_cache(maxsize=None)
def catalog():
    """Read-only tables; callers must not mutate the returned rows."""
    root=ET.parse(ROOT/(CONFIG+'CardBaseInfo.xml')).getroot()
    cards={int(c.get('ID')):c for c in root.iter('Card')}
    rares={int(e.get('id')):int(e.get('rare'))for e in ET.parse(ROOT/(CONFIG+'Inscription.xml')).getroot().iter('Inscription')if e.get('rare')}
    guide={int(e.get('id'))for e in ET.parse(ROOT/(CONFIG+'InscriptionGuide.xml')).getroot().iter('Inscription')}
    return cards,rares,guide


def obtainable_inscriptions():
    """Top level of each family only: rare5 plus obtainable rare6."""
    _,rares,guide=catalog()
    return sorted(i for i in guide if rares.get(i)in (5,6)and i not in UNOBTAINABLE_RARE6)


def assumed_card(card_id,cards,uid):
    row=cards[card_id];level=ASSUMED_NEW['level']
    return {'uid':uid,'id':card_id,'level':level,'exp':0,'stars':min(ASSUMED_NEW['stars'],int(row.get('maxstar'))),'bless':0,'inscription':0,
        'rune':0,'skin':0,'evolve':ASSUMED_NEW['evolve'],'lucky':0,'locked':0,
        'attack':float(int(row.get('AT'))+(level-1)*int(row.get('APL'))),
        'hp':float(int(row.get('HP'))+(level-1)*int(row.get('HPL')))}


def apply_hypothetical(lineup,roster,costs):
    """Rewrite in-memory copies only; spare material rows carry assumed cards."""
    cards,rares,_=catalog()
    rows={r['instance']:r for r in roster['cards']}
    used={split_gene(g)[0]for g in lineup}
    spare=[r['instance']for r in roster['cards']if r['observed_current_Card14']['id']==302 and r['instance']not in used]
    resolved=[]
    for gene in lineup:
        alias,inscription=split_gene(gene)
        if alias.startswith('new'):
            target=spare.pop();card=assumed_card(int(alias[3:]),cards,rows[target]['observed_current_Card14']['uid'])
            base=int(cards[card['id']].get('cost'))
            rows[target]['observed_current_Card14']=card
            costs[target]=dict(costs[target],card=card,cost=base,base_cost=base,inscription_add=0)
            alias=target
        if inscription is not None:
            card=rows[alias]['observed_current_Card14'];card['inscription']=inscription
            add=INSCRIPTION_RARE_COST[rares[inscription]-1]
            costs[alias]=dict(costs[alias],card=card,cost=costs[alias]['base_cost']+add+costs[alias].get('rune_delta',0),inscription_add=add)
        stars=gene_stars(gene)
        if stars is not None:
            # Hypothesis (unverified): stars only select the skill list; panel attack/hp do not depend on them.
            card=rows[alias]['observed_current_Card14'];top=int(cards[card['id']].get('maxstar'))
            if stars>top:raise ValueError('stars_above_maxstar:'+gene)
            if card['rune']and stars<top:raise ValueError('rune_requires_maxstar:'+gene)
            card['stars']=stars;costs[alias]=dict(costs[alias],card=card)
        level=gene_level(gene)
        if level is not None:
            card=rows[alias]['observed_current_Card14'];row=cards[card['id']]
            if level not in LEVEL_EVOLVE:raise ValueError('level_not_reachable:'+gene)
            card['level']=level;card['evolve']=max(card['evolve'],LEVEL_EVOLVE[level])
            card['attack']=float(int(row.get('AT'))+(level-1)*int(row.get('APL')))
            card['hp']=float(int(row.get('HP'))+(level-1)*int(row.get('HPL')))
            costs[alias]=dict(costs[alias],card=card)
        resolved.append(alias)
    return resolved


def card_name(card_id):
    row=catalog()[0].get(card_id)
    return row.get('Name')if row is not None else None


def duplicate_names(card_ids):
    """Same-name cards (not only the same CardID) cannot share one lineup (user rule 2026-12-07)."""
    seen={};dups=[]
    for card_id in card_ids:
        name=card_name(card_id)or'id%d'%card_id
        if name in seen:dups.append((name,seen[name],card_id))
        else:seen[name]=card_id
    return dups


def check_unique_names(resolved,roster):
    rows={r['instance']:r for r in roster['cards']}
    dups=duplicate_names([rows[a]['observed_current_Card14']['id']for a in resolved])
    if dups:raise ValueError('duplicate_card_name:'+','.join('%s(%d/%d)'%d for d in dups))


CONFLICT_TABLE=Path(__file__).resolve().parents[3]/'models'/'inscription-conflicts-owned-20261208.json'


@lru_cache(maxsize=None)
def conflict_table():
    """(CardID, stars) -> inscription IDs the original client conflict getter (0xA3B26C) rejects."""
    if not CONFLICT_TABLE.exists():return {}
    data=json.loads(CONFLICT_TABLE.read_text(encoding='utf-8'))
    return {(r['card_id'],r['stars']):{c['id']for c in r['conflicts']}for r in data['cards']}


_conflict_unknown_warned=set()


def check_inscription_conflicts(resolved,roster):
    """Each card can only carry inscriptions its own skills do not conflict with (e.g. 張飛 暴走 vs 斗魂)."""
    rows={r['instance']:r for r in roster['cards']};table=conflict_table();bad=[]
    for alias in resolved:
        card=rows[alias]['observed_current_Card14']
        if not card['inscription']:continue
        key=(card['id'],card['stars'])
        if key not in table:
            if key not in _conflict_unknown_warned:
                _conflict_unknown_warned.add(key)
                print('warning: inscription conflict unknown for card %d @%d (not in %s)'%(key+(CONFLICT_TABLE.name,)),file=sys.stderr)
            continue
        if card['inscription']in table[key]:bad.append('%s(%d)+%d'%(card_name(card['id']),card['id'],card['inscription']))
    if bad:raise ValueError('inscription_conflict:'+','.join(bad))


def compose_case(scenario_name,lineup,seed,max_size=None):
    scenario=deepcopy(io.read(scenario_name))
    roster,index,costs,refs=io.load_sources(scenario)
    if max_size is not None:scenario['constraints']['max_lineup_size']=max_size
    resolved=apply_hypothetical(lineup,roster,costs)
    # Cost cap and size are enforced by compose/compose_rotation; names are not.
    check_unique_names(resolved,roster)
    check_inscription_conflicts(resolved,roster)
    apply_owned_lineup_override(scenario,resolved,roster,refs['roster'])
    replacement=tape(seed)
    if replacement is not None:scenario['random_tape']=replacement
    return io.compose_request(scenario,roster,index,costs,refs)


def seal_plan(scenario_name,out,library):
    """One exact plan/authorization file set shared by read-only workers."""
    from .runtime import save_new,ref,LIBRARY_BYTES,LIBRARY_SHA
    binding=check_sources();out=Path(out)
    scenario=io.read(scenario_name)
    rotation=scenario['kind']=='conditional_boss_offline_scenario'
    # Rotation plans insist on a declared CP; workers still run only main passes.
    budgets={**scenario['budgets'],'checkpoint_replays':1 if rotation else 0}
    effective=deepcopy(scenario);effective['budgets']=budgets
    effective_path=out/'scenario.json';save_new(effective_path,effective)
    request=io.compose_file(str(effective_path));save_new(out/'request.json',request)
    pins={}
    for pin in binding['files']+binding['external_formal_dependencies']+[io.ref(BINDING),io.ref(effective_path)]:
        pins[pin['file']]=pin
    ends=2 if rotation else 1
    plan={'kind':'root_BossRotation_native_plan_v1'if rotation else'root_Guild1101_native_plan_v1',
        'schema_version':1,'single_worker':True,'status':'explicit_user_offline_search',
        'request':ref(out/'request.json'),'source_pins':list(pins.values()),'budgets':budgets,
        'maximum_native_ends':ends,'library':{'path':library,'bytes':LIBRARY_BYTES,'sha256':LIBRARY_SHA},
        'native_result_yet':None,'execution_requires_separate_root_exact_authorization':False,
        'scope':'Offline search worker base config; finalists need normal main+CP.'}
    plan_pin=save_new(out/'plan.json',plan)
    save_new(out/'authorization.json',{
        'kind':'root_authorized_BossRotation_native_v1'if rotation else'root_authorized_Guild1101_native_v1',
        'allowed':True,'authorization_basis':'User delegated offline lineup search; offline execution only.',
        'plan':plan_pin,'request':plan['request'],'source_pins':plan['source_pins'],
        'budgets':budgets,'maximum_native_ends':ends,'conditional_assumptions_accepted':True})
    return out/'plan.json',out/'authorization.json'


def unknown_primary(metrics):
    """Boss hits whose settled loss is Unknown (interleaved writes). measure() leaves them out of the
    candidate curve, so primary_known treats them as 0; count them and keep the request as an upper bound.
    Computed here because metrics.py is a hash-pinned accepted source (models/boss-rotation-cli-binding-v9.json)."""
    rows=[p for p in metrics['API_pairs']if p['api']=='receiveDamage'and p['target_role']=='primary'
          and p['direct_store_settled_available_HP_loss_candidate']is None]
    return {'primary_unknown_calls':len(rows),'primary_unknown_request_upper':sum(max(0,p['request_signed32'])for p in rows)}


def boss_start_hp(request):
    """The boss card_hp handed to the native initPlayers tuple (same value the phone exporter writes)."""
    from ..native_boss import parse_boss_initialization
    enemies=len(request['native_replay_json']['playerinfoup']['card'])
    return parse_boss_initialization(request['boss_initialization'],enemy_count=enemies)['native_tuple']['card_hp']


def primary_hp_end(state):
    """Last observed HP of the original boss; None when it was never observed."""
    rows=[r for r in state['registry'].values()if r.get('role')=='primary'and r.get('last')]
    if len(rows)!=1:return None
    hp=rows[0]['last'].get('hp')if 'hp'in rows[0]['last']else rows[0]['last'].get('last_observed',{}).get('hp')
    return hp


class Worker:
    def __init__(self,plan_path,auth_path):
        permit=authorize(plan_path,auth_path)
        self.budgets=permit['plan']['budgets'];self.gate=Gate(self.budgets);self.journal=NullJournal()
        self.engine,self.observer=build_battle(permit['request'],self.gate,self.journal,permit=permit,initialize=False)

    def _reset_gate(self):
        fresh=Gate(self.budgets)
        self.gate.started,self.gate.end,self.gate.steps,self.gate.events=fresh.started,fresh.end,0,0

    def conflict(self,card_id,stars,inscription):
        """Original client getter; a conflict means the slot cannot hold it."""
        return bool(self.engine._call(INSCRIPTION_CONFLICT,self.engine.config,card_id,stars,0,inscription))

    def run(self,request):
        engine,observer,gate=self.engine,self.observer,self.gate
        started=time.monotonic()
        engine.restore(observer.cold_checkpoint);self._reset_gate()
        prepare_profile(engine,observer,request,gate,self.journal)
        steps=0
        while not engine._call(IS_BATTLE_END,engine.logic):
            steps+=1;gate.step();observer.set_step(steps,'native_execTurn')
            engine._call(EXEC_TURN,engine.logic);observer.flush_host_return()
        observer.capture_curve(force=True)
        metrics=measure(observer.state,request['scoring_assumption'])
        curve=metrics['UI_curve_candidates']
        last=curve[-1]if curve else None
        end=primary_hp_end(observer.state)
        start=boss_start_hp(request)
        return {'primary_known':(last or {}).get('candidate_cumulative_by_role',{}).get('primary',0),
            'primary_hp_end':end,'primary_net':None if end is None else start-max(end,0),
            **unknown_primary(metrics),
            'ui_round':last['UI_round']if last else 0,'steps':steps,
            'curve':[row.get('candidate_cumulative_by_role',{}).get('primary',0)for row in curve],
            'seconds':round(time.monotonic()-started,2)}


_WORKER=None
_PATHS=None


def _init(plan_path,auth_path):
    global _WORKER,_PATHS
    _PATHS=(plan_path,auth_path);_WORKER=Worker(plan_path,auth_path)


def _case(job):
    scenario,lineup,seed,max_size=job
    try:
        request=compose_case(scenario,lineup,seed,max_size)
        for card in request['native_replay_json']['playerinfodown']['card']:
            if card['inscription']and _WORKER.conflict(card['id'],card['stars'],card['inscription']):
                return {'lineup':list(lineup),'seed':seed,'error':'inscription_conflict'}
        return {'lineup':list(lineup),'seed':seed,'cost':request['cost'],**_WORKER.run(request)}
    except Exception as error:
        # A failed guest call poisons the VM, so later cases need a fresh one.
        if _WORKER.engine.failure is not None:_init(*_PATHS)
        return {'lineup':list(lineup),'seed':seed,'error':type(error).__name__+':'+str(error)}


def candidates(scenario_name,per_card=6):
    """Best owned instances per CardID; different inscriptions stay separate."""
    scenario=io.read(scenario_name);roster,_,costs,_=io.load_sources(scenario)
    groups={}
    for row in roster['cards']:
        card=row['observed_current_Card14']
        if row['current_unnamed_u16_at_0x3a']['value']!=0:continue
        groups.setdefault(card['id'],[]).append((row['instance'],card))
    chosen={}
    for card_id,rows in groups.items():
        rows.sort(key=lambda r:(r[1]['stars'],r[1]['level'],r[1]['evolve'],r[1]['attack']+r[1]['hp']/10),reverse=True)
        seen=set()
        for alias,card in rows:
            if card['inscription']in seen:continue
            seen.add(card['inscription'])
            chosen[alias]={'id':card_id,'cost':costs[alias]['cost'],'level':card['level'],'stars':card['stars'],
                'evolve':card['evolve'],'base_cost':costs[alias]['base_cost']+costs[alias].get('rune_delta',0)}
            if len(seen)>=per_card:break
    return chosen


def legal(lineup,pool,cost_cap,size):
    ids=[pool[a]['id']for a in lineup]
    return 1<=len(lineup)<=size and not duplicate_names(ids)and sum(pool[a]['cost']for a in lineup)<=cost_cap


def new_candidates(scenario_name):
    """Guide cards the user can still obtain, as assumed Lv70 5-star copies."""
    cards,_,_=catalog();access=io.read(ACCESS);interval=access['unavailable_interval']
    blocked={int(r['card_id'])for key in ('entries','cards','bound_entries')for r in interval.get(key,[])}
    if not blocked:raise ValueError('unavailable_interval_entries_required')
    owned=candidates(scenario_name);best={}
    for row in owned.values():best[row['id']]=max(best.get(row['id'],0),row['stars'])
    chosen={}
    for card_id,card in cards.items():
        name=card.get('Name')or''
        if card_id in blocked or '*'in name or card.get('type')!='0' or card_id>=500:continue
        stars=min(ASSUMED_NEW['stars'],int(card.get('maxstar')))
        if best.get(card_id,0)>=stars:continue
        cost=int(card.get('cost'))
        chosen['new%d'%card_id]={'id':card_id,'cost':cost,'base_cost':cost,'level':ASSUMED_NEW['level'],
            'stars':stars,'evolve':ASSUMED_NEW['evolve']}
    return chosen


class Search:
    """Random screening, evolutionary refinement, seed-heavy final, then ablation."""
    def __init__(self,scenario,out,*,library=None,processes=12,max_size=8,inscriptions=False,new_cards=False,log=print,objective='net'):
        import multiprocessing
        if objective not in ('net','gross'):raise ValueError('objective_net_or_gross')
        # net = boss start HP - terminal HP (user 2026-12-04: score follows net damage when the boss heals).
        self.objective=objective
        self.scenario=scenario;self.max_size=max_size;self.log=log
        self.out=new_output(out);self.out.mkdir(parents=True,exist_ok=False)
        plan,auth=seal_plan(scenario,self.out,library_path(library))
        self.pool=multiprocessing.Pool(processes,_init,(str(plan),str(auth)))
        self.stream=(self.out/'results.jsonl').open('x',encoding='utf-8')
        self.scores={};self.rounds={};self.errors={};self.selection={};self.candidates=candidates(scenario)
        if new_cards:self.candidates.update(new_candidates(scenario))
        self.inscriptions=obtainable_inscriptions()if inscriptions else []
        self.rares=catalog()[1]
        self.cost_cap=io.read(scenario)['constraints']['cost_cap']

    def info(self,gene):
        alias,inscription=split_gene(gene);row=self.candidates[alias]
        if inscription is None:return {**row}
        return {**row,'cost':row['base_cost']+INSCRIPTION_RARE_COST[self.rares[inscription]-1]}

    def valid(self,lineup):
        for gene in lineup:
            alias,inscription=split_gene(gene)
            evolve=max(self.candidates[alias]['evolve'],LEVEL_EVOLVE.get(gene_level(gene),0))
            if inscription is not None and evolve<self.rares[inscription]-1:return False
        return legal(lineup,{g:self.info(g)for g in lineup},self.cost_cap,self.max_size)

    def evaluate(self,stage,lineups,seeds):
        jobs=[(self.scenario,tuple(l),s,self.max_size)for l in lineups for s in seeds
              if s not in self.scores.get(tuple(l),{})]
        started=time.monotonic()
        for i,row in enumerate(self.pool.imap_unordered(_case,jobs,chunksize=1),1):
            row['stage']=stage;self.stream.write(json.dumps(row,ensure_ascii=False)+'\n');self.stream.flush()
            key=tuple(row['lineup'])
            value=row.get('primary_net')if self.objective=='net'else row.get('primary_known')
            self.scores.setdefault(key,{})[row['seed']]=value if value is not None else 0
            self.rounds.setdefault(key,{})[row['seed']]=row.get('ui_round',0)
            if 'error' in row:self.errors[key]=row['error']
            if i%100==0:self.log(stage,i,len(jobs),round(time.monotonic()-started))

    def mean(self,lineup,seeds=None):
        """Mean over `seeds` only (all evaluated seeds when None); -1 when none were run."""
        values=self.scores.get(tuple(lineup),{})
        if seeds is not None:values={k:v for k,v in values.items()if k in set(seeds)}
        return sum(values.values())/len(values)if values else -1

    def random_lineup(self,generator,names,tries=100000):
        for _ in range(tries):
            size=generator.randint(5,self.max_size);lineup=generator.sample(names,size)
            if self.valid(lineup):return lineup
        raise ValueError('no_valid_random_lineup_after_%d_tries(cost_cap=%s)'%(tries,self.cost_cap))

    def mutate(self,generator,lineup,names):
        for _ in range(200):
            child=list(lineup);kind=generator.random()
            if self.inscriptions and kind<.45:
                i=generator.randrange(len(child))
                child[i]=with_inscription(child[i],generator.choice(self.inscriptions))
            elif kind<.7:child[generator.randrange(len(child))]=generator.choice(names)
            elif kind<.85:
                i,j=generator.sample(range(len(child)),2);child[i],child[j]=child[j],child[i]
            elif kind<.93 and len(child)<self.max_size:child.insert(generator.randrange(len(child)+1),generator.choice(names))
            elif len(child)>5:child.pop(generator.randrange(len(child)))
            if child!=list(lineup)and self.valid(child):return child
        return list(lineup)

    def card_effects(self):
        """Mean score of lineups containing a card, with at least 3 appearances."""
        totals={}
        for lineup,values in self.scores.items():
            score=sum(values.values())/len(values)
            for gene in lineup:totals.setdefault(split_gene(gene)[0],[]).append(score)
        return sorted(((sum(v)/len(v),len(v),a)for a,v in totals.items()if len(v)>=3),reverse=True)

    def report(self,lineup,seeds=None):
        """Statistics over `seeds` (run() passes held-out seeds only; None = every evaluated seed)."""
        row=self.scores[tuple(lineup)];turns=self.rounds[tuple(lineup)];held=set(seeds)if seeds is not None else set(row)
        values=sorted(v for k,v in row.items()if k in held);rounds=[v for k,v in turns.items()if k in held]
        n=len(values);genes=[self.info(g)for g in lineup]
        return {'lineup':list(lineup),'cost':sum(g['cost']for g in genes),'ids':[g['id']for g in genes],'n':n,
            'mean':round(sum(values)/n),'min':values[0],'p10':values[n//10],'median':values[n//2],'p90':values[n*9//10],
            'max':values[-1],'reach_round40_rate':round(sum(r>=40 for r in rounds)/n,3),
            'mean_end_round':round(sum(rounds)/n,1),'hypothetical_slots':sum('+'in g or g.startswith('new')for g in lineup),
            'selection_mean':round(sum(self.selection.get(tuple(lineup),[0]))/max(1,len(self.selection.get(tuple(lineup),[]))))}

    def ablate(self,lineup,seeds):
        """What each hypothetical inscription or new card adds to this lineup."""
        rows=[];base=self.mean(lineup,seeds)
        for i,gene in enumerate(lineup):
            alias,inscription=split_gene(gene)
            if alias.startswith('new'):kind,variant='drop_card',lineup[:i]+lineup[i+1:]
            elif inscription is not None:kind,variant='owned_inscription',lineup[:i]+(alias,)+lineup[i+1:]
            else:continue
            if not self.valid(variant):continue
            self.evaluate('ablate',[variant],seeds)
            rows.append({'gene':gene,'replacement':kind,'mean_without':round(self.mean(variant,seeds)),'gain':round(base-self.mean(variant,seeds))})
        return sorted(rows,key=lambda r:r['gain'],reverse=True)

    def run(self,*,seed=1,screen=1200,generations=8,children=60,keep=16,final=24,final_seeds=12,deep=3,deep_seeds=60,seeds=(0,1,2),seeds_lineups=()):
        """Selection and scoring use disjoint seeds (ai_review 修法 3).

        Screen: seeds[:2]. Elite and each generation: a fresh block of len(seeds) seeds, and parents are
        re-run on it, so a lucky parent cannot keep its place on old luck. Finalists are chosen by the mean
        of their per-generation means, then ranked and reported only on held-out seeds 100.. and 1000...
        """
        generator=random.Random(seed);names=sorted(self.candidates);width=len(seeds)
        if not 1<=final_seeds<=200:raise ValueError('final_seeds_1_to_200')  # 100..299, below generation blocks
        self.selection={}
        def block(g):  # generation g (elite = -1) seeds, disjoint from screen, final and deep seeds
            start=300+width*(g+1)
            if start+width>1000:raise ValueError('too_many_generations_for_seed_blocks')
            return list(range(start,start+width))
        def judge(stage,lineups,g):
            ids=block(g);self.evaluate(stage,lineups,ids)
            for l in lineups:self.selection.setdefault(tuple(l),[]).append(self.mean(l,ids))
            return sorted({tuple(l)for l in lineups},key=lambda l:self.mean(l,ids),reverse=True)
        self.log('candidates',len(names),'inscriptions',len(self.inscriptions),'cost_cap',self.cost_cap)
        self.evaluate('screen',[self.random_lineup(generator,names)for _ in range(screen)]+list(seeds_lineups),seeds[:2])
        strong=[a for _,_,a in self.card_effects()[:45]]or names
        strong=sorted(set(strong)|{split_gene(g)[0]for l in seeds_lineups for g in l})
        population=sorted(self.scores,key=lambda l:self.mean(l,seeds[:2]),reverse=True)[:keep]
        population=judge('elite',population,-1)[:keep]
        for generation in range(generations):
            parents=population
            offspring=[tuple(self.mutate(generator,generator.choice(parents),strong))for _ in range(children)]
            population=judge('gen%d'%generation,list(dict.fromkeys(list(parents)+offspring)),generation)[:keep]
            self.log('generation',generation,round(self.mean(population[0],block(generation))),population[0])
        score=lambda l:sum(self.selection[l])/len(self.selection[l])
        ranked=sorted(self.selection,key=score,reverse=True)[:final]
        final_set=list(range(100,100+final_seeds))
        self.evaluate('final',ranked,final_set)
        ranked=sorted(ranked,key=lambda l:self.mean(l,final_set),reverse=True)
        deep_set=list(range(1000,1000+deep_seeds))
        self.evaluate('deep',ranked[:deep],deep_set)
        # Finalists are ranked on final_set, so only deep_set is untouched by any choice: the top `deep`
        # report deep-set statistics; the rest can only report the ranking seeds (flagged).
        stats_seeds=lambda l:deep_set if l in ranked[:deep]and deep_seeds else final_set
        ablation=self.ablate(tuple(ranked[0]),final_set)
        summary={'scenario':self.scenario,'objective':self.objective,'seeds':list(seeds),'final_seed_count':len(final_set),'deep_seed_count':len(final_set)+deep_seeds,
            'seed_policy':'selection: screen 0..1, generation blocks 300..999; finalist ranking: 100..; top finalists report only 1000.. (never used for any choice)',
            'total_battles':sum(len(v)for v in self.scores.values()),'distinct_lineups':len(self.scores),
            'assumed_new_card':ASSUMED_NEW if any(a.startswith('new')for a in self.candidates)else None,
            'card_effects_top':[{'mean':round(m),'n':n,'instance':a,'id':self.candidates[a]['id'],'stars':self.candidates[a]['stars']}for m,n,a in self.card_effects()[:30]],
            'finalists':[dict(self.report(l,stats_seeds(l)),stats_seeds='deep_holdout'if stats_seeds(l)is deep_set else'final_ranking_seeds_biased_up')for l in ranked],
            'ablation_of_best':ablation,
            'status':'unverified_search_ranking_finalists_need_normal_main_plus_CP'}
        (self.out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
        self.stream.close();self.pool.close();self.pool.join()
        return summary
