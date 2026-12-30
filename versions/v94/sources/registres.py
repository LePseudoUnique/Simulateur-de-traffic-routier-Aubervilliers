"""Écrit les sources et les contrôles de la page dans deux fichiers du dossier calcul (v93, repris de textes.py). usage : registres.py donnees_page.json dossier_calcul"""
import csv, json, os, sys
F, CA = sys.argv[1:3]; d = json.load(open(F, encoding='utf8')); A = d['sim']['audit']; f = lambda fam: [c for c in A['checks'] if c['family'] == fam]
with open(os.path.join(CA, 'registre_sources_transparence.csv'), 'w', encoding='utf-8-sig', newline='') as g:
    w = csv.DictWriter(g, ('id_source', 'statut', 'statut_label', 'domaine', 'source_exacte', 'valeurs_injectees', 'usage_modele', 'limite_et_verification'), delimiter=';', extrasaction='ignore', lineterminator='\n')
    w.writeheader()
    w.writerows(d['sim']['sources_registry'])
with open(os.path.join(CA, 'audit_qualite_donnees.txt'), 'w', encoding='utf8') as g:
    g.write(f"Contrôles automatiques, version {d['versions'][0]['v']}. Fichier écrit par sources/registres.py, comme l'onglet « Réglages et contrôles ».\n")
    for fam, t, a, b in (('INTEGRITE', 'Le calcul est-il cohérent ?', 'n_int_ok', 'n_int_tot'), ('VALIDATION', 'Le modèle colle-t-il au terrain ?', 'n_emp_ok', 'n_emp_tot')):
        g.write(f'\n{t} {A[a]} sur {A[b]}\n')
        for c in f(fam):
            g.write(f"[{'Réussi' if c['ok'] else 'Échoué'}] {c['id']} : {c['label']}\n    {c['detail']}\n" + (f"    {c['pourquoi']}\n" if c.get('pourquoi') else ''))
