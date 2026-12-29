"""Temps prévu des bus entre arrêts, heure par heure (Île-de-France Mobilités, GTFS), sur les 22 sens de lignes déjà rattachés aux rues (preparation/files_attente_v69)."""
import zipfile,csv,io,json,collections,subprocess,datetime,sys
csv.field_size_limit(1<<30);Z=zipfile.ZipFile('data/idfm.zip');lire=lambda n:csv.DictReader(io.TextIOWrapper(Z.open(n),'utf-8-sig'))
HOP=json.load(open('v75/preparation/files_attente_v69/hop.json'));PAIR=collections.defaultdict(set)
for h in HOP: PAIR[(h['x'],h['y'])].add(h['g'])
lig={h['g'].split('/')[0] for h in HOP}
J=datetime.date(2027,1,12);js=J.strftime('%Y%m%d');jj='tuesday'
sv={r['service_id'] for r in lire('calendar.txt') if r[jj]=='1' and r['start_date']<=js<=r['end_date']}
for r in lire('calendar_dates.txt'):
    if r['date']==js: (sv.add if r['exception_type']=='1' else sv.discard)(r['service_id'])
ro={r['route_id']:r['route_short_name'] for r in lire('routes.txt') if r['route_type']=='3' and r['route_short_name'] in lig}
T={r['trip_id']:(ro[r['route_id']]+'/'+r['direction_id']) for r in lire('trips.txt') if r['route_id'] in ro and r['service_id'] in sv}
print('services',len(sv),'courses',len(T))
A={h['x'] for h in HOP}|{h['y'] for h in HOP}
p=subprocess.Popen("unzip -p data/idfm.zip stop_times.txt | grep -F -f data/arr.txt",shell=True,stdout=subprocess.PIPE,text=True) if not open('data/arr.txt','w').write('\n'.join(A)) is None else None
hd=next(csv.reader(io.TextIOWrapper(Z.open('stop_times.txt'),'utf-8-sig')));ix={k:hd.index(k) for k in('trip_id','arrival_time','departure_time','stop_id','stop_sequence')}
S=collections.defaultdict(list);sec=lambda s:sum(int(a)*b for a,b in zip(s.split(':'),(3600,60,1)))
for r in csv.reader(p.stdout):
    if r[ix['trip_id']] in T: S[r[ix['trip_id']]].append((int(r[ix['stop_sequence']]),sec(r[ix['arrival_time']]),sec(r[ix['departure_time']]),r[ix['stop_id']]))
O=collections.defaultdict(lambda:collections.defaultdict(list))
for t,v in S.items():
    v.sort()
    for a,b in zip(v,v[1:]):
        if b[0]==a[0]+1 and T[t] in PAIR.get((a[3],b[3]),()): O[T[t]+'|'+a[3]+'|'+b[3]][a[2]//3600].append(b[1]-a[2])
json.dump({k:{h:[sum(x)/len(x),len(x)] for h,x in v.items()} for k,v in O.items()},open('out/bus_heures.json','w'))
print('paires trouvées',len(O),'sur',len(HOP),'courses/heure',{h:sum(len(v.get(h,[])) for v in O.values()) for h in range(4,25)})
