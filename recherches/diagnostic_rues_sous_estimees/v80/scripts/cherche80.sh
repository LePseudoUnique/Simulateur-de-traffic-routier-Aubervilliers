cd /root/w/js
i=0; for a in "1 11 2" "1c 12 2" "1 13 4" "vide 14 2"; do set -- $a; i=$((i+1)); node cherche.js l80.json ../T80lcq ../v80/src/quartiers_par_troncon.json 5,6,7,8 12 380 $2 $1 $3 s$i.json > s$i.log 2>&1; done; tail -qn1 s[1-4].log
