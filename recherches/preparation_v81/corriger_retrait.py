"""v81 : supprime le retrait d'environ 1 % des trajets en voiture dès qu'une rue est modifiée à la main (aucune source). usage : corriger_retrait.py fichier [fichier...]"""
import sys
A = "var liveBonus = (scIdx === 0 && nCustomRules > 0) ? Math.min(0.035, 0.012 * nCustomRules) : 0.0;"
B = "var liveBonus = 0.0; /* v81 : une rue modifiée à la main ne retire plus de trajets d'office (1,2 % par rue avant, sans source) */"
for f in sys.argv[1:]:
    t = open(f, encoding='utf8', newline='').read(); assert t.count(A) == 1, (f, t.count(A)); open(f, 'w', encoding='utf8', newline='').write(t.replace(A, B)); print('corrigé', f)
