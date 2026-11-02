"""Owned-lineup offline search: python -m sanguo.lineup_search --scenario ... --out ..."""
import argparse
import json
from ._guild_boss.search import Search


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenario',required=True)
    parser.add_argument('--out',required=True,help='New directory strictly under repository outputs/')
    parser.add_argument('--library',help='Exact frozen ELF; alternatively SANGUO_NATIVE_LIBRARY')
    parser.add_argument('--workers',type=int,default=12)
    parser.add_argument('--max-size',type=int,default=8)
    parser.add_argument('--seed',type=int,default=1)
    parser.add_argument('--screen',type=int,default=1200)
    parser.add_argument('--generations',type=int,default=8)
    parser.add_argument('--children',type=int,default=60)
    parser.add_argument('--include',nargs='+',action='append',default=[],help='Known lineup to seed the screen; repeatable')
    args=parser.parse_args(argv)
    search=Search(args.scenario,args.out,library=args.library,processes=args.workers,max_size=args.max_size,
        log=lambda *row:print(*row,flush=True))
    summary=search.run(seed=args.seed,screen=args.screen,generations=args.generations,children=args.children,seeds_lineups=args.include)
    print(json.dumps({'out':str(search.out),'top':summary['finalists'][:3]},ensure_ascii=False))


if __name__=='__main__':main()
