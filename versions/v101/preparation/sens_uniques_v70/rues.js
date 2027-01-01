// états possibles de chaque rue : liste de tronçons [cut (brin à fermer ou -1), on (brin virtuel à ouvrir ou -1)]
module.exports=function(S){const E=S.edges,K=S.plan,N=S.nodes,ix={};E.forEach((e,i)=>(ix[e[0]+'_'+e[1]]??=[]).push(i));const by={};
 E.forEach((e,i)=>{if(!K.t[i]||!(e[2]&1)||!(e[3]&1)||K.bus[i]||e[11]&4096)return;const n=S.names[e[14]];if(!n||n==='(sans nom)'||/^Impasse/.test(n))return;const R=ix[e[1]+'_'+e[0]]||[],r=R.find(j=>E[j][2]&1);
  if(r!=null){if(K.bus[r]||!K.t[r]||e[0]>e[1])return;(by[n]??=[]).push({a:i,b:r,d:1})}else{const v=R.find(j=>E[j][11]&4096);if(v!=null&&!K.bus[v])(by[n]??=[]).push({a:i,b:v,d:0})}});
 const out={};for(const n in by){const p=by[n].map(q=>({...q,o:q.a,y:(N[E[q.a][0]][0]+N[E[q.a][1]][0])/2,x:(N[E[q.a][0]][1]+N[E[q.a][1]][1])/2})),sp=k=>Math.max(...p.map(q=>q[k]))-Math.min(...p.map(q=>q[k])),ns=sp('y')>sp('x')*.657||p.length<2&&Math.abs(N[E[p[0].a][1]][0]-N[E[p[0].a][0]][0])>.657*Math.abs(N[E[p[0].a][1]][1]-N[E[p[0].a][0]][1]);p.sort((u,v)=>ns?u.y-v.y:u.x-v.x);
  p.forEach(q=>{const e=E[q.a],d=ns?N[e[1]][0]-N[e[0]][0]:N[e[1]][1]-N[e[0]][1];if(d<0)[q.a,q.b]=[q.b,q.a]}); // a : vers nord/est ; b : vers sud/ouest
  const go=(q,f)=>{const g=f?q.a:q.b,c=f?q.b:q.a;return q.d?[c,-1]:g===q.o?null:[c,g]},mk=f=>p.map((q,i)=>go(q,f(i))).filter(Boolean),h=Math.floor(p.length/2),V=[['A',mk(()=>1)],['B',mk(()=>0)]];
  if(p.length>=2)V.push(['AB',mk(i=>i<h)],['BA',mk(i=>i>=h)]);const vu=new Set();out[n]=V.filter(([,l])=>l.length&&!vu.has(l.join())&&vu.add(l.join())).map(([v,l])=>({v,l}))}
 return out}
