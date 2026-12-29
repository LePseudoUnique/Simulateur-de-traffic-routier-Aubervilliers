# -*- coding: utf-8 -*-
"""Applique les changements de la version 58 à une copie du script.
Usage : python appliquer_v58.py script_source.py script_v58.py   (le fichier source n'est jamais modifié)
Chaque remplacement exige que le texte d'origine existe exactement une fois ; sinon rien n'est écrit."""
import re, sys
src, dst = sys.argv[1:3]
assert src != dst
t = open(src, encoding="utf-8").read()
errs = []

def sub(old, new, n=1, label=""):
    global t
    c = t.count(old)
    if c != n:
        errs.append(f"{c} occurrence(s) au lieu de {n} : {(label or old)[:110]!r}")
        return
    t = t.replace(old, new)

def before(anchor, add): sub(anchor, add + anchor)
def after(anchor, add): sub(anchor, anchor + add)

# ---------------------------------------------------------------- 1. Temps à trajets identiques, Python
after("    cat_edge_counts = {c_name: Counter() for c_name in cats}\n",
      "    fix_edge_counts = {c_name: Counter() for c_name in cats}   # v58 : mêmes trajets qu'en S0, poids constants\n"
      "    fix_msa_trips = {c_name: 0.0 for c_name in cats}\n")
after("        cur_cat_edges = {c_name: Counter() for c_name in cats}\n",
      "        cur_fix_edges = {c_name: Counter() for c_name in cats}\n"
      "        cur_fix_trips = {c_name: 0.0 for c_name in cats}\n")
sub("by_orig.setdefault((o, g_f), []).append((dest, rem_f, idx_p))", "by_orig.setdefault((o, g_f), []).append((dest, rem_f, idx_p, wb_p * d_mult))")
sub("for dest, rem_f, idx_t in dest_items:", "for dest, rem_f, idx_t, fix_f in dest_items:")
after("                    rem_trips_sum += rem_f\n", "                    cur_fix_trips[c_name] += fix_f\n")
after("                        cur_cat_edges[c_name][(u, v, k)] += rem_f\n", "                        cur_fix_edges[c_name][(u, v, k)] += fix_f\n")
after("                ce[e] = (1.0 - msa_w) * ce.get(e, 0.0) + msa_w * cce.get(e, 0.0)\n",
"""            fix_msa_trips[c_name] = (1.0 - msa_w) * fix_msa_trips[c_name] + msa_w * cur_fix_trips[c_name]
            fe = fix_edge_counts[c_name]
            cfe = cur_fix_edges[c_name]
            for e in set(fe) | set(cfe):
                fe[e] = (1.0 - msa_w) * fe.get(e, 0.0) + msa_w * cfe.get(e, 0.0)
""")
sub("""            out[c_name] = float(tot_t / denom)
        else:
            out[c_name] = np.nan
""", """            # v58 : `out[c]` = temps moyen des MÊMES trajets qu'en S0 (poids constants). L'ancienne moyenne, pondérée
            # par les seules voitures restantes, baissait mécaniquement quand les trajets longs passaient au vélo.
            out[c_name + "_restants"] = float(tot_t / denom)
            tot_fix = 0.0
            for (u, v, k), cnt_e in fix_edge_counts[c_name].items():
                if G_eval.has_edge(u, v, k):
                    tot_fix += cnt_e * float(G_eval[u][v][k]["travel_time"])
                elif G.has_edge(u, v, k):
                    tot_fix += cnt_e * float(G[u][v][k]["travel_time"])
            out[c_name] = float(tot_fix / max(1e-12, fix_msa_trips[c_name]))
            out[c_name + "_part_restante"] = float(denom / max(1e-12, fix_msa_trips[c_name]))
        else:
            out[c_name] = np.nan
            out[c_name + "_restants"] = np.nan
            out[c_name + "_part_restante"] = np.nan
""")

