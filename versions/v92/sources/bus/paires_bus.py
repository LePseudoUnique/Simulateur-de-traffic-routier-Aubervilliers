"""Prépare sources/bus/bus_direct.json : pour chaque tronçon entre deux arrêts, les brins du réseau actuel, et par ligne le temps de nuit et le retard habituel (horaires IDFM du 25/12/2026, v69).
Les brins sont retrouvés par la position de leurs deux bouts : à relancer quand le réseau change. usage : paires_bus.py donnees_v69.json donnees_page.json preparation/files_attente_v69 sortie.json"""
import json, sys, math
A, B = [json.load(open(p, encoding='utf8'))['sim'] for p in sys.argv[1:3]]; F = sys.argv[3] + '/'
xy = lambda S, n: (S['nodes'][n][0] * 111195, S['nodes'][n][1] * 73100)
G = {}
for i, e in enumerate(B['edges']):
    if e[13] >= 0: G.setdefault((round(xy(B, e[0])[0] / 20), round(xy(B, e[0])[1] / 20)), []).append(i)
def brin(k):
    e = A['edges'][k]; a, b = xy(A, e[0]), xy(A, e[1]); x, y = round(a[0] / 20), round(a[1] / 20)
    l = [(math.dist(a, xy(B, B['edges'][i][0])) + math.dist(b, xy(B, B['edges'][i][1])) + abs(B['edges'][i][4] - e[4]), i) for dx in (-1, 0, 1) for dy in (-1, 0, 1) for i in G.get((x + dx, y + dy), [])]
    return min(l)[1] if l and min(l)[0] < 15 else None
H = json.load(open(F + 'hop.json')); R = {r['g']: r for r in json.load(open(F + 'obs.json'))}
P = []; perdu = tot = 0
for h in H:
    o = {}
    for k, m in h['brins'].items():
        tot += m; i = brin(int(k))
        if i is None: perdu += m
        else: o[i] = o.get(i, 0) + m
    P.append([h['g'], h['x'].split(':')[1], h['y'].split(':')[1], h['m'], sorted(o)])
json.dump(dict(paires=P, lignes={g: dict(m=sum(p[3] for p in P if p[0] == g), nuit=round(r['nuit']), k=r['arrets'], peak=round(r['pointe']), offpeak=round(r['creuse']), hpm=round(max(0, r['matin'])), hps=round(max(0, r['soir']))) for g, r in R.items()}), open(sys.argv[4], 'w', encoding='utf8'), separators=(',', ':'))
print(f'{len(P)} tronçons, {100 * perdu / tot:.1f} % de la longueur sans brin actuel')
