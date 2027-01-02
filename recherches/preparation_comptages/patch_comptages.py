"""Ajoute la vérification « carte du Département ». usage : patch_comptages.py <dossier de version (copie)> <numéro>
Ne touche ni au réglage ni aux points de comptage. Ensuite : bash sources/construire.sh <sortie.html>"""
import json, os, shutil, sys
D, V = sys.argv[1], sys.argv[2]; H = os.path.dirname(os.path.abspath(__file__)) + '/'
def remplace(p, a, b):
    s = open(p, encoding='utf8').read(); assert s.count(a) == 1, (p, a, s.count(a)); open(p, 'w', encoding='utf8').write(s.replace(a, b))
shutil.copy(H + 'verification_departement.csv', D + '/calcul/'); shutil.copy(H + 'verification.js', D + '/sources/')
C = D + '/sources/construire.sh'
remplace(C, 'node "$H/depart.js"', 'node "$H/verification.js" "$H/donnees_page.json" "$H/moteur.js" "$H/../calcul" "$H/../tirages" "$H/../verification_departement_resultats.csv"\nnode "$H/depart.js"')
F = D + '/sources/page/fiabilite.js'
remplace(F, 'function notePane() {', open(H + 'verif_page.js', encoding='utf8').read() + 'function notePane() {')
remplace(F, '`<h2>Ce qui peut changer ces notes</h2><ul class="lfia">` +', 'verifDep() +\n    `<h2>Ce qui peut changer ces notes</h2><ul class="lfia">` +')
print('vérification du Département ajoutée ; version', V, ': compléter sources/versions.json et sources/donnees.py')
