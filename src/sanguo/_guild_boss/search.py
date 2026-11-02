"""Offline owned-lineup search: fast native main pass, one reused cold config.

A search result is a conditional ranking input, not an accepted run. Every
reported finalist must be re-run through the normal `guild_boss run` main+CP.
No live action, card change or score-formula claim happens here.
"""
from copy import deepcopy
import json
from pathlib import Path
import random
import time

from . import io
from .context import new_output
from .metrics import measure
from .runner import build_battle,prepare_profile
from .runtime import Gate,authorize
from .service import apply_owned_lineup_override,check_sources,library_path,BINDING

# Original BattleLogic::isBattleEnd; same call _run_pass uses as the terminal gate.
IS_BATTLE_END=0x9D70A4
EXEC_TURN=0x9D7424
TAPE_LENGTH=256


class NullJournal:
    """Search keeps no per-step raw; finalists get the full raw journal instead."""
    def save(self,stage,value):pass
    def close(self):pass


def tape(seed):
    """Seed 0 keeps the scenario tape; others are reproducible 1..100 bytes."""
    if seed==0:return None
    generator=random.Random(seed)
    return [generator.randint(1,100)for _ in range(TAPE_LENGTH)]


def compose_case(scenario_name,lineup,seed,max_size=None):
    scenario=deepcopy(io.read(scenario_name))
    roster,index,costs,refs=io.load_sources(scenario)
    if max_size is not None:scenario['constraints']['max_lineup_size']=max_size
    apply_owned_lineup_override(scenario,list(lineup),roster,refs['roster'])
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


class Worker:
    def __init__(self,plan_path,auth_path):
        permit=authorize(plan_path,auth_path)
        self.budgets=permit['plan']['budgets'];self.gate=Gate(self.budgets);self.journal=NullJournal()
        self.engine,self.observer=build_battle(permit['request'],self.gate,self.journal,permit=permit,initialize=False)

    def _reset_gate(self):
        fresh=Gate(self.budgets)
        self.gate.started,self.gate.end,self.gate.steps,self.gate.events=fresh.started,fresh.end,0,0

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
        return {'primary_known':(last or {}).get('candidate_cumulative_by_role',{}).get('primary',0),
            'ui_round':last['UI_round']if last else 0,'steps':steps,
            'curve':[row.get('candidate_cumulative_by_role',{}).get('primary',0)for row in curve],
            'seconds':round(time.monotonic()-started,2)}


_WORKER=None


def _init(plan_path,auth_path):
    global _WORKER
    _WORKER=Worker(plan_path,auth_path)


def _case(job):
    scenario,lineup,seed,max_size=job
    try:
        request=compose_case(scenario,lineup,seed,max_size)
        return {'lineup':list(lineup),'seed':seed,'cost':request['cost'],**_WORKER.run(request)}
    except Exception as error:
        return {'lineup':list(lineup),'seed':seed,'error':type(error).__name__+':'+str(error)}


def candidates(scenario_name,per_card=2):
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
            chosen[alias]={'id':card_id,'cost':costs[alias]['cost'],'level':card['level'],'stars':card['stars']}
            if len(seen)>=per_card:break
    return chosen


def legal(lineup,pool,cost_cap,size):
    ids=[pool[a]['id']for a in lineup]
    return 1<=len(lineup)<=size and len(set(ids))==len(ids)and sum(pool[a]['cost']for a in lineup)<=cost_cap


