"""Ajoute les origines par commune et par rue et les temps en transports. Usage : donnees62.py donnees61.json origines.json sortie.json"""
import json,sys
d,o=[json.load(open(x,encoding='utf8')) for x in sys.argv[1:3]];d['sim'].update(o);d['guide']=d['guide'].replace('v61','v62')
R=d['sim']['sources_registry'];assert not any(r['id_source']=='SRC-R1' for r in R)
R.append(dict(id_source='SRC-R1',statut='OFFICIEL_OBSERVE',statut_label='Officiel observé',domaine='Temps en transports entre communes, avec et sans RER B',source_exacte=o['transports']['source'],valeurs_injectees=f"{len(o['transports']['paires'])} paires de communes.",usage_modele="Comparaison seulement : aucun automobiliste ne passe encore au RER B dans le calcul.",limite_et_verification="Horaires théoriques, marche jusqu'au centre de chaque commune. Place dans les trains inconnue."))
json.dump(d,open(sys.argv[3],'w',encoding='utf8'),ensure_ascii=False,separators=(',',':'))
