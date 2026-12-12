# 用法: zfsim.sh 名稱 路線(魏国路线/蜀国路线/吴国路线) 關次(逗號) 變體json檔
cd /e/sanguo-you-ruhe; n=$1; r=$2; st=$3; vf=$4; export PYTHONIOENCODING=utf-8
python - "$n" "$r" "$st" "$vf" <<'PY'
import json,sys
n,r,st,vf=sys.argv[1:]
L=json.load(open('evidence/zhengfeng-20261212/expedition-levels.json',encoding='utf-8'))
for s in st.split(','):
    x=[y for y in L if y['route']==r and y['stage']==int(s)][0]
    spec={'level_ids':[int(x['level_id'])],'seeds':list(range(9001,9001+int(__import__('os').environ.get('NS','128')))),'enemy_level':None,'enemy_evolve':None,'enemy_wall':int(x['wall']),'player_wall':45000,'variants':json.load(open(vf,encoding='utf-8'))}
    json.dump(spec,open(f'outputs/smash/zf-{n}-{s}.json','w',encoding='utf-8'),ensure_ascii=False)
PY
export MSYS_NO_PATHCONV=1 PYTHONPATH=src ANDROID_SERIAL=R5CT120ZJLY; PY=/e/sanguo-you-ruhe-local/venv-native/Scripts/python.exe
for s in ${st//,/ }; do o=outputs/phone-native/zf-$n-$s; rm -rf $o; $PY evidence/zhengfeng-20261212/export_zf.py outputs/smash/zf-$n-$s.json $o >/dev/null && sh tools/phone-native/run_phone.sh $o -j 6 >/dev/null 2>&1; echo "== 第 $s 關"; python tools/phone-native/summarize_smash.py $o --by variant | sed -n '2,/^$/p'; done
