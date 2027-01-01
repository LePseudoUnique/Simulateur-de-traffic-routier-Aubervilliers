# usage : patch_py.py script_68.py script_69.py
import re,sys
s=open(sys.argv[1]).read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
r('OFFPEAK_DEMAND_FACTOR = 1.15\n','''OFFPEAK_DEMAND_FACTOR = 2.1     # v69 : une heure de journée (11 h à 15 h), réglée sur les horaires de bus ; 1,15 valait une heure moyenne, nuit comprise
# v69 : files d'attente aux feux. Réglage lu dans un fichier, pour pouvoir le remplacer par d'autres mesures de vitesse.
RETARDS_69_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "retards_rues_69.json")
def _charger_retards_69():
    if not os.path.exists(RETARDS_69_PATH):
        return {"parametres": {"file_kappa_axe": 0.8, "file_kappa_locale": 1.0, "file_perte_max": 0.8, "file_m_par_voiture": 6.5, "file_x_max": 3.0, "file_retard_max_s": 600.0, "file_periode_h": 1.0}, "troncons": {}}
    with open(RETARDS_69_PATH, "r", encoding="utf-8") as f:
        return json.load(f)
RETARDS_69 = _charger_retards_69()
def retard_69(u, v):
    """[secondes de retard par véhicule et par heure de débit, facteur de capacité du feu] d'un tronçon orienté."""
    return RETARDS_69["troncons"].get(f"{int(u)}_{int(v)}", (0.0, 1.0))
''')
r('''    rev_idx = np.full(M, -1, dtype=np.int64)
    for i, ((u, v, k), d) in enumerate(zip(edges, dref)):
''','''    rev_idx = np.full(M, -1, dtype=np.int64)
    voies69 = np.zeros(M); a69 = np.zeros(M); g69 = np.ones(M)
    for i, ((u, v, k), d) in enumerate(zip(edges, dref)):
        a69[i], g69[i] = retard_69(u, v)
        for lv in as_list(d.get("lanes")):
            try:
                if float(str(lv)) > 0:
                    voies69[i] = round(float(str(lv)), 2)
                    break
            except ValueError:
                pass
''')
r('''    def compute_times(q_sim):
''','''    P69 = RETARDS_69["parametres"]; H69 = float(P69["file_periode_h"])
    feu69 = ((jdel == 12.0) | (jdel == 8.0)) & ~motor
    capf69 = np.maximum(50.0, cap * np.where(struct, P69["file_kappa_axe"], P69["file_kappa_locale"]) * g69)
    voies69 = np.maximum(1.0, voies69); len69 = np.maximum(20.0, len_arr)

    def files_69(q, rho, t):
        cur_w["q69"] = q
        """v69 : attente au feu (formule du Highway Capacity Manual) et file qui déborde sur le carrefour amont."""
        sortie = np.zeros(n_nodes); np.add.at(sortie, eu, q)
        part = q / np.maximum(1.0, sortie[eu]); perte = np.zeros(n_nodes)
        for _ in range(3):
            c = capf69 * (1.0 - np.minimum(P69["file_perte_max"], perte[ev])); x = q / c
            stock = 0.5 * (q - c) * H69 * P69["file_m_par_voiture"] / voies69
            ref = np.where(feu69 & (x > 1.0), part * np.minimum(1.0, stock / len69) * (1.0 - 1.0 / np.maximum(x, 1e-9)), 0.0)
            perte = np.zeros(n_nodes); np.add.at(perte, eu, ref)
        c = capf69 * (1.0 - np.minimum(P69["file_perte_max"], perte[ev])); x = np.minimum(P69["file_x_max"], q / c)
        r1 = np.minimum(1.0, rho)
        fac = 1.0 + np.where(struct, STR_A * r1 ** STR_B, LOC_A * r1 ** LOC_B)
        tf = (tmove * fac + jdel_eff * 0.5 / (1.0 - 0.5 * np.minimum(1.0, x)) + jdel_eff * 0.5
              + 900.0 * H69 * ((x - 1.0) + np.sqrt((x - 1.0) ** 2 + 4.0 * x / (c * H69))))
        return np.where(feu69, tf, t)

    def compute_times(q_sim):
''')
r('''        t = tmove * congestion_factor_np(rho, struct) + jdel_eff
''','''        t = files_69(q, rho, tmove * congestion_factor_np(rho, struct) + jdel_eff)
''')
r('''            round(bg_off, 4),
            round(bg_pk, 4),
        ])''','''            round(bg_off, 4),
            round(bg_pk, 4),
            *retard_69(u, v),
        ])''')
