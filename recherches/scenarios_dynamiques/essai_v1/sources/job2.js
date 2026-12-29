const fs=require('fs'),K=require('./contextes.json'),c=n=>require('./cons_'+n+'.json').brins,ctxs={},plans={rien:{},garde:{brins:c('sans')}};
for(let i=1;i<7;i++){ctxs['ferme'+i]=K['ferme'+i];plans['recalcul'+i]={brins:c('ferme'+i),ctx:['ferme'+i]}}
fs.writeFileSync(__dirname+'/job2.json',JSON.stringify({ctxs,per:'peak',tirages:[6,7,8,10,11,12,14,15,16,17,18,19,20],plans}))
