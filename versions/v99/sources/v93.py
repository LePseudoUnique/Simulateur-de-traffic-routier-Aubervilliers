"""Hypothèses, sources et résultats de fiabilité ajoutés en v93. usage : v93.py donnees_page.json dossier_tirages
Lancé par construire.sh après textes.py. Pour changer une hypothèse : la valeur ici, puis robustesse.sh."""
import json, os, sys
F, TI = sys.argv[1:3]; H = os.path.dirname(os.path.abspath(__file__)) + '/'
d = json.load(open(F, encoding='utf8')); P = d['sim']['params']; R = {x['id_source']: x for x in d['sim']['sources_registry']}
fr = lambda x, n=1: f'{x:.{n}f}'.replace('.', ',').rstrip('0').rstrip(',')
# ---------- réglages ----------
P['evap_forte'] = 0.22          # hypothèse « beaucoup de trajets disparaissent » : le double de la médiane publiée (11 %)
P['conv_ecart_max'] = 0.001     # TAG M3.1 : écart relatif sous 0,1 %
P['conv_dq_max'] = 0.01         # variation du transit de quartier sur les dix dernières étapes : choix
P['conv_dt_max'] = 0.002        # variation de la durée des trajets en ville sur les dix dernières étapes : choix
P['part_sens_matin'] = P['part_sens_soir'] = [1, 1, 1, 1]   # transit, sorties, entrées, internes. Aucune source ne permet de les séparer
for k in ('evap_cairns_rate', 'evap_trigger_pen', 'modal_shift_cong_sens'): P.pop(k, None)   # mécanismes retirés du moteur
# ---------- part de transit ----------
B = json.load(open(H + 'robustesse/bilan.json', encoding='utf8')) if os.path.exists(H + 'robustesse/bilan.json') else None
if B:
    jeux = {}
    for k in ('30t', '50t', '70t'):
        z = json.load(open(f'{TI}/part_transit/t{k}_0.json')); jeux[k] = {'part': int(k[:2]), 'units': round(z['units'], 4), 'loc': round(z['loc'], 5), 'w': [round(x, 5) for x in z['w']]}
    p = {x['id']: x for x in B['part']}
    d['partTransit'] = {'base': p['base']['part'], 'jeux': jeux,
        'note': 'Le nombre total de voitures reste celui du réglage publié. Les trajets locaux sont donc réduits quand le transit augmente.',
        'lecture': f"Avec les trajets locaux tirés du recensement, 50 % de transit donnerait {fr(p['50']['reg']['vol'])} fois trop de voitures, et 70 % {fr(p['70']['reg']['vol'])} fois. Ces parts ne sont possibles que si les trajets locaux sont bien plus rares que prévu. 30 % reste possible. Les comptages ne suffisent pas pour trancher entre 20 et 30 %."}
    d['robustesse'] = B
# ---------- sources ----------
CAIRNS = "Cairns, Atkins et Goodwin (Disappearing traffic? The story so far, 2002), résumé par l'University of the West of England (https://uwe-repository.worktribe.com/OutputFile/7520718) : sur 63 cas, médiane de 11 % du trafic qui passait par la zone, de +26 % à une baisse supérieure à 100 %. Une partie peut s'être déplacée hors de la zone mesurée."
def change(i, champ, a, b):
    t = R[i][champ]
    if b in t: return
    assert a in t, (i, champ, a); R[i][champ] = t.replace(a, b)