# ---------------------------------------------------------------- 2. Trois niveaux de report, Python
m = re.search(r"BIKE_PULL_TARGETS_V46 = \[.*?\n\]\n", t, re.S)
assert m
t = t[:m.end()] + '''# v58 : fourchette de report vers le vélo et la trottinette (part des trajets voiture internes courts qui basculent).
#   S2 interne : 6 % prudent (mesure Lambeth, -6,4 %), 10 % central, 14 % optimiste (valeur des versions 46 à 57).
#   S1 et échanges : mêmes proportions que S2 (x 6/14 et x 10/14). S3 = S2 en prudent et en central, car aucune étude
#   trouvée ne chiffre un report supplémentaire dû au seul 20 km/h ; l'optimiste garde les 19 % d'origine (hypothèse).
def _cibles_velo(s1_int, s2_int, s3_int, s1_ech, s2_ech, s3_ech):
    return [
        {"transit_pur": 0.0, "echange_sortant": e, "echange_entrant": e, "interne": i}
        for e, i in ((0.0, 0.0), (s1_ech, s1_int), (s2_ech, s2_int), (s3_ech, s3_int))
    ]


NIVEAUX_VELO = {
    "prudent": _cibles_velo(0.039, 0.060, 0.060, 0.019, 0.032, 0.032),
    "central": _cibles_velo(0.064, 0.100, 0.100, 0.032, 0.054, 0.054),
    "optimiste": BIKE_PULL_TARGETS_V46,
}
NIVEAU_VELO = "central"     # niveau utilisé pour les résultats principaux (--niveau-velo)
EDP_LAMBDA_LEVELS = {}      # {niveau: {sc: {cat: lambda}}}
''' + t[m.end():]

sub("def calibrate_edp_lambdas(G_ref, pairs_by_cat, pair_dist_m=None):", "def calibrate_edp_lambdas(G_ref, pairs_by_cat, pair_dist_m=None, targets=None):")
before("    lam_sc_cat, tgt_sc_cat = {0: {}, 1: {}, 2: {}, 3: {}}, {0: {}, 1: {}, 2: {}, 3: {}}\n",
       "    targets = NIVEAUX_VELO[NIVEAU_VELO] if targets is None else targets   # v58\n")
sub("tgt = float(BIKE_PULL_TARGETS_V46[min(3, sc)].get(c_name, 0.0))", "tgt = float(targets[min(3, sc)].get(c_name, 0.0))")

before("def calibrate_edp_lambdas(", '''def set_niveau_velo(niveau):
    """v58 : choisit le niveau de report vélo utilisé pour les résultats principaux."""
    global NIVEAU_VELO
    if niveau not in NIVEAUX_VELO:
        raise ValueError(f"niveau de report vélo inconnu : {niveau}")
    NIVEAU_VELO = niveau


def niveau_record(cur_ev, ref_ev):
    """v58 : écarts d'un tirage par rapport à S0 (mêmes définitions que le bloc multi-graines)."""
    def _p(key):
        return 100.0 * (cur_ev[key] / ref_ev[key] - 1.0)
    return {
        "d_tr_com": _p("transit_commune") if ref_ev["transit_commune"] > 1.0 else 0.0,
        "d_sort": _p("echange_sortant"), "d_ent": _p("echange_entrant"), "d_int": _p("interne"), "d_loc": _p("local"),
        "d_int_rest": _p("interne_restants"), "report_int": 100.0 * (1.0 - cur_ev["interne_part_restante"]),
        "d_vcom": 100.0 * (cur_ev["veh_commune_h"] / max(1.0, ref_ev["veh_commune_h"]) - 1.0),
        "d_q": _p("transit_quartiers_vkm") if ref_ev["transit_quartiers_vkm"] >= 0.5 else 0.0,
        "d_byp": cur_ev["transit_bypass_pct"] - ref_ev["transit_bypass_pct"],
        "vkm_q": cur_ev["transit_quartiers_vkm"], "vkm_q_ref": ref_ev["transit_quartiers_vkm"],
    }


def niveau_resume(recs, is_ref):
    """v58 : moyenne, écart-type et verdicts sur les tirages (mêmes seuils que le bloc multi-graines)."""
    n = len(recs)
    st = {}
    for key in recs[0]:
        arr = np.array([float(x[key]) for x in recs], dtype=float)
        st[key] = (round(float(np.mean(arr)), 2), round(float(np.std(arr, ddof=1)), 2) if n >= 2 else 0.0)
    se = {k_s: (v_s[0], v_s[1] / math.sqrt(n) if n >= 2 else 0.0) for k_s, v_s in st.items()}
    v_tr, v_q, v_h, v_glob = evaluate_bilan_verdicts(
        st["d_tr_com"][0], st["d_vcom"][0], st["d_byp"][0], st["vkm_q"][0], float(np.mean([x["vkm_q_ref"] for x in recs])),
        st["d_q"][0], st["d_int"][0], st["d_loc"][0], st["d_sort"][0],
        stats={"tr_com": se["d_tr_com"], "vcom": se["d_vcom"], "byp": se["d_byp"], "q": se["d_q"], "vkm_q": se["vkm_q"],
               "int": se["d_int"], "loc": se["d_loc"], "sort": se["d_sort"]},
    )
    return {
        "int_m": st["d_int"][0], "int_sd": st["d_int"][1],
        "int_verdict": "reference" if is_ref else _verdict_seuil_sup(st["d_int"][0], se["d_int"][1], BILAN_MAX_INTERNE_PEN_PCT),
        "int_rest_m": st["d_int_rest"][0], "int_rest_sd": st["d_int_rest"][1],
        "report_int_m": st["report_int"][0], "report_int_sd": st["report_int"][1],
        "sort_m": st["d_sort"][0], "sort_sd": st["d_sort"][1], "ent_m": st["d_ent"][0], "ent_sd": st["d_ent"][1],
        "loc_m": st["d_loc"][0], "loc_sd": st["d_loc"][1],
        "vcom_m": st["d_vcom"][0], "vcom_sd": st["d_vcom"][1], "q_m": st["d_q"][0], "q_sd": st["d_q"][1],
        "trc_m": st["d_tr_com"][0], "trc_sd": st["d_tr_com"][1],
        "v_tr": "-" if is_ref else v_tr, "v_q": "-" if is_ref else v_q, "v_h": "-" if is_ref else v_h, "v_glob": "-" if is_ref else v_glob,
    }


''')

