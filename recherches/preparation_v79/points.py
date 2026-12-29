"""Crée calcul/points_de_comptage.csv à partir des fichiers existants (une seule fois ; ensuite le fichier se modifie à la main)."""
import csv,sys
C=sys.argv[1];s=list(csv.DictReader(open(C+'/trafics_systra_57.csv'),delimiter=';'))
val=list(csv.DictReader(open(C+'/validation_comptages_sections.csv',encoding='utf-8-sig'),delimiter=';'))[5:]
aj=[a for a in csv.DictReader(open(C+'/ajustement_comptages_57.csv',encoding='utf-8-sig'),delimiter=';')];co=aj[6:]
SY="Systra, éléments de diagnostic technique, plan de circulation d'Aubervilliers : trafic lu sur la carte, à 20 % près"
ET='DRIEAT, trafic moyen journalier en Île-de-France 2022-2024, data.gouv.fr : comptage d\'une semaine, '
CD="Département 93, compte rendu de la réunion publique du 25/03/2025, p. 7 : comptage d'une semaine, octobre 2022, jours ouvrés"
D=['nord','nord-est','est','sud-est','sud','sud-ouest','ouest','nord-ouest'];vers=lambda az:('' if D[round(az/45)%8] not in('est','ouest') else '')+D[round(az/45)%8]
R=[('R1','Avenue de la République','sud-est',48.90928,2.38652,147,7050,2022,CD,'RD 20 vers les Quatre-Chemins'),
('R2','Avenue de la République','nord-ouest',48.90928,2.38652,327,4850,2022,CD,'RD 20 vers la Mairie'),
('R3','Avenue Jean Jaurès','sud-ouest',48.90865,2.39756,215,8985,2024,ET+'note de qualité 16/20','RN 2 (vers S)'),
('R4','Avenue Jean Jaurès','nord-est',48.90865,2.39756,35,10252,2024,ET+'note de qualité 17/20','RN 2 (vers N)'),
('R5','Avenue de la Division Leclerc','sud-est',48.910365,2.414745,126,3885,2023,ET+'note de qualité 20/20','RD 27 (vers SE)'),
('R6','Avenue de la Division Leclerc','nord-ouest',48.910435,2.414815,306,3853,2023,ET+'note de qualité 20/20','RD 27 (vers NO)')]
o=csv.writer(open(sys.argv[2],'w',encoding='utf-8-sig',newline=''),delimiter=';');o.writerow('actif;id;rue;vers;lat;lon;cap;nature;reglage;par_jour;matin;soir;annee;source;controle'.split(';'))
for i,rue,v,la,lo,cap,j,an,src,ctl in R: o.writerow([1,i,rue,v,la,lo,cap,'compte',1,j,'','',an,src,ctl])
T=[r for r in s if r['cible']=='1'];assert len(T)==len(co)==35
for n,r in enumerate(s,1):
    ctl=''
    if r['cible']=='1':
        a=co[T.index(r)];assert abs(float(a['obs'])-float(r['vpj']))<1
        if a['predit_axe_cache']: ctl=a['nom']
    o.writerow([1,f'S{n}',r['rue'],vers(float(r['az'])),r['lat'],r['lon'],int(float(r['az'])),'etude',r['cible'],'',int(float(r['hpm'])),int(float(r['hps'])),'2022-2024',SY,ctl])
