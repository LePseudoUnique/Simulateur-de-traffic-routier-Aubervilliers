import re
import sys;p,OUT=sys.argv[1:3];s=open(p,encoding='utf8').read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]);s=s.replace(a,b)
def fn(name,new):
    global s
    m=re.search(r'^def '+name+r'\(.*?(?=^(?:def |[A-Z_]+ *=|# =====))',s,re.S|re.M);assert m,name;s=s[:m.start()]+new+s[m.end():]
b1=open('blk62.py').read();b2=open('blk62b.py').read()
r('cache_reseau_aubervilliers_v5.pkl")','cache_reseau_aubervilliers_v6.pkl")')
r('"flux_regionaux_57.csv")\n','"demande_communes_62.csv.gz")\nCOMMUNES_62_CSV = os.path.join(HERE, "communes_62.csv")\nCOMMUNES62, _DEM62, ECHANGE_COM62 = {}, {}, {}\nTIRAGE62_N = 24000             # v62 : trajets tirés dans la demande de commune à commune avant sélection\nFOND_SOMME = False             # v62 : True une fois la charge de fond figée sur S0 (q = fond + trafic simulé)\n')
for n in('load_flux_regionaux','_territoires57','flux_gate_weights'):fn(n,'')
fn('build_transit_regional',b1+'\n\n'+b2[:b2.index('def parts_communes62')]+b2[b2.index('def fixer_fond'):]+'\n\n'+open('blk62c.py').read()+'\n\n')
r('DETOUR_MAX_RATIO = 1.30 ','DETOUR_MAX_RATIO = 1.15 ')
r('SELECT_DETOUR = 12.0 ','SELECT_DETOUR = 8.0 ')
r('"transit_pur": (0.05, 20.0), "echange_sortant": (0.25, 4.0), "echange_entrant": (0.25, 4.0), "interne": (0.25, 4.0)','"transit_pur": (0.5, 2.0), "echange_sortant": (0.5, 2.0), "echange_entrant": (0.5, 2.0), "interne": (0.5, 2.0)')
r('return max(5.0, vpj * PART_POINTE_TRAJET * float(LOCAL_ALL_PURPOSES_MULT) / (DEMAND_SCALE_H_DEFAULT * PEAK_DEMAND_FACTOR))','return max(5.0, vpj * K_PEAK_TO_DAILY / (DEMAND_SCALE_H_DEFAULT * PEAK_DEMAND_FACTOR))   # v62 : demande déjà tous motifs')
r('''    t = main_type(d)
    if t in ("motorway", "trunk") or (t in ("primary", "secondary") and not inside_edge):''','''    if FOND_SOMME and "bg62" in d:
        return float(d["bg62"][0 if peak_hour else 1])
    t = main_type(d)
    if t in ("motorway", "trunk") or (t in ("primary", "secondary") and not inside_edge):''')
r('        q = np.maximum(q_sim, bg)   #','        q = (q_sim + bg) if FOND_SOMME else np.maximum(q_sim, bg)   # v62 : somme une fois le fond figé ;')
r('var q = Math.max(usage[i] * scaleMult, bg[i]);   // v57 : pas de double compte du transit régional','var q = usage[i] * scaleMult + bg[i];   // v62 : fond régional figé sur S0, une voiture renvoyée sur l\'A1 s\'y ajoute')
r('    apply_intersection_delays(G_full, factor=INTERSECTION_DELAY_FACTOR)\n    G_base','''    apply_intersection_delays(G_full, factor=INTERSECTION_DELAY_FACTOR)
    for _u, _v, _k, _d in G_full.edges(keys=True, data=True):   # v62 : axes régionaux ajoutés, feu de 8 s tous les 300 m (hypothèse)
        if _d.get("regionale"):
            _t = main_type(_d)
            _d["junction_delay"] = 0.0 if _t in ("motorway", "trunk") or "_link" in str(_d.get("highway")) else round(8.0 * float(_d["length"]) / 300.0, 2)
            _d["travel_time"] = float(_d["length"]) / (max(5.0, float(_d["speed_kph"])) / 3.6) + _d["junction_delay"]
    G_base''')
