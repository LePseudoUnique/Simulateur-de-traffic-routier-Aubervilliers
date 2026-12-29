// Durée des 6 itinéraires relevés sur Google Maps par Systra (soir), traversée rouverte, pointe, moyenne des tirages 0 à 4. node itineraires.js <dossier version> [tirages]
const fs=require('fs'),path=require('path'),V=path.resolve(process.argv[2]),NT=+process.argv[3]||5,L=f=>JSON.parse(fs.readFileSync(f)),d=L(V+'/sources/donnees_page.json'),ET=require(V+'/sources/etats.js'),N=s=>s.replace(/œ/g,'oe').normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const mo=new Function(fs.readFileSync(V+'/sources/moteur.js','utf8')+';return createTrafficEngine')();
const I=[['Heurtault','roosevelt','heurtault','felix faure','heurtault',4,4],['Goulet','victor hugo','goulet','quinet','goulet',4,4],['Victor Hugo sud','crevecoeur','victor hugo','goulet','victor hugo',5,12],['Victor Hugo nord','goulet','victor hugo','crevecoeur','victor hugo',5,12],['République sud','heurtault','de la republique','karman','de la republique',4,10],['République nord','karman','de la republique','heurtault','de la republique',5,12]];
const res=I.map(()=>[]);let nd;
for(let t=0;t<NT;t++){const o=L(V+'/tirages/od_'+t+'.json'),S=ET.sim({...d.sim,od:o.od,params:{...d.sim.params,transit_equiv_units:+(+o.units).toFixed(4)}},d.sim.situations.rouverte,null),m=mo(S,d.cat.length),z=m.simulate(1,'peak',[],false,false,false,S.params.wardrop_mode,'central').refS0,E=S.edges;
 const au=E.map(()=>null);nd??=(()=>{const x=S.nodes.map(()=>new Set());E.forEach(e=>{if(e[13]>=0){const n=N(d.cat[e[13]].nom);x[e[0]].add(n);x[e[1]].add(n)}});return x})();
 const G=S.nodes.map(()=>[]);E.forEach((e,i)=>{if(z.tt[i]<1e8)G[e[0]].push(i)});
 /* carrefour des deux rues, ou à défaut le point de la première rue le plus proche de la seconde */
 const de=a=>nd.map((s,i)=>[...s].some(x=>x.includes(a))?i:-1).filter(i=>i>=0),dist=(i,j)=>Math.hypot((S.nodes[i][0]-S.nodes[j][0])*111195,(S.nodes[i][1]-S.nodes[j][1])*73100);
 const co=(a,b)=>{const x=de(a),y=de(b),c=x.filter(i=>y.includes(i));if(c.length)return c;let m=[1e9];for(const i of x)for(const j of y){const q=dist(i,j);if(q<m[0])m=[q,i]}if(!t)console.log('  ',a,'et',b,': pas de carrefour commun, écart',Math.round(m[0]),'m');return[m[1]]};
 I.forEach(([nom,a,r,b,r2],k)=>{const A=co(a,r),B=new Set(co(b,r2));if(!A.length||!B.size){res[k].push([nom,A.length,B.size]);return}
  const D=new Float64Array(S.nodes.length).fill(1e30),M=new Float64Array(S.nodes.length),F=new Set(A);A.forEach(i=>D[i]=0);const Q=[...A];while(Q.length){const u=Q.shift();for(const i of G[u]){const v=E[i][1],c=D[u]+z.tt[i];if(c<D[v]-1e-9){D[v]=c;M[v]=M[u]+E[i][4];Q.push(v)}}}
  const j=[...B].sort((x,y)=>D[x]-D[y])[0];res[k].push([D[j]/60,M[j]])})}
I.forEach((x,k)=>{const r=res[k];if(typeof r[0][0]==='string')return console.log(x[0],'carrefour introuvable',r[0]);const m=r.reduce((s,y)=>s+y[0],0)/r.length;console.log(x[0].padEnd(18),m.toFixed(1),'min',Math.round(r[0][1]),'m | relevé',x[5],'à',x[6],m>=x[5]-.5&&m<=x[6]+.5?'dans la fourchette (à 30 s près)':'HORS')});
