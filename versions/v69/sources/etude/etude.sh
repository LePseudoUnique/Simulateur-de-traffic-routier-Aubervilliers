set -e; cd "$(dirname "$0")"; export APP=0,1,2,3,4,5,6,7
python3 - <<'P'
import json
c=json.load(open('contextes.json'));d=json.load(open('../donnees_v64.json'));C={x['id']:i for i,x in enumerate(d['cat'])}
c['travaux']={"rep":False,"parvis":False,"nom":"chantier ligne 15","regles":[{"key":f"t{C[k]}","scope":"segment","catIdx":C[k],"nameIdx":-1,"action":"filter"} for k in ('256241467_256241325','6798286333_256241325','256241327_256241325')]}
json.dump(c,open('contextes.json','w'))
P
node fermetures.js
for F in A B; do [ $F = A ] && APP=0,1,2,3,4,5,6,7 || APP=8,9,10,11,12,13,14,15
 (node consensus.js sans rep & node consensus.js travaux ferme1 ferme2 & node consensus.js ferme3 ferme4 & node consensus.js ferme5 ferme6 & wait); mkdir -p $F; mv cons_*.json $F/; done
cat > job.js <<'J'
const fs=require('fs'),L=require('./lib'),M=L.moteur(0),E=M.S.edges,K=require('./contextes.json');const pub=E.map((e,i)=>i).filter(i=>(E[i][3]&1)&&!(E[i][3]&2));
for(const F of['A','B']){const c=n=>require('./'+F+'/cons_'+n+'.json').brins,plans={rien:{},actuel:{brins:pub},garde:{brins:c('sans')}};for(const n in K)if(n!=='sans')plans['recalcul_'+n]={brins:c(n),ctx:[n]};
fs.writeFileSync('job'+F+'.json',JSON.stringify({ctxs:K,per:'peak',tirages:F==='A'?[8,9,10,11,12,13,14,15,16]:[0,1,2,3,4,5,6,7],plans}))}
J
node job.js; node valide.js jobA.json valA.json; node valide.js jobB.json valB.json