r('    cong_ratios = {edges[i]: round(float(rho[i]), 3) for i in range(M)}\n','    cong_ratios = {edges[i]: round(float(rho[i]), 3) for i in range(M)}\n    q62 = {edges[i]: float(q_sim[i]) for i in range(M) if q_sim[i] > 0}\n')
r('    out["cong_ratios"] = cong_ratios\n','    out["cong_ratios"] = cong_ratios\n    out["q62"] = q62\n')
r("""            if f_t:
                FLUX_STATS["familles_rues_comptees_pct"] = {k_f: round(100.0 * v_f / sum(f_t.values()), 1) for k_f, v_f in f_t.most_common()}
""","""            if f_t:   # v62 : part des trajets de passage ayant au moins un bout dans chaque regroupement
                g_t = Counter()
                for (c_o, c_d), v_f in f_t.items():
                    for g_ in {groupe62(c_o), groupe62(c_d)}:
                        g_t[g_] += v_f
                FLUX_STATS["familles_rues_comptees_pct"] = {k_f: round(float(100.0 * v_f / sum(f_t.values())), 1) for k_f, v_f in g_t.most_common()}
""")
m=re.search(r'    p1 = lambda x: f"\{x:\.0f\}"\n    roi = .*?sans mesure publique\)\."\)\n',s,re.S);assert m
s=s[:m.start()]+"""    p1 = lambda x: f"{x:.0f}"
    lst = ", ".join(f"{k} {p1(v)} %" for k, v in sorted(o.items(), key=lambda t: -t[1])[:6])
    return (f" Part des trajets de passage qui partent ou arrivent dans chaque secteur, sur les rues comptées : <b>{lst}</b> (un trajet a deux bouts, "
            f"le total dépasse donc 100 %). {p1(100 * GUIDED_SHARE)} % des conducteurs suivent un GPS (hypothèse, sans mesure publique).")
"""+s[m.end():]
r('''        sim_f = [sum(dd.get(i_c, 0.0) for dd in ev_f["track_flow"].values())''','''        ev_fo = evaluate(G0, pairs_by_cat, peak_hour=False, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={},
                         hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                         pair_l15_aff=pair_l15_aff, pair_rep_aff=pair_rep_aff, pair_pend_cos=pair_pend_cos,
                         rep_info=rep_info, period_mode="offpeak", transit_units=u_f)
        n_fond = fixer_fond_reactif(G0, G_full, [(ev_f, True), (ev_fo, False)])
        print(f"  Voies rapides et grands axes : charge de fond figée sur {n_fond} tronçons (v62), le trafic simulé s'y ajoute.")
        sim_f = [sum(dd.get(i_c, 0.0) for dd in ev_f["track_flow"].values())''')
r('LOCAL_ALL_PURPOSES_MULT = 1.38 ','LOCAL_ALL_PURPOSES_MULT = 1.92 ')
r('        sp = {"echange_sortant": s_out, "echange_entrant": s_in, "interne": s_int}\n    return u_tot, sp','        sp = {"echange_sortant": s_out, "echange_entrant": s_in, "interne": s_int}\n    if mult_all_purposes is None or m_all > 1.0:   # v62 : répartition de la demande tous motifs (journée, deux sens équilibrés)\n        sp = dict(LOCAL_SPLIT_62)\n    return u_tot, sp')
r('def compute_local_base_profile(','# v62 : trajets touchant Aubervilliers, demande tous motifs calée sur l\'enquête EGT 2018-2020 + 18 % livraisons et VTC (hypothèse) :\n#   41 500 sortants + 41 500 entrants + 15 400 internes par jour, soit 48,4 unités en pointe (8,5 % du trafic journalier)\nLOCAL_SPLIT_62 = {"echange_sortant": 0.421795, "echange_entrant": 0.421795, "interne": 0.15641}\n\n\ndef compute_local_base_profile(')

r('FLUX_MAX_PAIRS = 1000 ','FLUX_MAX_PAIRS = 2000 ')
r("    pairs_by_cat = build_pairs(G0, G_full=G_full, inside_nodes=inside, pois=pois)\n","    pairs_by_cat = build_pairs(G0, G_full=G_full, inside_nodes=inside, pois=pois)\n    fam_main62 = ({k: dict(v) for k, v in FLUX_FAM_COUPLE.items()}, {k: dict(v) for k, v in ECHANGE_COM62.items()})   # v62\n")
r("    od_payload = {}\n    g_list","    com_l62, com_ix62 = liste_communes62()\n    com62 = com62_paires(pairs_by_cat)\n    od_com62 = {}\n    od_payload = {}\n    g_list")
r("""                (int(g_list[idx_p]) if (c_name == "transit_pur" and idx_p < len(g_list)) else 0),
            ]""","""                (int(g_list[idx_p]) if (c_name == "transit_pur" and idx_p < len(g_list)) else 0),
                *champs_com62(com62[c_name][idx_p], com_ix62),
            ]""")
r('        "od": od_payload,\n','        "od": od_payload,\n        "communes": com_l62,\n        "od_communes": od_com62,\n')
r("    # Référence exacte du solveur Python sur S0..S3","    od_com62.update({c_n: {str(i): [[com_ix62.get(o, -1), com_ix62.get(d_, -1), sh] for o, d_, sh in z] for i, z in enumerate(zz) if len(z) > 1} for c_n, zz in com62.items()})\n    # Référence exacte du solveur Python sur S0..S3")
r("    sim_net = build_sim_payload(","    if FAM_MAIN62:\n        FLUX_FAM_COUPLE.clear()\n        FLUX_FAM_COUPLE.update(FAM_MAIN62[0])\n        ECHANGE_COM62.update(FAM_MAIN62[1])\n    sim_net = build_sim_payload(")
r("COMMUNES62, _DEM62, ECHANGE_COM62 = {}, {}, {}\n","COMMUNES62, _DEM62, ECHANGE_COM62 = {}, {}, {}\nFAM_MAIN62 = []\n")
r("    fam_main62 = (","    FAM_MAIN62[:] = (")
exec(open('txt62.py').read())
open(OUT,'w',encoding='utf8').write(s)
