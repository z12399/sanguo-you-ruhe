import json,glob,sys
R=sorted(sum((json.load(open(f,encoding='utf8')) for f in glob.glob(sys.argv[1])),[]),key=lambda r:-r[0]);n=int(sys.argv[2]);s=int(sys.argv[3]) if len(sys.argv)>3 else 2
for r in R[:n]: print(f'{r[0]:.0f} 傷{r[4]/1e4:.0f} P10 {r[5]/1e4:.0f}'+(f' 崩{r[7]*100:.1f}%' if len(r)>7 else '')+f' 兵{r[2]}/{r[3]}',' '.join(r[6][s:]))
