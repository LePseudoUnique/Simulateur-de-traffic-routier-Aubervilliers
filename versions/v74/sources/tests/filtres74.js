// Rouvre chaque filtre un par un et vérifie que l'alerte « raccourci » sort. node filtres74.js donnees.json moteur.js plan.json [situation]
const fs=require('fs'),[,,D,E,PL,SIT]=process.argv,d=JSON.parse(fs.readFileSync(D));d.sim=require('../etats.js').sim(d.sim,d.sim.situations[SIT||'aujourdhui']);const e=new Function(fs.readFileSync(E,'utf8')+';return createTrafficEngine')()(d.sim,d.cat.length),id={};d.cat.forEach((c,i)=>id[c.id.split('_').map(Number).sort((a,b)=>a-b).join('_')]=i);
let n=0,ok=0;for(const f of JSON.parse(fs.readFileSync(PL)).filtres){const k=[f.u,f.v].sort((a,b)=>a-b).join('_'),i=id[k];if(i==null){console.log('absent',k);continue}
 const S0=d.sim.edges.filter(x=>x[13]===i);if(S0.every(x=>((x[2]>>2)&1)===(x[2]&1)))continue;n++;
 const r=[{key:d.cat[i].id,catIdx:i,nom:d.cat[i].nom,nameIdx:e.findNameIndex(d.cat[i].nom),action:'reopen',direction:'we',scope:'segment'}],a=e.etat(2,r,false,false).openEval,b=e.etat(2,[],false,false).openEval,c=e.controle(2,r,false,false).raccourcis.filter(x=>x.brins.some(j=>a[j]&&!b[j]));if(c.length)ok++;else console.log('pas d\'alerte',f.rue,k,a.reduce((s,v,j)=>s+(v&&!b[j]?1:0),0))}
console.log(n,'filtres rouverts,',ok,'alertes')
