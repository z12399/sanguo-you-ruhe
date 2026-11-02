"""Star ladder: which star of which card changes the result of one stage.

Stars select a card's skill list, so a full star product is wasteful. Each card
is first compared at 1 star and max star on the same tapes; a card whose ends
are exactly equal is dropped, any other gets every star. Stars are not monotone
(Card22 at 3-4 stars lost 3/4 of the damage on boss 1000), so a statistical gate
on the two ends would hide such holes. The lineup itself stays fixed, so a
result reads "this card at this star inside this lineup", not a new best team.
"""
from math import sqrt
import json

from .search import Search,catalog,gene_stars,split_gene

Z95=1.96
SURVIVE_ROUND=40
SURVIVE_RATE=.9
NEAR_BEST=.95
REACH_SHIFT=.1
HARD_TO_GET={35,62,64,65,69,75}
# Card70 is weak below 4 stars per the user, so only its top star is worth a run.
TOP_ONLY={70}


def star_rungs(card_id,owned,top):
    """User-provided 2026-11-02: owned max star is enough, except hard-to-get tier 1 cards."""
    if card_id in TOP_ONLY:return [top]
    if card_id in HARD_TO_GET or not owned:return list(range(1,top+1))
    return list(range(min(owned,top),top+1))


def with_stars(gene,stars):
    alias,inscription=split_gene(gene)
    return alias+'@%d'%stars+('+%d'%inscription if inscription is not None else '')


def paired(low,high):
    """Mean of high-low on shared tapes and its 95% half width."""
    seeds=sorted(set(low)&set(high));diffs=[high[s]-low[s]for s in seeds];n=len(diffs)
    if n<2:raise ValueError('paired_needs_two_tapes')
    mean=sum(diffs)/n;variance=sum((d-mean)**2 for d in diffs)/(n-1)
    return {'n':n,'mean':round(mean),'half_width':round(Z95*sqrt(variance/n))}


def is_real(row):
    return abs(row['mean'])>row['half_width']


