# 蜀 8 困難四關換銘文搜尋（2026-12-17；帶劉備的蜀 8 陣、復生 Lv60；每關 2 輪、32 種子）
cd /e/sanguo-you-ruhe; S=evidence/story-20261214
B='card152,card155,card143,card49,card98,card175:i2206,card227,card140'
for st in 151 154 160 162; do
echo "##### $st-3"; PYTHONIOENCODING=utf-8 python $S/insc_search.py shu$st $st 3 8 32 2 "$B" 2>&1 | sed '1d'; done
