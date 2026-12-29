"""Forme horaire du trafic : comptages permanents de la Ville de Paris, tous les tronçons, 9 mardis à jeudis hors vacances scolaires (oct. 2026 : aucun ; nov.-déc. 2026)."""
import urllib.request,urllib.parse,json,concurrent.futures as cf,csv
J=['2026-11-10','2026-11-12','2026-11-17','2026-11-18','2026-11-19','2026-11-24','2026-11-25','2026-12-01','2026-12-03']
U='https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/comptages-routiers-permanents/records?'
def f(j):
    p=dict(select='avg(q) as q,count(q) as n',where=f"t_1h>=date'{j}T00:00:00' and t_1h<=date'{j}T23:00:00'",group_by='hour(t_1h) as h',limit=30,timezone='Europe/Paris')
    r=json.load(urllib.request.urlopen(U+urllib.parse.urlencode(p),timeout=50))['results']
    return j,{int(x['h']):(x['q'],x['n']) for x in r}
with cf.ThreadPoolExecutor(5) as ex: R=dict(ex.map(f,J))
with open('profil_horaire_paris.csv','w') as o:
    o.write('heure;debit_moyen_veh_h;mesures;rapport_a_17h\n')
    m={h:sum(R[j][h][0] for j in J if h in R[j])/sum(h in R[j] for j in J) for h in range(24)}
    for h in range(24): o.write(f"{h};{m[h]:.1f};{sum(R[j].get(h,(0,0))[1] for j in J)};{m[h]/m[17]:.3f}\n")
