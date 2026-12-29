def build_transit_regional(G_full, in_set, ext_pool, rng, verbose=True):
    """
    v62 : couples de transit tirés dans la demande tous motifs, de commune à commune (`demande_communes_62.csv.gz`).
    Tirage systématique proportionnel aux volumes : la part de chaque commune est respectée au départ. Un flux est retenu s'il
    peut raisonnablement passer par Aubervilliers (détour <= DETOUR_MAX_RATIO) ; les flux les plus directs par la commune sont
    tirés plus souvent, avec un poids réduit d'autant. Retourne (paires, poids, drapeaux guidés) ou None.
    """
    df = load_flux_regionaux("transit")
    if df is None:
        return None
    pool = set(ext_pool)
    terr = _territoires57(ext_pool, G_full)
    df = df.sort_values(["commune_o", "commune_d"], kind="stable")
    cum = np.cumsum(df.veh_jour.values)
    pas = cum[-1] / TIRAGE62_N
    dep = rng.random() * pas
    idx = np.searchsorted(cum, dep + pas * np.arange(TIRAGE62_N))
    rows = df[["commune_o", "commune_d", "node_e", "dif_e", "node_s", "dif_s"]].values
    tir = []
    for i in idx:
        co, cd, ne, de, ns, ds = rows[min(int(i), len(rows) - 1)]
        a_n = ext_pool[rng.choice(terr[co])] if de and terr.get(co) else ne
        b_n = ext_pool[rng.choice(terr[cd])] if ds and terr.get(cd) else ns
        if a_n != b_n and a_n in pool and b_n in pool:
            tir.append((a_n, b_n, co, cd))
    nl = list(G_full.nodes)
    ix = {n: i for i, n in enumerate(nl)}
    best = {}
    for u, v, d in G_full.edges(data=True):
        kk = (ix[u], ix[v])
        best[kk] = min(best.get(kk, 1e12), float(d.get("bg_cost", d.get("travel_time", 1.0))))
    rows_i, cols_i = zip(*best.keys())
    mat = csr_matrix((list(best.values()), (rows_i, cols_i)), shape=(len(nl), len(nl)))
    src = sorted({t[0] for t in tir}, key=ix.get)
    dst = sorted({t[1] for t in tir}, key=ix.get)
    d_f = _sp_dijkstra(mat, indices=[ix[n] for n in src])
    d_b = _sp_dijkstra(mat.T.tocsr(), indices=[ix[n] for n in dst])
    # « passer par la commune » = toucher un carrefour intérieur ou une route qui longe la limite (RN 2, RD 27)
    core = [ix[n] for n in (set(in_set) | set(G_full.graph.get("limite62") or [])) if n in ix]
    si, di = {n: i for i, n in enumerate(src)}, {n: i for i, n in enumerate(dst)}
    cand, memo = [], {}
    for a_n, b_n, co, cd in tir:
        if (a_n, b_n) not in memo:
            t0 = d_f[si[a_n], ix[b_n]]
            memo[(a_n, b_n)] = float(np.min(d_f[si[a_n]][core] + d_b[di[b_n]][core])) / t0 if np.isfinite(t0) and t0 > 1.0 else 99.0
        r = memo[(a_n, b_n)]
        if r <= DETOUR_MAX_RATIO:
            cand.append((math.exp(-SELECT_DETOUR * max(0.0, r - 1.0)), a_n, b_n, co, cd))
    if len(cand) < 50:
        return None
    cp = np.cumsum([c[0] for c in cand])
    n_t = min(int(FLUX_MAX_PAIRS), len(cand))
    pas2 = cp[-1] / n_t
    ch = np.minimum(np.searchsorted(cp, rng.random() * pas2 + pas2 * np.arange(n_t)), len(cand) - 1)
    agg = {}
    FLUX_FAM_COUPLE.clear()
    for i in ch:
        p, a_n, b_n, co, cd = cand[int(i)]
        q = pas * pas2 / p
        agg[(a_n, b_n)] = agg.get((a_n, b_n), 0.0) + q
        FLUX_FAM_COUPLE.setdefault((a_n, b_n), Counter())[(co, cd)] += q
    tot_kept = sum(agg.values())
    g_sh = min(1.0, max(0.0, float(GUIDED_SHARE)))
    norm = len(agg) / tot_kept
    pairs, weights, guided = [], [], []
    for (a_n, b_n), q in agg.items():
        for flag, sh in ((0, 1.0 - g_sh), (1, g_sh)):
            if sh > 1e-6:
                pairs.append((a_n, b_n))
                weights.append(round(max(1e-5, q * norm * sh), 6))
                guided.append(flag)
    FLUX_STATS.clear()
    FLUX_STATS.update({"fenetre_vpj": round(float(cum[-1])), "captable_vpj": round(len(cand) * pas), "retenu_vpj": round(tot_kept),
                       "n_couples": len(agg), "part_guidee": g_sh, "familles_pct": {}})
    if verbose:
        print(f"Transit régional (v62) : {FLUX_STATS['fenetre_vpj']} véh/j de commune à commune autour de la ville, dont {FLUX_STATS['captable_vpj']} "
              f"pouvant y passer (détour <= {100 * (DETOUR_MAX_RATIO - 1):.0f} %) ; {len(agg)} couples tirés, {100 * g_sh:.0f} % guidés GPS (hypothèse).")
    return pairs, weights, guided


def parts_communes62(ev, pairs_by_cat, seuil_cross=True):
    """v62 : véhicules (unités du modèle) traversant réellement la commune, par couple de communes."""
    return None


def fixer_fond_reactif(G0, G_full, evs):
    """
    v62 : le trafic régional non simulé des voies rapides et des grands axes extérieurs devient une charge fixe par tronçon,
    B = max(0, taux de fond x capacité - trafic simulé en S0). Ensuite q = B + trafic simulé : une voiture renvoyée sur l'A1 s'y ajoute.
    """
    global FOND_SOMME
    n, tot = 0, [0.0, 0.0]
    for u, v, k, d in G_full.edges(keys=True, data=True):
        ins_e = (u in G0 and v in G0)
        cap2, cap1 = edge_caps(d)
        cap = max(50.0, cap1 if (_is_osm_oneway(d) or not G_full.has_edge(v, u)) else cap2)
        val = []
        for i_p, (ev, pk) in enumerate(evs):
            u_f = regional_bg_util(d, ins_e, pk)
            val.append(max(0.0, u_f - ev["q62"].get((u, v, k), 0.0) / cap) if u_f > 0 else 0.0)
        d["bg62"] = tuple(round(x, 4) for x in val)
        if G0.has_edge(u, v, k):
            G0[u][v][k]["bg62"] = d["bg62"]
        n += 1 if max(val) > 0 else 0
    FOND_SOMME = True
    return n
