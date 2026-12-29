# v73 : trois situations de départ (calcul/etat_des_rues.csv), attente et bus mis en avant. Exécuté par ui73.py.
r('const PRD={hpm',"""/* situations de la ville : la liste des rues vient de D.etats, les changements de brins de D.sim.situations */
const SITS={aujourdhui:['avec les travaux','La ville aujourd\\'hui, avec les travaux','La traversée de l\\'avenue de la République est fermée pour le chantier de la ligne 15. Aucun comptage n\\'a été fait depuis : c\\'est une prévision.','Aujourd\\'hui'],
 rouverte:['avec la traversée rouverte','Traversée rouverte, dans les deux sens','La ville comme avant le chantier, seule situation comparée aux comptages. Le Département prévoit plutôt un sens unique vers les Quatre-Chemins en 2027 : c\\'est « ajouter un projet ».','Traversée rouverte'],
 definitive:['avec la traversée fermée pour toujours','Fermeture définitive de la traversée','Hypothèse à tester, pas un projet annoncé. Les sens de circulation d\\'avant le chantier sont rétablis. Tout est comparé à la traversée rouverte.','Traversée rouverte']};
const RF=()=>SITS[S.sit][3],DEF=()=>S.sit==='definitive';
const PRD={hpm""")
r("const S={niv:","const S={sit:'aujourdhui',niv:")
r("'La ville aujourd\\'hui','La ville avant le chantier de la ligne 15, comme au moment des comptages.'","'Aucun aménagement','Les rues restent comme dans la situation choisie.'")
r("COURT=['Aujourd\\'hui',","COURT=['Fermeture seule',")
r("const changed=()=>S.sc>0||","const changed=()=>DEF()||S.sc>0||")
# --- calcul : un moteur par situation et par plan de filtres, trois gardés en mémoire
a=s.index("let E=null,E1=null,E2=null,I0=null;");b=s.index(" const rl=m.rules.map",a)
s=s[:a]+"""let E=null,I0=null;const EN=new Map();
const moteur=(sit,eq)=>{const k=sit+(eq?1:0);let e=EN.get(k);if(e)EN.delete(k);else{e=createTrafficEngine(ETAT.sim(I0.init,I0.init.situations[sit],eq?I0.rendus:null),I0.n);e.ax=[];for(let i=0;i<I0.n;i++)e.ax.push(e.getSegmentAxisInfo(i));e.sit=sit}EN.set(k,e);if(EN.size>3)EN.delete(EN.keys().next().value);return e};
self.onmessage=ev=>{const m=ev.data;try{
 if(m.init){I0=m;self.postMessage({ax:moteur(m.sit,false).ax});return}
 E=moteur(m.sit,m.eq);
"""+s[b:]
r("self.postMessage({id:m.id,b,ctl})}catch","self.postMessage({id:m.id,b,ctl,axs:E.ax})}catch")
r(" B=m.b;CTL=m.ctl;"," B=m.b;CTL=m.ctl;AX=m.axs;")
r("wk.postMessage({init:D.sim,n:C.length,rendus:D.plan.rendus});","wk.postMessage({init:D.sim,n:C.length,rendus:D.plan.rendus,sit:S.sit});")
r("wk.postMessage({id:++job,sc:S.sc,","wk.postMessage({id:++job,sit:S.sit,sc:S.sc,")
r("if(m.k==='init'){S0=m.sim;","if(m.k==='init'){S0=ETAT.sim(m.sim,m.sim.situations[m.sit]);")
r("({k:'init',sim,n:C.length,app:a,test:t})","({k:'init',sim,sit:S.sit,n:C.length,app:a,test:t})")
r(".sort(),S.rep,S.l15]);",".sort(),S.rep,S.l15,S.sit]);")
# --- résultats sur plusieurs tirages, propres à chaque situation
r("const K=D.commerces,KT=D.tirages,KI={};","const K=D.commerces;let KT=D.sit.sit[S.sit].tir;const KI={};")
r("x[cs_()][KI[i]]","x[cs_()||6][KI[i]]")
r("const IN=D.ind,CAS=","let IN=D.sit.sit[S.sit].ind;const CAS=")
r("const NV=D.sim.niveaux_velo||null;","const NV=D.sim.niveaux_velo||null;if(NV)NV.multiseed=D.sit.sit.aujourdhui.ms;\nfunction situation(k){S.sit=k;const x=D.sit.sit[k];NV.multiseed=x.ms;IN=x.ind;KT=x.tir;if(k!=='rouverte'&&S.rep){S.rep=false;toast('Projet République retiré : il suppose la traversée rouverte.',false)}}\n/* le projet République n'a de sens que si la traversée rouvre */\nfunction projet(){S.rep=!S.rep;if(S.rep&&S.sit!=='rouverte'){situation('rouverte');return true}return false}")
r("cs_()||null;","cs_()||(DEF()?'0':null);");r("CAS={1:'Sens uniques'","CAS={0:'Fermeture seule',1:'Sens uniques'")
a=s.index("function multi(niv=S.niv){");b=s.index("\n",a)
s=s[:a]+"function multi(niv=S.niv){if(!NV||recal()||S.rules.length||S.l15||S.rep&&S.sc||S.wm!==(D.sim.bench_cfg?.wardrop_mode||'symetrique')||!['peak','offpeak'].includes(S.prd))return null;return NV.multiseed[niv][S.prd==='offpeak'?'off':'pk'][S.rep?'r':cs_()]||null}"+s[b:]
r("const nivs=()=>NV&&multi()?","const nivs=()=>NV&&S.sc&&multi()?")
r("return KR=comImpact","return KR=comImpact",1);r("const m=multi()&&S.niv===(NV?NV.actif:S.niv),f=KT","const m=!S.rep&&multi()&&S.niv===(NV?NV.actif:S.niv),f=KT")
r("tq=D.plan.transit?.[p]","tq=D.sit.sit[S.sit].transit?.[p]")
r("tq.local[i-1]","tq.local[i]");r("tq.coll[i-1]","tq.coll[i]")
r("K=['1','2','4','3','5','r'];return","K=[...DEF()?['0']:[],'1','2','4','3','5',...S.sit==='rouverte'?['r']:[]];return")
# --- la phrase et ses menus
r("""aria-haspopup="true">${esc(PRD[S.prd][0])}</button>, <button data-m="sc\"""","""aria-haspopup="true">${esc(PRD[S.prd][0])}</button>, <button data-m="sit" aria-haspopup="true">${esc(SITS[S.sit][0])}</button>, <button data-m="sc\"""")
r(" if(m==='sc')el.innerHTML="," if(m==='sit')el.innerHTML='<p>De quelle ville part-on ?</p>'+Object.keys(SITS).map(k=>opt(S.sit===k,SITS[k][1],SITS[k][2],'sit:'+k)).join('');\n if(m==='sc')el.innerHTML=")
r(" if(k==='l15'||k==='rep'){S[k]=!S[k];upd();"," if(k==='sit'){situation(v);shut();upd()}\n if(k==='l15'||k==='rep'){if(k==='l15')S.l15=!S.l15;else if(projet())toast('Le projet suppose la traversée rouverte : la situation de départ a changé.',false);upd();")
r("'Projet défini, à prendre ou à laisser.","'Suppose la traversée rouverte, mais en sens unique : c\\'est ce que prévoit le Département pour 2027. Le centre piéton vient de l\\'étude Systra, pas du Département.")
r("if(t.dataset.p){S.rep=!S.rep;upd()","if(t.dataset.p){projet();upd()")
r("{const vieux=S.plan?S.plan.sig!==sig():","{const vieux=S.plan?S.plan.sig!==sig():")
# --- « aujourd'hui » devient le nom de la situation à laquelle on compare
s=s.replace('''"Aujourd'hui",'Avec','Écart\'''','''RF(),'Avec','Écart\'''');r("<div><span>Aujourd'hui</span><i","<div><span>${RF()}</span><i")
r("`<br>Aujourd'hui : ${dur(z.t)}`","`<br>${RF()} : ${dur(z.t)}`");r("` Aujourd'hui : ${dur(z.t)}.`","` ${RF()} : ${dur(z.t)}.`")
r("d'écart avec aujourd'hui.","d'écart avec la situation de départ.");r("${nf(k.by0,1)} % aujourd'hui.","${nf(k.by0,1)} % au départ.")
r("La rue est presque vide aujourd\\'hui","La rue était presque vide")
r("dans la situation de départ.</p>'","avec la traversée rouverte : tous les comptages datent d\\'avant le chantier.</p>'")
# --- la carte : rues fermées par le chantier
r("function draw(){dat.clearLayers();mk.clearLayers();const l=S.lens;","""const ETS=()=>D.etats.filter(x=>x.situations.includes(S.sit)),jm=d=>{const p=d.split('-').map(Number);return(p[2]?(p[2]===1?'1er':p[2])+' ':'')+(p[1]?['janvier','février','mars','avril','mai','juin','juillet','août','septembre','octobre','novembre','décembre'][p[1]-1]+' ':'')+p[0]};
const catE=x=>[...new Set(x.b.map(b=>catB(b[0]<0?b[1]:b[0])).filter(i=>i>=0))];
function etatDraw(){if(S.lens==='orig'||S.lens==='hab')return;const vus=[];ETS().filter(x=>x.action==='ferme').forEach(x=>catE(x).forEach(i=>{const c=C[i].coords;line(c,{color:col('--paper'),weight:7},dat);line(c,{color:'#c3161c',weight:4,dashArray:'2 7',lineCap:'butt'},dat);
 const n=c.length>>1,m=c.length>2?c[n]:[(c[0][0]+c[1][0])/2,(c[0][1]+c[1][1])/2],q=map.latLngToContainerPoint(m);if(vus.some(o=>Math.hypot(o.x-q.x,o.y-q.y)<26))return;vus.push(q);mark(m,sign('ferme',22),22,`<b>${esc(x.rue)}</b><br>${DEF()?'Fermée aux voitures, hypothèse testée':'Fermée aux voitures depuis '+jm(x.du)+'<br>Chantier de la ligne 15, fin annoncée : '+jm(x.au)}`)}))}
/* ce que la fiche dit d'une rue touchée par le chantier */
const etatCard=i=>{const x=D.etats.find(x=>x.action!=='ajoute'&&catE(x).includes(i));if(!x)return'';const la=x.situations.includes(S.sit),src=` <a href="${esc(x.source)}" target="_blank" rel="noopener" style="color:var(--link)">Source</a>`;
 return`<div class="warn">${x.action==='ferme'?(!la?'Fermée aux voitures aujourd\\'hui, supposée rouverte dans cette situation.':DEF()?'Fermée aux voitures : hypothèse d\\'une fermeture définitive.':`Fermée aux voitures depuis ${jm(x.du)}, pour le chantier de la ligne 15. Fin annoncée : ${jm(x.au)}.`):la?'Sens d\\'avant le chantier.':`Sens inversé pendant le chantier, depuis ${jm(x.du)}.`}${src}</div>`};
function draw(){dat.clearLayers();mk.clearLayers();const l=S.lens;""")
r("signs(l!=='fond');\n pick();legend()}","signs(l!=='fond');\n etatDraw();pick();legend()}")
r("</p>\n ${changed()?(x=>`<div class=\"now\">","</p>${etatCard(i)}\n ${changed()?(x=>`<div class=\"now\">")
r(" const ov=[];if(on('amen')"," const ov=[];if(l!=='orig'&&l!=='hab'&&ETS().some(x=>x.action==='ferme'))ov.push(`<div class=\"k\"><svg width=\"34\" height=\"12\"><path d=\"M2 6h30\" stroke=\"#c3161c\" stroke-width=\"4\" stroke-dasharray=\"2 7\"/></svg> ${DEF()?'Fermeture testée':'Fermée pour travaux'}</div>`);if(on('amen')")
# --- la réponse
r("$('say').textContent=!on?'La situation de départ, avant tout changement.':","const seul=DEF()&&!S.sc&&!S.rules.length&&!S.l15,qq=m?m.q_m:k.dQ,net_=m?Math.abs(m.q_m)>m.q_sd:Math.abs(k.dQ)>=3;\n $('say').textContent=!on?(S.sit==='aujourdhui'?'La ville aujourd\\'hui, pendant les travaux. Aucun aménagement.':'La ville avec la traversée rouverte. Aucun aménagement.'):seul?(net_?(qq>0?'Sans la traversée, le transit augmente dans les rues de quartier.':'Sans la traversée, le transit recule dans les rues de quartier.'):'Sans la traversée, le transit change peu dans les rues de quartier.'):")
r("if(on&&(m?m.int_m:k.dT[3])>50)","if(on&&!seul&&(m?m.int_m:k.dT[3])>50)")
r("const M=(v,l,sub,ver)=>","const M=(v,l,sub,ver=null)=>");r("${ver?`<span class=\"v\">","${ver&&!seul?`<span class=\"v\">")
r("en auraient moins.</span>`);","en auraient moins.${Math.abs(ho.bus[0])<1||Math.abs(ho.bus[0])<ho.bus[1]?' La durée des bus change peu.':` Les bus mettraient environ <b>${nf(Math.abs(ho.bus[0]),1)} %</b> de temps en ${ho.bus[0]>0?'plus':'moins'}.`}</span>`);")
a=s.index("+M(big(m?.int_m,k.dT[3]),'durée des trajets dans la ville'");b=s.index("+mc+side()",a)
s=s[:a]+"""+M(big(m?.att_m,pd(k.r)>0?100*(pd(k.e)/pd(k.r)-1):0),'temps perdu aux feux et dans les bouchons',`${min(pd(k.e))} par trajet dans la ville, au lieu de ${min(pd(k.r))}. Trajet complet : ${big(m?.int_m,k.dT[3])}${m?' ± '+nf(m.int_sd,1):''}.`+(!m&&vhb==='NON'&&k.dT[3]<=NS.bilan_max_interne_pen_pct?' Les autres trajets locaux dépassent la limite.':''),vhb)"""+s[b:]
r("'pour un trajet dans la ville','Durée moyenne en voiture, dont '+min(pd(k.r))+' perdues dans les bouchons')","'pour un trajet dans la ville','Durée moyenne en voiture, dont '+min(pd(k.r))+' perdues aux feux et dans les bouchons')")
r("s&&m&&S.prd!=='offpeak'","s&&m&&S.sit==='aujourdhui'&&S.prd!=='offpeak'")
r("['bus','Durée du bus, des Quatre-Chemins à la Mairie',-1,'repose sur des hypothèses']","['att','Temps perdu aux feux et dans les bouchons',-1,'par trajet dans la ville'],['bus','Durée des bus dans la ville',-1,'toutes les lignes de jour']")
r("['Bus des Quatre-Chemins à la Mairie',sec(r.busRep4cMairieS),sec(e.busRep4cMairieS),pct(r.busRep4cMairieS?100*(e.busRep4cMairieS/r.busRep4cMairieS-1):0)],","")
r("<h2>Deux axes suivis de près</h2>'","<h2>Les bus</h2><p>Durée de toutes les lignes de jour dans la ville : '+pct(100*(busT(e)/busT(r)-1))+'. Aucune rue de bus ne change de sens dans le plan de sens uniques. Avec les filtres, les bus passent.</p><h2>Deux axes suivis de près</h2>'")
r("function calc(b){","const busT=z=>D.sim.plan.bl.reduce((t,n,e)=>t+(n?n*(z.tt[e]<1e4?z.tt[e]:E0[e][4]/(E0[e][5]/3.6)+E0[e][7]):0),0);\nfunction calc(b){")
r("h+=quatre(p)+bilCmp()","h+=bilCmp()");a=s.index("/* v68 : les quatre plans étudiés");b=s.index("const bilCmp=",a);s=s[:a]+s[b:]
r("la barre l'écart type autour. Sans ligne 15","la barre l'écart type autour. Situation : ${SITS[S.sit][1].toLowerCase()}. Sans ligne 15")
r("const q=D.sim.sensitivity;if(q&&p==='pk')","const q=D.sim.sensitivity;if(q&&p==='pk'&&S.sit==='aujourdhui')")
# --- la fiche : ce que laisse passer le feu
r("const bouCard=i=>{","""const feuCard=i=>{const e=B.ev.segSens[i];if(e<0||!E0[e][22])return'';const g=E0[e],q=B.ev.usageEdges[e]*B.ev.scaleMult,w=Math.max(0,B.ev.segTemps[i]-g[4]/(g[5]/3.6)-g[4]*g[21]),n=Math.round(w/NS.feu_cycle_s);return`<p style="margin:6px 0 0;font-size:15px">Au bout, le feu laisse passer environ <b>${nf(Math.round(g[22]/10)*10)} voitures par heure</b>, soit ${nf(Math.round(g[23]*NS.feu_cycle_s))} s de vert toutes les ${nf(NS.feu_cycle_s)} s. ${nf(Math.round(q/10)*10)} s'y présentent.${n>=2?` On attend environ ${n} feux.`:''}</p>`};
const bouCard=i=>{""")
r("le retard est une moyenne.'}</p>`};","le retard est une moyenne.'}</p>${feuCard(i)}`};")

