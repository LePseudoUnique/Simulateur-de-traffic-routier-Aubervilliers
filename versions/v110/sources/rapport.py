"""Écrit le rapport de validation et de robustesse (v93). usage : rapport.py     (après robustesse_bilan.js ; lancé par construire.sh)
Tous les nombres viennent des fichiers calculés, aucun n'est écrit à la main."""
import json, os, statistics as st
H = os.path.dirname(os.path.abspath(__file__)) + '/'
B = json.load(open(H + 'robustesse/bilan.json', encoding='utf8')); d = json.load(open(H + 'donnees_page.json', encoding='utf8')); P = d['notes']['points']
f = lambda x, n=0: f'{x:,.{n}f}'.replace(',', ' ').replace('.', ',')
pc = lambda x, n=1: ('+' if x > 0 else '-' if x < 0 else '') + f(abs(x), n if abs(x) < 10 else 0) + ' %'
T = lambda h, l: '| ' + ' | '.join(h) + ' |\n|' + '---|' * len(h) + '\n' + '\n'.join('| ' + ' | '.join(str(c) for c in r) + ' |' for r in l) + '\n'
V = {v['id']: v['court'] for v in d['variantes']['liste']}; nf = len(d['plan']['filtres']); ne = sum(1 for x in d['plan']['filtres'] if x.get('e'))
NOM = {'1': V['1'], '4': f'{ne} filtres', '5': f'{ne} filtres + 20 km/h', '2': f'{nf} filtres', '3': f'{nf} filtres + 20 km/h', 'r': 'Projet République seul', 'rien': 'Ne rien changer', 'egal': 'Pas départagés'}
HYP = {'dem': 'trajets qui disparaissent', 'elas': "conducteurs qui renoncent quand la route s'allonge", 'niv': 'report vers le vélo', 'part': 'part de transit', 'k': 'nombre de voitures', 'cap': 'capacité des rues et des feux', 'cong': 'effet des bouchons', 'gps': 'transit guidé par GPS', 'fond': 'trafic régional', 'l15': 'métro 15'}
VAL = {'dem': {'aucune': 'aucun', 'moderee': 'publié', 'forte': 'beaucoup'}, 'part': {'null': '21 %', '30t': '30 %', '50t': '50 %'}, 'fond': {'0': 'publié', '1': 'v72'}, 'l15': {'0': 'non ouvert', '1': 'ouvert'}}
val = lambda h, v: VAL.get(h, {}).get(v, {'bas': 'bas', 'moyen': 'moyen', 'haut': 'haut'}.get(v, v))
C = B['cas']; o = []
geh = lambda p: p['geh']; ab = lambda p: abs(p['mod'] - p['obs']); re = lambda p: 100 * ab(p) / p['obs']
def ligne(n, l): return [n, len(l), f(sum(p['obs'] for p in l)), f(sum(p['mod'] for p in l)), f(st.median(map(ab, l))), pc(100 * (sum(p['mod'] for p in l) / sum(p['obs'] for p in l) - 1)), f(st.median(map(re, l))) + ' %', f(st.median(map(geh, l)), 1), f"{sum(geh(p) < 5 for p in l)} sur {len(l)}"]
et = [p for p in P if p['nat'] == 'etude']; r = [p for p in P if p['nat'] == 'compte']; struct = lambda p: d['cat'][p['cat']].get('struct')
o.append(f"""# Rapport de validation et de robustesse

Écrit automatiquement par `sources/rapport.py`. Heure de pointe moyenne. Aucun trafic n'a été multiplié pour ressembler aux comptages.

## 1. Le modèle face aux chiffres disponibles

**Données insuffisantes pour une vraie validation.** Il y a {len(r)} comptages réels, sur trois avenues, tous utilisés pour le réglage. Les {len(et)} autres volumes viennent d'un autre modèle, celui de Systra. Tous datent d'avant la fermeture de l'avenue de la République.

""" + T(['Points', 'Nombre', 'Observé, total/h', 'Simulé, total/h', 'Écart médian/h', 'Écart total', 'Écart médian', 'GEH médian', 'GEH sous 5'], [
    ligne('Comptages réels (réglage)', r), ligne('Systra, utilisés pour le réglage', [p for p in et if p['reg']]), ligne('Systra, non utilisés', [p for p in et if not p['reg']]),
    ligne('Grands axes', [p for p in P if struct(p)]), ligne('Autres rues', [p for p in P if not struct(p)])]) + "\nDétail par point : `fiabilite_par_comptage.csv`.\n")
