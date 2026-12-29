// 6 fermetures d'essai choisies d'avance : les 6 tronçons intérieurs les plus chargés en S0 (moyenne des tirages d'apprentissage), hors avenue de la République, une seule par rue
const L=require('./lib'),fs=require('fs'),Ms=process.env.APP.split(',').map(t=>L.moteur(+t)),M=Ms[0],E=M.S.edges,C=M.d.cat,f=C.map(()=>0);
for(const m of Ms){const t=m.traficBase(m.etat(0,[],false,false),false,undefined);const ev=m.simulate(0,'offpeak',[],false,false,false).ev;ev.segFlow.forEach((q,i)=>f[i]+=q*ev.scaleMult/Ms.length)}
const ok=C.map(()=>false),st=C.map(()=>false);E.forEach(e=>{if(e[13]>=0&&(e[11]&8)&&!(e[11]&2)&&M.S.nodes[e[0]][2]&&M.S.nodes[e[1]][2])ok[e[13]]=true});
const vu=new Set(),K=JSON.parse(fs.readFileSync(__dirname+'/contextes.json'));let n=0;
for(const i of C.map((_,i)=>i).filter(i=>ok[i]&&C[i].nom!=='(sans nom)'&&!/République/.test(C[i].nom)).sort((a,b)=>f[b]-f[a])){if(vu.has(C[i].nom))continue;vu.add(C[i].nom);const r=[{key:'f'+i,scope:'segment',catIdx:i,nameIdx:-1,action:'filter'}],b=M.etat(0,r,false,false).blockedRules;
 if(Object.keys(b).length){console.log('impossible',C[i].nom);continue}K['ferme'+(++n)]={rep:false,parvis:false,regles:r,nom:C[i].nom,q:Math.round(f[i])};console.log(n,C[i].id,C[i].nom,C[i].cat,Math.round(f[i]));if(n===6)break}
fs.writeFileSync(__dirname+'/contextes.json',JSON.stringify(K))
