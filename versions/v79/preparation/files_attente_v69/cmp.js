const fs=require('fs'),[,,DON,ENG,PAR]=process.argv,d=JSON.parse(fs.readFileSync(DON)),S=d.sim,E=S.edges,R=JSON.parse(fs.readFileSync(__dirname+'/obs.json'));
let src=fs.readFileSync(ENG,'utf8');src=src.replace('segFlow: segFlow,','segFlow: segFlow,TT:curTt.slice(),RHO:rhoArr.slice(),Q:qTot.slice(),');if(PAR)Object.assign(S.params,JSON.parse(PAR));
const M=new Function(src+';return createTrafficEngine')()(S,d.cat.length),ev={};for(const m of['offpeak','peak'])ev[m]=M.simulate(0,m,[],false,false,false,S.params.wardrop_mode,'central').ev;
const t0=E.map(e=>e[4]/(e[5]/3.6)+e[7]);let A={p:[0,0,0],c:[0,0,0]};
for(const r of R){const f=m=>Object.entries(r.brins).reduce((s,[i,x])=>s+(ev[m].TT[i]-t0[i])*Math.min(1,x/E[i][4]),0),p=f('peak'),c=f('offpeak'),k=1000/r.m;console.log(r.g.padEnd(6),String(r.m).padStart(5)+'m  pointe bus',(r.pointe*k).toFixed(0).padStart(4),'modèle',(p*k).toFixed(0).padStart(4),' | creuse bus',(r.creuse*k).toFixed(0).padStart(4),'modèle',(c*k).toFixed(0).padStart(4));A.p[0]+=r.pointe;A.p[1]+=p;A.c[0]+=r.creuse;A.c[1]+=c}
const L=R.reduce((s,r)=>s+r.m,0)/1000;console.log('moyenne s/km pointe bus',(A.p[0]/L).toFixed(0),'modèle',(A.p[1]/L).toFixed(0),'creuse bus',(A.c[0]/L).toFixed(0),'modèle',(A.c[1]/L).toFixed(0));
module.exports={d,S,E,R,M,ev};