ca = [p for p in P if p.get('gc') is not None]
o.append(f"""
### Test « route cachée »

On retire du réglage tous les chiffres d'un axe entier, puis le modèle les devine. {len(ca)} points. **Ce test date de la v83 et n'a pas été refait** : il faut relancer tout le réglage en Python, un tirage seulement a été fait.

""" + T(['Rue', 'Nature', 'Observé/h', 'Deviné/h', 'Écart', 'GEH'], [[p['rue'] + ', vers ' + p['vers'], 'compté' if p['nat'] == 'compte' else 'étude', p['obs'], p['cache'], pc(100 * (p['cache'] / p['obs'] - 1)), f(p['gc'], 1)] for p in ca]) +
f"\nÉcart médian : {f(st.median(100 * abs(p['cache'] / p['obs'] - 1) for p in ca))} %.\n")
o.append("""
### Quels indicateurs utiliser

- **GEH** : il vaut pour des volumes par heure. Il ne doit pas être calculé sur des volumes par jour, sinon il paraît trop mauvais. Les comptages par jour sont ramenés à l'heure avec 7 % de la journée, d'après deux avenues d'Aubervilliers.
- **Écart en pourcentage** : utile sur les grands axes, trompeur dans une rue presque vide.
- **Écart en voitures** : à lire en premier dans les petites rues.
""")
o.append("\n## 2. Part de transit : ce que disent les comptages\n\nLa part de transit n'est pas mesurée. Quatre valeurs ont été essayées, puis le transit réglé à nouveau. Moyenne de 5 tirages.\n\n" + T(['Transit, part des voitures', 'Trajets locaux/h', 'Comptages réels, volume', 'GEH sous 5', 'Points du réglage, volume', 'GEH sous 5', 'Autres points, volume', 'GEH sous 5', 'Entrées / sorties de la ville par heure'],
    [[f(p['part']) + ' %' + (' (publié)' if p['id'] == 'base' else ''), f(p['locaux'])] + [x for g in ('compte', 'reg', 'val') for x in ('× ' + f(p[g]['vol'], 2), f(p[g]['bon'], 1) + ' sur ' + str(p[g]['n']))] + [f(p['portes'][0]) + ' / ' + f(p['portes'][1])] for p in sorted(B['part'], key=lambda p: p['id'] != 'base')]) +
    "\n- Les trajets locaux ne bougent pas dans les lignes à 6 888 trajets : même nombre, mêmes départs, mêmes arrivées.\n- Dans les autres lignes, ils sont réduits pour garder le même total de voitures.\n- " + d['partTransit']['lecture'] + "\n")
