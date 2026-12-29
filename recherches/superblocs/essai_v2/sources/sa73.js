// recherche conjointe : sens uniques (rue par rue) + boucles (diagonales). node sa73.js sortie graine minutes depart fils
const L=require('./outils73.js'),O=require('./v73/optim.js'),fs=require('fs');const [,,OUT,G,MIN,DEP,FILS]=process.argv;let s=+G*7919;const rnd=()=>(s=(s*1103515245+12345)%2147483648)/2147483648;
(async()=>{const S=L.S0(),V=O.rues(S),A=O.acces(S),DG=L.diagonales(),P=L.pool(+FILS),T=[5,6,7,8],a0=L.acces([],[]).k,p12=L.p12();
 // plan de départ : p12 exprimé rue par rue (tronçons conservés tels quels)
 const map=O.parRue(S,p12),X={};for(const n in V)X[n]=V[n].map(v=>v.l);for(const n in map){const i=(X[n]??=[]).findIndex(l=>l.join()===map[n].join());if(i<0)X[n].push(map[n])}
 const cle=n=>X[n].findIndex(l=>l.join()===map[n].join());let e0={r:{},d:{}};if(DEP==='p12')for(const n in map)e0.r[n]=cle(n);else for(const [n,k] of [[1575,0],[1586,0],[1917,0]])e0.d[n]=k;
 const cache=new Map();async function ev(e){const b=A.build(Object.keys(e.r).sort().map(n=>X[n][e.r[n]])),ban=Object.entries(e.d).flatMap(([n,k])=>L.bans(DG.find(d=>d.n==n&&d.k===k)));const c=b.slice().sort((x,y)=>x-y).join()+'|'+JSON.stringify(e.d);if(cache.has(c))return cache.get(c);
  if(Object.keys(e.d).length&&L.acces(b,ban).k>a0){const z={e,J:1e9,m:[0,0,0]};cache.set(c,z);return z}
  const x=await P.ev({b,ban,it:10},T);const k=Object.keys(e.r).length+Object.keys(e.d).length,z={e,b,ban,m:x.m,J:L.J(x.m,k)};cache.set(c,z);return z}
 let cur=await ev(e0),best=cur,n=0;const noms=Object.keys(X),t0=Date.now(),D=+MIN*6e4;console.log('départ',cur.J.toFixed(1),cur.m.map(v=>v.toFixed(1)).join('/'));const cp=e=>({r:{...e.r},d:{...e.d}});let last=t0;
 while(Date.now()-t0<D){const f=(Date.now()-t0)/D,te=.9*Math.pow(.06,f),e=cp(cur.e),u=rnd(),kr=Object.keys(e.r),kd=Object.keys(e.d);
  if(u<.15&&kr.length)delete e.r[kr[rnd()*kr.length|0]];else if(u<.27&&kr.length){const q=kr[rnd()*kr.length|0];e.r[q]=rnd()*X[q].length|0}else if(u<.35&&kd.length)delete e.d[kd[rnd()*kd.length|0]];
  else if(u<.62){const d=DG[rnd()*DG.length|0];e.d[d.n]=d.k;if(u>.55&&kr.length)delete e.r[kr[rnd()*kr.length|0]]}else{const q=noms[rnd()*noms.length|0];e.r[q]=rnd()*X[q].length|0}
  const x=await ev(e);n++;if(x.J<cur.J||rnd()<Math.exp((cur.J-x.J)/te))cur=x;if(x.J<best.J){best=x;fs.writeFileSync(OUT,JSON.stringify({...best,n}))}
  if(Date.now()-last>12e4){last=Date.now();console.log(Math.round((last-t0)/6e4)+' min',n,'cur',cur.J.toFixed(1),'best',best.J.toFixed(1),best.m.map(v=>v.toFixed(1)).join('/'),Object.keys(best.e.r).length+' rues',Object.keys(best.e.d).length+' boucles')}}
 fs.writeFileSync(OUT,JSON.stringify({...best,n}));console.log('FIN',n,best.J,best.m,JSON.stringify(best.e));P.fin()})()
