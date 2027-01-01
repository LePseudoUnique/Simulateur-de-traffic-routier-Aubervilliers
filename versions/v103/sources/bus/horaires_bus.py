"""Prépare sources/bus/bus_animes.json : tracés, arrêts et horaires publiés de toutes les lignes de bus qui s'arrêtent à Aubervilliers.
Rien n'est écrit à la main : relancer ce fichier avec un horaire plus récent met à jour lignes, trajets, arrêts, couleurs et heures.
Source : Île-de-France Mobilités, GTFS, https://eu.ftp.opendatasoft.com/stif/GTFS/IDFM-gtfs.zip (environ 150 Mo, valable 30 jours).
usage : horaires_bus.py IDFM-gtfs.zip donnees_page.json sortie.json [arrets_du_relais.json]   (Python 3 seul, environ 1 minute)"""
import collections, csv, datetime, io, json, math, sys, zipfile
GTFS, PAGE, SORTIE = sys.argv[1:4]
MARGE = (0.0045, 0.0065)  # les bus sont suivis jusqu'à environ 500 m autour de la ville
SIMPLE = 3.0              # un tracé simplifié reste à moins de 3 m du tracé publié
Z = zipfile.ZipFile(GTFS)
def lire(n):
    r = csv.reader(io.TextIOWrapper(Z.open(n), 'utf-8-sig')); return next(r), r
def lignes(n):
    h, r = lire(n); return (dict(zip(h, x)) for x in r)
VILLE = json.load(open(PAGE, encoding='utf8'))['comm']
BO = [min(p[0] for p in VILLE) - MARGE[0], min(p[1] for p in VILLE) - MARGE[1], max(p[0] for p in VILLE) + MARGE[0], max(p[1] for p in VILLE) + MARGE[1]]
def dans(la, lo):
    c = False; j = VILLE[-1]
    for i in VILLE:
        if (i[1] > lo) != (j[1] > lo) and la < (j[0] - i[0]) * (lo - i[1]) / (j[1] - i[1]) + i[0]: c = not c
        j = i
    return c
XY = lambda la, lo: ((lo - 2.385) * 73100, (la - 48.91) * 111195)

A = {s['stop_id']: (s['stop_name'], float(s['stop_lat'] or 0), float(s['stop_lon'] or 0)) for s in lignes('stops.txt') if s['location_type'] in ('', '0')}
VUS = {s for s, v in A.items() if dans(v[1], v[2])}
R = {r['route_id']: r for r in lignes('routes.txt') if r['route_type'] == '3'}
T = {t['trip_id']: t for t in lignes('trips.txt') if t['route_id'] in R}
h, r = lire('stop_times.txt'); it, ia, iq, id_ = (h.index(k) for k in ('trip_id', 'stop_id', 'stop_sequence', 'departure_time'))
G = {}; cour = None; tamp = []
def finir():
    if tamp and any(x[ia] in VUS for x in tamp): G[cour] = sorted((int(x[iq]), x[ia], x[id_]) for x in tamp)
for x in r:                      # le fichier est groupé par course : une seule lecture suffit
    if x[it] != cour: finir(); cour, tamp = x[it], []
    if x[it] in T: tamp.append(x)
finir()
utile = {T[t]['shape_id'] for t in G}; SH = collections.defaultdict(list)
for s in lignes('shapes.txt'):
    if s['shape_id'] in utile: SH[s['shape_id']].append((int(s['shape_pt_sequence']), float(s['shape_pt_lat']), float(s['shape_pt_lon'])))

# jours de service : un bit par date
cal = list(lignes('calendar.txt')); D = lambda s: datetime.date(int(s[:4]), int(s[4:6]), int(s[6:]))
d0, d1 = min(D(c['start_date']) for c in cal), max(D(c['end_date']) for c in cal); N = (d1 - d0).days + 1
SV = collections.defaultdict(int); JS = 'monday tuesday wednesday thursday friday saturday sunday'.split()
for c in cal:
    for k in range(N):
        j = d0 + datetime.timedelta(k)
        if D(c['start_date']) <= j <= D(c['end_date']) and c[JS[j.weekday()]] == '1': SV[c['service_id']] |= 1 << k
