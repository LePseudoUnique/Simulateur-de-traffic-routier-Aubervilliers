"""Ajoute à la page le bilan (gains et contreparties) et l'origine des voitures. usage : ui63.py ui_avant.html ui_apres.html"""
import sys,re
u=open(sys.argv[1],encoding='utf8').read()
def r(a,b):
    global u
    assert u.count(a)==1,(a[:90],u.count(a)); u=u.replace(a,b)
u=re.sub(r'(<title>Simulateur Aubervilliers, version )\d+','\\g<1>63',u)
r("minZoom:12,maxZoom:18","minZoom:8,maxZoom:18")
r(",['mailles','Quartiers']];",",['mailles','Quartiers'],...(OR?[['orig','Origine des voitures']]:[])];")
r("/* ---------- vues ---------- */","""/* ---------- origine des voitures (v63) ---------- */
const CM=D.sim.communes,OR=CM&&D.sim.origines,OT=OR?OR.communes.map(x=>({...x,...CM[x.c],tot:x.entrant+x.sortant+x.transit_depart+x.transit_arrivee,tr:x.transit_depart+x.transit_arrivee})).sort((a,b)=>b.tot-a.tot):[];
const AUB=[48.9135,2.3845],MOM=OT[0]?.tot||1;
const oHome=()=>{const t=OT.slice(0,14).map(x=>[x.lat,x.lon]);map.fitBounds(L.latLngBounds([...t,AUB]),{paddingTopLeft:[innerWidth>900?280:12,70],paddingBottomRight:[24,innerWidth>640?24:190]})};
function oDraw(){OT.slice(0,14).reverse().forEach(x=>{const w=Math.max(1.2,16*Math.sqrt(x.tot/MOM));L.polyline([[x.lat,x.lon],AUB],{renderer:rData,color:col('--link'),weight:w,opacity:.45,lineCap:'round'}).bindTooltip(oTip(x),{sticky:true}).addTo(dat)});
 OT.slice(0,14).forEach(x=>mark([x.lat,x.lon],relI(x.fiab,18),18,oTip(x)))}
const oTip=x=>`<b>${esc(x.nom)}</b><br>${nf(x.entrant+x.sortant)} voitures par jour depuis ou vers Aubervilliers<br>${nf(x.tr)} qui traversent la ville<br>${REL[x.fiab][1]}`;
const oLeg=()=>`<h2>D'où viennent les voitures</h2><div class="orig">${OT.slice(0,innerWidth>640?8:4).map(x=>`<div>${relI(x.fiab,14)}<span>${esc(x.nom)}</span><i style="width:${Math.max(3,56*x.tot/MOM)}px"></i><b>${nf(x.tot)}</b></div>`).join('')}</div><p>Voitures par jour qui partent de la commune ou y vont, et qui passent par Aubervilliers.</p>`;
const oCard=i=>{const z=OR&&D.sim.origines_rues?.[i];return z?`<h3>D'où viennent ces voitures</h3><div class="orig">${z.top.filter(x=>x[1]>=1).map(([c,p])=>`<div><span>${esc(CM[c].nom)}</span><i style="width:${Math.max(3,1.1*p)}px"></i><b>${nf(p)} %</b></div>`).join('')}</div><p class="meta">Commune de départ, avant tout changement. ${relI('ko',13)} Simple estimation.</p>`:''};
const oPane=()=>{const s=OR.source,g={};OT.forEach(x=>{const k=x.groupe;g[k]=g[k]||[0,0];g[k][0]+=x.entrant+x.sortant;g[k][1]+=x.tr});return`<h2>D'où viennent les voitures</h2><p>Voitures par jour, tous motifs. Environ ${nf(s.traversants_jour)} (± ${nf(s.traversants_et)}) traversent Aubervilliers sans s'y arrêter.</p>`+tb(th('Commune','Entrent dans la ville','En sortent','La traversent, au départ','La traversent, à l\\'arrivée','Part du transit, départ ou arrivée'),OT.slice(0,25).map(x=>tr(`<span style="display:inline-flex;gap:7px">${relI(x.fiab)}<span>${esc(x.nom)}</span></span>`,nf(x.entrant),nf(x.sortant),nf(x.transit_depart),nf(x.transit_arrivee),nf(x.part_transit,1)+' % ± '+nf(x.part_transit_et,1))))+'<h2>Par territoire</h2>'+tb(th('Territoire','Depuis ou vers la ville','Traversent la ville'),Object.entries(g).sort((a,b)=>b[1][0]+b[1][1]-a[1][0]-a[1][1]).map(([k,v])=>tr(esc(k),nf(v[0]),nf(v[1]))))+`<p>Un trajet qui traverse la ville est compté à sa commune de départ et à sa commune d'arrivée. Sources : ${esc(s.texte)}. Données ${esc(s.annee)}, ${nf(s.tirages)} tirages.</p>`};

/* ---------- bilan : les mêmes indicateurs pour tous les aménagements (v63) ---------- */
const IN=D.ind,CAS={1:'Sens uniques',2:'Filtres',3:'Filtres + 20 km/h',r:'République seul'};
const IK=[['loc','Voitures dans les petites rues',-1,'km parcourus'],['coll','Voitures dans les rues collectrices',-1,'km parcourus'],['axe','Voitures sur les grands axes',-1,'km parcourus'],['q','Transit dans les rues de quartier',-1,'km parcourus'],['vcom','Voitures dans la ville',-1,''],['int','Durée des trajets en voiture dans la ville',-1,''],['bus','Durée du bus, des Quatre-Chemins à la Mairie',-1,'repose sur des hypothèses'],['hd','Habitants : trafic autour de chez eux',1,'hm','hp',' %'],['ed','Écoles et crèches : trafic autour',1,'em','ep','']];
const cas=()=>!IN||S.rules.length||S.l15||S.wm!=='symetrique'||(NV&&S.niv!==NV.actif)||!['peak','offpeak'].includes(S.prd)||(S.rep&&S.sc)?null:S.rep?'r':S.sc||null;
const sens=(x,g)=>x[2]<.8||Math.abs(x[0])<1||Math.abs(x[0])<x[1]?0:Math.sign(x[0])*g;
const pv=(x,k)=>k.length>4?'':pct(x[0])+' ± '+nf(x[1],x[1]<10?1:0);
const pair=(o,k)=>`${nf(o[k[3]][0])}${k[5]} avec moins de trafic, ${nf(o[k[4]][0])}${k[5]} avec plus`;
function bilan(){const c=cas();if(!c)return changed()&&IN?'<h2>Gains et contreparties</h2><p>Ce bilan existe pour chaque aménagement seul et pour le projet République seul, à l\\'heure de pointe moyenne ou en heure creuse.</p>':'';
 const o=IN[S.prd==='offpeak'?'off':'pk'][c],G={1:[],'-1':[],0:[]};IK.forEach(k=>G[sens(o[k[0]],k[2])].push(k));
 const li=k=>`<li><b>${k.length>4?pair(o,k):pv(o[k[0]],k)}</b><span>${k[1]}${k.length<5&&k[3]?` (${k[3]})`:''}${k[0]==='ed'?`, sur ${IN.ecoles}`:''}</span></li>`,b=(t,l,cl)=>`<section class="${cl}"><h3>${t}</h3>${l.length?`<ul>${l.map(li).join('')}</ul>`:'<p>Rien de net.</p>'}</section>`;
 return`<h2>Gains et contreparties</h2><p>${relI('ko',14)} Simples estimations du modèle, moyenne de ${IN.n} tirages. Un effet est dit net si au moins 8 tirages sur 10 vont dans le même sens et si l\\'effet dépasse sa marge (±).</p><div class="bil">${b('Ce qui s\\'améliore',G[1],'dn')}${b('Ce qui se dégrade',G[-1],'up')}</div>${G[0].length?`<details class="src"><summary>Pas d'effet net (${G[0].length})</summary><ul class="bn">${G[0].map(li).join('')}</ul></details>`:''}
 <h3>Repères sur la sécurité</h3><p>${relI('ok',14)} De ${IN.ans[0]} à ${IN.ans[1]}, ${nf(IN.victimes20)} des ${nf(IN.victimes)} victimes d'accidents l'ont été dans les rues prévues à 20 km/h.</p><p>${relI('mid',14)} À Londres, les quartiers à trafic limité ont eu 35 % de blessés en moins, sans hausse nette sur les rues voisines (<a href="https://researchonline.lshtm.ac.uk/id/eprint/4676732" target="_blank" rel="noopener">étude 2012-2024</a>). Ce résultat ne se transpose pas directement à Aubervilliers.</p>`}
const bilCmp=()=>{if(!IN)return'';const o=IN[S.prd==='offpeak'?'off':'pk'],K=Object.keys(CAS);return'<h2>Tous les indicateurs, côte à côte</h2><p>Moyenne de '+IN.n+' tirages ± écart type. Habitants : trafic en baisse ou en hausse d\\'au moins 10 % autour de chez eux. Écoles : au moins 20 %.</p>'+tb(th('Indicateur',...K.map(k=>CAS[k])),IK.map(k=>tr(k[1],...K.map(c=>{const x=o[c],s=sens(x[k[0]],k[2]);return`<span class="${s>0?'dn':s<0?'up':'tag'}">${k.length>4?nf(x[k[3]][0])+k[5]+' moins<br>'+nf(x[k[4]][0])+k[5]+' plus':pv(x[k[0]],k)}</span>`}))))};

/* ---------- vues ---------- */""")
r("S.lens=b.dataset.l;const x=","const old=S.lens;S.lens=b.dataset.l;if(S.lens==='orig')oHome();else if(old==='orig')home();const x=")
r(" if(l==='enjeu')h="," if(l==='orig')h=oLeg();\n if(l==='enjeu')h=")
r(" ${S.lens==='com'?comCard(i):''}"," ${S.lens==='com'?comCard(i):''}${oCard(i)}")
r("['cnt','Comptages'],","...(OR?[['ori','Origine']]:[]),['cnt','Comptages'],")
r("  h=(changed()?'<h2>Les trois objectifs</h2>'","  h=bilan()+(changed()?'<h2>Les trois objectifs</h2>'")
r(" if(tab==='cnt')h="," if(tab==='ori')h=oPane();\n if(tab==='cnt')h=")
m=re.search(r" if\(l==='fiab'\|\|l==='portes'\)\{",u); assert m; u=u[:m.start()]+" if(l==='orig')oDraw();\n"+u[m.start():]
r("  const tq=D.plan.transit?.[p];","  h+=bilCmp();const tq=D.plan.transit?.[p];")
r("function labels(){labs.clearLayers();","function labels(){labs.clearLayers();const oz=S.lens==='orig';")
r(" CITY.forEach(c=>put(c[1],c[2],c[0],'city'));const bd"," if(oz){OT.slice(0,14).forEach(x=>{const p=map.latLngToContainerPoint([x.lat,x.lon]),q=map.containerPointToLatLng([p.x,p.y+17]);put(q.lat,q.lng,x.nom.replace(' Arrondissement',''),'')});put(...AUB,'Aubervilliers','city');return}\n CITY.forEach(c=>put(c[1],c[2],c[0],'city'));const bd")
r("focus({preventScroll:true});draw()};","focus({preventScroll:true});draw();if(old==='orig'||S.lens==='orig')labels()};")
i=u.index('</style>'); u=u[:i]+""".orig>div{display:flex;align-items:center;gap:7px;font-size:14.5px;padding:2px 0}.orig span{flex:1;min-width:0}.orig i{height:8px;background:var(--link);border-radius:2px;flex:none}.orig b{min-width:44px;text-align:right}
.bil{display:grid;grid-template-columns:1fr 1fr;gap:12px 24px}.bil h3{margin:6px 0}.bil ul,.bn{list-style:none;margin:0;padding:0}.bil li,.bn li{padding:7px 0;border-top:1px solid var(--st);line-height:1.3}.bil li b,.bn li b{display:block}.bil .dn li b{color:var(--less)}.bil .up li b{color:var(--more)}@media(max-width:640px){.bil{grid-template-columns:1fr}}
"""+u[i:]
open(sys.argv[2],'w',encoding='utf8').write(u)
