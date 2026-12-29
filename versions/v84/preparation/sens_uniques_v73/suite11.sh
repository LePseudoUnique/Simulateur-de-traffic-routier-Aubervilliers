export SIT=aujourdhui IT=12; T=5,6,7,8,9,110,111,112
INI=i_s6.json node sa.js a1.json 11 18 $T 1 .25 > a1.log 2>&1
INI=i_ret5.json node sa.js a2.json 12 18 $T 1 .25 > a2.log 2>&1
node sa.js a3.json 13 18 $T 1 .25 > a3.log 2>&1
export IT=50; for t in 5,6,7,8,9,10,11,12,13,14,15,16 105,106,107,108,109,110,111,112; do node val.js s6.json,a1.json,a2.json,a3.json $t; done > vala.log 2>&1