after("    EDP_LAMBDA_SC.update(lam_edp_sc)\n", '''    EDP_LAMBDA_LEVELS.clear()
    for niv in NIVEAUX_VELO:   # v58 : un calage par niveau, transmis à la page interactive
        EDP_LAMBDA_LEVELS[niv] = (
            lam_edp_sc if niv == NIVEAU_VELO
            else calibrate_edp_lambdas(G_full, pairs_by_cat, pair_dist_m=pair_od_dist, targets=NIVEAUX_VELO[niv])[0]
        )
''')
before("    FAST_PATHS = not a.chemins_nx\n", "    set_niveau_velo(a.niveau_velo)\n")
before('    ap.add_argument("--sens-uniques", type=int', '''    ap.add_argument("--niveau-velo", choices=list(NIVEAUX_VELO), default=NIVEAU_VELO,
                    help="v58 : niveau de report vers le vélo des résultats principaux (S2 interne : prudent 6 %%, central 10 %%, optimiste 14 %%)")
''')
sub('''                "ecart_interne_pct": round(100 * (cur_ev["interne"] / ref_ev["interne"] - 1), 2),
''', '''                "ecart_interne_pct": round(100 * (cur_ev["interne"] / ref_ev["interne"] - 1), 2),
                "niveau_report_velo": NIVEAU_VELO,
                "ecart_interne_ancienne_methode_pct": round(100 * (cur_ev["interne_restants"] / ref_ev["interne_restants"] - 1), 2),
                "trajets_internes_retires_pct": round(100 * (1.0 - cur_ev["interne_part_restante"]), 2),
''')

# Calcul des trois niveaux sur les mêmes tirages
before('    multiseed_summary = {"n_seeds": n_seeds, "off": {}, "pk": {}}\n', '''    # v58 : fourchette prudent / central / optimiste, évaluée sur les mêmes plans et les mêmes tirages
    niv_records = {(niv, prd, i): [] for niv in NIVEAUX_VELO for prd in ("off", "pk") for i in range(len(results))}
    niv_bench = {}

    def _run_niveaux(p_n, aff_l15_n, aff_rep_n, pend_n, dist_n, refs_n, evs_actif, garder_bench=False):
        for niv in NIVEAUX_VELO:
            bench = {"off": [], "pk": []}
            for idx_n, r_n in enumerate(results):
                meme = (niv == NIVEAU_VELO) or (idx_n == 0 and not REPUBLIQUE_SENS_UNIQUE)
                edp_n = None if meme else compute_pairs_edp_factors(
                    G_full, p_n, idx_n, rep_ow=REPUBLIQUE_SENS_UNIQUE, lam_by_cat=EDP_LAMBDA_LEVELS[niv][idx_n],
                    pair_rep_aff=aff_rep_n, pair_dist_m=dist_n,
                )
                for prd in ("off", "pk"):
                    ev_n = evs_actif[(prd, idx_n)] if meme else solve_equilibrium_with_wardrop(
                        r_n["G"], idx_n, is_peak=(prd == "pk"), ref_ev=refs_n[prd],
                        p_cat=p_n, p_l15=aff_l15_n, p_rep=aff_rep_n, p_pend=pend_n, p_edp=edp_n, skip_noshift=True,
                    )[0]
                    niv_records[(niv, prd, idx_n)].append(niveau_record(ev_n, refs_n[prd]))
                    bench[prd].append(
                        [round(float(ev_n[k_b]), 2) for k_b in ("transit_pur", "echange_sortant", "echange_entrant", "interne")]
                        + [round(float(ev_n[k_b]), 1) for k_b in ("veh_commune_h", "veh_km_urbain_h")]
                    )
            if garder_bench:
                niv_bench[niv] = bench

    print("\\nFourchette de report vélo (prudent / central / optimiste) en cours...", flush=True)
    _run_niveaux(
        pairs_by_cat, pair_l15_aff, pair_rep_aff, pair_pend_cos, pair_od_dist, {"off": base_off_nol15, "pk": base_pk_nol15},
        {**{("off", i): r["res"] for i, r in enumerate(results)}, **{("pk", i): r["res_peak"] for i, r in enumerate(peak_results)}},
        garder_bench=True,
    )
''')
sub('''            for idx_sc, r in enumerate(results):
                ev_off_i, _, _ = solve_equilibrium_with_wardrop(''', '''            evs_actif_i = {}
            for idx_sc, r in enumerate(results):
                ev_off_i, _, _ = solve_equilibrium_with_wardrop(''')
