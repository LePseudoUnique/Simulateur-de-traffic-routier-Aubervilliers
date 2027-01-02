const fs=require('fs'),S=__dirname+'/v/sources/';
const ET=require(S+'etats.js'),OPT=new Function(fs.readFileSync(S+'optim.js','utf8')+';return OPT')(),RUES=require(S+'rues.js');
const d=JSON.parse(fs.readFileSync(S+'donnees_page.json')),F=new Function(fs.readFileSync(S+'moteur.js','utf8')+';return createTrafficEngine')();
const net=ET.sim(d.sim,d.sim.situations.aujourdhui,null);
d.textes&&d.cat.forEach(c=>['cat','block_label'].forEach(k=>c[k]=d.textes[c[k]]));
const eng=t=>F(t&&t.od?{...net,od:t.od,params:{...net.params,transit_equiv_units:t.units}}:net,d.cat.length,{page:true});
const su=d.dose.su, op=net.edges.map(e=>e[3]&1?1:0);
const brins=m=>{const A=OPT.acces(net,op),L=su.filter((_,i)=>m>>i&1).map(r=>r.l);return A.build([...L,...L]);};
module.exports={d,net,eng,su,brins,RUES,OPT,ET};
