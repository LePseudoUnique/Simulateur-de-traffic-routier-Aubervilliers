"""Trace : passage de la page v73 à la v74. sources/ui.html est maintenant la source directe, à modifier à la main."""
import re,sys
p=sys.argv[1];s=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]);s=s.replace(a,b)
r('version 73</title>','version 74</title>')
# --- morceaux dans leurs propres fichiers
a=s.index('/* ---------- calques (v70) ----------');b=s.index('const sw=(c,h,n)=>');open('calques.js','w',encoding='utf8').write(s[a:b]);s=s[:a]+'/*CALQUES*/\n'+s[b:]
a=s.index('/* Actualiser (v70)');b=s.index('function planPane()');open('actualiser.js','w',encoding='utf8').write(s[a:b]);s=s[:a]+'/*ACTUALISER*/\n'+s[b:]
r('/* ---------- départ ---------- */','/*ANIMATION*/\n/*RIDEAU*/\n/*PRESENTATION*/\n/* ---------- départ ---------- */')
r('/* ---------- état ---------- */','/*RUES*/\n/* ---------- état ---------- */')
# --- structure
r('<button id="b_meth">Données et méthode</button>','<span class="tb"><button id="b_pres">Présentation</button><button id="b_meth">Données et méthode</button></span>')
r(' <section id="leg"',''' <div id="anote" hidden></div>
 <div id="rid" role="slider" tabindex="0" aria-label="Rideau avant / après" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" hidden><span id="rav"></span><i aria-hidden="true"></i><span id="rap"></span></div>
 <section id="leg"''')
