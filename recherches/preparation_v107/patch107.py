"""python3 patch107.py <dossier de la version copiée> : ajoute le bruit du trafic. S'arrête sans rien écrire si un repère manque."""
import os, shutil, sys
V = sys.argv[1]; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ajouts'); F = {}
lit = lambda p: F.get(p) or open(os.path.join(V, p), encoding='utf8').read()
def rep(p, o, n):
    s = lit(p)
    if s.count(o) != 1: sys.exit(f'{p} : {s.count(o)} fois « {o[:80]} »')
    F[p] = s.replace(o, n)
J = 'sources/page/'
rep(J + 'ordre.txt', '../climat.js\n', '../climat.js\n../bruit.js\n'); rep(J + 'ordre.txt', '\njournee.js\n', '\njournee.js\nbruit.js\n')
rep(J + 'calques.js', "  ['com', 'Rues commerçantes'", "  ['bruit', 'Bruit du trafic', 'Estimation du bruit devant les façades, sur 24 heures.'],\n  ['com', 'Rues commerçantes'")
rep(J + 'rideau.js', "const RLENS = ['trafic', 'bou'", "const RLENS = ['trafic', 'bou', 'bruit'")
rep(J + 'legende.js', "  if (l === 'fond') h = '';", "  if (l === 'bruit') h = B ? bruitLeg() : '';\n  if (l === 'fond') h = '';")
rep(J + 'couches.js', "  if (l === 'trafic' && B) {", "  if (l === 'bruit' && B) {\n    drawBruit();\n    if (S.rid) drawBruit(1, gau);\n  }\n  if (l === 'trafic' && B) {")
rep(J + 'couches.js', "['trafic', 'delta', 'bou', 'busd',", "['trafic', 'delta', 'bou', 'bruit', 'busd',")
rep(J + 'couches.js', "  if (B && S.lens === 'bou') t += bouTip(i);", "  if (B && S.lens === 'bou') t += bouTip(i);\n  if (B && S.lens === 'bruit') t += bruitTip(i);")
rep(J + 'fiche.js', "${B ? bouCard(i) : ''}", "${B ? bouCard(i) : ''}${bruitCard(i)}")
rep(J + 'detail.js', "  ['com', 'Commerces', 'res'", "  ['bru', 'Bruit', 'res', 'Le bruit du trafic devant les façades, et ce que le plan y change.'],\n  ['com', 'Commerces', 'res'")
rep(J + 'detail.js', "  cli: cliPage,\n", "  cli: cliPage,\n  bru: () => bruitPage(),\n")
rep(J + 'calcul.js', "function run() {\n  RS = listeCle();\n", "function run() {\n  RS = listeCle();\n  bruitDemande();\n"); rep(J + 'calcul.js', "  B = m.b;\n", "  B = m.b;\n  bruitPret();\n")
K = 'sources/construire.sh'
rep(K, 'python3 "$H/v94.py"', 'node "$H/bruit/controle.js" "$H/donnees_page.json" fiches\npython3 "$H/v94.py"'); rep(K, 'node "$H/depart.js"', 'node "$H/bruit/controle.js" "$H/donnees_page.json"\nnode "$H/depart.js"')
rep(K, ' Adresses plus récentes : adresses.py', ' Bruit du trafic : valeurs dans calcul/bruit_parametres.json ; bruit/geometrie.py à relancer si le réseau, les bâtiments, les adresses ou les bus changent. Adresses plus récentes : adresses.py')
rep('sources/tests/tous.sh', '"direct $Z"', '"direct $Z" "bruit $Z"'); rep('sources/tests/calques.js', "'trafic','bou','com'", "'trafic','bou','bruit','com'"); rep('sources/tests/animation_couleurs.js', "'trafic','bou','com'", "'trafic','bou','bruit','com'")
F[J + 'style.css'] = lit(J + 'style.css').rstrip('\n') + "\n\n/* Bruit du trafic */\n.bvue { margin: 0 0 8px; }\n.bvue button { padding: 6px 10px 4px; font-size: 15px; }\n"
r = 'calcul/influence_roles.csv'; s = lit(r).rstrip('\n'); assert 'SRC-BR1' not in s
F[r] = s + "\nSRC-BR1;aucune;Méthode et valeurs du bruit du trafic, pour la carte et la page « Bruit » seulement. Ne change pas le trafic.\nSRC-BR2;aucune;Carte officielle du bruit routier, pour comparer seulement. Ne change ni le trafic ni le bruit calculé.\n"
T = [os.path.relpath(os.path.join(d, x), A) for d, _, n in os.walk(A) for x in n]
for q in T:
    if os.path.exists(os.path.join(V, q)): sys.exit(q + ' existe déjà')
for p, s in F.items(): open(os.path.join(V, p), 'w', encoding='utf8').write(s)
for q in T: os.makedirs(os.path.dirname(os.path.join(V, q)), exist_ok=True); shutil.copyfile(os.path.join(A, q), os.path.join(V, q))
print('patch 107 posé')
