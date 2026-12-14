# 換銘文搜尋批次：兵困鐵籠山普通、蜀漢滅亡普通、率兵伐吳簡單（原陣、復生；每關最多 2 輪）
cd /e/sanguo-you-ruhe; S=evidence/story-20261214
B='card206:s3,card220:i2201,card150,card90,card82,card187,card145,card210'
for sd in 167:2 172:2 173:1; do st=${sd%:*}; d=${sd#*:}
echo "##### $st-$d"; PYTHONIOENCODING=utf-8 python $S/insc_search.py s$st $st $d 8 32 2 "$B" 2>&1 | sed '1d' ; done
