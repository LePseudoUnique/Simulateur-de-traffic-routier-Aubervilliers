P="/mnt/project-files/projet auber circu v80"; cd /root/w/js
K=1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.85,0.9,0.95,1.05,1.1,1.15
node niveaux.js l80.json moteur.js etats.js ../T80lcq rouverte $K 0,1,2,3 ../niv_l; python3 controle_bus.py "$P" ../niv_l > bus_l80.log 2>&1
cd /root/w; L=landy,cibles,quai
(PART_POINTE=0.06 bash file80.sh d0 p6:$L:0 p6:$L:1 p6:$L:2 & PART_POINTE=0.06 bash file80.sh d1 p6:$L:3 p6:$L:4 & PART_POINTE=0.085 bash file80.sh d2 p85:$L:0 p85:$L:1 p85:$L:2 & PART_POINTE=0.085 bash file80.sh d3 p85:$L:3 p85:$L:4 & wait)
mkdir -p T80p6 T80p85; for t in 0 1 2 3 4; do cp t80_p6_$t/od_$t.json T80p6/; cp t80_p85_$t/od_$t.json T80p85/; done
cd js; for n in 12 13; do node sensibilite.js jeux_l80.json moteur.js plan_${n}_rues.json ../v80/src/plan2/rend.json sens_${n}.json > sens_$n.log 2>&1; done
cat bus_l80.log; tail -13 sens_12.log; tail -13 sens_13.log
