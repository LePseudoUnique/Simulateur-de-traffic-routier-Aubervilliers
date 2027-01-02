"""Bruit du trafic : ce que chaque façade « entend » de chaque tronçon, passages de bus, niveau de la carte officielle, adresses par tronçon.
usage : geometrie.py donnees_page.json calcul/bruit_parametres.json bruit/rues.json [dossier_cache]
Aucun niveau de bruit n'est calculé ici : la page le calcule à partir du trafic affiché. À relancer si le réseau, les bâtiments, les adresses ou les horaires de bus changent, ou « propagation » dans les paramètres.
Téléchargé : bâtiments (IGN, BD TOPO), carte du bruit routier 2022 (Bruitparif, Licence Ouverte 2.0). Nécessite shapely, pyproj, numpy et pillow. Environ une minute."""
import collections, datetime, io, json, math, os, re, sys, unicodedata, urllib.request
import numpy as np, shapely
from PIL import Image
from pyproj import Transformer
from shapely.geometry import LineString, Point, shape
P, PAR, SORTIE = sys.argv[1:4]; CACHE = sys.argv[4] if len(sys.argv) > 4 else '/tmp/cache_bruit'; os.makedirs(CACHE, exist_ok=True)
d = json.load(open(P, encoding='utf8')); R = json.load(open(PAR, encoding='utf8')); G = R['propagation']; E, N, C = d['sim']['edges'], d['sim']['nodes'], d['cat']
T = Transformer.from_crs(4326, 2154, always_xy=True); M = Transformer.from_crs(2154, 3857, always_xy=True); W = Transformer.from_crs(4326, 3857, always_xy=True)
HZ, REC, POR, MAX, REFL = G['hauteur_m'], G['recul_m'], G['portee_m'], G['facade_max_m'], 1 - G['absorption_facade']
def lire(nom, url):
    f = os.path.join(CACHE, nom)
    if not os.path.exists(f):
        with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'}), timeout=180) as r: o = r.read()
        open(f, 'wb').write(o)
    return open(f, 'rb').read()
# tronçons : tous ceux où l'on roule font du bruit, ceux de la ville reçoivent un niveau
brins = collections.defaultdict(list)
for e in E:
    if e[13] >= 0: brins[e[13]].append(e)
L = {i: LineString([T.transform(b, a) for a, b in C[i]['coords']]) for i in brins}
ville = [i for i in sorted(brins) if all(N[e[0]][2] and N[e[1]][2] for e in brins[i])]
assert len(ville) > 300, 'nœuds de la ville introuvables'
la = [p[0] for i in ville for p in C[i]['coords']]; lo = [p[1] for i in ville for p in C[i]['coords']]; BOX = (min(la) - .003, min(lo) - .004, max(la) + .003, max(lo) + .004)
# bâtiments
bat, k = [], 0
while True:
    f = json.loads(lire(f'bat_{k}.json', 'https://data.geopf.fr/wfs/ows?service=WFS&version=2.0.0&request=GetFeature&typeName=BDTOPO_V3:batiment&outputFormat=application/json&srsName=EPSG:2154&count=5000&sortBy=cleabs&startIndex=%d&bbox=%.4f,%.4f,%.4f,%.4f,urn:ogc:def:crs:EPSG::4326' % (k, *BOX)))['features']
    bat += [shape(x['geometry']) for x in f if not x['properties'].get('construction_legere')]
    if len(f) < 5000: break
    k += 5000
bat = [g if g.is_valid else g.buffer(0) for g in bat]; TB = shapely.STRtree(bat)
# points de réception : 2 m devant la façade, des deux côtés, tous les 10 m
def facade(x, y, nx, ny):
    ray = LineString([(x, y), (x + nx * MAX, y + ny * MAX)]); r = [Point(x, y).distance(bat[j].intersection(ray)) for j in TB.query(ray, predicate='intersects')]
    return min(r) if r else None
def coupe(l, t):
    a, b, q = l.interpolate(max(0, t - 1)), l.interpolate(min(l.length, t + 1)), l.interpolate(t); z = math.hypot(b.x - a.x, b.y - a.y) or 1
    return q.x, q.y, -(b.y - a.y) / z, (b.x - a.x) / z
S, own = [], []
for j, l in L.items():
    n = max(1, round(l.length / G['pas_source_m']))
    for k in range(n): q = l.interpolate((k + .5) * l.length / n); S.append((q.x, q.y, l.length / n)); own.append(j)
