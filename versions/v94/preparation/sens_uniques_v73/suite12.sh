export SIT=aujourdhui IT=50
for a in a1 s6; do node elag.js $a.json elag_$a.json > elag_$a.log 2>&1
K=$(node -e "const c=JSON.parse(require('fs').readFileSync('elag_$a.json'));c.sort((x,y)=>x.J+.25*Object.keys(x.e).length-y.J-.25*Object.keys(y.e).length);console.log(Object.keys(c[0].e).length)")
echo $a $K; ELAG=elag_$a.json IT=30 node ret.js $K ret_$a.json 3 > ret_$a.log 2>&1; done
for t in 5,6,7,8,9,10,11,12,13,14,15,16 105,106,107,108,109,110,111,112; do node val.js ret_a1.json,ret_s6.json $t; done
SIT=rouverte node val.js ret_a1.json,ret_s6.json 5,6,7,8,9,10,11,12
