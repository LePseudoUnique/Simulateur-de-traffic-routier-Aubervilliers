"""Complète les données de la v63 pour le recalcul des plans. usage : donnees64.py donnees_v63.json attributs_brins.json tirages/ plans_republique.json sortie.json"""
import json,sys,os
d=json.load(open(sys.argv[1]));s=d['sim']
s['plan']=json.load(open(sys.argv[2]))
assert all(len(v)==len(s['edges']) for v in s['plan'].values())
AP=[1,2,3,4,5];TE=[8,9,10,11,12,13]          # tirages d'apprentissage (avec le tirage 0 de la page) et de contrôle
def tir(t):
    o=json.load(open(os.path.join(sys.argv[3],'od_%d.json'%t)))
    assert all(abs(a[0]-b[0])+abs(a[1]-b[1])<1e-6 for a,b in zip(o['nodes'],s['nodes']))
    return dict(t=t,units=round(o['units'],4),od={k:[p[:8] for p in v] for k,v in o['od'].items()})
d['tir']=dict(app=[tir(t) for t in AP],test=[tir(t) for t in TE])
if os.path.exists(sys.argv[4]): d['planRep']=json.load(open(sys.argv[4]))
d['etudePlan']=("<h2>Ce que montre l'étude préalable</h2><p>Huit situations ont été testées sur 17 tirages mis de côté : le projet République, le chantier de la ligne 15 et la fermeture d'un tronçon sur six axes très chargés. "
 "Dans aucune, le plan recalculé ne réduit nettement plus le transit que le plan publié. Avec le projet République, il fait même moins bien : +4,4 points ± 1,7. "
 "Le cas le plus favorable est la fermeture d'un tronçon de l'avenue Jean Jaurès : −2,1 points ± 2,9, trop incertain pour conclure.</p>")
json.dump(d,open(sys.argv[5],'w'),ensure_ascii=False,separators=(',',':'))