r('''        "rho_cap": float(RHO_CAP),
''','''        "rho_cap": float(RHO_CAP), **RETARDS_69["parametres"],
''')
MARQUE='''    cong_ratios = {edges[i]: round(float(rho[i]), 3) for i in range(M)}
'''
AJOUT='''    # v69 : retard en plus relevé sur les horaires de bus. Il compte dans les durées, pas dans le choix de la route (débits calés sur les comptages)
    cur_w["t"] = cur_w["t"] + np.minimum(P69["file_retard_max_s"], a69 * cur_w["q69"])
    for d, tv in zip(dref, cur_w["t"].tolist()):
        d["travel_time"] = tv

'''
r(MARQUE, AJOUT + MARQUE)
r("(ne simule pas le micro-phasage seconde par seconde des contrôleurs de feux ni la remontée physique de file d'un nœud à l'amont)","(la remontée d'une file sur le carrefour amont est approchée depuis la v69, voir SRC-F1 ; le détail des feux n'est pas simulé)")
r('''        {
            "id_source": "SRC-13",
''','''        {
            "id_source": "SRC-F1",
            "statut": "HYPOTHESE_MODELE",
            "statut_label": "Hypothèse / Modèle",
            "domaine": "Files d'attente aux feux et temps perdu (v69)",
            "source_exacte": "Île-de-France Mobilités, horaires théoriques des bus (GTFS du 25/12/2026), 22 lignes et sens ; formule de retard aux feux du Highway Capacity Manual 2000 (TRB)",
            "valeurs_injectees": f"Capacité d'un feu = {RETARDS_69['parametres']['file_kappa_axe']} x capacité de l'axe ; 6,5 m par voiture en file ; période de 1 h ; journée = {OFFPEAK_DEMAND_FACTOR} contre {PEAK_DEMAND_FACTOR} en pointe ; {len(RETARDS_69['troncons'])} tronçons réglés",
            "usage_modele": "Donne la durée réelle des trajets, bouchons compris. Le retard relevé sur les bus s'ajoute aux durées en proportion du trafic ; il ne change pas le choix de la route.",
            "limite_et_verification": "Horaires prévus et non mesurés, arrondis à la minute ; 5 s de montée en plus par arrêt retirées (hypothèse). Une rue sans bus reçoit le retard moyen des rues mesurées.",
        },
        {
            "id_source": "SRC-13",
''')
r('"4. CONGESTION : ÉQUILIBRE MSA TRIANGULAIRE ACTIF HORS POINTE ET EN POINTE (modèle physique v34)",','''"4. CONGESTION : ÉQUILIBRE MSA TRIANGULAIRE ACTIF HORS POINTE ET EN POINTE (modèle physique v34)",
        "   - v69 : aux feux, l'attente suit la formule du Highway Capacity Manual, et une file plus longue que la rue bloque en partie le carrefour précédent.",
        "     Le retard restant est relevé sur les horaires de bus (retards_rues_69.json) et ajouté aux durées en proportion du trafic.",''')
r('"plan_quartiers_68.json")   # v68','"plan_quartiers_69.json")   # v69')
r('choisis en v68 sur le trafic simulé','choisis en v69 sur le trafic simulé')
r('deux axes différents (v68)','deux axes différents (v69)')
# moteur embarqué
src=open('cal/patch_js.py').read()
for a,b in re.findall(r"^r\('''(.*?)''','''(.*?)'''\)",src,re.S|re.M): r(a,b)
open(sys.argv[2],'w').write(s)
