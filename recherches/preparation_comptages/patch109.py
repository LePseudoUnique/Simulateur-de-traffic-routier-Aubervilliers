"""v109. usage : patch109.py <copie du dossier v108>     Puis : bash sources/construire.sh simulateur_v109.html"""
import json, os, subprocess, sys
D = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)) + '/'; S = D + '/sources/'
def remplace(p, a, b):
    s = open(p, encoding='utf8').read(); assert s.count(a) == 1, (p, a, s.count(a)); open(p, 'w', encoding='utf8').write(s.replace(a, b))
subprocess.run([sys.executable, H + 'patch_comptages.py', D, '109'], check=True)
import shutil; shutil.copy(H + 'v109.py', S); shutil.copy(H + 'comptages_dep.js', S + 'tests/')
remplace(S + 'construire.sh', '# Reconstruit la page v108.', '# Reconstruit la page v109.')
remplace(S + 'construire.sh', 'python3 "$H/v106.py" "$H/donnees_page.json"\n', 'python3 "$H/v106.py" "$H/donnees_page.json"\npython3 "$H/v109.py" "$H/donnees_page.json"\n')
remplace(S + 'donnees.py', "['v']=='108'", "['v']=='109'")
remplace(S + 'tests/tous.sh', '"bruit $Z"', '"bruit $Z" "comptages_dep $Z"')
p = D + '/calcul/influence_roles.csv'; s = open(p, encoding='utf8').read(); open(p, 'w', encoding='utf8').write(s.rstrip('\n') + "\nSRC-V109;aucune;Comptages du Département, pour vérifier seulement. Ne change pas le trafic.\n")
p = S + 'versions.json'; L = json.load(open(p, encoding='utf8'))
L.insert(0, {'v': '109', 'date': '2027-01-02', 'titre': 'Le modèle face aux comptages du Département', 'points': [
  "La page « Comptages » compare le modèle à la carte officielle du Département, sur 18 portions de rue qui n'ont pas servi à le régler.",
  "Chaque chiffre est montré avec son année et sa source.",
  "Les rues où le modèle se trompe le plus sont en tête de liste.",
  "Deux écarts entre sources sont signalés sans trancher : avenue Jean-Jaurès et rue de Crèvecœur.",
  "Le calcul du trafic et les effets des plans n'ont pas changé."]})
json.dump(L, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
p = D + '/donnees_manquantes.md'; remplace(p, '**Pour les ajouter**', "**Vérification seule, ajoutée en v109** : la carte 2024 du Département (18 portions de rue, moyennes de 2021 à 2023, `calcul/verification_departement.csv`). Elle ne donne ni le sens, ni l'heure, ni la situation depuis le chantier.\n\n**Pour les ajouter**")
subprocess.run([sys.executable, S + 'v109.py', S + 'donnees_page.json'], check=True)
subprocess.run(['node', S + 'influence_bilan.js'], check=True, cwd=S)
print('patch v109 appliqué')
