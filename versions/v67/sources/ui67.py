"""Interface v67 : carte des voitures des habitants par quartier. usage : ui67.py ui_v66.html sortie.html"""
import re,sys
s=open(sys.argv[1],encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
s,k=re.subn(r'(<title>Simulateur Aubervilliers, version )\d+',r'\g<1>67',s);assert k==1
r("Le plan qui apaise le plus : plus aucun raccourci par les petites rues entre deux axes.","Plus aucun raccourci par les petites rues entre deux axes, mais les trajets en voiture des habitants s'allongent très fortement.")
r("Le transit baisse moins, mais les trajets des habitants s'allongent beaucoup moins. Des raccourcis restent dans les autres quartiers.","Le transit baisse presque autant, et les trajets des habitants s'allongent beaucoup moins. Des raccourcis restent dans les autres quartiers.")
r("['mailles','Quartiers'],","['mailles','Quartiers'],['hab','Voitures des habitants'],")
r("else if(old==='orig')home();","else if(old==='orig'||S.lens==='hab')home();")
r("if(old==='orig'||S.lens==='orig')labels()","if(['orig','hab'].includes(old)||['orig','hab'].includes(S.lens))labels()")
r("function labels(){labs.clearLayers();","function labels(){labs.clearLayers();if(S.lens==='hab')return;")
r(" if(l==='mailles')D.sb.forEach("," if(l==='hab')HQ.forEach(q=>{L.polygon(q.contour.map(p=>p.map(x=>[x[1],x[0]])),{renderer:rData,color:col('--paper'),weight:2,fillColor:mix('--lo','--hi',[0,.12,.4,.7,1][hc_(q.voitures)]),fillOpacity:q.menages?.85:.12}).bindTooltip(hTip(q),{sticky:true}).addTo(dat);if(q.menages&&map.getZoom()>=(innerWidth>640?13.5:14.5))mark(q.c,`<div class=\"lab\" style=\"font-size:14px;text-shadow:none;color:var(${hc_(q.voitures)>2?'--paper':'--ink'})\">${nf(q.voitures)}</div>`,0,null)});\n if(l==='mailles')D.sb.forEach(")
r(" if(l==='fiab'){const n="," if(l==='hab'){const n={ok:0,mid:0,ko:0};HQ.forEach(q=>q.menages&&n[q.f]++);h=`<h2>Voitures des habitants</h2><div class=\"hk\">${[['Moins de 400',1],['400 à 599',2],['600 à 799',3],['800 et plus',4]].map(x=>`<div class=\"k\"><svg width=\"22\" height=\"14\"><rect width=\"22\" height=\"14\" rx=\"2\" fill=\"${mix('--lo','--hi',[0,.12,.4,.7,1][x[1]])}\" fill-opacity=\".85\"/></svg> ${x[0]}</div>`).join('')}</div><p style=\"display:block\">Environ ${nf(HQ.reduce((a,q)=>a+q.voitures,0)/50)*1?nf(Math.round(HQ.reduce((a,q)=>a+q.voitures,0)/50)*50):''} voitures. Recensement INSEE 2023, ${HQ.length} quartiers. Touchez un quartier pour le détail.</p><details><summary>Fiabilité</summary>${[['ok','Chiffre utilisable seul'],['mid','À regrouper avec ses voisins'],['ko','Quartier atypique, à prendre avec prudence']].map(x=>`<div class=\"k\">${relI(x[0],16)} ${x[1]} <b>${n[x[0]]}</b></div>`).join('')}</details>`}\n if(l==='fiab'){const n=")
r("function draw(){dat.clearLayers();","""/* v67 : voitures des ménages par quartier INSEE */
const HQ=D.habitants.quartiers,hc_=v=>v<1?0:v<400?1:v<600?2:v<800?3:4,hTip=q=>q.menages?`<b>${esc(q.nom)}</b><br>${nf(q.voitures)} voitures pour ${nf(q.menages)} ménages<br>${nf(q.taux)} % des ménages en ont au moins une<br>Emplois : environ ${nf(q.emplois)}<br>${relI(q.f,13)} ${{ok:'Chiffre utilisable seul',mid:'À regrouper avec ses voisins',ko:'Quartier atypique, prudence'}[q.f]}`:`<b>${esc(q.nom)}</b><br>Aucun habitant recensé`;
function draw(){dat.clearLayers();""")
r("map.on('zoomend moveend',labels);","map.on('zoomend moveend',labels);map.on('zoomend',()=>{if(S.lens==='hab')draw()});")
r(".hab{display:block;",".hk{display:flex;flex-direction:column}@media(max-width:640px){.hk{display:grid;grid-template-columns:1fr 1fr;column-gap:10px}}.hab{display:block;")
i=s.index("$('say').textContent=!on?");j=s.index("replace(/\\|.*/,'.');",i)+len("replace(/\\|.*/,'.');")
s=s[:j]+"\n if(on&&(m?m.int_m:k.dT[3])>50)$('say').textContent=$('say').textContent.replace(/certains trajets d'habitants s'allongent trop/,'les trajets en voiture des habitants s\\'allongent très fortement');"+s[j:]
r("Texte du script de calcul de la v62.","Texte du script de calcul.")
s=s.replace("${nf(HQ.reduce((a,q)=>a+q.voitures,0)/50)*1?nf(Math.round(HQ.reduce((a,q)=>a+q.voitures,0)/50)*50):''}","${nf(Math.round(HQ.reduce((a,q)=>a+q.voitures,0)/50)*50)}")
open(sys.argv[2],'w',encoding='utf8').write(s)