# --- filtres posés sur un itinéraire de substitution du Département
r("' et secours passent'+(x.voisin","' et secours passent'+(x.subst?'<br>Attention : itinéraire de substitution prévu par le Département':'')+(x.voisin")
r(" verd=[vq,vt,vhb];"," const SU=new Set(D.subst||[]),sub=S.sc>=2?[...new Set(duPlan(D.plan.filtres).filter(x=>x.subst).map(x=>x.rue))]:S.sc===1?[...new Set((recal()?S.plan.brins:PUB).filter(e=>e>=0).map(nomB).filter(n=>SU.has(n)))]:[];verd=[vq,vt,vhb];")
r("+pd(k.r)",'+pd(k.r)',0) if False else None
r(" const n5=D.sim.multiseed"," if(sub.length)$('say').insertAdjacentHTML('beforeend',`<span class=\"hab\">Ce plan ${S.sc===1?'change le sens de':'coupe'} ${plur(sub.length,'rue prévue','rues prévues')} par le Département comme itinéraire de substitution de l'avenue de la République : ${esc(sub.join(', '))}.</span>`);\n const n5=D.sim.multiseed")

# --- textes des plans de filtres : ordre refait en v73
r("Le transit baisse moins, mais les trajets des habitants ne s'allongent pas. 2 rues passent à double sens.","Le transit baisse moins, et les trajets des habitants s'allongent moins. ${nDE} ${nDE>1?'rues passent':'rue passe'} à double sens.")
r("Le plan qui apaise le plus à l'heure de pointe parmi ceux étudiés : ${QE[1]} quartiers sur ${QE[2]}.","Le grand plan : ${QE[1]} quartiers sur ${QE[2]}. Au-delà, les feux des avenues saturent.")
# --- solidité : le résultat avec chaque hypothèse
r("esc(q.by_sc[i].tag.toLowerCase()))))}","esc(q.by_sc[i].tag.toLowerCase()))))+(q.jeux?'<p>Transit dans les rues de quartier, puis durée des trajets en ville, avec chaque hypothèse.</p>'+tb(th('Hypothèse',COURT[1],COURT[4],COURT[2]),q.jeux.map(j=>tr(esc(j.nom),...[1,4,2].map(c=>pct(j.r[c].q[0])+' ± '+nf(j.r[c].q[1],0)+', durée '+pct(j.r[c].int[0])))))+'<p>± : écart type entre 5 tirages de trajets.</p>':'')}")

