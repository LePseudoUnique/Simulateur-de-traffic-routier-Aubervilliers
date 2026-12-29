"""Ajoute à la page la fermeture de rue, l'alerte bus, le contrôle des filtres et le recalcul des sens uniques. usage : ui64.py ui_v63.html ui_v64.html"""
import sys,re
u=open(sys.argv[1],encoding='utf8').read()
def r(a,b):
    global u
    assert u.count(a)==1,(a[:90],u.count(a)); u=u.replace(a,b)
u=re.sub(r'(<title>Simulateur Aubervilliers, version )\d+','\\g<1>64',u)
r('<p id="say">Le modèle calcule la situation…</p>','<p id="say">Le modèle calcule la situation…</p><div id="al" hidden></div>')
r(".dn{color:var(--less)}",""".btn[disabled]{opacity:.5}#al{display:grid;gap:5px;margin:0 0 11px;font-size:15px;line-height:1.35;max-height:132px;overflow:auto}#al>div{display:flex;flex-wrap:wrap;gap:4px 12px;align-items:center;background:var(--soft);border-radius:6px;padding:7px 11px}#al>div>span{flex:1 1 260px}#al button{text-decoration:underline;text-underline-offset:3px;font-weight:700;padding:5px 0}#al .go2{text-decoration:none;background:var(--link);color:var(--paper);border-radius:6px;padding:7px 12px 5px}#al progress{width:110px;accent-color:var(--link)}
.dn{color:var(--less)}""")
# état et moteur
r("rules:[],sel:null};","rules:[],sel:null,plan:null};")
r("const rl=m.rules.map(r=>({...r,nameIdx:E.findNameIndex(r.nom)}));","const rl=m.rules.map(r=>({...r,nameIdx:E.findNameIndex(r.nom)})),pk=m.plan?m.plan.join():'';if(pk!==(self.pk||'')){E.poserPlan(1,m.plan||null);self.pk=pk}")
r("self.postMessage({id:m.id,b:E.simulate(m.sc,m.prd,rl,m.l15,m.rep,m.par,m.wm,m.niv||undefined)})","const b=E.simulate(m.sc,m.prd,rl,m.l15,m.rep,m.par,m.wm,m.niv||undefined);let ctl=null;if(rl.length){const k=E.controle(m.sc,rl,m.rep,m.par);ctl={perdus:k.perdus.length,rac:k.raccourcis&&k.raccourcis.map(x=>({de:x.de,vers:x.vers,b:x.brins}))}}self.postMessage({id:m.id,b,ctl})")
r("B=m.b;window.__bundle=B;","B=m.b;CTL=m.ctl;window.__bundle=B;")
r("const past=[];let B=null,","const past=[];let CTL=null,B=null,")
r("rules:S.rules.map(({key,catIdx,nom,action,direction,scope})=>({key,catIdx,nom,action,direction,scope}))})}","rules:rmap(),plan:recal()?S.plan.brins:null})}\n/* une rue fermée (travaux, événement) bloque tout le monde ; pour le trafic auto, c'est la même coupure qu'un filtre */\nconst rmap=()=>S.rules.map(({key,catIdx,nom,action,direction,scope})=>({key,catIdx,nom,action:action==='ferme'?'filter':action,direction,scope}));\nconst recal=()=>S.sc===1&&!!S.plan;")
# phrase et menus
r('${esc(SCN[S.sc][0])}</button>','${esc(SCN[S.sc][0]+(recal()?\' (plan recalculé)\':\'\'))}</button>')
r("const ACT={filter:'Filtre modal',","const ACT={ferme:'Rue fermée',filter:'Filtre modal',")
r("'<p>Cliquez une rue sur la carte, ou cherchez-la ici.</p>","'<p>Cliquez une rue sur la carte, ou cherchez-la ici. Travaux, marché, accident : choisissez « Fermer la rue ».</p>")
r(";${r.action};${r.direction||''};Exporté depuis carte dynamique`",";${r.action==='ferme'?'filter':r.action};${r.direction||''};${r.action==='ferme'?'Fermeture temporaire, bus compris':'Exporté depuis carte dynamique'}`")
# panneaux
r("function sign(a,s=24,r){","function sign(a,s=24,r){if(a==='ferme')return`<svg width=\"${s}\" height=\"${s}\" viewBox=\"0 0 24 24\" aria-hidden=\"true\">${r?'<circle cx=\"12\" cy=\"12\" r=\"12\" fill=\"#ffcf00\"/>':''}<circle cx=\"12\" cy=\"12\" r=\"${r?8:9}\" fill=\"#fff\" stroke=\"#e1251b\" stroke-width=\"4\"/></svg>`;")
r("if(S.sc===1){const seen={};D.mod[1]","if(recal())S.plan.brins.forEach(e=>{const g=E0[e],c=C[catB(e)]?.coords;if(c)line(c,{color:'#0b4da2',weight:small?1.5:5,opacity:.9,dashArray:small?'2 5':null},dat);const a=D.sim.nodes[g[1]],b=D.sim.nodes[g[0]],m=c&&c.length>2?c[c.length>>1]:[(a[0]+b[0])/2,(a[1]+b[1])/2];mark(m,sign('oneway',s,null).replace(/rotate\\(\\d+/,'rotate('+Math.round((ang([a,b])+360)%360)),s,'Sens unique du plan recalculé, '+esc(nomB(e)))});\n else if(S.sc===1){const seen={};D.mod[1]")
r("/* panneaux */","/* panneaux */\nconst E0=D.sim.edges,nomB=e=>D.sim.names[E0[e][14]]||'(sans nom)',catB=e=>{if(E0[e][13]>=0)return E0[e][13];const r=E0.findIndex(x=>x[0]===E0[e][1]&&x[1]===E0[e][0]);return r<0?-1:E0[r][13]};")
r("[sign('oneway',22,{direction:'we'}),'Votre essai (bord jaune)']);","[sign('oneway',22,{direction:'we'}),'Votre essai (bord jaune)']);if(S.rules.some(r=>r.action==='ferme'))k.push([sign('ferme',22),'Rue fermée']);")
# moyennes publiées : seulement pour le plan publié
r("function multi(niv=S.niv){if(S.rep)return null;","function multi(niv=S.niv){if(S.rep||recal())return null;")
r("const cas=()=>!IN||S.rules.length","const cas=()=>!IN||recal()||S.rules.length")
# carte de la rue
r("acts=['none','filter',","acts=['none',...(MW.has(i)?[]:['ferme']),'filter',")
r("nm={none:'Ne rien changer',","nm={none:'Ne rien changer',ferme:'Fermer la rue',")
r("""${S.rep?'Retirer le projet':'Activer le projet'}</button>""","""${S.rep?'Retirer le projet':'Activer le projet'}</button><h3>Travaux ou événement</h3><div class="acts">${['none','ferme'].map(k=>`<button data-a="${k}" aria-pressed="${(r?.action||'none')===k}">${sign(k,30)}${nm[k]}</button>`).join('')}</div>""")
r("${bl?`<div class=\"warn\">${esc(bl)}</div>`:''}","${bl?`<div class=\"warn\">${esc(bl)}</div>`:''}${r?busCard(r):''}")
r("scope:a==='filter'||a==='reopen'","scope:a==='filter'||a==='ferme'||a==='reopen'")
r("toast(a==='none'?'Changement retiré.':(ACT[a]+' : '+c.nom))","const bl_=a==='ferme'?busDe(S.rules.at(-1)).ici:[];toast(a==='none'?'Changement retiré.':ACT[a]+' : '+c.nom+(bl_.length?'. Bus à dévier : '+bl_.join(', '):''))")
r("/* ---------- la rue ---------- */","""/* ---------- alertes et recalcul du plan (v64) ---------- */
const MW=new Set(E0.filter(e=>e[11]&2).map(e=>e[13]));
const segDe=r=>r.scope==='street'&&r.nom!=='(sans nom)'?C.map((c,i)=>c.nom===r.nom?i:-1).filter(i=>i>=0):AX?.[r.catIdx]?.grp||[r.catIdx];
const tri=a=>[...new Set(a)].sort((x,y)=>String(x).localeCompare(String(y),'fr',{numeric:true}));
function busDe(r){const ici=tri(segDe(r).flatMap(i=>C[i].bus_lines));return{ici,rue:ici.length||r.nom==='(sans nom)'?[]:tri(C.filter(c=>c.nom===r.nom&&(c._t??inTown(c.lat,c.lon))).flatMap(c=>c.bus_lines))}}
const lig=a=>(a.length>1?'lignes ':'ligne ')+a.join(', ');
function busCard(r){const b=busDe(r);if(r.action==='ferme')return`<div class="warn">${b.ici.length?'Bus à dévier : '+esc(lig(b.ici))+'.':b.rue.length?'Aucun bus repéré sur ce tronçon, mais la rue porte ailleurs : '+esc(lig(b.rue))+'. À vérifier.':'Aucune ligne de bus repérée ici.'}</div>`;
 if(!b.ici.length)return'';return r.action==='oneway'?`<div class="warn">Rue de bus (${esc(lig(b.ici))}). Si le bus roule dans les deux sens, il lui faut un couloir en sens inverse.</div>`:r.action==='filter'?`<div class="warn">Rue de bus (${esc(lig(b.ici))}). Le filtre doit laisser passer le bus.</div>`:''}
const sig=()=>JSON.stringify([rmap().map(r=>[r.key,r.action,r.action==='oneway'?r.direction:'',r.scope]).sort(),S.rep,S.l15]);
const parRue=b=>{const o={};b.forEach(e=>(o[nomB(e)]=o[nomB(e)]||[]).push(e));return o};
const PUB=E0.map((e,i)=>(e[2]&1)&&!(e[2]&2)?i:-1).filter(i=>i>=0);
function ecart(b){const p=parRue(PUB),n=parRue(b);return{meme:Object.keys(n).filter(k=>p[k]&&p[k].join()===n[k].join()),autre:Object.keys(n).filter(k=>p[k]&&p[k].join()!==n[k].join()),entre:Object.keys(n).filter(k=>!p[k]),sort:Object.keys(p).filter(k=>!n[k])}}
const net=x=>Math.abs(x[0])>2.6*x[1]&&Math.abs(x[0])>=1?Math.sign(x[0]):0;
const avis=c=>{const q=net(c.q),t=net(c.t);return q<0&&t<=0?['mieux','Il fait mieux que le plan publié.']:q>0||t>0&&q===0?['pire','Il fait moins bien que le plan publié, qu\\'il vaut mieux garder.']:q<0?['part','Il réduit plus le transit, mais allonge les trajets dans la ville.']:['egal','Il ne fait pas nettement mieux que le plan publié : changer les panneaux n\\'apporterait rien de sûr.']};
let RC=null;
function alertes(){const h=[],bt=(k,t,c='')=>`<button data-al="${k}" class="${c}">${t}</button>`;
 if(B){const an=S.rules.filter(r=>B.blockedRules?.[r.key]);if(an.length)h.push(`<span><b>Coupure non appliquée</b> : ${esc(tri(an.map(r=>r.nom)).join(', '))}. Elle isolerait tout un secteur.</span>`)}
 const f=S.rules.filter(r=>r.action==='ferme'&&!B?.blockedRules?.[r.key]),bu=tri(f.flatMap(r=>busDe(r).ici));if(bu.length)h.push(`<span><b>Bus à dévier</b> : ${esc(lig(bu))}.</span>`);
 if(S.rules.length&&CTL){if(CTL.perdus)h.push(`<span><b>Accès coupé</b> : ${plur(CTL.perdus,'carrefour ne peut plus être rejoint ou quitté','carrefours ne peuvent plus être rejoints ou quittés')} en voiture.</span>`);
  if(CTL.rac?.length){const x=CTL.rac.find(x=>x.de&&x.vers)||CTL.rac[0],v=[...new Set(x.b.map(nomB).filter(n=>n!=='(sans nom)'))];h.push(`<span><b>Raccourci rouvert</b> entre ${esc(x.de||'un grand axe')} et ${esc(x.vers||'un autre axe')}${v.length?', par '+esc(v.join(', ')):''}. Il faut déplacer ou ajouter un filtre.</span>`+bt('rac','Voir'))}
  else if(CTL.rac)h.push('<span>Les filtres tiennent : aucun raccourci rouvert par les petites rues.</span>')}
 if(S.sc===1){if(RC)h.push(`<span>Recalcul du plan en cours…</span><progress max="1" value="${RC.p}" aria-label="Avancement du recalcul"></progress>`+bt('stop','Arrêter'));
  else if(S.plan){const ok=S.plan.sig===sig();h.push(`<span>${ok?(S.plan.err?'':`<b>Plan recalculé.</b> ${{mieux:'Mieux que le plan publié',pire:'Moins bien que le plan publié',part:'Moins de transit, mais trajets plus longs',egal:'Pas nettement mieux que le plan publié'}[avis(S.plan.cmp)[0]]} : transit de quartier ${pct(S.plan.cmp.q[0])} ± ${nf(S.plan.cmp.q[1],1)}, moyenne de ${S.plan.cmp.n} tirages. En dessous, un seul tirage.`):'<b>Plan calculé pour une autre situation.</b>'}</span>${ok?'':bt('calc','Recalculer','go2')}${bt('voir','Voir les rues')}${bt('pub','Revenir au plan publié')}`)}
  else if(S.rules.length||S.rep||S.l15)h.push(`<span>${RCE?'Le recalcul a échoué : '+esc(RCE):'Ce plan de sens uniques a été conçu sans '+(S.rules.length?'vos modifications':'ce projet')+'.'}</span>${bt('calc','Recalculer le plan','go2')}`)}
 $('al').innerHTML=h.map(x=>`<div>${x}</div>`).join('');const hid=!h.length;if($('al').hidden!==hid){$('al').hidden=hid;map.invalidateSize({animate:false})}}
let RCE=null;
$('al').onclick=e=>{const k=e.target.closest('[data-al]')?.dataset.al;if(!k)return;
 if(k==='calc')recalcul();if(k==='stop'){RC?.fin();RC=null;alertes()}if(k==='pub'){S.plan=null;upd()}if(k==='voir')show('plan');
 if(k==='rac'){const x=CTL.rac.find(x=>x.de&&x.vers)||CTL.rac[0];map.fitBounds(L.latLngBounds(x.b.flatMap(b=>[D.sim.nodes[E0[b][0]],D.sim.nodes[E0[b][1]]]).map(n=>[n[0],n[1]])),{padding:[70,70],maxZoom:17});selL.clearLayers();x.b.forEach(b=>{const c=C[catB(b)]?.coords;if(c)L.polyline(c,{renderer:rData,interactive:false,color:col('--more'),weight:13,opacity:.35}).addTo(selL)})}};
/* Le recalcul tourne dans plusieurs fils à part : le plan est appris sur certains tirages de trajets, puis comparé au plan publié sur d'autres tirages. */
const psrc=$('engine').textContent+`
let S0,n,A,T,G;const eng=t=>createTrafficEngine(t.od?{...S0,od:t.od,params:{...S0.params,transit_equiv_units:t.units}}:S0,n),rg=c=>({...c,regles:c.regles.map(r=>({...r,nameIdx:A[0].findNameIndex(r.nom)}))});
self.onmessage=({data:m})=>{try{let o;
 if(m.k==='init'){S0=m.sim;n=m.n;A=m.app.map(eng);T=m.test}
 if(m.k==='pas'){if(m.ctx)G=A[0].planPas(rg(m.ctx));const x=G.next(m.t);o=x}
 if(m.k==='trafic'){const c=rg(m.ctx);o=null;for(const E of A){const r=E.traficPlan(m.brins,c,m.iters);if(!o)o={tr:Float64Array.from(r.tr),loc:Float64Array.from(r.loc),u:r.u};else{for(let i=0;i<o.tr.length;i++){o.tr[i]+=r.tr[i];o.loc[i]+=r.loc[i]}o.u+=r.u}self.postMessage({av:1})}}
 if(m.k==='eval'){A.length=1;const c=rg(m.ctx);o=[];for(const t of T){const E=eng(t),r=m.plans.map(b=>{const x=E.evalPlan(b,c);self.postMessage({av:1});return x});o.push([100*(r[1].q/r[0].q-1),100*(r[1].t/r[0].t-1)])}}
 self.postMessage({o})}catch(e){self.postMessage({err:String(e&&e.message||e)})}}`;
async function recalcul(){if(RC)return;RCE=null;const sg0=sig(),ctx={regles:rmap(),rep:S.rep,parvis:S.rep,l15:S.l15,bus:true};
 const poser=p=>{S.plan={...p,sig:sg0};if(sig()===sg0||S.sc===1)upd();if($('dlg').open)pane()};
 if(!S.rules.length&&S.rep&&!S.l15&&D.planRep)return poser(D.planRep);
 const app=[{},...D.tir.app],test=D.tir.test,W=Math.max(1,Math.min(4,app.length,(navigator.hardwareConcurrency||4))),url=URL.createObjectURL(new Blob([psrc],{type:'text/javascript'})),ws=Array.from({length:W},()=>new Worker(url)),tot=app.length*3+test.length*2;let av=0,rej0;
 const me=RC={p:0,fin(){ws.forEach(w=>w.terminate());URL.revokeObjectURL(url);rej0?.('stop')}};alertes();
 const stop=new Promise((_,j)=>rej0=j);stop.catch(()=>{});
 const dem=(w,m)=>Promise.race([stop,new Promise((ok,ko)=>{w.onmessage=({data:d})=>{if(d.av){me.p=++av/tot;const b=$('al').querySelector('progress');if(b)b.value=me.p}else d.err?ko(d.err):ok(d.o)};w.onerror=e=>ko(e.message||'erreur');w.postMessage(m)})]);
 const tous=f=>Promise.all(ws.map((w,i)=>dem(w,f(i))));
 try{const t0=performance.now(),{od_communes,communes,origines,origines_rues,sources_registry,...sim}=D.sim;
  await tous(i=>({k:'init',sim,n:C.length,app:app.filter((_,j)=>j%W===i),test:test.filter((_,j)=>j%W===i)}));
  let x=await dem(ws[0],{k:'pas',ctx});
  while(!x.done){const R=await tous(()=>({k:'trafic',ctx,brins:x.value.brins,iters:x.value.iters})),t=R[0];R.slice(1).forEach(r=>{for(let i=0;i<t.tr.length;i++){t.tr[i]+=r.tr[i];t.loc[i]+=r.loc[i]}t.u+=r.u});for(let i=0;i<t.tr.length;i++){t.tr[i]/=app.length;t.loc[i]/=app.length}t.u/=app.length;x=await dem(ws[0],{k:'pas',t})}
  const b=x.value.brins,V=(await tous(()=>({k:'eval',ctx,plans:[PUB,b]}))).flat(),ms=k=>{const a=V.map(v=>v[k]),m=a.reduce((p,q)=>p+q,0)/a.length;return[m,Math.sqrt(a.reduce((p,q)=>p+(q-m)**2,0)/(a.length-1)/a.length)]};
  me.fin();RC=null;poser({brins:b,cmp:{q:ms(0),t:ms(1),n:V.length,app:app.length},s:Math.round((performance.now()-t0)/1000)})}
 catch(e){if(RC!==me)return;me.fin();RC=null;RCE=String(e);alertes()}}
function planPane(){if(!S.plan)return'<p>Aucun plan recalculé pour l\\'instant.</p>';const x=ecart(S.plan.brins),c=S.plan.cmp,li=(t,a)=>a.length?`<h3>${t}</h3><ul>${a.sort((p,q)=>p.localeCompare(q,'fr')).map(n=>`<li>${esc(n)}</li>`).join('')}</ul>`:'',pm=v=>pct(v[0])+' ± '+nf(v[1],1);
 return`<h2>${avis(c)[1]}</h2>${S.plan.sig===sig()?'':'<p><b>Ce plan a été calculé pour une autre situation.</b></p>'}`+tb(th('À la place du plan publié','Écart'),[tr('Transit dans les rues de quartier',pm(c.q)),tr('Durée des trajets dans la ville',pm(c.t))])+`<p>${relI('ko',14)} Simple estimation du modèle, à l'heure de pointe moyenne. Le plan est choisi sur ${c.app} tirages de trajets, puis comparé sur ${c.n} autres. ± : erreur type de la moyenne.</p>${li('Rues qui entrent dans le plan',x.entre)}${li('Rues dont le sens ou la longueur change',x.autre)}${li('Rues qui sortent du plan',x.sort)}${li('Rues inchangées',x.meme)}<h2>Comment le plan est choisi</h2><p>Même règle que le plan publié : dix rues au plus, choisies en trois vagues là où le transit pèse le plus, sans isoler aucun carrefour. Les rues parcourues par un bus et les rues que vous avez modifiées ne sont jamais mises en sens unique. Le recalcul ne concerne que les sens uniques, pas les filtres.</p>${D.etudePlan||''}`}

/* ---------- la rue ---------- */""")
r("function answer(){const k=calc(B),","function answer(){alertes();const k=calc(B),")
r("function upd(){ask();","function upd(){ask();CTL=null;alertes();")
r("const TABS=[['res','Résultats'],","const TABS=[['res','Résultats'],['plan','Plan recalculé'],")
r("$('tabs').innerHTML=TABS.map(","$('tabs').innerHTML=TABS.filter(([k])=>k!=='plan'||S.plan).map(")
r(" if(tab==='com')h=B?comPane()"," if(tab==='plan')h=planPane();\n if(tab==='com')h=B?comPane()")
r("@media(max-height:760px)","@media(max-width:640px){footer{display:flex;flex-direction:column;max-height:36vh;overflow:auto;padding-block:8px}footer>*{flex:none}#al{order:-1;max-height:none;font-size:14.5px;margin-bottom:8px}#al>div{padding:5px 10px}#al>div>span{flex:1 1 170px}body.fiche footer{display:none}body.fiche #leg{display:none}#card{max-height:86%}#toast{left:12px;right:12px;transform:none;width:auto;max-width:none}}\n@media(max-height:760px)")
r("$('card').hidden=false;$('card').scrollTop=st;","fiche(true);$('card').scrollTop=st;")
r("function closeCard(){S.sel=null;$('card').hidden=true;","const fiche=o=>{if($('card').hidden!==o)return;$('card').hidden=!o;document.body.classList.toggle('fiche',o);if(innerWidth<=640){const c=map.getCenter();map.invalidateSize({animate:false});map.setView(c,map.getZoom(),{animate:false})}};\nfunction closeCard(){S.sel=null;fiche(false);")
open(sys.argv[2],'w',encoding='utf8').write(u)
