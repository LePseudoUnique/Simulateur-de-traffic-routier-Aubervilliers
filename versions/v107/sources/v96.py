"""Nouveaux noms des pages du détail (v96). usage : v96.py donnees_page.json     Lancé par construire.sh avant registres.py. Les anciennes notes de version ne sont pas réécrites."""
import json, sys
F = sys.argv[1]; d = json.load(open(F, encoding='utf8'))
NOMS = [("Onglet « Végétaliser »", "Page « Végétaliser »"), ("l'onglet « Végétaliser »", "la page « Végétaliser »"), ("l'onglet « Réglages et contrôles », partie « Réglage avancé »", "la page « Réglages », partie « Réglage avancé »"), ('« Réglages et contrôles »', '« Réglages »'),
        ("l'onglet « Solidité »", 'la page « Solidité des plans »'), ("onglet « Solidité »", 'page « Solidité des plans »'), ("Onglet « Solidité »", 'Page « Solidité des plans »'),
        ("l'onglet Commerces", 'la page « Commerces »'), ("l'onglet Comparer", 'la page « Plans côte à côte »'), ("l'onglet Comptages", 'la page « Comptages »'), ("l'onglet Sources", 'la page « Sources »')]
n = 0
def suivre(x):
    global n
    if isinstance(x, str):
        for a, b in NOMS:
            n += x.count(a); x = x.replace(a, b)
        return x
    if isinstance(x, list): return [suivre(y) for y in x]
    if isinstance(x, dict): return {k: v if k == 'versions' else suivre(v) for k, v in x.items()}
    return x
d = suivre(d)
json.dump(d, open(F, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print('v96 :', n, 'noms de pages mis à jour')
