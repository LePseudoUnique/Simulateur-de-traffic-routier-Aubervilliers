"""Place à végétaliser (v95) : pour chaque tronçon mesuré, distances aux façades et aux limites de propriété tous les 2,5 m, et arbres déjà là.
usage : geometrie.py donnees_page.json dossier_calcul sortie.json [dossier_cache]
Entrée : calcul/largeurs_rues.csv (à compléter à la main : une ligne par lecture). Le reste est téléchargé : bâtiments (IGN, BD TOPO), cadastre (Etalab), arbres (Plaine Commune, OpenStreetMap).
À relancer si une ligne est ajoutée à largeurs_rues.csv. Nécessite shapely et pyproj."""
import csv, gzip, json, math, os, sys, urllib.parse, urllib.request
from pyproj import Transformer
from shapely.geometry import LineString, Point, shape
from shapely import transform
from shapely.strtree import STRtree
P, CAL, SORTIE = sys.argv[1:4]; CACHE = sys.argv[4] if len(sys.argv) > 4 else '/tmp/cache_vegetal'; os.makedirs(CACHE, exist_ok=True)
PAS, PORTEE = 2.5, 15
BB = '48.898,2.360,48.926,2.412'
WFS = 'https://data.geopf.fr/wfs/ows?service=WFS&version=2.0.0&request=GetFeature&typeName=BDTOPO_V3:batiment&outputFormat=application/json&srsName=EPSG:2154&count=5000&sortBy=cleabs&startIndex=%d&bbox=' + BB + ',urn:ogc:def:crs:EPSG::4326'
CAD = 'https://cadastre.data.gouv.fr/data/etalab-cadastre/latest/geojson/communes/93/93001/cadastre-93001-parcelles.json.gz'
ARB = 'https://static.data.gouv.fr/resources/les-arbres-geres-par-plaine-commune/20260528-062637/20260527-plainecommune-arbres-urbains-data.csv'
OSM = 'https://overpass-api.de/api/interpreter?data=' + urllib.parse.quote('[out:json];node[natural=tree](' + BB + ');out;')
def lire(nom, url):
    f = os.path.join(CACHE, nom)
    if not os.path.exists(f):
        with urllib.request.urlopen(url, timeout=180) as r: d = r.read()
        open(f, 'wb').write(d)
    return open(f, 'rb').read()
T = Transformer.from_crs(4326, 2154, always_xy=True); vers = lambda g: transform(g, lambda x, y: T.transform(x, y), interleaved=False)
bat = []
for k in (0, 5000, 10000):
    bat += [shape(f['geometry']) for f in json.loads(lire(f'bat_{k}.json', WFS % k))['features'] if not f['properties'].get('construction_legere')]
bat = [g if g.is_valid else g.buffer(0) for g in bat]
par = [vers(shape(f['geometry'])) for f in json.loads(gzip.decompress(lire('parcelles.json.gz', CAD)))['features']]
par = [g if g.is_valid else g.buffer(0) for g in par]
arb = [T.transform(float(r['long']), float(r['lat'])) for r in csv.DictReader(lire('arbres_pc.csv', ARB).decode('utf-8-sig').splitlines()) if r['commune'] == 'Aubervilliers' and r['long']]
for e in json.loads(lire('arbres_osm.json', OSM))['elements']: arb.append(T.transform(e['lon'], e['lat']))
TB, TP, TA = STRtree(bat), STRtree(par), STRtree([Point(a) for a in arb])
C = json.load(open(P, encoding='utf8'))['cat']; ix = {c['id']: c for c in C}
L = {}
for r in csv.DictReader(open(os.path.join(CAL, 'largeurs_rues.csv'), encoding='utf-8-sig'), delimiter=';'):
    if r['troncon'] not in ix: sys.exit('tronçon inconnu : ' + r['troncon'])
    m = L.setdefault(r['troncon'], [])
    if r['largeur_roulable_m']:
        assert abs(float(r['bord_gauche_m']) - float(r['bord_droit_m']) - float(r['largeur_roulable_m'])) < .06, r
        m.append([float(r['position_sur_le_troncon']), float(r['bord_droit_m']), float(r['bord_gauche_m']), int(r['file_stationnement_a_droite']), int(r['file_stationnement_a_gauche']), float(r['bande_cyclable_m']), 1 if r['lecture'] == 'nette' else 0])
def rayon(arbre, G, p, n, s):
    """distance du point p au premier objet dans la direction s*n, ou -1 si p est dedans"""
    if any(G[i].contains(Point(p)) for i in arbre.query(Point(p))): return -1
    l = LineString([p, (p[0] + s * n[0] * PORTEE, p[1] + s * n[1] * PORTEE)])
    d = [Point(p).distance(G[i].intersection(l)) for i in arbre.query(l) if G[i].intersects(l)]
    return round(min(d), 1) if d else 99
out = {}
for id_, m in L.items():
    if not m: out[id_] = {'m': []}; continue
    l = LineString([T.transform(b, a) for a, b in ix[id_]['coords']]); n = int(l.length // PAS); st = []
    for k in range(n + 1):
        t = min(l.length, k * PAS); a, b = l.interpolate(max(0, t - 1)), l.interpolate(min(l.length, t + 1)); q = l.interpolate(t)
        d = math.hypot(b.x - a.x, b.y - a.y); g = (-(b.y - a.y) / d, (b.x - a.x) / d)
        st.append([rayon(TB, bat, (q.x, q.y), g, -1), rayon(TB, bat, (q.x, q.y), g, 1), rayon(TP, par, (q.x, q.y), g, -1), rayon(TP, par, (q.x, q.y), g, 1)])
    ex = []
    for i in TA.query(l.buffer(12)):
        z = Point(arb[i])
        if l.distance(z) > 12: continue
        t = l.project(z); q, b = l.interpolate(t), l.interpolate(min(l.length, t + .5)); a = l.interpolate(max(0, t - .5))
        o = ((b.x - a.x) * (z.y - q.y) - (b.y - a.y) * (z.x - q.x)) / math.hypot(b.x - a.x, b.y - a.y)
        if not any(math.hypot(t - u, o - v) < 2.5 for u, v in ex): ex.append([round(t, 1), round(o, 1)])
    out[id_] = {'m': sorted(m), 'l': round(l.length, 1), 's': st, 'a': sorted(ex)}
json.dump({'pas': PAS, 'troncons': out}, open(SORTIE, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(out), 'tronçons,', sum(1 for x in out.values() if x['m']), 'mesurés,', sum(len(x.get('a', [])) for x in out.values()), 'arbres existants à moins de 12 m de l\'axe')
