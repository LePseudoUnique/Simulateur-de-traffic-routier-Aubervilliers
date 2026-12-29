const fs=require('fs'),H=__dirname+'/../',d=JSON.parse(fs.readFileSync(H+'donnees_v64.json')),M=new Function(fs.readFileSync(H+'moteur_v64.js','utf8')+';return createTrafficEngine')()(d.sim,d.cat.length);
const R=(()=>{let x=7;return()=>(x=x*16807%2147483647)/2147483647})(),o=[];
const add=(sc,rl,r)=>{for(const k of['openLoc','openEval']){const st=M.etat(sc,rl,r,r)[k];o.push({sc,r,k,n:rl.length,open:[...st].map((v,i)=>v?i:-1).filter(i=>i>=0),js:M.raccourcis(st).map(x=>[x.brins[0],x.brins.at(-1)]).length})}};
for(const r of[false,true])for(const s of[0,1,2,3])add(s,[],r);
const F=d.cat.map((c,i)=>i).filter(i=>!d.cat[i].struct&&d.cat[i].nom!=='(sans nom)');
for(let j=0;j<12;j++){const c=F[Math.floor(R()*F.length)];add(2,['reopen','twoway','oneway'].slice(j%3,j%3+1).map(a=>({key:'x',catIdx:c,nom:d.cat[c].nom,nameIdx:M.findNameIndex(d.cat[c].nom),action:a,direction:'ns',scope:'street'})),j%2===0)}
fs.writeFileSync(process.argv[2],JSON.stringify(o));