S, own = np.array(S), np.array(own); TS = shapely.STRtree(shapely.points(S[:, :2]))
# carte officielle : la couleur de chaque pixel donne une tranche de 5 dB
COUL = [((150, 0, 100), 77.5), ((213, 0, 255), 72.5), ((255, 0, 0), 67.5), ((255, 170, 0), 62.5), ((255, 255, 0), 57.5), ((185, 255, 115), 52.5), ((85, 255, 0), 47.5), ((76, 200, 0), 42.5)]
RES = 3; x0, y0 = (int(v) for v in W.transform(BOX[1], BOX[0])); x1, y1 = W.transform(BOX[3], BOX[2]); LA, HA = int((x1 - x0) / RES), int((y1 - y0) / RES)
img = np.array(Image.open(io.BytesIO(lire('bruitparif_lden.png', f'https://raster.bruitparif.fr/mapproxy/service?service=WMS&request=GetMap&layers=CSB4_w4echConso_Route_A_Lden&styles=&format=image%2Fpng&transparent=true&version=1.1.1&width={LA}&height={HA}&srs=EPSG%3A3857&bbox={x0},{y0},{x0 + LA * RES},{y0 + HA * RES}'))).convert('RGBA')).astype(int)
q = ((img[:, :, None, :3] - np.array([c for c, _ in COUL])[None, None]) ** 2).sum(-1); OFF = np.array([v for _, v in COUL])[q.argmin(-1)]; OFF[(img[:, :, 3] < 128) | (q.min(-1) > 900)] = np.nan
def officiel(x, y):
    X, Y = M.transform(x, y); c, r = int((X - x0) / RES), int((y0 + HA * RES - Y) / RES); return OFF[r, c] if 0 <= r < HA and 0 <= c < LA else np.nan
# passages de bus par période, le jour choisi
BA = d['busAnimes']; d0 = datetime.date.fromisoformat(BA['du']); d1 = datetime.date.fromisoformat(BA['au']); jour = datetime.date.fromisoformat(R['bus']['jour'])
if not d0 < jour <= d1: jour = next(x for x in (d0 + datetime.timedelta(i) for i in range(1, 9)) if x.weekday() == 1); print('jour des bus hors des horaires, remplacé par', jour)
bit = (jour - d0).days; JX = [int(h, 16) for h in BA['jeux']]; TR = []
for t in BA['traces']:
    a = b = 0; p = []
    for k in range(0, len(t), 2): a += t[k]; b += t[k + 1]; p.append(T.transform(b / 1e5, a / 1e5))
    TR.append(LineString(p))
def suit(tr, l):
    """le tracé du bus passe-t-il dans ce tronçon ? à moins de 14 m et dans la même direction, sur 2 points sur 3"""
    n = 0
    for f in (.2, .5, .8):
        p = l.interpolate(f, normalized=True); s = tr.project(p)
        if tr.distance(p) > 14: continue
        u, v = tr.interpolate(max(0, s - 3)), tr.interpolate(min(tr.length, s + 3)); a, b = l.interpolate(max(0, f * l.length - 3)), l.interpolate(min(l.length, f * l.length + 3)); g, h = (v.x - u.x, v.y - u.y), (b.x - a.x, b.y - a.y)
        n += abs(g[0] * h[0] + g[1] * h[1]) / ((math.hypot(*g) * math.hypot(*h)) or 1) > .85
    return n >= 2