sub('''                for prd_name, cur_ev, ref_ev in (
                    ("hors_pointe", ev_off_i, ref_off_i),''', '''                evs_actif_i[("off", idx_sc)], evs_actif_i[("pk", idx_sc)] = ev_off_i, ev_pk_i
                for prd_name, cur_ev, ref_ev in (
                    ("hors_pointe", ev_off_i, ref_off_i),''')
before("            TRANSIT_EQUIV_UNITS = u_main_v57\n",   # avant de rétablir le volume de transit du tirage principal
       "            _run_niveaux(p_i, aff_l15_i, aff_rep_i, pend_i, dist_i, {\"off\": ref_off_i, \"pk\": ref_pk_i}, evs_actif_i)\n")
before("    # Complète les lignes mono-graine (les lignes multi-graines portent déjà", '''    # v58 : synthèse de la fourchette (page interactive, CSV et contrôle de cohérence avec le bloc multi-graines)
    option_active = bool(REPUBLIQUE_SENS_UNIQUE or LIGNE_15_ACTIVE)
    niveaux_velo = {
        "ordre": list(NIVEAUX_VELO), "actif": NIVEAU_VELO, "n_seeds": n_seeds,
        "libelles": {"prudent": "Prudent", "central": "Central", "optimiste": "Optimiste"},
        "cibles_interne_pct": {niv: [round(100.0 * c_sc["interne"], 1) for c_sc in tg] for niv, tg in NIVEAUX_VELO.items()},
        "cibles_echanges_pct": {niv: [round(100.0 * c_sc["echange_sortant"], 1) for c_sc in tg] for niv, tg in NIVEAUX_VELO.items()},
        "multiseed": {
            niv: {
                "n_seeds": n_seeds,
                **{prd: {i: niveau_resume(niv_records[(niv, prd, i)], i == 0 and not option_active) for i in range(len(results))} for prd in ("off", "pk")},
            } for niv in NIVEAUX_VELO
        },
        "py_bench": niv_bench,
    }
    niveaux_coherents = n_seeds < 2 or all(
        niveaux_velo["multiseed"][NIVEAU_VELO][prd][i][k_c] == multiseed_summary[prd][i][k_c]
        for prd in ("off", "pk") for i in range(len(results)) for k_c in multiseed_summary[prd][i]
    )
    pd.DataFrame([
        {
            "niveau": niv, "periode": {"off": "hors_pointe", "pk": "heure_de_pointe"}[prd], "scenario": results[i]["name"], "nb_tirages": n_seeds,
            "cible_report_interne_pct": niveaux_velo["cibles_interne_pct"][niv][i], "trajets_internes_retires_pct": s_n["report_int_m"],
            "temps_interne_pct": s_n["int_m"], "temps_interne_ecart_type": s_n["int_sd"], "temps_interne_ancienne_methode_pct": s_n["int_rest_m"],
            "temps_sortant_pct": s_n["sort_m"], "temps_desserte_pct": s_n["loc_m"], "vehicules_commune_pct": s_n["vcom_m"],
            "transit_quartiers_pct": s_n["q_m"], "transit_quartiers_ecart_type": s_n["q_sd"],
            "bilan_transit": s_n["v_tr"], "bilan_quartiers": s_n["v_q"], "bilan_habitants": s_n["v_h"], "bilan_global": s_n["v_glob"],
        }
        for niv in NIVEAUX_VELO for prd in ("off", "pk") for i in range(len(results))
        for s_n in (niveaux_velo["multiseed"][niv][prd][i],)
    ]).to_csv(FOURCHETTE_CSV, index=False, sep=";", encoding="utf-8-sig")
    for niv in NIVEAUX_VELO:
        print(f"  [{niv:9s}] pointe : " + " | ".join(
            f"S{i} interne {s_n['int_m']:+.1f} ± {s_n['int_sd']:.1f} %, véh. {s_n['vcom_m']:+.1f} %, quartiers {s_n['q_m']:+.1f} %, bilan {s_n['v_glob']}"
            for i, s_n in niveaux_velo["multiseed"][niv]["pk"].items() if i > 0))

''')
after('SENSIBILITE_CSV = os.path.join(HERE, "sensibilite_scenarios.csv")\n', 'FOURCHETTE_CSV = os.path.join(HERE, "fourchette_report_modal.csv")   # v58\n')
sub('        "n_seeds": n_seeds,\n        "junction_factor"', '        "n_seeds": n_seeds,\n        "niveaux_velo": niveaux_velo,\n        "niveaux_coherents": niveaux_coherents,\n        "junction_factor"')
sub("{SENSIBILITE_CSV}\\n", "{SENSIBILITE_CSV}\\n  {FOURCHETTE_CSV}\\n")
before('    # I14 (v56) :', '''    niv_a = params.get("niveaux_velo") or {}
    if niv_a:
        ret = {n_a: niv_a["multiseed"][n_a]["pk"][2]["report_int_m"] for n_a in niv_a["ordre"]}
        _add_chk("I58_FOURCHETTE_REPORT", "INTEGRITE", "Fourchette de report vélo ordonnée et niveau actif identique au bloc multi-graines (v58)",
                 ret["prudent"] < ret["central"] < ret["optimiste"] and bool(params.get("niveaux_coherents")),
                 "Trajets voiture internes retirés en S2 (pointe) : " + " / ".join(f"{n_a} {v_a:.1f} %" for n_a, v_a in ret.items()) + ".")

''')