r('<dialog id="dlg"','''<section id="pres" aria-label="Présentation" hidden><div id="ptx" aria-live="polite"></div><div id="pcm"><div id="pbar"></div><button id="pprev">Précédent</button><button id="ppl">Pause</button><button id="pnext" class="btn">Suivant</button><button id="pquit">Quitter</button></div><p class="pn">Estimations du modèle, moyenne de 5 tirages, à l'heure de pointe. Voitures animées : illustration, pas du temps réel.</p></section>
<dialog id="dlg"''')
r('.orig>div{',''' .tb{display:flex;gap:18px;flex:none}#ask .rue,.lk{color:var(--link);text-decoration:underline;text-underline-offset:3px;font:inherit}
#anote{position:absolute;top:66px;left:12px;z-index:890;background:var(--paper);color:var(--mute);border-radius:6px;padding:4px 9px 2px;font-size:14px;box-shadow:0 1px 5px #0003;pointer-events:none}
#rid{position:absolute;top:0;bottom:0;width:44px;margin-left:-22px;z-index:700;cursor:ew-resize;touch-action:none;outline-offset:-4px}#rid::before{content:"";position:absolute;left:20px;top:0;bottom:0;width:4px;background:var(--ink);box-shadow:0 0 0 1.5px var(--paper)}
#rid i{position:absolute;left:0;top:50%;width:44px;height:44px;margin-top:-22px;border-radius:50%;background:var(--ink);box-shadow:0 0 0 2px var(--paper)}#rid i::before,#rid i::after{content:"";position:absolute;top:17px;width:9px;height:9px;border:solid var(--paper);border-width:0 0 3px 3px;transform:rotate(45deg);left:10px}#rid i::after{left:auto;right:10px;transform:rotate(225deg)}
#rid span{position:absolute;top:104px;white-space:nowrap;background:var(--ink);color:var(--paper);font-weight:700;font-size:15px;border-radius:6px;padding:6px 11px 4px;pointer-events:none}#rav{right:34px}#rap{left:34px}
#pres{background:var(--paper);border-top:1px solid var(--line);padding:16px 24px 14px;position:relative;z-index:1000}#ptx{max-width:1080px;min-height:104px}#ptx h2{font-size:clamp(22px,2vw,34px);line-height:1.15;margin:0 0 6px}#ptx p{font-size:clamp(17px,1.35vw,24px);line-height:1.4;margin:0;text-wrap:pretty}
#pcm{display:flex;align-items:center;gap:16px;margin-top:10px}#pcm>button{padding:8px 4px 6px;font-weight:700}#pcm>button:not(.btn){text-decoration:underline;text-underline-offset:3px}#pcm>button[disabled]{opacity:.4}#pcm .btn{padding:9px 14px 7px}#pbar{flex:1;display:flex;gap:6px}#pbar button{flex:1;padding:12px 0}#pbar button::before{content:none}#pbar button{position:relative;height:30px}#pbar button::after{content:"";position:absolute;inset:12px 0;background:var(--line);border-radius:3px}#pbar i{position:absolute;left:0;top:12px;height:6px;background:var(--link);border-radius:3px;z-index:1}
.pn{color:var(--mute);font-size:14px;margin:8px 0 0}body.pres #ask,body.pres footer,body.pres #lens,body.pres .tb,body.pres #al{display:none}body.pres #anote{top:12px}body.pres #rid span{top:52px}
@media(max-width:640px){.tb{gap:12px;flex-direction:column;align-items:flex-end;gap:0}#pres{padding:12px 16px}#pcm{flex-wrap:wrap;gap:4px 14px}#pbar{flex:1 0 100%}#pquit{margin-inline-start:auto}#ptx{min-height:150px}.pn{font-size:13px}#anote{font-size:13px}#rid span{font-size:14px;max-width:42vw;overflow:hidden;text-overflow:ellipsis}body.pres #leg{display:none}}
.orig>div{''')
# --- situations et variantes
r(" definitive:['avec la traversée fermée"," chantier:['depuis le chantier','La ville aujourd\\'hui, comparée à l\\'avant-chantier','Sert à la présentation.','Avant le chantier',1],\n definitive:['avec la traversée fermée")
r("const RF=()=>SITS[S.sit][3],DEF=()=>S.sit==='definitive';","const RF=()=>SITS[S.sit][3],DEF=()=>S.sit==='definitive',SEUL=()=>DEF()||S.sit==='chantier'; /* SEUL : la situation est elle-même comparée à une autre */\n/* variantes du plan de sens uniques : calcul/variantes_sens_uniques.json */\nconst VL=D.variantes.liste,VA=()=>VL.find(v=>v.id===S.va)||VL[0],PB=()=>VA().brins||PUB,cid=()=>S.sc===1?VA().id:String(cs_());")
r("const COURT=['Fermeture seule','Sens uniques',","const COURT=['Fermeture seule',VL[0].court,")
r("ORD=[1,2,4,3,5];","ORD=[1,2,4,3,5],NOMC={...COURT,...Object.fromEntries(VL.map(v=>[v.id,v.court])),r:'République seul'},ORDV=[...VL.map(v=>v.id),'2','4','3','5'];")
r("const S={sit:'aujourdhui',","const S={va:D.variantes.defaut,rid:false,sit:'aujourdhui',")
r("sur:{amen:true},rules:[]","sur:{amen:true,anim:!matchMedia('(prefers-reduced-motion:reduce)').matches},rules:[]")
r("const changed=()=>DEF()||","const changed=()=>SEUL()||")
r("S.sc===1?(recal()?","S.sc===1?(recal()?",0) if False else None
r("(recal()?S.plan.brins:PUB)","(recal()?S.plan.brins:PB())",2)
r("ecart(b){const p=parRue(PUB)","ecart(b){const p=parRue(PB())")
# --- le moteur
r("pk=m.plan?m.plan.join():'';if(pk!==(E.pk||'')){E.poserPlan(1,m.plan||null);E.pk=pk}","pk=(m.plan?m.plan.join():'')+(m.bans?.length?'|'+m.bans.join():'');if(pk!==(E.pk||'')){E.poserPlan(1,m.plan||null,m.bans);E.pk=pk}")
r("m.niv||undefined);let ctl=null;","m.niv||undefined);if(m.pre)return;let ctl=null;")
a=s.index(" wk.postMessage({id:++job,sit:S.sit");b=s.index("\n",a)
s=s[:a]+" wk.postMessage({id:++job,...demande(S)})}\nconst demande=S=>({sit:S.sit,sc:S.sc,eq:S.eq&&S.sc>=2,prd:S.prd,l15:S.l15,rep:S.rep,par:S.rep,wm:S.wm,niv:S.niv,rules:rmap(S.rules),plan:S.sc===1&&S.plan?S.plan.brins:S.sc===1?VA().brins:null,bans:S.sc===1?VA().interdits:null});"+s[b:]
r("const rmap=()=>S.rules.map(","const rmap=(l=S.rules)=>l.map(")
r(" B=m.b;CTL=m.ctl;AX=m.axs;window.__bundle=B;draw();"," B=m.b;CTL=m.ctl;AX=m.axs;window.__bundle=B;animPoser(true);draw();")
r("if(S.sel!=null)card();if($('dlg').open)pane()};\nwk.onerror","if(S.sel!=null)card();if($('dlg').open)pane();presPret()};\nwk.onerror")
r("if(m.err){$('say').textContent='Le calcul a échoué : '+m.err;return}","if(m.err){$('say').textContent='Le calcul a échoué : '+m.err;if(PR)presFin(false);return}")
# --- phrase et menus
r("esc(SCN[cs_()][0]+","esc((S.sc===1?VA().phrase:SCN[cs_()][0])+")
r("Object.keys(SITS).map(k=>opt(","Object.keys(SITS).filter(k=>!SITS[k][4]).map(k=>opt(")
r("[0,1,2,4,3,5].map(i=>opt(cs_()===i,SCN[i][1],SCN[i][2],'sc:'+i)).join('')","[0,1,2,4,3,5].map(i=>i===1?VL.map(v=>opt(S.sc===1&&VA().id===v.id,'Sens uniques, '+v.nom,v.desc,'va:'+v.id)).join('')+`<p>Sens uniques : aucune adresse ni aucun parking connu n'est coupé. Pas de rue de bus. Les vélos gardent le double sens.</p>`:opt(cs_()===i,SCN[i][1],SCN[i][2],'sc:'+i)).join('')")
r(" if(k==='sc'){S.eq="," if(k==='va'){if(S.va!==v){S.plan=null;if(RC){RC.fin();RC=null}}S.va=v;S.eq=false;S.sc=1;shut();upd()}\n if(k==='sc'){S.eq=")
r("if(changed()&&!was&&S.lens==='trafic')S.lens='delta';was=changed();if(!changed()&&S.lens==='delta')S.lens='trafic';","if(!changed())S.rid=false;if(changed()&&!was&&S.lens==='trafic'&&!S.rid)S.lens='delta';was=changed();if(!changed()&&S.lens==='delta')S.lens='trafic';")
r("if(S.lens==='fond'||S.lens==='trafic')S.lens='delta';upd()","if(!S.rid&&(S.lens==='fond'||S.lens==='trafic'))S.lens='delta';upd()")
# --- résultats par cas
r("a:i=>x[cs_()||6][KI[i]]","a:i=>x[KT.cols.indexOf(cid())][KI[i]]")
r("CAS={0:'Fermeture seule',1:'Sens uniques',2:COURT[2],4:COURT[4],3:COURT[3],5:COURT[5],r:'République seul'};","CAS=NOMC;")
r("S.rep?'r':cs_()||(DEF()?'0':null);","S.rep?'r':S.sc?cid():SEUL()?'0':null;")
r("[S.rep?'r':cs_()]||null}","[S.rep?'r':cid()]||null}")
r("by_sc?.[cs_()]","by_sc?.[cid()]")
r("K=[...DEF()?['0']:[],'1','2','4','3','5',...","K=[...SEUL()?['0']:[],...S.sit==='chantier'?[]:ORDV,...")
r("const a=ORD.map(i=>m[i]),lo=","const a=ORDV.map(i=>m[i]),lo=");r("`<b>${COURT[ORD[i]]}</b><div class=\"t\"","`<b>${NOMC[ORDV[i]]}</b><div class=\"t\"")
r("th('Transit, moyenne de 5 tirages',...ORD.map(i=>COURT[i])),[tr('Petites rues',...ORD.map(i=>tq.local[i]).map(tqv)),tr('Rues collectrices',...ORD.map(i=>tq.coll[i]).map(tqv))]","th('Transit, moyenne de 5 tirages',...ORDV.map(i=>NOMC[i])),[tr('Petites rues',...ORDV.map(i=>tq.local[i]).map(tqv)),tr('Rues collectrices',...ORDV.map(i=>tq.coll[i]).map(tqv))]")
r("const seul=DEF()&&!S.sc","const seul=SEUL()&&!S.sc") if s.count("const seul=DEF()&&!S.sc") else r("const seul=DEF()&&","const seul=SEUL()&&")
r("const ETS=()=>D.etats.filter(x=>x.situations.includes(S.sit))","const SITE=()=>S.sit==='chantier'?'aujourdhui':S.sit,ETS=()=>D.etats.filter(x=>x.situations.includes(SITE()))")
r("la=x.situations.includes(S.sit)","la=x.situations.includes(SITE())")
# --- rues qui se chargent le plus
r("function answer(){alertes();","""/* rue par rue : 5 tirages si le cas est publié, sinon le calcul affiché */
const LR=RUES.liste(C,E0,D.sim.nodes);
function rues(){const c=cas(),x=c&&D.sit.sit[S.sit].rues?.[S.prd==='offpeak'?'off':'pk']?.[c];return x?{...x,n:D.sit.n}:{...RUES.bilan(LR,[{r:RUES.moyennes(LR,i=>flow(i,1)),a:RUES.moyennes(LR,i=>flow(i))}]),n:1}}
const rueTxt=()=>{const x=rues(),a=x.plus.slice(0,3);return`<span class="hab">${a.length?`${a.length>1?'Rues qui se chargent le plus':'Rue qui se charge le plus'} : ${a.map(v=>`<button class="lk" data-rue="${v[4]}">${esc(v[0])}</button> (de ${nf(v[1])} à ${nf(v[2])} voitures par heure)`).join(', ')}.${x.n>1?'':' Calculé sur un seul tirage.'}`:'Aucune rue ne se charge nettement.'}</span>`};
function ruesPane(){const x=rues(),t=(h,a)=>`<h2>${h}</h2>`+(a.length?tb(th('Rue',RF(),'Avec','Écart'),a.map(v=>tr(esc(v[0]),nf(v[1]),nf(v[2]),sg(v[2]-v[1])+(v[3]?' ± '+nf(v[3]):'')))):'<p>Aucune.</p>'),S_=RUES.S;return t('Rues qui se chargent le plus',x.plus)+t('Rues qui s\\'allègent le plus',x.moins)+`<p>Voitures par heure, deux sens additionnés, moyenne de la rue. ${x.n>1?`Moyenne de ${x.n} tirages ± écart type.`:'Un seul tirage.'} Une rue est citée si elle change d'au moins ${S_.ecart} voitures par heure et de ${nf(100*S_.part)} %, ${x.n>1?`dans le même sens pour ${nf(S_.accord*x.n)} tirages sur ${x.n}, `:''}et si elle en porte au moins ${S_.mini} avant ou après. Ces seuils sont des choix. ${relI('ko',14)} Simple estimation.</p>`}
function answer(){alertes();""")
r(" const n5=D.sim.multiseed?.n_seeds,"," if(on)$('say').insertAdjacentHTML('beforeend',rueTxt());\n const n5=D.sim.multiseed?.n_seeds,")
r("$('res').onclick=e=>{","$('say').onclick=e=>{const b=e.target.closest('[data-rue]');if(b)open_(+b.dataset.rue,true)};\n$('res').onclick=e=>{")
r("h=bilan()+(changed()?'<h2>Les trois objectifs</h2>'","h=bilan()+(changed()?ruesPane()+'<h2>Les trois objectifs</h2>'")
# --- dessin : trafic et bouchons pour une situation ou l'autre
r("const line=(c,o,g)=>L.polyline(c,{renderer:rData,","const line=(c,o,g)=>L.polyline(c,{renderer:g===gau?rGau:rData,")
r("labs=L.layerGroup().addTo(map)","labs=L.layerGroup().addTo(map)") 
r("L.marker([la,lo],{interactive:false,keyboard:false,","L.marker([la,lo],{pane:'pn',interactive:false,keyboard:false,")
r("const rBase=PN('pb',300)","map.createPane('pn').style.cssText+='z-index:610;pointer-events:none';\nconst rBase=PN('pb',300)")
a=s.index(" if(l==='trafic'&&B){let mx=20;");b=s.index("\n",a)
s=s[:a]+" if(l==='trafic'&&B){const mx=Math.max(20,...C.map((c,i)=>Math.max(flow(i),S.rid?flow(i,1):0)));scale=mx;drawTrafic(mx,0,dat);if(S.rid)drawTrafic(mx,1,gau)}"+s[b:]
r("function draw(){dat.clearLayers();mk.clearLayers();","function drawTrafic(mx,ref,g){const a=C.map((c,i)=>[flow(i,ref),i]).filter(x=>x[0]>=.4).sort((p,q)=>p[0]-q[0]),ramp=Array.from({length:21},(_,i)=>mix('--lo','--hi',i/20));a.forEach(([v,i])=>{const t=Math.sqrt(v/mx);line(C[i].coords,{color:ramp[Math.round(t*20)],weight:1.6+8*t,opacity:C[i]._t?.95:.4},g)})}\nfunction draw(){dat.clearLayers();mk.clearLayers();gau.clearLayers();")
r(" if(l==='bou'&&B)drawBou();"," if(l==='bou'&&B){drawBou();if(S.rid)drawBou(1,gau)}")
r(" etatDraw();pick();legend()}"," etatDraw(mk,dat);if(S.rid&&!SEUL())etatDraw(gau,gau);pick();legend();ridClip();animNote()}")
r("function etatDraw(){","function etatDraw(gm,gl){");r("weight:7},dat);line(c,{color:'#c3161c',weight:4,dashArray:'2 7',lineCap:'butt'},dat);","weight:7},gl);line(c,{color:'#c3161c',weight:4,dashArray:'2 7',lineCap:'butt'},gl);")
r("fin annoncée : '+jm(x.au)}`)}))}","fin annoncée : '+jm(x.au)}`,null,gm)}))}")
r("const mark=(c,h,s,tip,on)=>{const m=L.marker(c,{","const mark=(c,h,s,tip,on,g=mk)=>{const m=L.marker(c,{...(g===gau?{pane:'pgm'}:{}),");r("return m.addTo(mk)};","return m.addTo(g)};")
r("if(B&&S.lens==='trafic')t+=`<br>${vh(flow(i))} véh/h`;","if(B&&S.lens==='trafic')t+=S.rid?`<br>${vh(flow(i,1))} → ${vh(flow(i))} véh/h`:`<br>${vh(flow(i))} véh/h`;")
r("const theme=()=>{drawBase();draw()}","const theme=()=>{ACOL=null;drawBase();draw()}")
# --- panneau « tourner obligatoire » de la variante à boucle
r(" if(S.sc>=2){D.mod[S.sc].forEach"," if(S.sc===1&&!recal())(VA().boucles||[]).forEach(b=>{const p=(u,t)=>[b.c[0]+(u[0]-b.c[0])*t,b.c[1]+(u[1]-b.c[1])*t],k=u=>Math.min(1,45/map0(u,b.c));b.liens.forEach(([u,v])=>line([p(u,k(u)),p(u,k(u)*.35),p(v,k(v)*.35),p(v,k(v))],{color:'#0b4da2',weight:small?3:6,opacity:.95},dat));mark(b.c,sign('tourne',s+4),s+4,`<b>${esc(b.texte)}</b><br>On ne peut plus continuer tout droit à ce carrefour.<br>Vélos et secours : à prévoir sur place`)});\n if(S.sc>=2){D.mod[S.sc].forEach")
r(" if(a==='none')return`<svg"," if(a==='tourne')return`<svg width=\"${s}\" height=\"${s}\" viewBox=\"0 0 24 24\" aria-hidden=\"true\"><circle cx=\"12\" cy=\"12\" r=\"11\" fill=\"#0b4da2\" stroke=\"#fff\" stroke-width=\"1.6\"/><path d=\"M8.4 18v-5.2q0-3 3-3h2.2V6.4l5 5-5 5V13h-2v5z\" fill=\"#fff\"/></svg>`;\n if(a==='none')return`<svg")
# --- légende
r("k.push([sign('oneway',22),'Sens unique']);","k.push([sign('oneway',22),'Sens unique'],...(!recal()&&VA().boucles?.length?[[sign('tourne',22),'Tourner obligatoire']]:[]));")
r(" if(l==='orig')h=oLeg();\n if(l==='enjeu')"," if(animOn())ov.unshift(animLeg());\n if(l==='orig')h=oLeg();\n if(l==='enjeu')")
r("jusqu'à ${vh(scale)}</div><p>Trafic simulé par le modèle, pas compté.</p>`","jusqu'à ${vh(scale)}</div><p>Trafic simulé par le modèle, pas compté.${S.rid?' Même échelle des deux côtés du rideau.':''}</p>`")
r("Object.assign(S,d.S,{sel:null});ask()","{Object.assign(S,d.S,{sel:null});situation(S.sit)}ask()")
r("hot?.snapshot?.(()=>({S:{...S,sel:null}}))","hot?.snapshot?.(()=>({S:PR?JSON.parse(PR.av):{...S,sel:null}}))")
r("Et si, <button","Et si, <button")
open(p,'w',encoding='utf8').write(s)
# --- calques
s=open('calques.js',encoding='utf8').read()
r("[['delta','Avant / après',","[['delta','Évolution du trafic',")
r("const SUR=[['amen'","const SUR=[['anim','Voitures animées'],['amen'")
r("hab:{mailles:'La carte montre déjà un autre découpage en quartiers.'}","hab:{mailles:'La carte montre déjà un autre découpage en quartiers.',anim:'Cette carte montre où habitent les voitures, pas où elles roulent.'}")
r("SUR.every(([k])=>!!S.sur[k]===(k==='amen'))","!S.rid&&SUR.every(([k])=>k==='anim'||!!S.sur[k]===(k==='amen'))")
r("${n}</button><span class=\"sep\">Ajouter :</span>`","${n}</button><button data-r aria-pressed=\"${!!S.rid}\" ${changed()?'':'aria-disabled=\"true\" title=\"Choisissez d\\'abord un aménagement.\"'}>Rideau avant / après</button><span class=\"sep\">Ajouter :</span>`")
r("function couleur(k){const old=S.lens;S.lens=k;","function couleur(k){const old=S.lens;if(S.rid&&!RLENS.includes(k)){S.rid=false;animPoser(false)}S.lens=k;")
r(" if('z' in d){S.sur={amen:true};"," if('r' in d){rideau(!S.rid);$('lens').querySelector('[data-r]').focus({preventScroll:true});return}\n if('z' in d){S.rid=false;S.sur={amen:true,anim:S.sur.anim};")
r("S.sur=Object.fromEntries(s.map(k=>[k,true]));","S.sur={...Object.fromEntries(s.map(k=>[k,true])),anim:S.sur.anim};")
r("S.sur[d.s]=!S.sur[d.s];lens();","S.sur[d.s]=!S.sur[d.s];if(d.s==='anim'){animPoser(false);animDessin()}lens();")
r("function drawBou(){const a=[];C.forEach((c,i)=>{const x=bt(i);if(x&&flow(i)>=1)","function drawBou(ref,g=dat){const a=[];C.forEach((c,i)=>{const x=bt(i,ref);if(x&&flow(i,ref)>=1)");r("opacity:(m?.95:.6)*(C[i]._t?1:.6)},dat)})}","opacity:(m?.95:.6)*(C[i]._t?1:.6)},g)})}")
open('calques.js','w',encoding='utf8').write(s)
s=open('actualiser.js',encoding='utf8').read()
r("Z??=A.map(E=>E.evalPlan([],c))","Z??=A.map(E=>E.evalPlan([],{...c,interdits:null}))")
r("ctx={regles,rep:S.rep,parvis:S.rep,l15:S.l15}","PUB=PB(),ctx={regles,rep:S.rep,parvis:S.rep,l15:S.l15,interdits:VA().interdits}")
open('actualiser.js','w',encoding='utf8').write(s)
