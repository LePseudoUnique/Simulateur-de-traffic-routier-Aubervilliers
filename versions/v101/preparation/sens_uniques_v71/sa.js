// recuit : change l'état d'une rue à la fois. node sa.js sortie graine minutes tirages limiteDuree coutRue
const L=require('./lib'),fs=require('fs'),[,,OUT,G,MIN,TIR,LIM,CR,NOINV]=process.argv;let s=+G*7919;const rnd=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648};
(async()=>{const S=L.D().sim,V=require('./optim.js').rues(S),A=require('./optim.js').acces(S),T=TIR.split(',').map(Number),P=L.pool(4),noms=Object.keys(V),t0=Date.now(),D=+MIN*6e4;
 if(NOINV)for(const n of noms)V[n]=V[n].filter(v=>v.l.every(x=>x[1]<0));
 const build=e=>A.build(Object.keys(e).sort().map(n=>V[n][e[n]].l)),sc=(m,k)=>m[0]+4*Math.max(0,m[1]-LIM)+CR*k,cache=new Map();
 const ev=async e=>{const b=build(e),k=b.slice().sort((a,c)=>a-c).join();if(cache.has(k))return cache.get(k);const x=await P.ev(b,T),w={};x.w.forEach(o=>{for(const n in o)w[n]=(w[n]||0)+o[n]});const r={e:{...e},b,m:x.m,w,J:sc(x.m,Object.keys(e).length)};cache.set(k,r);return r};
 const ini=process.env.INI?Object.fromEntries(Object.entries(JSON.parse(fs.readFileSync(process.env.INI)).pl).filter(([n,v])=>V[n]&&V[n].some(x=>x.v===v)).map(([n,v])=>[n,V[n].findIndex(x=>x.v===v)])):{};let cur=await ev(ini),best=cur,n=0,acc=0,last=0;const save=()=>fs.writeFileSync(OUT,JSON.stringify({best:{J:best.J,m:best.m,b:best.b,pl:Object.entries(best.e).map(([n,i])=>[n,V[n][i].v])},n}));
 while(Date.now()-t0<D){const f=(Date.now()-t0)/D,temp=.9*Math.pow(.06,f);const e={...cur.e},ks=Object.keys(e),u=rnd();
  if(u<.22&&ks.length)delete e[ks[rnd()*ks.length|0]];
  else if(u<.42&&ks.length){const q=ks[rnd()*ks.length|0];e[q]=rnd()*V[q].length|0}
  else{const c=noms.filter(q=>!(q in e)&&V[q].length),w=c.map(q=>Math.sqrt(cur.w[q]||0)+.5);let z=rnd()*w.reduce((a,b)=>a+b,0),i=0;while((z-=w[i])>0)i++;e[c[i]]=rnd()*V[c[i]].length|0;if(u>.88&&ks.length)delete e[ks[rnd()*ks.length|0]]}
  const x=await ev(e);n++;if(x.J<cur.J||rnd()<Math.exp((cur.J-x.J)/temp)){cur=x;acc++}if(x.J<best.J){best=x;save()}
  if(Date.now()-last>6e4){last=Date.now();console.log(Math.round((last-t0)/6e4)+'min',n,acc,'cur',cur.J.toFixed(1),'best',best.J.toFixed(1),best.m.slice(0,3).map(q=>q.toFixed(1)).join('/'),Object.keys(best.e).length+' rues')}}
 save();P.fin()})()