def stats(scores,rounds):
    values=sorted(scores.values());n=len(values)
    return {'n':n,'mean':round(sum(values)/n),'min':values[0],'p10':values[n//10],'median':values[n//2],'max':values[-1],
        'reach_round40_rate':round(sum(r>=SURVIVE_ROUND for r in rounds.values())/n,3),
        'mean_end_round':round(sum(rounds.values())/n,1)}


def breakpoints(rows):
    """Lowest star that holds to round 40, and lowest within 5% of the best mean."""
    best=max(r['mean']for r in rows)
    holds=[r['stars']for r in rows if r['reach_round40_rate']>=SURVIVE_RATE]
    return {'survive_star':holds[0]if holds else None,
        'survive_needs_upgrade':bool(holds)and holds[0]>rows[0]['stars'],
        'near_best_star':next(r['stars']for r in rows if r['mean']>=NEAR_BEST*best),
        'non_monotone':any(is_real(r['gain_from_previous'])and r['gain_from_previous']['mean']<0 for r in rows if 'gain_from_previous' in r)}


class Ladder(Search):
    def __init__(self,scenario,out,**options):
        super().__init__(scenario,out,**options)
        self.cards=catalog()[0]

    def top_star(self,gene):
        return int(self.cards[self.info(gene)['id']].get('maxstar'))

    def own_star(self,gene):
        return gene_stars(gene)or self.info(gene)['stars']

    def variant(self,lineup,i,stars):
        return lineup[:i]+(with_stars(lineup[i],stars),)+lineup[i+1:]

    def usable(self,lineup,i,stars):
        """Runes need max star, so an owned rune card has no lower rung."""
        alias=split_gene(lineup[i])[0]
        if alias.startswith('card'):
            if self.rune(alias)and stars<self.top_star(lineup[i]):return False
        return self.valid(self.variant(lineup,i,stars))

    def rune(self,alias):
        from . import io
        if not hasattr(self,'_runes'):
            roster=io.load_sources(io.read(self.scenario))[0]
            self._runes={r['instance']:r['observed_current_Card14']['rune']for r in roster['cards']}
        return self._runes[alias]

    def rungs(self,lineup,i):
        alias=split_gene(lineup[i])[0]
        owned=self.candidates[alias]['stars']if alias.startswith('card')else 0
        wanted=star_rungs(self.info(lineup[i])['id'],owned,self.top_star(lineup[i]))
        return [s for s in wanted if self.usable(lineup,i,s)]

    def probe(self,lineup,i,seeds):
        """Lowest wanted star against max star on the same tapes."""
        rungs=self.rungs(lineup,i)
        if len(rungs)<2:return None
        rungs=[rungs[0],rungs[-1]]
        self.evaluate('probe',[self.variant(lineup,i,s)for s in rungs],seeds)
        rungs=[s for s in rungs if self.variant(lineup,i,s)not in self.errors]
        if len(rungs)<2:return None
        low,high=(self.variant(lineup,i,s)for s in rungs)
        gap=paired(self.scores[low],self.scores[high])
        reach=[sum(r>=SURVIVE_ROUND for r in self.rounds[v].values())/len(self.rounds[v])for v in (low,high)]
        return {'gap':gap,'reach_shift':round(reach[1]-reach[0],3),'real':gap['mean']!=0 or gap['half_width']>0 or reach[0]!=reach[1]}

    def climb(self,lineup,i,seeds,base):
        rungs=self.rungs(lineup,i)
        self.evaluate('ladder',[self.variant(lineup,i,s)for s in rungs],seeds)
        rows=[];previous=None
        for star in rungs:
            key=self.variant(lineup,i,star)
            if key in self.errors:continue
            scores={s:self.scores[key][s]for s in seeds};rounds={s:self.rounds[key][s]for s in seeds}
            row={'stars':star,**stats(scores,rounds),'versus_base':paired(base,scores)}
            if previous is not None:row['gain_from_previous']=paired(previous,scores)
            rows.append(row);previous=scores
        return rows

    def best_slot(self,lineup,gene,seeds):
        """Try one outside card in every slot; the cheapest test that still places it."""
        options=[lineup[:i]+(gene,)+lineup[i+1:]for i in range(len(lineup))]
        options=[o for o in options if self.valid(o)]
        self.evaluate('slot',options,seeds)
        options=[o for o in options if o not in self.errors]
        return max(options,key=self.mean)if options else None

    def alias_of(self,card_id):
        """Best owned instance of a CardID, else its assumed copy."""
        rows=[(a,r)for a,r in self.candidates.items()if r['id']==card_id]
        if not rows:raise ValueError('card_not_a_candidate:%d'%card_id)
        return max(rows,key=lambda p:(p[0].startswith('card'),p[1]['stars'],p[1]['level']))[0]

    def outside(self,alias):
        """Owned instance when there is one, else the assumed copy, at max star."""
        return with_stars(alias,self.top_star(alias))

    def ladder(self,lineup,*,outsiders=(),forced=(),keep=10,probe_seeds=6,ladder_seeds=15,slot_seeds=2):
        lineup=tuple(lineup);probes=list(range(1000,1000+probe_seeds));rungs=list(range(2000,2000+ladder_seeds))
        self.evaluate('base',[lineup],rungs)
        ids={self.info(g)['id']for g in lineup}
        placed=[]
        forced=[self.alias_of(self.candidates[a]['id'])for a in forced]
        outsiders=[self.alias_of(self.candidates[a]['id'])for a in outsiders]
        for alias in dict.fromkeys(forced+outsiders):
            if self.candidates[alias]['id']in ids:continue
            variant=self.best_slot(lineup,self.outside(alias),list(range(1000,1000+slot_seeds)))
            if variant is not None:placed.append((alias,variant))
        placed.sort(key=lambda p:self.mean(p[1]),reverse=True)
        chosen=[p for p in placed if p[0]in forced]+[p for p in placed if p[0]not in forced][:keep]
        self.log('placed',len(placed),'kept',len(chosen))
        rows=[]
        subjects=[('lineup',lineup,i)for i in range(len(lineup))]
        subjects+=[('outside',v,[split_gene(g)[0]for g in v].index(a))for a,v in chosen]
        for role,team,i in subjects:
            row={'role':role,'gene':team[i],'card_id':self.info(team[i])['id'],'name':self.cards[self.info(team[i])['id']].get('Name'),
                'slot':i+1,'owned_star':self.candidates[split_gene(team[i])[0]]['stars'],'lineup':list(team)}
            row['probe']=self.probe(team,i,probes)
            # A top-only outsider still needs its one rung to compare with the base.
            if role=='outside' and row['probe'] is None or row['probe']and row['probe']['real']:
                row['ladder']=self.climb(team,i,rungs,self.scores[lineup])
                if row['ladder']:row['breakpoints']=breakpoints(row['ladder'])
            rows.append(row);self.log(role,row['name'],row['probe'])
        summary={'scenario':self.scenario,'base_lineup':list(lineup),'base':stats(self.scores[lineup],self.rounds[lineup]),
            'probe_tapes':probe_seeds,'ladder_tapes':ladder_seeds,'total_battles':sum(len(v)for v in self.scores.values()),
            'rows':rows,'status':'fixed_lineup_star_comparison_not_a_reoptimized_team',
            'assumptions':'Lv and evolve stay as owned, or Lv70 evolve5 for assumed copies; stars change skill list only.'}
        (self.out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
        self.stream.close();self.pool.close();self.pool.join()
        return summary
