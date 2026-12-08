"""Offline lineup search: python -m sanguo.lineup_search --scenario ... --out ...

Validator only, not a recommender (docs/ai_review.md 修法 5): random draws and random order cannot find
timing/combo lineups. Use it to pick a card for a slot whose role is already fixed by mechanism, or to
check neighbours of the current lineup (--include). Keep --workers small on shared machines.
"""
import argparse
import json
from ._guild_boss.search import Search


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenario',required=True)
    parser.add_argument('--out',required=True,help='New directory strictly under repository outputs/')
    parser.add_argument('--library',help='Exact frozen ELF; alternatively SANGUO_NATIVE_LIBRARY')
    parser.add_argument('--workers',type=int,default=4)
    parser.add_argument('--max-size',type=int,default=8)
    parser.add_argument('--seed',type=int,default=1)
    parser.add_argument('--screen',type=int,default=1200)
    parser.add_argument('--generations',type=int,default=8)
    parser.add_argument('--children',type=int,default=60)
    parser.add_argument('--inscriptions',action='store_true',help='Also try obtainable rare5/rare6 inscriptions')
    parser.add_argument('--new-cards',action='store_true',help='Also try obtainable cards as assumed Lv70 5-star copies')
    parser.add_argument('--from-summary',help='Seed the search with finalists of an earlier summary.json')
    parser.add_argument('--include',nargs='+',action='append',default=[],help='Known lineup to seed the screen; repeatable')
    parser.add_argument('--objective',choices=('net','gross'),default='net',help='net: boss start HP minus terminal HP (default); gross: summed damage, ignores boss healing')
    args=parser.parse_args(argv)
    search=Search(args.scenario,args.out,library=args.library,processes=args.workers,max_size=args.max_size,
        inscriptions=args.inscriptions,new_cards=args.new_cards,objective=args.objective,log=lambda *row:print(*row,flush=True))
    include=list(args.include)
    if args.from_summary:
        with open(args.from_summary,encoding='utf-8')as stream:include+=[row['lineup']for row in json.load(stream)['finalists'][:8]]
    summary=search.run(seed=args.seed,screen=args.screen,generations=args.generations,children=args.children,seeds_lineups=[tuple(l)for l in include])
    print(json.dumps({'out':str(search.out),'top':summary['finalists'][:3]},ensure_ascii=False))


if __name__=='__main__':main()
