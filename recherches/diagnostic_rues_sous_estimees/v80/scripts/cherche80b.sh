cd /root/w/js; export HORS=../v80/calcul/rues_hors_plan.csv
i=0; for a in "1 21" "1c 22"; do set -- $a; i=$((i+1)); node cherche2.js l80.json ../T80lcq ../v80/src/quartiers_par_troncon.json 5,6,7,8 12 700 $2 $1 0 u$i.json > u$i.log 2>&1; done; tail -qn1 u?.log
