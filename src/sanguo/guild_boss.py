"""GuildBoss1101 offline CLI: python -m sanguo.guild_boss check|run."""
import argparse
import json
from ._guild_boss import service


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='command',required=True)
    for mode in ['check','run']:
        command=sub.add_parser(mode)
        command.add_argument('--scenario',required=True,help='Explicit full scenario JSON; no implicit HP/RNG')
        command.add_argument('--lineup',nargs='+',help='Owned aliases; each original Card14 and equipment preserved')
        command.add_argument('--experimental-primary-hp-v1',action='store_true',help='Versioned full primary HP sidecar; conditional Auto profile only')
        if mode=='run':
            command.add_argument('--out',required=True,help='New directory strictly under repository outputs/')
            command.add_argument('--library',help='Exact frozen ELF; alternatively SANGUO_NATIVE_LIBRARY')
    args=parser.parse_args(argv)
    try:
        result=service.check(args.scenario,args.lineup,experimental_primary_hp=args.experimental_primary_hp_v1)if args.command=='check'else service.execute(args.scenario,args.out,lineup=args.lineup,library=args.library,experimental_primary_hp=args.experimental_primary_hp_v1)
    except (ValueError,OSError,RuntimeError,ImportError)as error:
        parser.exit(2,json.dumps({'status':'failed','error':str(error)},ensure_ascii=False)+'\n')
    print(json.dumps(result,ensure_ascii=False))


if __name__=='__main__':main()
