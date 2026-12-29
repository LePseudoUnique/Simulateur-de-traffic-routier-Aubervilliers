/* v60 : effet estimé sur les commerces. Entrées : commerces, trafic par tronçon avant / après (véh/h).
   Bornes tirées d'études ; proportionnalité au trafic, seuils et part interne : conventions. */
const CH={standard:[-10,0,8],automobile:[-10,-4,0],auto:['automobile','equipement_lourd'],seuil:50,mini:.2,accord:.8};
/* dv : variation du trafic, ou null si la rue est déjà calme ou change peu */
function comVar(b,a){if(Math.max(a,b)<CH.seuil)return null;const dv=b>0?(a-b)/b:1;return Math.abs(dv)<CH.mini-1e-9?null:dv}
/* tirages : liste de {b,a}, deux fonctions tronçon -> véh/h. interne : part des ventes déplacées entre rues de la ville. */
function comImpact(data,tirages,interne){
 const segs={},n=tirages.length,W=data.commerces.reduce((s,c)=>s+c[3],0),brut=tirages.map(()=>[0,0,0]);
 data.commerces.forEach(c=>{if(c[4]<0)return;const g=segs[c[4]]||(segs[c[4]]={n:0,w:0,p:[0,0,0]});g.n++;g.w+=c[3];CH[CH.auto.includes(data.familles[c[2]])?'automobile':'standard'].forEach((p,k)=>g.p[k]+=p*c[3])});
 const o={segs,total:data.commerces.length,calme:0,charge:0,flou:0,n};
 for(const i in segs){const g=segs[i];let nc=0,nh=0,d=0;g.v=[0,0,0];
  tirages.forEach((t,j)=>{const dv=comVar(t.b(+i),t.a(+i));if(dv==null)return;if(dv>0){nh++;return}nc++;d-=dv;for(let k=0;k<3;k++)brut[j][k]-=dv*g.p[k]});
  g.st=nc>=CH.accord*n?'calme':nh>=CH.accord*n?'charge':nc+nh<=(1-CH.accord)*n+1e-9?'stable':'flou';
  if(g.st==='calme')g.v=g.p.map(p=>d/n*p/g.w);
  if(g.st!=='stable')o[g.st]+=g.n}
 const net=brut.map(b=>b.map(v=>W?v/W*(1-interne):0)),moy=k=>net.reduce((s,x)=>s+x[k],0)/n;
 o.net=[0,1,2].map(moy);o.sd=[0,1,2].map(k=>n>1?Math.sqrt(net.reduce((s,x)=>s+(x[k]-o.net[k])**2,0)/(n-1)):null);
 return o}
