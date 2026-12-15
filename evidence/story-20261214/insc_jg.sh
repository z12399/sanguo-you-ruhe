cd /e/sanguo-you-ruhe; S=evidence/story-20261214
for sd in 167:2 172:2 173:1; do st=${sd%:*}; d=${sd#*:}
PYTHONIOENCODING=utf-8 python $S/insc_jg.py $st $d $S/jg$st.json; echo "##### $st-$d"; sh $S/runs.sh jg$st | grep "%" | head -15; done
