import json
D='P/sources/donnees_etats.json';T='P/tirages'
J=[("Réglage retenu (40 % du transit guidé par GPS)",{}),("Trafic régional : autre estimation (celle de la v72)",dict(fond='P/sources/plan2/fond_regional_v72.json')),
("Aucun transit guidé par GPS",dict(gps=0)),("Tout le transit guidé par GPS",dict(gps=1)),
("Rues et feux : 20 % de capacité en moins",dict(cap=.8)),("Rues et feux : 20 % de capacité en plus",dict(cap=1.2)),
("Sans le retard relevé sur les bus",dict(retard=0)),("Retard des bus compté en partie dans le choix de la route",dict(params={'file_part_choix':.3})),
("Petites rues parcourues à la vitesse limite",dict(lent=0))]
json.dump([dict(nom=n,donnees=D,tirages=T,**o) for n,o in J],open('jeux.json','w'),ensure_ascii=False,indent=1)