# ---------------------------------------------------------------- 3. Données et moteur de la page
before('        "edp_rep_comfort": float(K_EDP_REP_BIKE),\n', '''        "edp_lambda_levels": {
            niv: [
                [float(lam_n.get(sc, {}).get(c_name, 1.0)) for c_name in ("transit_pur", "echange_sortant", "echange_entrant", "interne")]
                for sc in range(4)
            ] for niv, lam_n in EDP_LAMBDA_LEVELS.items()
        },
        "niveau_velo": NIVEAU_VELO,
''')
before('        "multiseed": multiseed_summary or None,\n', '        "niveaux_velo": params.get("niveaux_velo") or None,\n')

sub("      var catMsaTrips = [0.0, 0.0, 0.0, 0.0];\n", """      var catMsaTrips = [0.0, 0.0, 0.0, 0.0];
      /* v58 : mêmes trajets qu'en S0 (poids constants), pour un temps moyen comparable entre scénarios */
      var fixEdges = [new Float64Array(M), new Float64Array(M), new Float64Array(M), new Float64Array(M)];
      var curFixEdges = [new Float64Array(M), new Float64Array(M), new Float64Array(M), new Float64Array(M)];
      var fixMsaTrips = [0.0, 0.0, 0.0, 0.0];
""")
sub("        for (var ni = 0; ni < curUsageNames.length; ni++) curUsageNames[ni] = 0.0;\n",
    "        for (var cf0 = 0; cf0 < 4; cf0++) curFixEdges[cf0].fill(0.0);\n"
    "        for (var ni = 0; ni < curUsageNames.length; ni++) curUsageNames[ni] = 0.0;\n")
sub("          var remSum = 0.0;\n", "          var remSum = 0.0;\n          var fixSum = 0.0;\n")
after("              remSum += remF;\n", "              var fixF = (dstObj.wBase || 1.0) * dirW;\n              fixSum += fixF;\n")
after("                curCatEdges[c][pe] += remF;\n", "                curFixEdges[c][pe] += fixF;\n")
after("          catMsaTrips[c] = keepW * catMsaTrips[c] + msaW * remSum;\n", "          fixMsaTrips[c] = keepW * fixMsaTrips[c] + msaW * fixSum;\n")
after("          catEdges[3][ej] = keepW * catEdges[3][ej] + msaW * curCatEdges[3][ej];\n",
      "          for (var cf1 = 0; cf1 < 4; cf1++) fixEdges[cf1][ej] = keepW * fixEdges[cf1][ej] + msaW * curFixEdges[cf1][ej];\n")
