const fs=require('fs'),{d,net,su,RUES}=require('./lib.js');const LR=RUES.liste(d.cat,net.edges,net.nodes);
const nb=m=>{let n=0;for(;m;m&=m-1)n++;return n;};
const T=[0,1,2,3].map(t=>new Map(fs.readFileSync(`${__dirname}/exh_${t}.jsonl`,'utf8').trim().split('\n').map(l=>{const x=JSON.parse(l);return[x[0],x];})));
const ok=[...T[0].keys()].filter(m=>T.every(x=>x.has(m)));
const axe=LR.map(r=>!!d.cat[r.i].struct),noms=new Set(su.map(r=>r.n));
console.log('rues',LR.length,'axes',axe.filter(x=>x).length,'états',ok.length);
const W=LR.map((r,k)=>axe[k]?0:r.l/1000);
const moy=(m,D)=>{const a=new Float64Array(LR.length);D.forEach(t=>T[t].get(m)[4].forEach((v,k)=>a[k]+=v/D.length));return a;};
const cout=(f,z)=>f.reduce((s,v,k)=>s+W[k]*Math.max(0,v-z[k]),0);
function tout(D){const z=moy(0,D),C=new Map();ok.forEach(m=>C.set(m,cout(moy(m,D),z)));return C;}
const S4=ok.filter(m=>nb(m)===4),S8=ok.filter(m=>nb(m)===8);
const paires=[];for(const a of S4)for(const b of S8)if((a&b)===a)paires.push([a,b]);
const note=(C,p)=>C.get(p[0])+C.get(p[1]);
const q=(D,m)=>D.reduce((s,t)=>s+100*(T[t].get(m)[1]/T[t].get(0)[1]-1),0)/D.length;
const nom=m=>su.filter((_,i)=>m>>i&1).map(r=>r.n).join(', ');
const A=[0,1,2,3],C=tout(A);
const n=paires.map(p=>note(C,p)).sort((a,b)=>a-b),pc=x=>n[Math.floor(x*(n.length-1))].toFixed(1);
console.log('ordres',paires.length,'coût min',pc(0),'10e',pc(.1),'médiane',pc(.5),'90e',pc(.9),'max',pc(1),'| plan complet seul',C.get(4095).toFixed(1));
const meil=(C,P=paires)=>P.reduce((a,b)=>note(C,b)<note(C,a)?b:a);
const pire=paires.reduce((a,b)=>note(C,b)>note(C,a)?b:a),best=meil(C);
for(const [k,p] of [['meilleur',best],['pire',pire]])console.log(k,note(C,p).toFixed(1),'\n 1:',nom(p[0]),q(A,p[0]).toFixed(1),'\n 2:',nom(p[1]&~p[0]),q(A,p[1]).toFixed(1),'\n 3:',nom(4095&~p[1]),q(A,4095).toFixed(1));
// généralisation
for(const [X,Y] of [[[0,1],[2,3]],[[2,3],[0,1]],[[0,2],[1,3]]]){const cx=tout(X),cy=tout(Y),b=meil(cx),l=paires.map(p=>note(cy,p)),v=note(cy,b);console.log('choisi sur',X,': coût sur',Y,v.toFixed(1),'rang',(100*l.filter(x=>x<v).length/l.length).toFixed(1)+'%','min',Math.min(...l).toFixed(1),'méd',l.sort((a,b)=>a-b)[l.length>>1].toFixed(1));}
// méthode rapide : additive
const z=moy(0,A),un=su.map((_,i)=>moy(1<<i,A)),sauf=su.map((_,i)=>moy(4095&~(1<<i),A)),f=moy(4095,A);
const est=m=>{const k=nb(m),w=k/12,a=new Float64Array(z.length);for(let j=0;j<z.length;j++){let x=z[j],y=f[j];for(let i=0;i<12;i++)if(m>>i&1)x+=un[i][j]-z[j];else y+=sauf[i][j]-f[j];a[j]=Math.max(0,(1-w)*x+w*y);}return a;};
const Ce=new Map();[...S4,...S8].forEach(m=>Ce.set(m,cout(est(m),z)));
const tri=paires.slice().sort((a,b)=>note(Ce,a)-note(Ce,b));
const corr=(x,y)=>{const mx=x.reduce((a,b)=>a+b)/x.length,my=y.reduce((a,b)=>a+b)/y.length;let s=0,u=0,v=0;x.forEach((a,i)=>{s+=(a-mx)*(y[i]-my);u+=(a-mx)**2;v+=(y[i]-my)**2;});return s/Math.sqrt(u*v);};
console.log('corrélation estimé/réel',corr(paires.map(p=>note(Ce,p)),paires.map(p=>note(C,p))).toFixed(3));
for(const K of [1,4,8,12,20]){const b=meil(C,tri.slice(0,K)),v=note(C,b);console.log('rapide, top',K,v.toFixed(1),'rang',(100*n.filter(x=>x<v).length/n.length).toFixed(2)+'%','états à calculer',new Set(tri.slice(0,K).flat()).size);}
