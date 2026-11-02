"""Star breakpoints for one stage: python -m sanguo.star_ladder --scenario ... --summaries ... --out ..."""
import argparse
import json
from ._guild_boss.ladder import Ladder


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scenario',required=True)
    parser.add_argument('--out',required=True,help='New directory strictly under repository outputs/')
    parser.add_argument('--summaries',nargs='+',required=True,help='Search summaries; best finalist is the base lineup')
    parser.add_argument('--force-ids',nargs='*',type=int,default=[155],help='CardIDs always tested (not instance aliases)')
    parser.add_argument('--library',help='Exact frozen ELF; alternatively SANGUO_NATIVE_LIBRARY')
    parser.add_argument('--workers',type=int,default=15)
    parser.add_argument('--max-size',type=int,default=8)
    parser.add_argument('--keep',type=int,default=10)
    parser.add_argument('--outsiders',type=int,default=20)
    args=parser.parse_args(argv)
    runs=[]
    for path in args.summaries:
        with open(path,encoding='utf-8')as stream:runs.append(json.load(stream))
    finalists=[row for run in runs for row in run['finalists']]
    # The base stays an owned team so each rung reads as one upgrade from today.
    best=max([row for row in finalists if not row['hypothetical_slots']]or finalists,key=lambda row:row['mean'])
    ladder=Ladder(args.scenario,args.out,library=args.library,processes=args.workers,max_size=args.max_size,
        inscriptions=True,new_cards=True,log=lambda *row:print(*row,flush=True))
    effects=[row for run in runs for row in run['card_effects_top']]
    effects.sort(key=lambda row:row['mean'],reverse=True)
    outsiders=[row['instance']for row in effects if row['instance']in ladder.candidates][:args.outsiders]
    forced=[ladder.alias_of(card_id)for card_id in args.force_ids]
    summary=ladder.ladder(best['lineup'],outsiders=outsiders,forced=forced,keep=args.keep)
    print(json.dumps({'out':str(ladder.out),'base':summary['base'],'total_battles':summary['total_battles']},ensure_ascii=False))


if __name__=='__main__':main()
