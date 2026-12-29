"""Interface v66 : choix entre deux plans de filtres. usage : ui66.py ui_v65.html sortie.html"""
import re,sys
s=open(sys.argv[1],encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
s,k=re.subn(r'(<title>Simulateur Aubervilliers, version )\d+',r'\g<1>66',s);assert k==1
# état et textes
r("nF=D.plan.filtres.length,nD=D.plan.double_sens.length,","nF=D.plan.filtres.length,nD=D.plan.double_sens.length,nE=D.plan.filtres.filter(x=>x.e).length,nDE=D.plan.double_sens.filter(x=>x.e).length,QE=D.plan.quartiers,")
i=s.index("['on posait des filtres modaux'");j=s.index("const COURT=")
s=s[:i]+"""[`on posait ${nF} filtres modaux`,'Filtres modaux, plan complet',`${nF} filtres. Le plan qui apaise le plus : plus aucun raccourci par les petites rues entre deux axes. Vélos, piétons, bus et secours passent. ${nD} rues passent à double sens.`],[`on posait ${nF} filtres et du 20 km/h`,'Plan complet et 20 km/h','Les mêmes filtres, avec du 20 km/h près des écoles et des parcs.'],
 [`on posait ${nE} filtres modaux`,'Filtres modaux, plan équilibré',`${nE} filtres, dans ${QE[0]} quartiers sur ${QE[1]}. Le transit baisse moins, mais les trajets des habitants s'allongent beaucoup moins. Des raccourcis restent dans les autres quartiers.`],[`on posait ${nE} filtres et du 20 km/h`,'Plan équilibré et 20 km/h',`Les mêmes ${nE} filtres, avec du 20 km/h près des écoles et des parcs.`]];
/* cas affiché : 0 à 3 comme avant (plan complet), 4 et 5 = plan équilibré sans et avec 20 km/h */
const cs_=()=>S.eq&&S.sc>=2?S.sc+2:S.sc,duPlan=a=>S.eq?a.filter(x=>x.e):a;
"""+s[j:]
r("const COURT=['Aujourd\\'hui','Sens uniques','Filtres','Filtres + 20 km/h'];","const COURT=['Aujourd\\'hui','Sens uniques','Complet','Complet + 20 km/h','Équilibré','Équilibré + 20 km/h'],ORD=[1,2,4,3,5];")
r("sc:2,prd:'peak'","sc:2,eq:false,prd:'peak'")
# moteur : un second jeu de rues pour le plan équilibré
r("let E=null;self.onmessage=","let E=null,E1=null,E2=null,I0=null;self.onmessage=")
r("if(m.init){E=createTrafficEngine(m.init,m.n);","if(m.init){I0=m;E=E1=createTrafficEngine(m.init,m.n);")
r(" const rl=m.rules.map("," if(m.eq&&!E2){const x=new Set(I0.rendus);E2=createTrafficEngine({...I0.init,edges:I0.init.edges.map((e,i)=>{if(!x.has(i))return e;const c=e.slice();for(const k of[2,3])c[k]=(c[k]&~12)|(c[k]&1?12:0);return c})},I0.n)}E=m.eq?E2:E1;\n const rl=m.rules.map(")
r("if(pk!==(self.pk||'')){E.poserPlan(1,m.plan||null);self.pk=pk}","if(pk!==(E.pk||'')){E.poserPlan(1,m.plan||null);E.pk=pk}")
r("ctl={perdus:k.perdus.length,rac:k.raccourcis&&k.raccourcis.map(","let rc=k.raccourcis;if(rc&&m.eq){const a=E.etat(m.sc,rl,m.rep,m.par).openEval,b0=E.etat(m.sc,[],m.rep,m.par).openEval;rc=rc.filter(x=>x.brins.some(i=>a[i]&&!b0[i]))}ctl={perdus:k.perdus.length,rac:rc&&rc.map(")
r("wk.postMessage({init:D.sim,n:C.length})","wk.postMessage({init:D.sim,n:C.length,rendus:D.plan.rendus})")
r("wk.postMessage({id:++job,sc:S.sc,","wk.postMessage({id:++job,sc:S.sc,eq:S.eq&&S.sc>=2,")
# phrase et menu
r("SCN[S.sc][0]","SCN[cs_()][0]")
r("SCN.map((s,i)=>opt(S.sc===i,s[1],s[2],'sc:'+i)).join('')","[0,1,2,4,3,5].map(i=>opt(cs_()===i,SCN[i][1],SCN[i][2],'sc:'+i)).join('')")
r("if(k==='sc'){S.sc=+v;","if(k==='sc'){S.eq=+v>3;S.sc=S.eq?+v-2:+v;")
# carte
r("D.plan.double_sens.forEach(x=>{line","duPlan(D.plan.double_sens).forEach(x=>{line")
r("D.plan.filtres.forEach(x=>mark","duPlan(D.plan.filtres).forEach(x=>mark")
r("Rue mitoyenne : accord de la commune voisine","Sur la limite communale ou au-delà : accord de la commune voisine à vérifier")
# résultats
r("a:i=>x[S.sc][KI[i]]","a:i=>x[cs_()][KI[i]]")
r("m[S.prd==='offpeak'?'off':'pk'][S.sc]","m[S.prd==='offpeak'?'off':'pk'][cs_()]")
r("NV.cibles_interne_pct[n][S.sc]","NV.cibles_interne_pct[n][cs_()]")
r("by_sc?.[S.sc]","by_sc?.[cs_()]")
r("2:'Filtres',3:'Filtres + 20 km/h',r:'République seul'}","2:'Plan complet',4:'Plan équilibré',3:'Complet + 20 km/h',5:'Équilibré + 20 km/h',r:'République seul'}")
r("K=Object.keys(CAS);","K=['1','2','4','3','5','r'];")
r("S.rep?'r':S.sc||null","S.rep?'r':cs_()||null")
r("else if(CTL.rac)h.push('<span>Les filtres tiennent : aucun raccourci rouvert par les petites rues.</span>')","else if(CTL.rac)h.push('<span>Les filtres tiennent : '+(S.eq?'vos changements n\\'ouvrent aucun nouveau raccourci.':'aucun raccourci rouvert par les petites rues.')+'</span>')")
# habitants : toujours visibles sous la phrase de résultat
r("[vhb].replace(', ni',vq==='NON'?\". L'effet n'est pas net pour les habitants non plus|\":', ni').replace(/\\|.*/,'.');","[vhb].replace(', ni',vq==='NON'?\". L'effet n'est pas net pour les habitants non plus|\":', ni').replace(/\\|.*/,'.');\n const hc=on&&cas(),ho=hc&&hc!=='r'?IN[S.prd==='offpeak'?'off':'pk'][hc]:null;if(ho)$('say').insertAdjacentHTML('beforeend',`<span class=\"hab\">Autour de chez eux, <b>${nf(ho.hp[0])} %</b> des habitants auraient plus de trafic et <b>${nf(ho.hm[0])} %</b> en auraient moins.</span>`);")
r("#say{font-size:18px;font-weight:700;margin:0 0 10px;line-height:1.3}","#say{font-size:18px;font-weight:700;margin:0 0 10px;line-height:1.3}.hab{display:block;font-size:15.5px;font-weight:400;margin-top:2px}@media(max-width:640px){.hab{font-size:14px}}")
# comparaison
r("<h2>Les trois aménagements, ","<h2>Les aménagements, ")
r("a=[1,2,3].map(i=>m[i]),lo=","a=ORD.map(i=>m[i]),lo=")
r("<b>${COURT[i+1]}</b>","<b>${COURT[ORD[i]]}</b>")
r("...COURT.slice(1)),[tr('Petites rues',...tq.local.map(","...ORD.map(i=>COURT[i])),[tr('Petites rues',...ORD.map(i=>tq.local[i-1]).map(")
r("tr('Rues collectrices',...tq.coll.map(","tr('Rues collectrices',...ORD.map(i=>tq.coll[i-1]).map(")
r("Les plans de quartier ferment les traversées des petites rues, pas celles des collectrices.","Le plan complet ferme les traversées de toutes les petites rues, pas celles des collectrices. Le plan équilibré ne traite que ${QE[0]} quartiers sur ${QE[1]}.".replace('${QE[0]}',"'+QE[0]+'").replace('${QE[1]}',"'+QE[1]+'"))
r("Solidité face aux hypothèses</h2>'","Solidité face aux hypothèses</h2><p>Le plan équilibré n\\'a pas encore été testé sur ces jeux d\\'hypothèses.</p>'")
open(sys.argv[2],'w',encoding='utf8').write(s)
