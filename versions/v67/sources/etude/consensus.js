// règle S1 v58 (bus protégés), trafic moyenné sur les tirages d'apprentissage. node consensus.js contexte...
const L=require('./lib'),fs=require('fs'),Ms=process.env.APP.split(',').map(t=>L.moteur(+t)),CTX=JSON.parse(fs.readFileSync(__dirname+'/contextes.json'));
for(const n of process.argv.slice(2)){const ctx={...CTX[n],bus:true},T=Date.now();
 const moy=(st,it)=>{const R=Ms.map(m=>m.traficBase(st,!!ctx.rep,it)),o={tr:R[0].tr.map((_,i)=>L.st(R.map(r=>r.tr[i]))[0]),loc:R[0].loc.map((_,i)=>L.st(R.map(r=>r.loc[i]))[0]),u:L.st(R.map(r=>r.u))[0]};return o};
 const p=Ms[0].planSensUniques(ctx,moy);console.log(n,Date.now()-T,'ms',p.brins.length,p.rues.join(' | '));fs.writeFileSync(__dirname+'/cons_'+n+'.json',JSON.stringify(p))}