for c in lignes('calendar_dates.txt'):
    k = (D(c['date']) - d0).days
    if 0 <= k < N: SV[c['service_id']] = SV[c['service_id']] | 1 << k if c['exception_type'] == '1' else SV[c['service_id']] & ~(1 << k)

def simplifier(P, tol):          # Douglas-Peucker
    garde = {0, len(P) - 1}; pile = [(0, len(P) - 1)]
    while pile:
        a, b = pile.pop(); (ax, ay), (bx, by) = P[a], P[b]; dx, dy = bx - ax, by - ay; q = dx * dx + dy * dy; m = (0, 0)
        for i in range(a + 1, b):
            u = max(0, min(1, ((P[i][0] - ax) * dx + (P[i][1] - ay) * dy) / q)) if q else 0
            m = max(m, (math.hypot(P[i][0] - ax - u * dx, P[i][1] - ay - u * dy), i))
        if m[0] > tol: garde.add(m[1]); pile += [(a, m[1]), (m[1], b)]
    return sorted(garde)
def tracer(s):
    L = [(a, b) for _, a, b in sorted(SH[s])]; L = [L[i] for i in simplifier([XY(*p) for p in L], SIMPLE)]
    L = [(round(a * 1e5), round(b * 1e5)) for a, b in L]
    return [p for i, p in enumerate(L) if not i or p != L[i - 1]]
def placer(L, S):                # distance de chaque arrêt le long du tracé, sans jamais revenir en arrière
    P = [XY(a / 1e5, b / 1e5) for a, b in L]; C = [0]
    for a, b in zip(P, P[1:]): C.append(C[-1] + math.dist(a, b))
    K = []
    for s in S:
        x, y = XY(*A[s][1:]); K.append([])
        for i, (a, b) in enumerate(zip(P, P[1:])):
            dx, dy = b[0] - a[0], b[1] - a[1]; u = max(0, min(1, ((x - a[0]) * dx + (y - a[1]) * dy) / ((dx * dx + dy * dy) or 1)))
            K[-1].append((C[i] + u * (C[i + 1] - C[i]), math.hypot(a[0] + u * dx - x, a[1] + u * dy - y)))
        K[-1] = sorted(k for k in K[-1] if k[1] < 60) or [min(K[-1], key=lambda k: k[1])]
    M = [[(k[1], None) for k in K[0]]]   # programmation dynamique : le plus près possible, dans l'ordre
    for p, k in zip(K, K[1:]):
        l = []
        for d, e in k:
            z = [(M[-1][j][0], j) for j in range(len(p)) if p[j][0] <= d + .5]
            l.append((min(z)[0] + e, min(z)[1]) if z else (1e9, 0))
        M.append(l)
    j = min(range(len(M[-1])), key=lambda j: M[-1][j][0]); tot = M[-1][j][0]; o = []
    for i in range(len(K) - 1, -1, -1): o.append(K[i][j]); j = M[i][j][1]
    assert tot < 1e8, S
    return [round(k[0]) for k in o[::-1]], max(k[1] for k in o)

lg, arr, tra, par, sorties = {}, {}, {}, {}, []
minute = lambda s: int(s[:-6]) * 60 + int(s[-5:-3]) + (int(s[-2:]) >= 30)
B36 = '0123456789abcdefghijklmnopqrstuvwxyz'
for t, l in G.items():
    e = [i for i, x in enumerate(l) if BO[0] < A[x[1]][1] < BO[2] and BO[1] < A[x[1]][2] < BO[3]]
    if not SV[T[t]['service_id']]: continue
    a, b = max(0, e[0] - 1), min(len(l) - 1, e[-1] + 1); m = l[a:b + 1]
    k = (T[t]['route_id'], T[t]['shape_id'], T[t]['trip_headsign'] if T[t]['trip_headsign'] not in ('', 'Aller', 'Retour') else A[l[-1][1]][0], a > 0, b < len(l) - 1, tuple(x[1] for x in m))
    H = [minute(x[2]) for x in m]; assert max((y - x for x, y in zip(H, H[1:])), default=0) < 36 and H == sorted(H), t
    p = ''.join(B36[y - x] for x, y in zip(H, H[1:]))
    if len(m) > 1: par.setdefault(k, collections.defaultdict(int))[H[0], p] |= SV[T[t]['service_id']]