def rangs(ids): return T(['Hypothèse', 'Classement, du plus fort recul du transit au plus faible', 'Premier net'], [[u['nom'], ', '.join(NOM[c] for c in u['rang']), NOM.get(u['premier'], 'non') if u['premier'] else 'non'] for u in B['un'] if u['id'] in ids])
o.append("\n### Effet des plans selon la part de transit\n\nTransit dans les rues de quartier, puis communes voisines (kilomètres hors autoroutes).\n\n" + T(['Hypothèse'] + [NOM[c] for c in C], [[u['nom']] + [f"{pc(u['c'][c]['q'][0])} ± {f(u['c'][c]['q'][1])}, voisines {pc(u['c'][c]['ext'][0])}" for c in C] for u in B['un'] if u['id'] in ('base', 't30', 't50', 't70', 't30t', 't50t', 't70t')]) + '\n' + rangs(('base', 't30', 't50', 't70', 't30t', 't50t', 't70t')))
o.append("\n## 3. Trajets qui disparaissent\n\nTrajets par heure. Chaque trajet n'est compté qu'une fois : contourner n'est pas disparaître.\n\n")
LAB = {'aucune': 'aucun', 'base': 'réglage publié', 'forte': 'beaucoup'}
o.append(T(['Plan', 'Hypothèse', 'Transit de quartier', 'Transit : contourne', 'Transit : disparaît', 'Locaux : vélo', 'Locaux : bus', 'Locaux : renonce ou change de mode'],
    [[NOM[c], LAB[i], pc(100 * (x['kmQuartier']['apres'] / x['kmQuartier']['avant'] - 1)), f(x['transit']['contournent'] - x['transit']['reviennent']), f(sum(x['transit']['retires'].values())), f(x['local']['retires']['velo']), f(x['local']['retires']['bus']), f(x['local']['retires']['retrait'])] for c in C for i in ('aucune', 'base', 'forte') for x in [B['dec'][i][c]]]))
o.append(f"\n« Beaucoup » : au moins {f(100 * d['sim']['params']['evap_forte'])} % des trajets qui passaient par une rue fermée ou inversée. C'est le double de la médiane publiée (11 %). Ce n'est pas une mesure.\n")
o.append(f"\n## 4. {B['n_combi']} combinaisons d'hypothèses\n\nToutes les hypothèses changent ensemble, sur les mêmes 5 tirages. Une fréquence n'est pas une probabilité.\n\n" + T(['Plan', 'Transit, réglage publié', 'Transit, 8 combinaisons sur 10', 'Extrêmes', 'Durée en ville, publié', '8 sur 10', 'Extrêmes'],
    [[NOM[c], f"{pc(B['base'][c]['q'][0])} ± {f(B['base'][c]['q'][1], 1)}", f"{pc(m['q'][0])} à {pc(m['q'][2])}", f"{pc(m['q'][3])} à {pc(m['q'][4])}", f"{pc(B['base'][c]['int'][0])} ± {f(B['base'][c]['int'][1], 1)}", f"{pc(m['int'][0])} à {pc(m['int'][2])}", f"{pc(m['int'][3])} à {pc(m['int'][4])}"] for c in C for m in [B['combi'][c]['m']]]) +
    '\n### Fréquence de chaque effet\n\n' + T(['Plan', 'Moins de transit de quartier', 'Au moins 15 % de moins', 'Moins de voitures dans les petites rues', 'Durées préservées', 'Les trois objectifs'], [[NOM[c]] + [f"{B['combi'][c]['f'][k]} %" for k in ('qbas', 'q15', 'locbas', 'hab', 'tout')] for c in C]) +
    "\n### Quel plan arrive premier\n\nPremier seulement si l'écart dépasse la marge entre tirages et l'imprécision du calcul. « Jamais battu » : aucun autre choix n'est meilleur sur le transit, les petites rues et les durées à la fois.\n\n" + T(['Choix', 'Transit', 'Petites rues', 'Durée des trajets locaux', 'Jamais battu'], [[NOM[k]] + [f"{B['pref'][k][q]} %" for q in ('q', 'loc', 'des')] + [f"{B['pref'][k]['bon']} %" if 'bon' in B['pref'][k] else ''] for k in ('rien', '1', '4', '5', '2', '3', 'egal')]))
def infl(c, q):
    l = [x for x in B['combi'][c]['inf'][q] if x['part'] >= 5][:3]
    return '<br>'.join(f"{HYP[x['h']]} ({x['part']} %) : " + ', '.join(f"{val(x['h'], k)} {pc(v)}" for k, v in x['moy'].items()) for x in l) or 'aucune ne domine'
