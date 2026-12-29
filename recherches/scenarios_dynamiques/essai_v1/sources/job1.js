const fs=require('fs'),L=require('./lib');const M=L.moteur(0),E=M.S.edges,C=require('./contextes.json');
const pub=E.map((e,i)=>i).filter(i=>(E[i][3]&1)&&!(E[i][3]&2)),c=n=>require('./cons_'+n+'.json').brins;
fs.writeFileSync(__dirname+'/job1.json',JSON.stringify({ctxs:C,per:'peak',tirages:[6,7,8,10,11,12,14,15,16,17,18,19,20],plans:{rien:{},fige:{brins:pub},regle_sans:{brins:c('sans')},regle_rep:{brins:c('rep'),ctx:['rep']},regle_travaux:{brins:c('travaux'),ctx:['travaux']}}}))