per = [(p['de'], p['a']) for p in R['periodes']]; dans = lambda h, a, b: a <= h < b if a < b else h >= a or h < b
bus = collections.defaultdict(lambda: [0, 0, 0]); SU = {}
for p in BA['trajets']:
    if p['s'] not in SU: SU[p['s']] = [i for i in L if suit(TR[p['s']], L[i])]
    n = [0, 0, 0]
    for x in p['h']:
        if JX[x[2]] >> bit & 1: n[next(k for k, (a, b) in enumerate(per) if dans((x[0] + 10) % 1440 // 60, a, b))] += 1
    for i in SU[p['s']]:
        for k in range(3): bus[i][k] += n[k]
# adresses : même rue si possible, sinon la plus proche
nor = lambda s: re.sub('[^a-z0-9]+', ' ', unicodedata.normalize('NFD', s.lower().replace('œ', 'oe')).encode('ascii', 'ignore').decode()).strip()
noms = collections.defaultdict(list)
for i in ville:
    for x in C[i]['nom'].split(' / '): noms[nor(x)].append(i)
VL = [L[i] for i in ville]; TV = shapely.STRtree(VL); adr = collections.Counter(); loin = 0
for nom, l in d['adresses']['rues']:
    for _, a, o in l:
        p = Point(T.transform(2.36 + o / 1e5, 48.9 + a / 1e5)); m = min(((L[i].distance(p), i) for i in noms.get(nor(nom), [])), default=(1e9, 0))
        if m[0] > 150: k = TV.nearest(p); m = (VL[k].distance(p), ville[k])
        if m[0] > 150: loin += 1
        else: adr[m[1]] += 1
# facteurs : niveau reçu = 10 log de la somme, sur les tronçons visibles, de facteur x puissance par mètre
out, liens = {}, 0
for i in ville:
    l = L[i]; n = max(1, round(l.length / G['pas_facade_m'])); rec, of = [], []
    K = [coupe(l, (k + .5) * l.length / n) for k in range(n)]
    for x, y, nx, ny in K:
        f = [facade(x, y, s * nx, s * ny) for s in (-1, 1)]
        for s, a, b in ((-1, *f), (1, f[1], f[0])):
            if a is None or a < REC + 1: continue
            ux, uy = s * nx, s * ny; rec.append((x + ux * (a - REC), y + uy * (a - REC), (x - ux * (2 * b + a - REC), y - uy * (2 * b + a - REC)) if b else None, ux, uy, x, y, b))
    fac = int(bool(rec))
    if fac: of = [officiel(r[0], r[1]) for r in rec]
    else: rec = [(x + s * nx * G['sans_facade_m'], y + s * ny * G['sans_facade_m'], None, s * nx, s * ny, x, y, None) for x, y, nx, ny in K for s in (-1, 1)]
    Z = collections.Counter()
    for rx, ry, m, nx, ny, x, y, b in rec:
        c = TS.query(Point(rx, ry), predicate='dwithin', distance=POR); rays = shapely.linestrings(np.stack([np.tile([rx, ry], (len(c), 1)), S[c, :2]], 1)); vis = np.ones(len(c), bool); vis[np.unique(TB.query(rays, predicate='intersects')[0])] = False
        w = S[c, 2] / (2 * math.pi * ((S[c, 0] - rx) ** 2 + (S[c, 1] - ry) ** 2 + HZ * HZ))
        if m: w = w + np.where(-((S[c, 0] - x) * nx + (S[c, 1] - y) * ny) < b, REFL * S[c, 2] / (2 * math.pi * ((S[c, 0] - m[0]) ** 2 + (S[c, 1] - m[1]) ** 2 + HZ * HZ)), 0)
        for j, z in zip(own[c[vis]], w[vis]): Z[int(j)] += float(z)
    s = sum(Z.values()); g = {j: z / len(rec) for j, z in Z.items() if z > .003 * s}; liens += len(g); of = [v for v in of if v == v]
    out[i] = {'f': fac, 'g': g, 'o': round(float(np.mean(of)), 1) if of else None, 'a': adr[i]}
ids = sorted(set(out) | set(bus) | {j for x in out.values() for j in x['g']}); rang = {i: k for k, i in enumerate(ids)}
json.dump({'note': "Écrit par geometrie.py, ne pas modifier à la main. ids : tronçons. rues : f = façade trouvée, g = [tronçon entendu, facteur x 100 000], o = moyenne de la carte officielle en dB (Bruitparif 2022, Licence Ouverte 2.0), a = adresses. bus : passages le jour, le soir, la nuit.",
  'jour_bus': str(jour), 'ids': [C[i]['id'] for i in ids], 'rues': {rang[i]: {**x, 'g': [[rang[j], float(f'{z * 1e5:.3g}')] for j, z in sorted(x['g'].items(), key=lambda t: -t[1])]} for i, x in out.items()}, 'bus': {rang[i]: b for i, b in sorted(bus.items()) if sum(b)}},
  open(SORTIE, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'tronçons,', liens, 'liens,', sum(1 for x in out.values() if not x['f']), 'sans façade,', sum(adr.values()), 'adresses,', loin, 'loin de toute rue,', len(bus), 'tronçons avec bus,', round(os.path.getsize(SORTIE) / 1e3), 'ko')