change('SRC-19', 'source_exacte', 'Cairns, Atkins & Goodwin (2002, Disappearing traffic : 20-25 % du trafic affecté disparaît après réduction de capacité, synthèse 70 études)', CAIRNS.rstrip('.'))
change('SRC-19', 'valeurs_injectees', "évaporation = 17.5 % du trafic affecté, déclencheur +15 % d'allongement, bornes littérature 10-25 %", "évaporation (v93) : aucune, réglage publié (élasticité seule), ou au moins 22 % des trajets qui passaient par une rue fermée ou inversée")
change('SRC-19', 'usage_modele', "l'évaporation de Cairns retire de la demande (au lieu d'un faux report modal) le trafic qui disparaît après une perte de capacité.", "l'évaporation forte (v93) est une hypothèse à comparer, jamais le réglage par défaut. Elle ne s'ajoute pas à l'élasticité : le plus fort des deux effets est retenu.")
change('SRC-19', 'limite_et_verification', 'Contrôles I12 (évaporation <= 25 % + 2 pts du trafic affecté) et I13', "De la v46 à la v92, l'évaporation ne se déclenchait dans aucun cas publié. Contrôle I13")
change('SRC-15', 'valeurs_injectees', "évaporation de Cairns = 17.5 % du trafic affecté (dès +15 % d'allongement)", "évaporation : hypothèse à trois niveaux depuis la v93 (SRC-19)")
change('SRC-15', 'limite_et_verification', " et le contrôle I12 borne l'évaporation à la fourchette Cairns 10-25 % du trafic affecté", '')
S = d['sim']['sources_registry']; N = lambda i, t, s, v, u, l: S.append({'id_source': i, 'statut': 'HYPOTHESE_MODELE', 'statut_label': 'Hypothèse / Modèle', 'domaine': t, 'source_exacte': s, 'valeurs_injectees': v, 'usage_modele': u, 'limite_et_verification': l})
if 'SRC-V93A' not in R:
    N('SRC-V93A', "Stabilité du calcul", "Department for Transport (Royaume-Uni), TAG Unit M3.1, Highway assignment modelling : écart relatif sous 0,1 %, https://www.gov.uk/government/publications/tag-unit-m3-1-highway-assignment-modelling.", "Écart relatif sous 0,1 %. Sur les dix dernières étapes : transit de quartier stable à 1 %, durée des trajets en ville stable à 0,2 %.", "Alerte dans la page quand le calcul affiché n'est pas assez stable.", "Les deux seuils de stabilité sont des choix. Le guide demande de vérifier plusieurs étapes de suite, pas la dernière seule.")
    N('SRC-V93B', "Solidité : hypothèses croisées", "Aucune mesure : bornes choisies pour explorer. Programme : sources/robustesse.js.", "Voir PLAGES dans sources/robustesse.js et robustesse_combinaisons.csv.", "Onglet « Solidité ». N'entre pas dans le calcul affiché.", "Une fréquence n'est pas une probabilité. Des hypothèses non testées peuvent aussi changer le résultat : emplacement des trajets locaux, vitesse des petites rues, comportement des GPS.")
    N('SRC-V93C', "Part de transit au départ", "Aucune étude publique trouvée pour Aubervilliers. 30, 50 et 70 % sont des hypothèses.", "Part publiée : résultat du réglage sur les comptages, avec des trajets locaux tirés du recensement et de l'enquête régionale (SRC-27).", "Réglage au choix dans « Réglages et contrôles » et onglet « Solidité ».", "Il faudrait un relevé de plaques ou des données de téléphones aux entrées de la ville pour la connaître.")
# ---------- contrôles ----------
A = d['sim']['audit']; C = [c for c in A['checks'] if not c['id'].startswith(('I12', 'I93', 'V93'))]
x = d['depart']['b'] if 'depart' in d else None
if B:
    v = B['conv']['gr'][0]
    C.append({'id': 'I93_EQUILIBRE', 'family': 'INTEGRITE', 'ok': v['tag'] == v['n'], 'label': "Le calcul s'arrête-t-il assez près de l'équilibre ?", 'detail': f"Réglage publié, 17 tirages et 6 plans : {v['tag']} calculs sur {v['n']} sous l'écart de 0,1 % demandé, le plus grand à {fr(100 * v['pire'], 3)} %. Avec quatre fois plus d'étapes, le transit de quartier d'un tirage bouge de {fr(B['precision']['q'])} points au plus.", 'pourquoi': "Un plan n'est pas meilleur qu'un autre si l'écart entre les deux est plus petit que l'imprécision du calcul."})
    C.append({'id': 'I93_NON_SERVIS', 'family': 'INTEGRITE', 'ok': B['depart']['nonservis'] < 1, 'label': "Tous les trajets trouvent-ils une route dans la ville d'aujourd'hui ?", 'detail': f"{fr(B['depart']['nonservis'])} trajets par heure n'ont pas de route sur {B['depart']['local']}, car leur point de départ ou d'arrivée est sur la partie fermée de l'avenue de la République.", 'pourquoi': "Ils manquent avant et après chaque plan : la comparaison entre plans n'en dépend pas."})
    q = p['base']['cat']['autres rues']; C.append({'id': 'V93_PETITES_RUES', 'family': 'VALIDATION', 'ok': q['bon'] >= .85 * q['n'], 'label': 'Les rues hors grands axes ont-elles le bon volume ?', 'detail': f"{q['n']} points de l'étude Systra seulement, aucun comptage réel. Le modèle y met {fr(q['vol'], 2)} fois le volume de l'étude.", 'pourquoi': "Le modèle sous-estime ces rues. Un pourcentage de baisse y est plus sûr qu'un nombre de voitures."})
for c in C:
    if c['id'].startswith('I03'): c['label'] += ' (traversée rouverte)'
A['checks'] = C; fam = lambda f: [c for c in C if c['family'] == f]; ok = lambda l: sum(bool(c['ok']) for c in l)
A.update(n_ok=ok(C), n_total=len(C), n_int_ok=ok(fam('INTEGRITE')), n_int_tot=len(fam('INTEGRITE')), n_emp_ok=ok(fam('VALIDATION')), n_emp_tot=len(fam('VALIDATION')))
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v93 : solidité', 'présente' if B else 'ABSENTE, lancer robustesse.sh')