o.append("\n### Hypothèses qui comptent le plus\n\nEntre parenthèses : part des différences entre combinaisons expliquée par cette hypothèse seule. La valeur la plus haute montre les conditions défavorables.\n\n" + T(['Plan', 'Transit de quartier', 'Durée en ville'], [[NOM[c], infl(c, 'q'), infl(c, 'int')] for c in C]))
o.append("\n### Une hypothèse à la fois\n\nTransit de quartier, puis durée en ville.\n\n" + T(['Hypothèse'] + [NOM[c] for c in C], [[u['nom']] + [f"{pc(u['c'][c]['q'][0])}, {pc(u['c'][c]['int'][0])}" for c in C] for u in B['un']]))
n = B['tirages']['n']
o.append("\n## 5. Hasard des tirages\n\nMoyenne et marge à 95 % environ, en ajoutant des tirages.\n\n" + T(['Transit de quartier'] + [f'{x} tirages' for x in n], [[NOM[c]] + [f'{pc(a)} ± {f(b, 1)}' for a, b in B['tirages']['c'][c]['q']] for c in C]) + '\n' + T(['Durée en ville'] + [f'{x} tirages' for x in n], [[NOM[c]] + [f'{pc(a)} ± {f(b, 1)}' for a, b in B['tirages']['c'][c]['int']] for c in C]) +
    '\n' + T(['Écart type sur le transit, en points', 'Un tirage', 'Moyenne de 5 tirages', 'Hypothèses'], [[NOM[c]] + [f(x, 1) for x in B['combi'][c]['v']['q']] for c in C]))
v = B['conv']; z = B['precision']
o.append(f"\n## 6. Stabilité du calcul\n\nLe guide TAG M3.1 demande un écart relatif sous 0,1 %. « Stable » demande en plus que, sur les dix dernières étapes, le transit de quartier bouge de moins de 1 % et la durée en ville de moins de 0,2 %.\n\n" + T(['Calculs', 'Nombre', 'Écart sous 0,1 %', 'Stables', 'Écart le plus grand'], [[g['nom'] or '… dont ' + NOM[g['cas']], g['n'], f(100 * g['tag'] / g['n']) + ' %', f(100 * g['ok'] / g['n']) + ' %', f(100 * g['pire'], 3) + ' %'] for g in v['gr']]) +
    f"\n**Ce que cela change** : avec le réglage publié, entre 50 et 200 étapes, le transit de quartier bouge de {f(z['q'], 1)} points au plus pour un tirage ({', '.join(NOM[c] + ' ' + f(z['c'][c], 1) for c in C)}), la durée en ville de {f(z['int'], 1)} point. Deux plans plus proches que cela ne sont pas départagés. Avec 15 % de voitures en plus, le calcul est moins précis : {f(z['plus'], 1)} points et {f(z['plusint'], 1)} points au plus, pour un tirage.\n")
Q = [q['nom'] for q in d['habitants']['quartiers']]
def ext(c): l = sorted((x, q) for x, q in zip(B['quartiers'][c], Q) if x is not None); return [NOM[c], *(', '.join(f'{q} {pc(x)}' for x, q in s) for s in (l[::-1][:3], l[:3]))]
b = B['base']
o.append("\n## 7. Effets pour les habitants, réglage publié\n\n" + T(['Plan', 'Entrer', 'Sortir', 'Dans la ville', 'Distance en ville', 'Trajets allongés de plus de 2 min', 'Petites rues', 'Communes voisines'], [[NOM[c], *(f"{pc(b[c][k][0])} ± {f(b[c][k][1], 1)}" for k in ('ent', 'sor', 'int', 'dint')), f(b[c]['long2'][0]) + ' %', f"{pc(b[c]['loc'][0])} ± {f(b[c]['loc'][1], 1)}", f"{pc(b[c]['ext'][0])} ± {f(b[c]['ext'][1], 1)}"] for c in C]) + '\nDurée de tous les trajets qui partent du quartier ou y arrivent :\n\n' + T(['Plan', 'Quartiers les plus pénalisés', 'Quartiers les moins pénalisés'], [ext(c) for c in C]))
open(H + '../rapport_validation_et_robustesse.md', 'w', encoding='utf8').write(''.join(o)); print('rapport écrit')