jeux = {}; ecart = 0; P = []
for k in sorted(par, key=lambda k: (R[k[0]]['route_short_name'], T[next(iter(G))]['trip_id'], -len(par[k]))):
    rid, sid, dest, av, ap, st = k; r = R[rid]; n = r['route_short_name']
    lg.setdefault(n, dict(id=rid.split(':')[1], c='#' + (r['route_color'] or '666666'), t='#' + (r['route_text_color'] or 'ffffff')))
    if sid not in tra: tra[sid] = tracer(sid)
    d, w = placer(tra[sid], st); ecart = max(ecart, w); pf = {}; h = []
    for s in st: arr.setdefault(s.split(':')[1], [A[s][0], round(A[s][1], 5), round(A[s][2], 5), int(s in VUS)])
    for (h0, p), b in sorted(par[k].items()): h.append([h0, pf.setdefault(p, len(pf)), jeux.setdefault(b, len(jeux))])
    P.append(dict(l=n, v=dest, s=sid, a=[s.split(':')[1] for s in st], d=d, av=int(av), ap=int(ap), p=list(pf), h=h))
S = list(tra)
for p in P: p['s'] = S.index(p['s'])
def delta(L):
    o = list(L[0])
    for a, b in zip(L, L[1:]): o += [b[0] - a[0], b[1] - a[1]]
    return o
# semaine de référence, quand la date demandée n'est plus couverte : la semaine pleine qui a le plus de courses
def nb(k): return sum(1 for p in P for x in p['h'] if list(jeux)[x[2]] >> k & 1)
lundis = [k for k in range(N - 6) if (d0 + datetime.timedelta(k)).weekday() == 0]; sem = max(lundis, key=lambda k: sum(nb(k + i) for i in range(7)))
# les lignes ne publient pas toutes 30 jours : la date de fin est la dernière avant une chute de plus de moitié face au même jour de la semaine de référence
rf = lambda k: nb(sem + (k - sem) % 7); fin = max(k for k in range(sem, N) if all(nb(i) >= .5 * rf(i) for i in range(sem, k + 1))); deb = min(k for k in range(sem + 1) if all(nb(i) >= .5 * rf(i) for i in range(k, sem + 1)))
O = dict(source='Île-de-France Mobilités, horaires publiés (GTFS)', du=str(d0), au=str(d1), valable=[deb, fin], semaine=sem, lignes=lg, arrets=arr, traces=[delta(tra[s]) for s in S], jeux=[format(b, 'x') for b in jeux], trajets=P)
json.dump(O, open(SORTIE, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(lg), 'lignes', sorted(lg), len(arr), 'arrêts', len(S), 'tracés', len(P), 'trajets', sum(len(p['h']) for p in P), 'passages', 'du', d0, 'au', d1, 'valable du', d0 + datetime.timedelta(deb), 'au', d0 + datetime.timedelta(fin), 'semaine', d0 + datetime.timedelta(sem), 'arrêt le plus loin de son tracé : %.0f m' % ecart)
print({k: len(json.dumps(v, ensure_ascii=False, separators=(',', ':'))) for k, v in O.items()})
print('courses par jour', [nb(k) for k in range(N)])
if len(sys.argv) > 4:            # arrêts à garder par le relais, dans et autour de la ville
    L = json.load(open(sys.argv[4])); json.dump({n: sorted({a for p in P if p['l'] == n for a in p['a']}) for n in L}, open(sys.argv[4].replace('lignes', 'arrets'), 'w'), separators=(',', ':'))
