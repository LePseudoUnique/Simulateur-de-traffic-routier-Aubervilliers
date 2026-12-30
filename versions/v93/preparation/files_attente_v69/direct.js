// Retard propre à chaque rue, calculé aux débits de la v68 (ajustés sur les comptages) : retard des bus moins retard que donne déjà la formule des feux.
// node direct.js donnees68 moteur68 dossier_tirages defaut kaxe klocale sortie [lignes exclues]
const fs=require('fs'),[,,DON,ENG,T,DEF,K,KL,OUT,HORS]=process.argv,ex=new Set((HORS||'').split(',')),H=JSON.parse(fs.readFileSync(__dirname+'/hop.json')).filter(h=>!ex.has(h.g.split('/')[0]));
let src=fs.readFileSync(ENG,'utf8').replace('segFlow: segFlow,','segFlow: segFlow,TT:curTt.slice(),Q:qTot.slice(),RHO:rhoArr.slice(),');const raw=fs.readFileSync(DON,'utf8');
let E,P;const X={peak:null,offpeak:null};
for(let t=0;t<5;t++){const d=JSON.parse(raw),S=d.sim,o=JSON.parse(fs.readFileSync(T+'/od_'+t+'.json'));S.od=o.od;S.params.transit_equiv_units=+(+o.units).toFixed(4);S.params.offpeak_demand_factor=2.1;E=S.edges;P=S.params;const M=new Function(src+';return createTrafficEngine')()(S,d.cat.length);
 for(const m in X){const e=M.simulate(0,m,[],false,false,false,P.wardrop_mode,'central').ev;X[m]=X[m]||{T:E.map(()=>0),Q:E.map(()=>0)};E.forEach((x,i)=>{const s=(x[11]&4)!==0,cap=Math.max(50,(x[11]&1)?x[16]:x[15]),r=e.RHO[i],q=e.Q[i],tm=x[4]/(x[5]/3.6);let t=Math.min(e.TT[i],600);
   if((x[7]===12||x[7]===8)&&!(x[11]&2)){const f0=s?1+P.str_a*r**P.str_b+P.str_c*Math.max(0,r-P.str_rho0)**3:1+P.loc_a*r**P.loc_b+P.loc_c*Math.max(0,r-P.loc_rho0)**2,r1=Math.min(1,r),f1=s?1+P.str_a*r1**P.str_b:1+P.loc_a*r1**P.loc_b,c=Math.max(50,cap*(s?+K:+KL)),z=Math.min(3,q/c);
    t+=tm*(f1-f0)-x[7]+x[7]*.5/(1-.5*Math.min(1,z))+x[7]*.5+900*((z-1)+Math.sqrt((z-1)**2+4*z/c))}
   X[m].T[i]+=(t-tm-x[7])/5;X[m].Q[i]+=q/5})}}
const num=E.map(()=>0),den=E.map(()=>0);let so=0,sm=0;
for(const h of H){const B=Object.entries(h.brins).filter(([i,x])=>x>.2*E[i][4]),L=B.reduce((s,[,x])=>s+x,0);if(!L)continue;
 let D=0,q=0;for(const[m,c]of[['peak','pointe'],['offpeak','creuse']]){const md=B.reduce((s,[i,x])=>s+X[m].T[i]*Math.min(1,x/E[i][4]),0);so+=h[c];sm+=md;D+=h[c]-md;q+=B.reduce((s,[i,x])=>s+X[m].Q[i]*x,0)/L}
 for(const[i,x]of B){num[i]+=D/L/Math.max(200,q)*x;den[i]+=x}}   // s par m par véh/h
const cap=e=>Math.max(50,e[15]),b=[];const a=E.map((e,i)=>den[i]?num[i]/den[i]:null);E.forEach((e,i)=>{if(den[i])b.push([Math.max(-1,a[i])*cap(e),den[i]])});
const w=b.reduce((s,x)=>s+x[1],0),moy=Math.max(0,b.reduce((s,x)=>s+x[0]*x[1],0)/w);console.log('retard bus/modèle aux débits de référence',(so/sm).toFixed(2),'| brins mesurés',b.length,'| moyenne s/km à saturation',(moy*1000).toFixed(0));
const o={};E.forEach((e,i)=>{if(e[11]&2)return;const v=den[i]?Math.max(0,a[i]*e[4]):+DEF*moy*e[4]/cap(e);if(v>1e-5)o[i]=[+Math.min(.3,v).toFixed(5),1]});fs.writeFileSync(OUT,JSON.stringify(o));