sub("      var times = [0.0, 0.0, 0.0, 0.0];\n", "      var times = [0.0, 0.0, 0.0, 0.0];\n      var timesRestants = [0.0, 0.0, 0.0, 0.0];\n      var partRestante = [1.0, 1.0, 1.0, 1.0];\n")
sub("""          times[c2] = totT / denom;
""", """          timesRestants[c2] = totT / denom;
          var totFix = 0.0;
          var feArr = fixEdges[c2];
          for (var enf = 0; enf < M; enf++) {
            if (feArr[enf] > 0) totFix += feArr[enf] * curTt[enf];
          }
          times[c2] = totFix / fixMsaTrips[c2];
          partRestante[c2] = denom / fixMsaTrips[c2];
""")
after("        times: times,\n", "        timesRestants: timesRestants,\n        partRestante: partRestante,\n")
sub("function computeEdpPairFactors(scIdx, nCustomRules, repOnewayActive) {\n", """function normNiveauVelo(niveau) {
      return (P.edp_lambda_levels && P.edp_lambda_levels[niveau]) ? niveau : (P.niveau_velo || 'central');
    }
    function computeEdpPairFactors(scIdx, nCustomRules, repOnewayActive, niveauVelo) {
      var lamTab = (P.edp_lambda_levels && P.edp_lambda_levels[normNiveauVelo(niveauVelo)]) || P.edp_lambda;
""")
sub("(P.edp_lambda && P.edp_lambda[scIdx] && P.edp_lambda[scIdx][c] !== undefined) ? P.edp_lambda[scIdx][c] : 1.0",
    "(lamTab && lamTab[scIdx] && lamTab[scIdx][c] !== undefined) ? lamTab[scIdx][c] : 1.0")
sub("function solveEquilibriumWithWardrop(scState, periodMode, refEv, scIdx, nCustom, l15Active, repOnewayActive, wardropMode) {",
    "function solveEquilibriumWithWardrop(scState, periodMode, refEv, scIdx, nCustom, l15Active, repOnewayActive, wardropMode, niveauVelo) {")
sub("var edpByCat = computeEdpPairFactors(scIdx, nCustom, repOnewayActive);", "var edpByCat = computeEdpPairFactors(scIdx, nCustom, repOnewayActive, niveauVelo);")
sub("function simulate(scIdx, periodMode, liveRulesList, l15Active, repOnewayActive, repParvisActive, wardropMode) {\n",
    "function simulate(scIdx, periodMode, liveRulesList, l15Active, repOnewayActive, repParvisActive, wardropMode, niveauVelo) {\n"
    "      /* v58 : niveauVelo = 'prudent' | 'central' | 'optimiste' (défaut : P.niveau_velo) */\n"
    "      var nivV = normNiveauVelo(niveauVelo);\n")
sub("'_' + repTag + '_' + wMode;", "'_' + repTag + '_' + wMode + '_' + nivV;")
sub("scIdx, nCustom, l15Active, repOnewayActive, wMode)", "scIdx, nCustom, l15Active, repOnewayActive, wMode, nivV)", n=2)
sub("        wardropMode: wMode,\n", "        wardropMode: wMode,\n        niveauVelo: nivV,\n")

# ---------------------------------------------------------------- 4. Affichage
sub("    function getWardropMode() {\n", """    function getNiveauVelo() {
      var el = $('niveau_velo_sel');
      return el ? el.value : (SIM_NET.params.niveau_velo || 'central');
    }
    function getWardropMode() {
""")
sub("effParvisOn, wMode);\n", "effParvisOn, wMode, getNiveauVelo());\n")
sub("(SIM_NET.py_bench && benchPrdMatch) ? SIM_NET.py_bench[pk ? 'pk' : 'off'] : null;",
    "(SIM_NET.py_bench && benchPrdMatch) ? ((SIM_NET.niveaux_velo && SIM_NET.niveaux_velo.py_bench[getNiveauVelo()]) || SIM_NET.py_bench)[pk ? 'pk' : 'off'] : null;")
sub("        var msPrd = SIM_NET.multiseed[pk ? 'pk' : 'off'];\n",
    "        var nivMs = SIM_NET.niveaux_velo && SIM_NET.niveaux_velo.multiseed[simBundle.niveauVelo || SIM_NET.params.niveau_velo];\n"
    "        var msPrd = (nivMs || SIM_NET.multiseed)[pk ? 'pk' : 'off'];\n")
