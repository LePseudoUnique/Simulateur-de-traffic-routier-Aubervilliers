const fs=require('fs'),{d,net,su,RUES}=require('./lib.js'),LR=RUES.liste(d.cat,net.edges,net.nodes),ord=JSON.parse(fs.readFileSync('ordre.json'));
const T=[0,1,2,3,4].map(t=>({...JSON.parse(fs.readFileSync(`mes_${t}.json`)),...JSON.parse(fs.readFileSync(`mesf_${t}.json`))}));
const nom=m=>su.filter((_,i)=>m>>i&1).map(r=>r.n),et={};
for(const m in T[0]){const o={};for(const q of ['q','loc','vcom','int']){const a=T.map(x=>x[m][q]),M=a.reduce((x,y)=>x+y)/5,sd=Math.sqrt(a.reduce((x,y)=>x+(y-M)**2,0)/4);o[q]=[+M.toFixed(2),+sd.toFixed(2),a.filter(v=>Math.sign(v)===Math.sign(M)).length/5];}
 Object.assign(o,RUES.bilan(LR,T.map(x=>x[m])));et[nom(+m).sort().join('|')]=o;console.log(m,JSON.stringify(o));}
console.log('publié',JSON.stringify(d.sit.sit.aujourdhui.ind.pk['1']).slice(0,200),JSON.stringify(d.sit.sit.aujourdhui.rues.pk['1'].plus));
const ordres={},choix={};const nb={2:'924',3:'34 650',4:'369 600'};
for(const n in ord){let av=0;ordres[n]=ord[n].map(m=>{const l=nom(m&~av);av=m;return l;});}
fs.writeFileSync('phases.json',JSON.stringify({n:5,ordres,choix,etats:et}));
