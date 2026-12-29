const L=require('./eng73.js');
function diagonales(s='aujourdhui'){const S=L.S0(s),E=S.edges,N=S.nodes,K=S.plan,o=[];const inc=N.map(()=>[]);E.forEach((e,i)=>{if(e[2]&1){inc[e[0]].push(i);inc[e[1]].push(i)}});
 N.forEach((p,n)=>{const ed=inc[n],v=[...new Set(ed.map(i=>E[i][0]===n?E[i][1]:E[i][0]))];if(v.length!==4||!ed.every(i=>K.t[i]&&!K.a[i])||ed.some(i=>K.bus[i]))return;
 v.sort((a,b)=>Math.atan2(N[a][0]-p[0],(N[a][1]-p[1])*.657)-Math.atan2(N[b][0]-p[0],(N[b][1]-p[1])*.657));
 [[[0,1],[2,3]],[[1,2],[3,0]]].forEach((g,k)=>o.push({n,k,paires:g.map(x=>x.map(j=>v[j])),rues:[...new Set(ed.map(i=>S.names[E[i][14]]))]}))});return o}
// interdictions de tourner d'une diagonale, y compris vers les sens inversés par un plan
function bans(d){const S=L.S0(),E=S.edges,of=x=>d.paires.findIndex(q=>q.includes(x)),a=[],b=[];E.forEach((e,i)=>{if(e[1]===d.n&&of(e[0])>=0)a.push(i);if(e[0]===d.n&&of(e[1])>=0)b.push(i)});return a.flatMap(i=>b.filter(j=>of(E[i][0])!==of(E[j][1])).map(j=>[i,j]))}
// tronçons de la commune qu'on ne peut plus atteindre ou quitter, interdictions de tourner comprises
function acces(b,ban,s='aujourdhui'){const S=L.S0(s),E=S.edges,N=S.nodes,off=new Set(b.filter(e=>e>=0)),on=new Set(b.filter(e=>e<0).map(e=>~e)),op=E.map((e,i)=>((e[2]&1)&&!off.has(i))||on.has(i)),B=new Set((S.forbidden_turns||[]).concat(ban).map(x=>x[0]+'_'+x[1])),O=N.map(()=>[]),I=N.map(()=>[]);E.forEach((e,i)=>{if(op[i]){O[e[0]].push(i);I[e[1]].push(i)}});
 const a=E.findIndex((e,i)=>op[i]&&S.names[e[14]]==='Avenue Jean Jaurès'),go=f=>{const s=new Set([a]),q=[a];while(q.length)for(const y of f(q.pop()))if(!s.has(y)){s.add(y);q.push(y)}return s},F=go(x=>O[E[x][1]].filter(y=>!B.has(x+'_'+y))),G=go(x=>I[E[x][0]].filter(y=>!B.has(y+'_'+x)));
 const r=[];E.forEach((e,i)=>{if(op[i]&&(N[e[0]][2]||N[e[1]][2])&&!(F.has(i)&&G.has(i)))r.push(i)});return{k:r.length,rues:[...new Set(r.map(i=>S.names[E[i][14]]))]}}
const J=(m,k)=>m[0]+4*Math.max(0,m[1]-1)+.25*k;
module.exports={...L,diagonales,bans,acces,J};