sub("if (!sens || !pk || isRefState || !msMatchesBenchCfg || !sens.by_sc || !sens.by_sc[s]) return '';",
    "if (!sens || !pk || isRefState || !msMatchesBenchCfg || !sens.by_sc || !sens.by_sc[s]) return '';\n"
    "            if (simBundle.niveauVelo && simBundle.niveauVelo !== SIM_NET.params.niveau_velo) return '';")
sub("      var habDetail = 'interne ' + (dInt", """      if (msRow && !isRefState && SIM_NET.niveaux_velo) {
        var NV = SIM_NET.niveaux_velo;
        var fmtN = function (x) { return (x > 0 ? '+' : '') + x.toFixed(1).replace('.', ',') + ' %'; };
        msBox += '<div style="margin-top:4px;padding:4px 6px;background:#f0fdf4;border:1px solid #86efac;border-radius:4px;font-size:10.2px;color:#14532d">' +
          '<b>Fourchette selon le report vers le vélo</b> (moy. ' + NV.n_seeds + ' tirages)' +
          '<table style="width:100%;font-size:10px;border-collapse:collapse;margin-top:2px"><tr style="text-align:right"><th style="text-align:left">Niveau</th><th>Report visé</th><th>Temps interne</th><th>Véhicules</th><th>Quartiers</th></tr>' +
          NV.ordre.map(function (n) {
            var rN = NV.multiseed[n][pk ? 'pk' : 'off'][s];
            return '<tr style="text-align:right' + (n === simBundle.niveauVelo ? ';font-weight:bold;background:#dcfce7' : '') + '"><td style="text-align:left">' + NV.libelles[n] + '</td><td>' +
              NV.cibles_interne_pct[n][s].toFixed(1).replace('.', ',').replace(',0', '') + ' %</td><td>' + fmtN(rN.int_m) + '</td><td>' + fmtN(rN.vcom_m) + '</td><td>' + fmtN(rN.q_m) + '</td></tr>';
          }).join('') + '</table></div>';
      }

      var habDetail = 'interne ' + (dInt""")
sub('''   <div style="margin-bottom:7px;padding:6px 8px;background:#f0fdf4;border:1px solid #86efac;border-radius:4px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
     <b style="color:#14532d">Équilibre élastique (Wardrop)</b>''', '''   <div style="margin-bottom:7px;padding:6px 8px;background:#f0fdf4;border:1px solid #86efac;border-radius:4px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
     <b style="color:#14532d">Report vers le vélo et la trottinette</b>
     <select id="niveau_velo_sel" style="font-size:10.5px;padding:1px 4px;border:1px solid #86efac;border-radius:3px;background:#fff;cursor:pointer">
      <option value="prudent"__NV_PRU__>Prudent (S2 : 6 %)</option>
      <option value="central"__NV_CEN__>Central (S2 : 10 %)</option>
      <option value="optimiste"__NV_OPT__>Optimiste (S2 : 14 %)</option>
     </select>
    </div>
    <div style="font-size:10px;color:#166534;margin-top:2px;line-height:1.28">
     Part des trajets courts en voiture à l'intérieur d'Aubervilliers qui passent au vélo ou à la trottinette. Les temps affichés comparent les <b>mêmes trajets</b> qu'à l'état actuel.
    </div>
   </div>

   <div style="margin-bottom:7px;padding:6px 8px;background:#f0fdf4;border:1px solid #86efac;border-radius:4px">
    <div style="display:flex;justify-content:space-between;align-items:center;gap:6px">
     <b style="color:#14532d">Équilibre élastique (Wardrop)</b>''')
before('        "__W_SYM_SEL__": ', '''        "__NV_PRU__": " selected" if NIVEAU_VELO == "prudent" else "",
        "__NV_CEN__": " selected" if NIVEAU_VELO == "central" else "",
        "__NV_OPT__": " selected" if NIVEAU_VELO == "optimiste" else "",
''')
sub("report vélo 3,5–9 %", "report vélo interne visé : 6,4 %, fourchette 3,9 à 9 %")
sub("report vélo 6,5–14 %", "report vélo interne visé : 10 %, fourchette 6 à 14 %")
sub("report actif jusqu'à 19 % en interne", "report interne visé : 10 %, fourchette 6 à 19 %")