class Search:
    """Three stages: random screening, evolutionary refinement, seed-heavy final."""
    def __init__(self,scenario,out,*,library=None,processes=12,max_size=8,log=print):
        import multiprocessing
        self.scenario=scenario;self.max_size=max_size;self.log=log
        self.out=new_output(out);self.out.mkdir(parents=True,exist_ok=False)
        plan,auth=seal_plan(scenario,self.out,library_path(library))
        self.pool=multiprocessing.Pool(processes,_init,(str(plan),str(auth)))
        self.stream=(self.out/'results.jsonl').open('x',encoding='utf-8')
        self.scores={};self.candidates=candidates(scenario)
        self.cost_cap=io.read(scenario)['constraints']['cost_cap']

    def evaluate(self,stage,lineups,seeds):
        jobs=[(self.scenario,tuple(l),s,self.max_size)for l in lineups for s in seeds
              if s not in self.scores.get(tuple(l),{})]
        started=time.monotonic()
        for i,row in enumerate(self.pool.imap_unordered(_case,jobs,chunksize=1),1):
            row['stage']=stage;self.stream.write(json.dumps(row,ensure_ascii=False)+'\n');self.stream.flush()
            if 'error'not in row:self.scores.setdefault(tuple(row['lineup']),{})[row['seed']]=row['primary_known']
            if i%100==0:self.log(stage,i,len(jobs),round(time.monotonic()-started))

    def mean(self,lineup):
        values=self.scores.get(tuple(lineup),{})
        return sum(values.values())/len(values)if values else -1

    def random_lineup(self,generator,names):
        while True:
            size=generator.randint(5,self.max_size);lineup=generator.sample(names,size)
            if legal(lineup,self.candidates,self.cost_cap,self.max_size):return lineup

    def mutate(self,generator,lineup,names):
        for _ in range(200):
            child=list(lineup);kind=generator.random()
            if kind<.55:child[generator.randrange(len(child))]=generator.choice(names)
            elif kind<.8:
                i,j=generator.sample(range(len(child)),2);child[i],child[j]=child[j],child[i]
            elif kind<.9 and len(child)<self.max_size:child.insert(generator.randrange(len(child)+1),generator.choice(names))
            elif len(child)>5:child.pop(generator.randrange(len(child)))
            if child!=list(lineup)and len(set(child))==len(child)and legal(child,self.candidates,self.cost_cap,self.max_size):return child
        return list(lineup)

    def card_effects(self):
        """Mean score of lineups containing a card, with at least 3 appearances."""
        totals={}
        for lineup,values in self.scores.items():
            score=sum(values.values())/len(values)
            for alias in lineup:totals.setdefault(alias,[]).append(score)
        return sorted(((sum(v)/len(v),len(v),a)for a,v in totals.items()if len(v)>=3),reverse=True)

    def run(self,*,seed=1,screen=1200,generations=8,children=60,keep=16,final=24,final_seeds=12,seeds=(0,1,2),seeds_lineups=()):
        generator=random.Random(seed);names=sorted(self.candidates)
        self.log('candidates',len(names),'cost_cap',self.cost_cap)
        self.evaluate('screen',[self.random_lineup(generator,names)for _ in range(screen)]+list(seeds_lineups),seeds[:2])
        strong=[a for _,_,a in self.card_effects()[:45]]or names
        population=sorted(self.scores,key=self.mean,reverse=True)[:keep]
        self.evaluate('elite',population,seeds)
        for generation in range(generations):
            parents=sorted(population,key=self.mean,reverse=True)[:keep]
            offspring=[self.mutate(generator,generator.choice(parents),strong)for _ in range(children)]
            self.evaluate('gen%d'%generation,offspring,seeds)
            population=sorted(set(parents)|{tuple(c)for c in offspring},key=self.mean,reverse=True)[:keep]
            self.log('generation',generation,round(self.mean(population[0])),population[0])
        ranked=sorted((l for l,v in self.scores.items()if len(v)>=len(seeds)),key=self.mean,reverse=True)[:final]
        self.evaluate('final',ranked,list(seeds)+list(range(100,100+final_seeds)))
        table=[]
        for lineup in sorted(ranked,key=self.mean,reverse=True):
            values=sorted(self.scores[tuple(lineup)].values())
            table.append({'lineup':list(lineup),'cost':sum(self.candidates[a]['cost']for a in lineup),
                'ids':[self.candidates[a]['id']for a in lineup],'n':len(values),'mean':round(sum(values)/len(values)),
                'min':values[0],'median':values[len(values)//2],'max':values[-1]})
        summary={'scenario':self.scenario,'seeds':list(seeds),'final_seed_count':len(seeds)+final_seeds,
            'total_battles':sum(len(v)for v in self.scores.values()),'distinct_lineups':len(self.scores),
            'card_effects_top':[{'mean':round(m),'n':n,'instance':a,**self.candidates[a]}for m,n,a in self.card_effects()[:30]],
            'finalists':table,'status':'unverified_search_ranking_finalists_need_normal_main_plus_CP'}
        (self.out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
        self.stream.close();self.pool.close();self.pool.join()
        return summary
