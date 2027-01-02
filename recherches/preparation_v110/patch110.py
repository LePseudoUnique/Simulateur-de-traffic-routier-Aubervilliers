"""python3 patch110.py <copie du dossier v109> : pose la v110 (phases de réalisation d'un plan). Puis : bash sources/construire.sh simulateur_v110.html"""
import json, os, shutil, subprocess, sys
V = os.path.abspath(sys.argv[1]); H = os.path.dirname(os.path.abspath(__file__)); S = V + '/sources/'
subprocess.run([sys.executable, H + '/patch_phases.py', V], check=True)
def remplace(p, a, b):
    s = open(p, encoding='utf8').read(); assert s.count(a) == 1, (p, a, s.count(a)); open(p, 'w', encoding='utf8').write(s.replace(a, b))
remplace(S + 'construire.sh', '# Reconstruit la page v109.', '# Reconstruit la page v110.')
remplace(S + 'donnees.py', "['v']=='109'", "['v']=='110'")
p = S + 'versions.json'; L = json.load(open(p, encoding='utf8')); assert L[0]['v'] == '109'
L.insert(0, {'v': '110', 'date': '2027-01-02', 'titre': 'Réaliser un plan en plusieurs phases', 'points': [
  "Le bouton « Réaliser en plusieurs phases » découpe un plan en 2, 3 ou 4 phases et recalcule toute la ville après chacune.",
  "Deux priorités au choix : ménager les rues voisines, ou baisser le transit plus tôt.",
  "Pour chaque phase : les rues à modifier, ce qui s'améliore et ce qui se dégrade. Les phases à surveiller sont signalées.",
  "Une rue peut être déplacée d'une phase à l'autre. Cela marche aussi avec des filtres, le 20 km/h et vos propres rues.",
  "Les phases entrent dans le lien de partage et dans la fiche à imprimer.",
  "Le calcul du trafic et les effets des plans n'ont pas changé."]})
json.dump(L, open(p, 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print('patch v110 appliqué')