# --- une baisse nette mais pas sûrement au-delà de l'objectif se dit comme telle
r("""\"L'effet sur les rues de quartier n'est pas net\"})[vq]""","""m&&net_&&qq<0?`Le transit recule dans les rues de quartier, sans être sûr d'atteindre l'objectif de ${nf(-NS_Q())} %`:\"L'effet sur les rues de quartier n'est pas net\"})[vq]""")
r("const SITS={","const NS_Q=()=>-D.sim.params.bilan_min_quartiers_drop_pct;\nconst SITS={")
r("tr('Petites rues',...ORD.map(i=>tq.local[i]).map(x=>pct(x[0])+' ± '+nf(x[1])))","tr('Petites rues',...ORD.map(i=>tq.local[i]).map(tqv))");r("tr('Rues collectrices',...ORD.map(i=>tq.coll[i]).map(x=>pct(x[0])+' ± '+nf(x[1])))","tr('Rues collectrices',...ORD.map(i=>tq.coll[i]).map(tqv))")
r("const bilCmp=","const tqv=x=>x[1]>50?'trop variable':pct(x[0])+' ± '+nf(x[1]);\nconst bilCmp=")
r(".replace(/\\|.*/,'.');",".replace(/\\|.*/,'.').replace(', ni celui',vq==='INSIG.'&&m&&net_&&qq<0?\". L'effet n'est pas net pour les habitants. |\":', ni celui').replace(/ \\|.*/,'');",1)
