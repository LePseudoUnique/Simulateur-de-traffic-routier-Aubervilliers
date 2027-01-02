"""python3 patch106.py <dossier de la version copiée> : ajoute la page « Coût ». S'arrête sans rien écrire si un repère manque."""
import os, shutil, sys, json
V = sys.argv[1]; A = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ajouts'); F = {}
lit = lambda p: F.get(p) or open(os.path.join(V, p), encoding='utf8').read()
def rep(p, o, n):
    s = lit(p)
    if s.count(o) != 1: sys.exit(f'{p} : {s.count(o)} fois « {o[:80]} »')
    F[p] = s.replace(o, n)
D = 'sources/page/detail.js'
rep(D, "  ['com', 'Commerces', 'res', 'Les commerces dont la rue change.'],\n", "  ['cout', 'Coût', 'res', 'Ce que coûterait le plan, ce qui est compté et ce qui ne l\\'est pas.', 'ouvert'],\n  ['com', 'Commerces', 'res', 'Les commerces dont la rue change.'],\n")
rep(D, "  veg: vgPane,\n", "  veg: vgPane,\n  cout: coutPane,\n")
rep('sources/page/ordre.txt', '../carbone.js\n', '../carbone.js\n../couts.js\n')
rep('sources/page/ordre.txt', '\ncarbone.js\n', '\ncarbone.js\ncouts.js\n')
rep('sources/construire.sh', 'python3 "$H/v101.py" "$H/donnees_page.json"\n', 'python3 "$H/v101.py" "$H/donnees_page.json"\npython3 "$H/v106.py" "$H/donnees_page.json"\n')
rep('sources/tests/tous.sh', '"carbone $Z" ', '"carbone $Z" "couts $Z" ')
F['sources/page/style.css'] = lit('sources/page/style.css').rstrip('\n') + '\n' + open(A + '/sources/page/couts.css', encoding='utf8').read()
r = 'calcul/influence_roles.csv'; s = lit(r).rstrip('\n'); assert 'SRC-V106' not in s
F[r] = s + "\nSRC-V106;aucune;Coût des aménagements, pour la page « Coût » seulement. Ne change pas le trafic.\n"
for d, _, n in os.walk(A):
    for x in n:
        q = os.path.relpath(os.path.join(d, x), A)
        if x == 'couts.css': continue
        if os.path.exists(os.path.join(V, q)): sys.exit(q + ' existe déjà')
for p, s in F.items(): open(os.path.join(V, p), 'w', encoding='utf8').write(s)
for d, _, n in os.walk(A):
    for x in n:
        if x != 'couts.css': shutil.copyfile(os.path.join(d, x), os.path.join(V, os.path.relpath(os.path.join(d, x), A)))
print('patch 106 posé')
