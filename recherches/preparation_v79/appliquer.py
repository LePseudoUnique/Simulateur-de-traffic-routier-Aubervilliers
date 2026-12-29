"""Pose la note de fiabilité sur une copie d'une version. usage : appliquer.py DOSSIER_COPIE ANCIEN NOUVEAU"""
import sys,shutil,os,json
V,av,nv=sys.argv[1:4];H=os.path.dirname(os.path.abspath(__file__))+'/';S=V+'/sources/'
def rep(f,a,b):
    s=open(V+'/'+f,encoding='utf8').read();assert s.count(a)==1,(f,s.count(a),a[:90]);open(V+'/'+f,'w',encoding='utf8').write(s.replace(a,b))
for f in('points_de_comptage.csv','reglages_note.csv'): shutil.copyfile(H+f,V+'/calcul/'+f)
shutil.copyfile(H+'fiabilite.js',S+'fiabilite.js');shutil.copyfile(H+'page/fiabilite.js',S+'page/fiabilite.js');shutil.copyfile(H+'tests/fiabilite.js',S+'tests/fiabilite.js')
open(S+'page/style.css','a',encoding='utf8').write('\n'+open(H+'style.css',encoding='utf8').read())
rep('sources/page/ordre.txt','carte.js\n','carte.js\nfiabilite.js\n')
rep('sources/page/carte.js',"""D.cnt.forEach(c => {
  const g = CG.find(g => g[0].rue === c.rue && g[0].f === c.f && map0(g[0].c, c.c) < 40);""","""D.notes.points.forEach(c => {
  c.f = c.nat === 'compte' ? 'ok' : 'mid';
  const g = CG.find(g => g[0].rue === c.rue && g[0].f === c.f && map0(g[0].c, c.c) < 40);""")
rep('sources/page/couches.js',"g.map(c => `<br>${nf(c.obs)} véh/j ${vu(c.f)} ${VERS[c.sens]}, ${nf(c.sim)} simulés (${pct(100 * (c.sim / c.obs - 1))})`).join(''),",
 "g.map(c => `<br>${versFi(c)} : ${nf(c.obs)} véh/h ${vu(c.f)}, ${nf(c.mod)} dans le modèle. Note ${NOTES[c.niv].toLowerCase()}`).join(''),")
rep('sources/page/fiche.js',"""<b>${REL[cs[0].f][1]}</b> sur cet axe${cs[0].f === 'ok' ? ', en ' + cs[0].annee : ' (étude Systra)'} : ` + cs.map(x => `${nf(x.obs)} véhicules par jour ${VERS[x.sens]}, contre ${nf(x.sim)} simulés`).join(' ; ') + '.' :""",
 """<b>${REL[cs[0].f][1]}</b> sur cet axe${cs[0].f === 'ok' ? ', en ' + cs[0].an : ' (étude Systra)'}.` :""")
s=open(S+'page/fiche.js',encoding='utf8').read();i=s.index("Aucun comptage sur cette rue.'}</span></div>")+len("Aucun comptage sur cette rue.'}</span></div>");open(S+'page/fiche.js','w',encoding='utf8').write(s[:i]+'\n ${noteRue(i)}'+s[i:])
rep('sources/page/detail.js','''      "<h2>Comptages réels</h2><p>Véhicules par jour. Le simulé''','''      notePane() +
      "<details class='src'><summary>En voitures par jour, comme dans les versions précédentes</summary><h2>Comptages réels</h2><p>Véhicules par jour. Le simulé''')
rep('sources/page/detail.js',"""      '<h2>Entrées de ville</h2>' +""","""      '</details><h2>Entrées de ville</h2>' +""")
rep('sources/construire.sh','node "$H/depart.js"','node "$H/fiabilite.js" "$H/donnees_page.json" "$H/moteur.js" "$H/../calcul" "$H/../tirages" "$H/../fiabilite_par_comptage.csv"\nnode "$H/depart.js"')
rep('sources/donnees.py',f"['v']=='{av}'",f"['v']=='{nv}'")
rep('sources/donnees.py','json.dump(d,open(sys.argv[3]',"""# v79 : note de fiabilité (fiabilite.js complète ensuite le champ « notes »)
d['sim']['sources_registry'].append({"id_source":"SRC-GEH","statut":"OFFICIEL_OBSERVE","statut_label":"Officiel observé","domaine":"Note de fiabilité : seuils du GEH","source_exacte":"Department for Transport (Royaume-Uni), TAG Unit M3.1, Highway assignment modelling, tableau 2 : GEH inférieur à 5 pour au moins 85 % des points, https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling. Seuils de 5 et 10 utilisés aussi par Systra pour l'étude d'Aubervilliers (éléments de diagnostic technique). SUMO retient 5 par défaut (routeSampler, option --geh-ok).","valeurs_injectees":"Bonne sous 5, passable de 5 à 10, mauvaise à partir de 10. Trafic par heure. Totaux par jour multipliés par 7 %.","usage_modele":"Note de chaque point de comptage. N'entre pas dans le calcul du trafic.","limite_et_verification":"Le modèle se règle avec 8,5 % de la journée à l'heure de pointe, valeur sans source. Les données locales donnent 6 à 7 % : avenue Jean Jaurès (Systra et DRIEAT) et comptages permanents de Paris."})
json.dump(d,open(sys.argv[3]""")
W=json.load(open(S+'versions.json',encoding='utf8'));assert W[0]['v']==av
W.insert(0,{"v":nv,"date":"2026-12-27","titre":"Une note de fiabilité par comptage","points":["Chaque point de comptage a une note : bonne, passable ou mauvaise. Elle compare le trafic du modèle au trafic compté, avec le GEH, l'indicateur des bureaux d'études.","Les vrais comptages et les volumes de l'étude Systra sont séparés. Les points gardés à part aussi.","La note s'affiche sur la fiche des rues concernées, et la liste complète dans l'onglet Comptages.","Le calcul du trafic n'a pas changé : tous les autres chiffres sont les mêmes."]})
json.dump(W,open(S+'versions.json','w',encoding='utf8'),ensure_ascii=False,indent=1)
