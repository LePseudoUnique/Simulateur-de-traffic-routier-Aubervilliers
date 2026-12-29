# v73 : la page ne chiffre plus l'effet sur les ventes. Elle montre les commerces dont la rue devient plus calme ou plus chargée. Appelé par ui73.py.
def ligne(debut,neuf):
    global s
    a=s.index('\n'+debut)+1;assert s.count('\n'+debut)==1,debut;b=s.index('\n',a);s=s[:a]+neuf+s[b+(0 if neuf else 1):]
a=s.index("/* ---------- commerces (repris de la v60) ---------- */");b=s.index("const K=D.commerces,KT=D.tirages");s=s[:a]+'''/* ---------- commerces ---------- */
/* v73 : classe les commerces selon le trafic de leur rue avant / après. Aucun effet sur les ventes n'est chiffré. Seuils : conventions. */
const CH={seuil:50,mini:.2,accord:.8};
/* variation du trafic, ou null si la rue est déjà calme ou change peu */
function comVar(b,a){if(Math.max(a,b)<CH.seuil)return null;const dv=b>0?(a-b)/b:1;return Math.abs(dv)<CH.mini-1e-9?null:dv}
/* tirages : liste de {b,a}, deux fonctions tronçon -> véh/h */
function comImpact(data,tirages){
 const segs={},n=tirages.length;data.commerces.forEach(c=>{if(c[4]>=0)(segs[c[4]]||(segs[c[4]]={n:0})).n++});
 const o={segs,total:data.commerces.length,calme:0,charge:0,flou:0,n};
 for(const i in segs){const g=segs[i];let nc=0,nh=0;tirages.forEach(t=>{const dv=comVar(t.b(+i),t.a(+i));if(dv!=null)dv>0?nh++:nc++});
  g.st=nc>=CH.accord*n?'calme':nh>=CH.accord*n?'charge':nc+nh<=(1-CH.accord)*n+1e-9?'stable':'flou';if(g.st!=='stable')o[g.st]+=g.n}
 return o}
const VENTES='Effet sur les ventes probablement faible, incertain dans les deux sens, non mesuré à Aubervilliers.';

'''+s[b:]
r("return KR=comImpact(K,t,S.int)}","return KR=comImpact(K,t)}")
ligne("const p0=(x,d)=>","");ligne("const rg=(v,d=0)=>","");ligne("const comSd=r=>","")
r("S={int:.5,","S={")
ligne("function comRues()","function comRues(){const m={};for(const i in KR.segs){const g=KR.segs[i],q=m[C[i].nom]||(m[C[i].nom]={nom:C[i].nom,n:0,calme:0,charge:0,flou:0,stable:0});q.n+=g.n;q[g.st]+=g.n}return Object.values(m).sort((a,b)=>b.calme+b.charge-a.calme-a.charge||b.n-a.n)}")
a=s.index("\n if(on)comLab()}");b=s.index("function comCard(i)");s=s[:a]+"}\n"+s[b:]
s=s.replace("comLab();","")
a=s.index("${!on?'':g.st==='calme'?`<div class=\"com\">");b=s.index("\nfunction comLeg()",a)
s=s[:a]+"""${!on?'':`<p style="margin:6px 0 0;font-size:15px">${{calme:'La rue devient plus calme.',charge:'La rue devient plus chargée.',flou:'Les tirages ne donnent pas tous le même sens.',stable:'Le trafic change peu, ou la rue est déjà calme.'}[g.st]}${g.st==='calme'||g.st==='charge'?' '+VENTES:''}</p>`}`}"""+s[b:]
a=s.index(" return on?`<h2 style=\"display:flex;gap:7px\">${relI('ko',19)} Ventes");b=s.index(":`<h2>${r.total} commerces repérés</h2>",a)
s=s[:a]+""" return on?`<h2>Commerces et trafic de leur rue</h2>${row('calme','Rue plus calme',r.calme)}${row('charge','Rue plus chargée',r.charge)}${row('flou','Sens incertain',r.flou)}<p style="display:block">Nombre de commerces, sur ${r.total}. ${VENTES}</p>`"""+s[b:]
r("dans la phrase pour voir l'effet estimé.</p>`}","dans la phrase pour voir quelles rues commerçantes changent.</p>`}")
r("flou:['--mid','effet incertain']","flou:['--mid','sens incertain']")
a=s.index("function comPane()");b=s.index(" <h2>Quels commerces</h2>",a)
s=s[:a]+"""function comPane(){com();const r=KR,on=changed(),A=(u,t)=>`<a href="${u}" target="_blank" rel="noopener" style="color:var(--link)">${t}</a>`;
 return`<h2>Commerces et trafic de leur rue</h2><p>${VENTES} La page ne chiffre donc pas cet effet. Elle montre ce que le modèle calcule : les commerces dont la rue devient plus calme ou plus chargée.</p>`
 +(on?`<p>${r.calme} commerces sur ${r.total} sont dans une rue plus calme, ${r.charge} dans une rue plus chargée et ${r.flou} dans une rue où le sens est incertain. ${r.n>1?`Une rue est classée quand au moins 4 tirages sur ${r.n} vont dans le même sens.`:'Un seul tirage : le classement des rues peut changer.'}</p><h2>Rue par rue</h2>`+tb(th('Rue','Commerces','Plus calme','Plus chargée','Incertain'),comRues().filter(q=>q.calme+q.charge+q.flou).slice(0,25).map(q=>tr(esc(q.nom),q.n,q.calme||'',q.charge||'',q.flou||'')))+'<p>Les 25 rues où le plus de commerces sont concernés.</p>':'<p>Choisissez un aménagement pour voir les rues qui changent.</p>')
 +`<p>Une rue compte comme plus calme ou plus chargée à partir de 20 % d'écart, et seulement au-dessus de 50 voitures par heure. Ces deux seuils sont des choix.</p>
 <h2>Pourquoi ne pas chiffrer les ventes</h2><p>Les études faites ailleurs trouvent des baisses, des hausses ou aucun effet net. Exemples : ${A('https://council.vancouver.ca/20110728/documents/penv3-BusinessImpactStudyReportDowntownSeparatedBicycleLanes-StantecReport.pdf','Vancouver')}, ${A('https://senseable.mit.edu/papers/pdf/20211028_Yoshimura-etal_StreetPedestrianization_Cities.pdf','Espagne')}, ${A('https://www.zukunft-nachhaltige-mobilitaet.de/wp-content/uploads/2020/10/Arancibia-et-al.-2019_Measuring-the-Local-Economic-Impacts-of-Replacing-On-Street-Parking-With-Bike-Lanes.pdf','Toronto et New York')}. Aucune ne porte sur une ville comme Aubervilliers. Leurs résultats sont détaillés dans la note methode_commerces.md. Demander aux commerçants comment viennent leurs clients serait le meilleur moyen d'en savoir plus.</p>
"""+s[b:]
r(" Chacun pèse selon son effectif et le chiffre d'affaires moyen de son secteur (${A('https://www.insee.fr/fr/statistiques/2015773','Insee 2024')}).","")
r("ne sont rattachés à aucune rue du modèle et comptent sans effet, dont","ne sont rattachés à aucune rue du modèle, dont")
r("""<b class="rng">${rg(kc.net,1)}</b><div class="l">${relI('ko',15)} ventes des commerces</div><small>Simple estimation, du cas prudent au cas optimiste. ${comSd(kc)}</small>""","""<b>${nf(kc.calme)}</b><div class="l">commerces dont la rue devient plus calme<span style="font-weight:400;color:var(--mute)">, et ${nf(kc.charge)} plus chargée</span></div><small>Sur ${nf(kc.total)}. Estimation du modèle.</small>""")
r("+(g.st==='calme'?`<br>Ventes : ${rg(g.v)} (estimation)`:'')","")
r("'Effet sur les commerces','Ventes estimées, rue par rue.'","'Rues commerçantes','Les commerces dont la rue devient plus calme ou plus chargée.'")
r("L\\'effet sur les commerces est expliqué dans l\\'onglet Commerces.","Les commerces sont expliqués dans l\\'onglet Commerces.")
r("mk.clearLayers();comL.clearLayers();","mk.clearLayers();")
r("if(t.id==='cint'){S.int=t.value/100;answer();if($('dlg').open)pane()}",'')
