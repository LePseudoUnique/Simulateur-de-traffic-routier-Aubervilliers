import sys
s=open(sys.argv[1],encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]);s=s.replace(a,b)
i=s.index("    # v55 (SRC-25) : modulation infra-communale des nœuds internes G0");j=s.index("    ext_nodes = []\n    if G_full is not None:\n        ext_nodes",i)
old=s[i:j];k=old.index("        grid_cells = eff_iris.get")
# le type d'IRIS du cache n'est jamais H/A/D : on garde la densité carroyée, et les totaux par quartier viennent de l'INSEE
new="    part_dom67, quartier67, part67 = 1.0, {}, {}\n    # v67 : voitures des ménages (INSEE, IRIS) et emplois (Sirene) par quartier ; la densité carroyée ne sert qu'à l'intérieur d'un quartier\n    if isinstance(eff_iris, dict) and eff_iris.get(\"ok\"):\n"+old[k:]+"    part_dom67, quartier67, part67 = quartiers67_poids(G0, res_weights, attr_weights)\n\n"
s=s[:i]+new+s[j:]
r("def build_pairs(G0,",'''QUARTIERS67_JSON = os.path.join(HERE, "quartiers_67.json")


def quartiers67_poids(G0, res_w, attr_w):
    """v67 : cale les poids des carrefours sur les voitures et sur les emplois de chaque quartier INSEE (IRIS).
    Modifie res_w et attr_w ; retourne la part des échanges dont le bout aubervillois est un domicile."""
    with open(QUARTIERS67_JSON, encoding="utf-8") as f:
        q = json.load(f)
    polys = [(it, [Polygon(p) for p in it["contour"]]) for it in q["iris"]]
    de = {}
    for n in G0.nodes:
        pt = Point(float(G0.nodes[n]["x"]), float(G0.nodes[n]["y"]))
        de[n] = min(polys, key=lambda t: min(p.distance(pt) for p in t[1]))[0]["iris"]
    par = {}
    for n, c in de.items():
        par.setdefault(c, []).append(n)
    base = dict(res_w)
    emp = {n: 0.0 for n in G0.nodes}
    for la, lo, c, e in q["emplois_cellules"]:
        ns = sorted(par.get(c) or list(G0.nodes), key=lambda n: haversine(la, lo, G0.nodes[n]["y"], G0.nodes[n]["x"]))[:3]
        w = [attr_w[n] / (40.0 + haversine(la, lo, G0.nodes[n]["y"], G0.nodes[n]["x"])) for n in ns]
        for n, x in zip(ns, w):
            emp[n] += e * x / sum(w)
    res_n = {n: 0.0 for n in G0.nodes}
    att_n = {n: 0.0 for n in G0.nodes}
    for it in q["iris"]:
        ns = par.get(it["iris"]) or []
        if not ns:   # quartier sans carrefour du réseau : ses voitures partent des 3 carrefours les plus proches
            c = max((Polygon(p) for p in it["contour"]), key=lambda p: p.area).centroid
            ns = sorted(G0.nodes, key=lambda n: haversine(c.y, c.x, G0.nodes[n]["y"], G0.nodes[n]["x"]))[:3]
        sb = sum(base[n] for n in ns)
        se = sum(emp[n] for n in ns)
        for n in ns:
            res_n[n] += it["voitures"] * base[n] / sb
            # attraction : emplois + 0,5 x population (visites, écoles, services), comme dans la demande entre communes
            att_n[n] += (it["emplois"] * emp[n] / se if se > 0 else it["emplois"] / len(ns)) + 0.5 * it["pop"] * base[n] / sb
    res_w.update(res_n)
    attr_w.update(att_n)
    phi = float(q["part_domicile"])
    sr, sa = sum(res_n.values()), sum(att_n.values())
    part = {}
    for n, c in de.items():
        part[c] = part.get(c, 0.0) + phi * res_n[n] / sr + (1.0 - phi) * att_n[n] / sa
    return phi, de, part


def build_pairs(G0,''')
r('''            o = _weighted_choice(rng, in_ids, in_res_w)
            d = _weighted_choice(rng, ext_pool, ext_sort_w)''','''            o = _weighted_choice(rng, in_ids, in_res_w if rng.random() < part_dom67 else in_attr_w)
            d = _weighted_choice(rng, ext_pool, ext_sort_w)''')
r('''            o = _weighted_choice(rng, ext_pool, ext_entr_w)
            d = _weighted_choice(rng, in_ids, in_attr_w)''','''            o = _weighted_choice(rng, ext_pool, ext_entr_w)
            d = _weighted_choice(rng, in_ids, in_res_w if rng.random() < part_dom67 else in_attr_w)''')
r('''            d = _weighted_choice(rng, in_ids, in_attr_w)
            if o == d:''','''            d = _weighted_choice(rng, in_ids, in_attr_w)
            if rng.random() < 0.5:
                o, d = d, o   # aller ou retour
            if o == d:''')
r("""        winners = keyed[:N_PAIRS_PER_CAT]
""","""        winners = keyed[:N_PAIRS_PER_CAT]
        if part67 and cat in ("sortant", "entrant"):
            # v67 : chaque quartier reçoit sa part exacte des trajets (arrondi au plus fort reste)
            bout = 0 if cat == "sortant" else 1
            quota = {c: int(N_PAIRS_PER_CAT * p) for c, p in part67.items()}
            reste = sorted(part67, key=lambda c: (quota[c] - N_PAIRS_PER_CAT * part67[c], c))
            for c in reste[:N_PAIRS_PER_CAT - sum(quota.values())]:
                quota[c] += 1
            gard, autres = [], []
            for t in keyed:
                c = quartier67.get(t[1][bout])
                if quota.get(c, 0) > 0:
                    quota[c] -= 1
                    gard.append(t)
                else:
                    autres.append(t)
            winners = (gard + autres)[:N_PAIRS_PER_CAT]
""")
r("(Habitat x1,25 vs Activité x0,35), et renforce l'attraction économique attr_weights dans les zones d'Activité (x1,65), à total communal invariant.","[remplacé en v67 par SRC-29 : les totaux par quartier viennent du recensement et de Sirene ; la densité ne joue plus qu'à l'intérieur d'un quartier].")
r("""        {
            "id_source": "SRC-26",
            "statut": "SCRAPE_GEOSPATIAL",""","""        {
            "id_source": "SRC-29",
            "statut": "OFFICIEL_OBSERVE",
            "statut_label": "Officiel observé",
            "domaine": "v67 : voitures des ménages et emplois par quartier INSEE (28 IRIS)",
            "source_exacte": "INSEE, recensement 2023, base logement IRIS (ménages à une voiture, à deux ou plus) ; base Sirene de décembre 2026 (tranches d'effectif) ; IGN, contours IRIS GE.",
            "valeurs_injectees": "17 253 voitures et 36 861 emplois répartis dans 28 quartiers (quartiers_67.json).",
            "usage_modele": "Part de chaque quartier dans les trajets liés à Aubervilliers : 46 % des bouts aubervillois à un domicile (voitures), 54 % à un lieu d'activité (emplois + 0,5 x population). Total de trajets inchangé.",
            "limite_et_verification": "Emplois : milieu de la tranche d'effectif, et 25 % des agents de la mairie comptés à l'hôtel de ville (hypothèses). 460 carrefours seulement : les voitures d'un quartier partent de quelques points.",
        },
        {
            "id_source": "SRC-26",
            "statut": "SCRAPE_GEOSPATIAL",""")
open(sys.argv[2],'w',encoding='utf8').write(s)
