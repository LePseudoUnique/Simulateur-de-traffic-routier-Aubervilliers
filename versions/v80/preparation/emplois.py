import duckdb,json,numpy as np,csv
from shapely.geometry import shape,Point
q="""select e.trancheEffectifsEtablissement t, round(g.y_latitude,3) la, round(g.x_longitude,3) lo, any_value(g.plg_iris) ir, g.plg_iris iris, count(*) n,
 sum(case when g.qualite_xy in ('11','12','21') then 1 else 0 end) ok
from 'etab.parquet' e left join 'geoloc.parquet' g using(siret)
where e.codeCommuneEtablissement='93001' and e.etatAdministratifEtablissement='A' and e.trancheEffectifsEtablissement not in ('NN','00') and e.trancheEffectifsEtablissement is not null
group by all"""
R=duckdb.sql(q).fetchall()
M={'01':1.5,'02':4,'03':7.5,'11':14,'12':34,'21':74,'22':149,'31':224,'32':374,'41':749,'42':1499,'51':3000,'52':7000,'53':10000}
I={};P={};bad=0;tot=0;big=[]
for t,la,lo,_,ir,n,ok in R:
    e=M[t]*n;tot+=e
    if la is None:bad+=e;continue
    I[ir]=I.get(ir,0)+e;P[(la,lo,ir)]=P.get((la,lo,ir),0)+e
    if M[t]>=374:big.append((t,la,lo,ir,n))
print('total',tot,'sans position',bad,'etab',sum(r[5] for r in R),'position sure',sum(r[6] for r in R));print(big)
for k,v in sorted(I.items(),key=lambda x:-x[1]):print(k,round(v))
json.dump([[la,lo,ir,round(v,1)] for (la,lo,ir),v in P.items()],open('emplois_cellules.json','w'))
print(duckdb.sql("select count(*) n, sum(case when e.trancheEffectifsEtablissement in ('NN','00') or e.trancheEffectifsEtablissement is null then 1 else 0 end) sans from 'etab.parquet' e where codeCommuneEtablissement='93001' and etatAdministratifEtablissement='A'").fetchall())
print(duckdb.sql("select qualite_xy,count(*) from 'geoloc.parquet' where plg_code_commune='93001' group by 1").fetchall())
