"""Écart entre arbres d'alignement à Aubervilliers (v95). usage : ecart_arbres.py arbres_pc.csv (fichier de Plaine Commune, voir geometrie.py)
Pour chaque arbre : moyenne des distances au voisin le plus proche et au premier voisin de l'autre côté, s'ils sont alignés et à moins de 30 m."""
import csv, sys
import numpy as np
from pyproj import Transformer
T = Transformer.from_crs(4326, 2154, always_xy=True)
r = [x for x in csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')) if x['commune'] == 'Aubervilliers' and x['typologie_espace_vert_aitf'].startswith('13')]
X = np.array([T.transform(float(x['long']), float(x['lat'])) for x in r])
d = np.hypot(*(X[:, None] - X[None]).transpose(2, 0, 1)); d[np.arange(len(X)), np.arange(len(X))] = 1e9
o = []
for i in range(len(X)):
    j = np.argsort(d[i])[:8]; u = (X[j] - X[i]) / d[i][j][:, None]
    z = [k for k, v in zip(j, u) if v @ u[0] < -.9]
    if z and d[i][j[0]] > 1.5 and d[i][z[0]] < 30: o.append((d[i][j[0]] + d[i][z[0]]) / 2)
print(len(X), 'arbres,', len(o), 'dans un alignement. Quartiles :', np.percentile(o, [25, 50, 75]).round(1))
