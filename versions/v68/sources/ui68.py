"""Interface v68 : plans à 57 et 20 filtres. usage : ui68.py ui_v67.html sortie.html"""
import re,sys
s=open(sys.argv[1],encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
s,k=re.subn(r'(<title>Simulateur Aubervilliers, version )\d+',r'\g<1>68',s);assert k==1
i=s.index("[`on posait ${nF} filtres modaux`");j=s.index("/* cas affiché")
s=s[:i]+"""[`on posait ${nF} filtres modaux`,`Filtres modaux, plan à ${nF} filtres`,`Le plan qui apaise le plus à l'heure de pointe parmi ceux étudiés : ${QE[1]} quartiers sur ${QE[2]}. Les trajets en voiture des habitants s'allongent nettement. Vélos, piétons, bus et secours passent. ${nD} rues passent à double sens.`],[`on posait ${nF} filtres et du 20 km/h`,`${nF} filtres et 20 km/h`,'Les mêmes filtres, avec du 20 km/h près des écoles et des parcs.'],
 [`on posait ${nE} filtres modaux`,`Filtres modaux, plan à ${nE} filtres`,`Le plan léger : ${QE[0]} quartiers sur ${QE[2]}. Le transit baisse moins, mais les trajets des habitants ne s'allongent pas.`],[`on posait ${nE} filtres et du 20 km/h`,`${nE} filtres et 20 km/h`,`Les mêmes ${nE} filtres, avec du 20 km/h près des écoles et des parcs.`]];
"""+s[j:]
r("(plan complet), 4 et 5 = plan équilibré sans et avec 20 km/h","(plan à 57 filtres), 4 et 5 = plan à 20 filtres sans et avec 20 km/h")
r("'Complet','Complet + 20 km/h','Équilibré','Équilibré + 20 km/h']","nF+' filtres',nF+' filtres + 20 km/h',nE+' filtres',nE+' filtres + 20 km/h']")
r("2:'Plan complet',4:'Plan équilibré',3:'Complet + 20 km/h',5:'Équilibré + 20 km/h'","2:COURT[2],4:COURT[4],3:COURT[3],5:COURT[5]")
r("if(rc&&m.eq){","if(rc){")
r("(S.eq?'vos changements n\\'ouvrent aucun nouveau raccourci.':'aucun raccourci rouvert par les petites rues.')","'vos changements n\\'ouvrent aucun nouveau raccourci.'")
r("Le plan complet ferme les traversées de toutes les petites rues, pas celles des collectrices. Le plan équilibré ne traite que '+QE[0]+' quartiers sur '+QE[1]+'.</p>'","Les filtres ferment les traversées des petites rues, pas celles des collectrices : '+QE[1]+' quartiers sur '+QE[2]+' avec '+nF+' filtres, '+QE[0]+' avec '+nE+' filtres.</p>'")
r("<p>Le plan équilibré n\\'a pas encore été testé sur ces jeux d\\'hypothèses.</p>'","<p>'+q.n_configs+' jeux d\\'hypothèses. Un aménagement tient quand les trois objectifs sont atteints ensemble.</p>'")
r("tb(th('Aménagement','Tient dans','Avis'),[1,2,3].map(","tb(th('Aménagement','Tient dans','Avis'),ORD.map(")
r("  h+=bilCmp();","  h+=quatre(p)+bilCmp();")
r("const bilCmp=()=>","""/* v68 : les quatre plans étudiés, sur les mêmes trajets et avec les mêmes indicateurs */
const quatre=p=>{const V=D.plansV67?.[p],o=IN[p],A=[['74 filtres',V['74']],[nF+' filtres',o[2]],['26 filtres',V['26']],[nE+' filtres',o[4]],['74 filtres + 20 km/h',V['74z']],[nF+' filtres + 20 km/h',o[3]],['26 filtres + 20 km/h',V['26z']],[nE+' filtres + 20 km/h',o[5]]];
 return'<h2>Les quatre plans de filtres étudiés</h2><p>Mêmes trajets et mêmes indicateurs. Les plans à 74 et 26 filtres sont ceux de la version 67. Moyenne de '+IN.n+' tirages ± écart type.</p>'+tb(th('Plan','Transit de quartier','Durée en ville','Habitants : plus de trafic','Habitants : moins de trafic'),A.map(([n,x])=>tr(n,pv(x.q,[]),pv(x.int,[]),nf(x.hp[0])+' %',nf(x.hm[0])+' %')))};
const bilCmp=()=>""")
open(sys.argv[2],'w',encoding='utf8').write(s)
