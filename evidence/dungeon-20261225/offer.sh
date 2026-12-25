# 讀選卡畫面並列出每張卡的技能與後期價值
python -X utf8 pickcards.py read | tee $1/offer.txt; python -X utf8 -c "
import json,csv,rogsim as R
P=json.load(open(R.WORK/'late.json',encoding='utf-8')); s=open(R.WORK/'offer.txt',encoding='utf-8').read().split('：')[1].strip().split('、')
C={r['名稱']:r for r in csv.DictReader(open('../dungeon-20261214/pool-lv56.csv',encoding='utf-8'))}
for n in s: r=C[n]; print(n,'後期%.0f%%'%(100*P.get(n,0)),r['稀有'],r['勢力'],'統'+r['統率'],'攻%s血%s速%s'%(r['攻Lv56'],r['血Lv56'],r['速']),r['技能'][:170])"
