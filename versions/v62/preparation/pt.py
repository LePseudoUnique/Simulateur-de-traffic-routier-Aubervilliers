# temps de porte a porte en transports, mardi 12/01/2027 7h30-8h30, GTFS Ile-de-France Mobilites
import duckdb,numpy as np,pandas as pd,pickle,math
from numba import njit
D='../gtfs/';DAY='20270112';c=duckdb.connect();c.execute("set threads=4")
r=lambda f:f"read_csv('{D}{f}.txt',all_varchar=true)"
c.execute(f"""create table sv as select service_id from {r('calendar')} where tuesday='1' and start_date<='{DAY}' and end_date>='{DAY}' and service_id not in (select service_id from {r('calendar_dates')} where date='{DAY}' and exception_type='2') union select service_id from {r('calendar_dates')} where date='{DAY}' and exception_type='1'""")
c.execute(f"create table tr as select t.trip_id,t.route_id,r.route_short_name s,r.route_type rt,r.route_long_name l from {r('trips')} t join sv using(service_id) join {r('routes')} r using(route_id)")
c.execute(f"""create table st as select trip_id,stop_id,cast(stop_sequence as int) q,
 cast(split_part(departure_time,':',1) as int)*3600+cast(split_part(departure_time,':',2) as int)*60+cast(split_part(departure_time,':',3) as int) dep,
 cast(split_part(arrival_time,':',1) as int)*3600+cast(split_part(arrival_time,':',2) as int)*60+cast(split_part(arrival_time,':',3) as int) arr
 from {r('stop_times')} where trip_id in (select trip_id from tr) and departure_time>='07:00:00' and departure_time<'12:00:00'""")
x=c.execute("""select st.trip_id t,stop_id a,dep,lead(stop_id) over w b,lead(arr) over w arr,(rt='2' and s='B' and l='B') rerb from st join tr using(trip_id) window w as (partition by st.trip_id order by q)""").df()
x=x[x.b.notna()];print('connexions',len(x),'dont RER B',x.rerb.sum())
S=pd.read_csv(D+'stops.txt',usecols=['stop_id','stop_name','stop_lon','stop_lat','location_type','parent_station'],dtype={'stop_id':str,'parent_station':str})
ids=pd.Index(S.stop_id);xy=np.c_[S.stop_lon*73200,S.stop_lat*111300]
x=x.sort_values('dep');ca=ids.get_indexer(x.a);cb=ids.get_indexer(x.b);tid=pd.factorize(x.t)[0];ok=(ca>=0)&(cb>=0)
dep,arr=x.dep.values.astype(np.int64),x.arr.values.astype(np.int64);rb=x.rerb.values.astype(bool)
T=pd.read_csv(D+'transfers.txt',dtype={0:str,1:str});ta=ids.get_indexer(T.from_stop_id);tb=ids.get_indexer(T.to_stop_id);tw=T.min_transfer_time.fillna(120).values.astype(np.int64);k=(ta>=0)&(tb>=0);ta,tb,tw=ta[k],tb[k],tw[k]
o=np.argsort(ta,kind='stable');ta,tb,tw=ta[o],tb[o],tw[o];ptr=np.searchsorted(ta,np.arange(len(ids)+1))
@njit
def csa(n,nt,E,ca,cb,dep,arr,tid,ok,use,ptr,tb,tw,t0):
    A=E.copy();on=np.zeros(nt,np.bool_)
    for i in range(n):
        for p in range(ptr[i],ptr[i+1]):
            if E[i]<10**8 and E[i]+tw[p]<A[tb[p]]:A[tb[p]]=E[i]+tw[p]
    for k in range(np.searchsorted(dep,t0),len(dep)):
        if not ok[k] or not use[k]:continue
        if on[tid[k]] or A[ca[k]]<=dep[k]:
            on[tid[k]]=True;b=cb[k]
            if arr[k]<A[b]:
                A[b]=arr[k]
                for p in range(ptr[b],ptr[b+1]):
                    if arr[k]+tw[p]<A[tb[p]]:A[tb[p]]=arr[k]+tw[p]
    return A
R=pickle.load(open('../src/reg.pkl','rb'));C=R['C']
idf=[k for k in C if k[:2] in('75','77','78','91','92','93','94','95')]
C2=[k for k in idf if 2.10<C[k][1]<2.65 and 48.72<C[k][2]<49.10]+['CDG'];print('communes',len(C2))
P={k:np.array([C[k][1]*73200,C[k][2]*111300]) for k in C2}
if 'CDG' in P:P['CDG']=np.array([2.5711*73200,49.0042*111300])
acc={k:(lambda d:(np.where(d<1500)[0],np.maximum(60,(d[d<1500]*1.3/1.25)).astype(np.int64)))(np.hypot(*(xy-P[k]).T)) for k in C2}
use=np.ones(len(dep),bool);nob=~rb
def mat(use,nm):
    out=np.full((len(C2),len(C2)),np.nan)
    for i,k in enumerate(C2):
        ii,w=acc[k]
        if len(ii)==0:continue
        L=[]
        for t0 in (27000,27900,28800,29700):
            E=np.full(len(ids),10**9,np.int64);E[ii]=t0+w
            A=csa(len(ids),tid.max()+1,E,ca,cb,dep,arr,tid,ok,use,ptr,tb,tw,t0)
            L.append([ (A[acc[q][0]]+acc[q][1]).min()-t0 if len(acc[q][0]) else 1e9 for q in C2])
        out[i]=np.mean(L,0)
    out[out>4*3600]=np.nan;np.save(nm,out);return out/60
a=mat(use,'pt_tout.npy');b=mat(nob,'pt_sans_b.npy');pickle.dump(C2,open('pt_codes.pkl','wb'))
nx=lambda n:[k for k in C2 if C[k][0]==n][0]
for o_,d_ in (('Aéroport Roissy-CDG','Paris 10e Arrondissement'),('Paris 10e Arrondissement','Aéroport Roissy-CDG'),('Stains','Paris 10e Arrondissement'),('Gonesse','Paris 10e Arrondissement'),('Drancy','Paris 8e Arrondissement'),('La Courneuve','Paris 18e Arrondissement'),('Aulnay-sous-Bois','Paris 5e Arrondissement'),('Le Blanc-Mesnil','Pantin'),('Sarcelles','Pantin')):
    i,j=C2.index(nx(o_)),C2.index(nx(d_));print(o_,'->',d_,round(a[i,j]),'min ; sans RER B',round(b[i,j]))
