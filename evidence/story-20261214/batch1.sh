cd /e/sanguo-you-ruhe; S=evidence/story-20261214
W8a=c58,c64,c122,c211,c203,c217,c66,c95; W8b=c58,c122,c211,c203,c114,c51,c229,c231; W8c=c58,c64,c122,c211,c203,c81,c103,c110
S8a=c48,c72,c98,c152,c143,c4,c155,c25; S8b=c48,c72,c98,c152,c143,c140,c149,c32; S8c=c48,c72,c98,c152,c4,c38,c41,c227
S6a=c48,c72,c98,c152,c143,c227,c145,c82; S6b=c48,c72,c98,c152,c143,c25,c145,c188
Q8a=c145,c82,c188,c189,c13,c193,c60,c150; Q8b=c145,c82,c193,c60,c208,c73,c45,c111
U8a=c92,c204,c192,c179,c94,c215,c202,c151; U6a=c92,c192,c179,c94,c215,c202,c145,c82
G1=c145,c193,c60,c192,c94,c48,c72,c82; G2=c226,c220,c150,c90,c82,c187,c145,c230
W4=c58,c122,c211,c203,c145,c193,c60,c82; W5=c58,c122,c211,c203,c64,c145,c193,c82; W6=c58,c122,c211,c203,c64,c217,c145,c82
one(){ tag=$1; st=$2; d=$3; shift 3; args=""; for a in "$@"; do eval v=\$$a; args="$args $a=$(echo $v|sed 's/c/card/g')"; done
  PYTHONIOENCODING=utf-8 python $S/mks.py $S/$tag.json $st $d 64 11 $args >/dev/null; echo "##### $tag"; sh $S/runs.sh $tag | grep "%"; }
one s138d3 138 3 W8a W8b W8c
one s146d3 146 3 S6a S6b S8a
one s151d3 151 3 S8a S8b S8c
one s154d3 154 3 S8a S8b S8c
one s155d2 155 2 G1 G2 S8a
one s156d3 156 3 W8a W8b W8c
one s158d2 158 2 W4 W8a W8b
one s159d2 159 2 W4 W8a G1
one s160d3 160 3 S8a S8b S8c
one s161d2 161 2 U6a U8a G1
one s162d2 162 2 G1 G2 S8a
one s163d2 163 2 W6 W8a W8b
one s164d1 164 1 G1 G2 Q8a
one s165d2 165 2 W5 W8a W8b
one s166d2 166 2 G1 G2 S8a
one s167d2 167 2 G1 G2 W8a
one s168d2 168 2 G1 G2 Q8a
one s169d2 169 2 G1 G2 S8a
one s170d2 170 2 G1 G2 Q8a
one s171d2 171 2 Q8a Q8b G1
one s172d1 172 1 G1 G2 Q8a