# ---------------------------------------------------------------- 5. Documentation
before('        "6. ' if t.count('        "6. ') == 1 else '        "   - Trottinette électrique (EDPM, SRC-20) :', '''        f"   - v58 : FOURCHETTE DE REPORT VÉLO. Niveau des résultats principaux : {NIVEAU_VELO}. Cibles internes S1/S2/S3 :",
        "     prudent 3,9/6/6 %, central 6,4/10/10 %, optimiste 9/14/19 % (valeurs des versions 46 à 57). Repère du niveau",
        "     prudent : -6,4 % de km voiture chez les habitants des quartiers apaisés de Lambeth (Londres). S1 et échanges suivent",
        "     les proportions de S2 ; S3 = S2 en prudent et central, faute d'étude chiffrant l'effet du seul 20 km/h.",
        "     Les trois niveaux sont évalués sur les mêmes tirages : fourchette_report_modal.csv et sélecteur de la page.",
        "   - v58 : TEMPS À TRAJETS IDENTIQUES. Les temps moyens portent sur les mêmes trajets qu'en S0, à poids constants.",
        "     Avant, la moyenne ne portait que sur les voitures restantes et baissait quand les trajets longs passaient au vélo.",
''')
sub('"id_source": "SRC-20",\n            "statut": "HYPOTHESE_MODELE",', '"id_source": "SRC-20",\n            "statut": "HYPOTHESE_MODELE",')
sub('sur les tirages v46 (C15)."\n', 'sur les tirages v46 (C15). "\n                "v58 : fourchette 6 / 10 / 14 % en S2 interne ; repère prudent = étude Lambeth LTN (-6,4 % de km voiture, forte incertitude) ; '
    '10 % et 14 % restent des hypothèses au-dessus de cette mesure, appuyées sur le contexte local."\n')
i0 = t.index('"""'); i1 = t.index("\nVersion 5", i0)
base = re.match(r"\nVersion (\d+)", t[i1:]).group(1)
t = t[:i1 + 1] + f"""Version 58 : Temps à trajets identiques et fourchette de report vélo (à partir de la v57.1) :
  1. Les temps moyens (Python et page) portent sur les mêmes trajets qu'en S0 ; l'ancienne moyenne sur les seules voitures
     restantes est conservée dans `*_restants` / `timesRestants`. Report de dissuasion, Wardrop et verdicts suivent la nouvelle.
  2. Report vélo en trois niveaux (`NIVEAUX_VELO`, `--niveau-velo`, défaut central) : S2 interne 6 / 10 / 14 %.
     `simulate(..., niveauVelo)`, `SIM_NET.niveaux_velo`, `fourchette_report_modal.csv`, contrôle I58.

""" + t[i1 + 1:]
t, n1 = re.subn(r"AUDIT v5\d", "AUDIT v58", t)
t, n2 = re.subn(r"VALIDATION EMPIRIQUE \(v5\d\)", "VALIDATION EMPIRIQUE (v58)", t)
if not (n1 and n2): errs.append("titres d'audit introuvables")

# ---------------------------------------------------------------- 6. Vitesse : fiche des rues (résultat identique)
_old = """                near_other_mwy = (not is_mwy_road) and any(
                    haversine(alat, alon, float(r2["geometry"].centroid.y), float(r2["geometry"].centroid.x)) <= 22.0
                    for _, r2 in gdf.iterrows()
                    if r2.geometry is not None and not r2.geometry.is_empty
                    and (hw_types({"highway": r2.get("highway")}) & {"motorway", "trunk"})
                )
"""
if t.count(_old) == 1:   # sinon la v57 l'a déjà changé : rien à faire
    sub(_old, "                near_other_mwy = (not is_mwy_road) and any(haversine(alat, alon, y_m, x_m) <= 22.0 for y_m, x_m in mwy_centres)\n")
    after("    acc_pts = [(r[0], r[1], GRAV_POIDS[r[4]], r[3]) for r in acc_rows]\n", """    mwy_centres = [   # v58 : centres des voies rapides calculés une seule fois (environ 13 min gagnées)
        (float(r2["geometry"].centroid.y), float(r2["geometry"].centroid.x))
        for _, r2 in gdf.iterrows()
        if r2.geometry is not None and not r2.geometry.is_empty
        and (hw_types({"highway": r2.get("highway")}) & {"motorway", "trunk"})
    ]
""")

if errs:
    print("ÉCHEC, rien n'est écrit :"); [print(" -", e) for e in errs]; sys.exit(1)
compile(t, dst, "exec")
open(dst, "w", encoding="utf-8").write(t)
print("OK, base v" + base, "->", dst)
