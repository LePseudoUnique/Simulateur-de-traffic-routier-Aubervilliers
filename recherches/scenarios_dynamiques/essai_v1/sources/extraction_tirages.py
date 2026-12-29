s=open('v58/etude_circulation_aubervilliers_58.py',encoding='utf8').read()
a='    G2, filters = scenario2(G0, use0, edge_block, local_use=local_use0, reevaluate=_reeval_transit_use, inside_nodes=inside)\n'
assert s.count(a)==1
ins='''    _nl = {n: i for i, n in enumerate(G_full.nodes)}
    if os.environ["SEEDS"].startswith("1,"):
        _E = {}
        for u, v, k, d in G0.edges(keys=True, data=True):
            _E[f"{_nl[u]}_{_nl[v]}"] = [1 if _is_through_candidate(d) else 0, sorted(hw_types(d)), edge_block.get(frozenset((u, v)), -1), street_name(d), int(u in inside and v in inside), int(is_bus_corridor(d)), float(use0.get((u, v, k), 0)), float(local_use0.get((u, v, k), 0)), k]
        json.dump({"E": _E, "streets1": streets1, "oneway": [[_nl[u], _nl[v], s] for u, v, k, s in oneway_edges], "g0nodes": [_nl[n] for n in G0.nodes], "parallel": [[_nl[u], _nl[v], k] for u, v, k in G0.edges(keys=True) if k], "pi": [[_nl[u], _nl[v]] for u, v, k in (rep_info.get("parvis") or [])], "units": TRANSIT_EQUIV_UNITS}, open("meta.json", "w"))
        print("META", flush=True)
    for rep_i in [int(x) for x in os.environ["SEEDS"].split(",")]:
        p_i = build_pairs(G0, G_full=G_full, inside_nodes=inside, pois=pois, seed=SEED + 101 * rep_i, verbose=False, skip_bg_annot=True)
        aff_l15_i = compute_pairs_l15_affinities(G_full, p_i, poly=poly)
        aff_rep_i = compute_pairs_rep_affinities(G_full, p_i)
        pend_i = compute_pairs_pendular_cos(G_full, p_i)
        u_main_v57 = TRANSIT_EQUIV_UNITS
        w_i, u_i, _ = _ajuster_v57(p_i, aff_l15_i, aff_rep_i, pend_i, cibles_v57)
        p_i.weights.update(w_i)
        u_i, n_ri = elaguer_transit(p_i, u_i)
        if n_ri:
            aff_l15_i = compute_pairs_l15_affinities(G_full, p_i, poly=poly)
            aff_rep_i = compute_pairs_rep_affinities(G_full, p_i)
            pend_i = compute_pairs_pendular_cos(G_full, p_i)
        dist_i = compute_pairs_od_distances(G_full, p_i)
        _g = getattr(p_i, "guided", None) or []
        _od = {}
        for c_n in ("transit_pur", "echange_sortant", "echange_entrant", "interne"):
            _w = get_cat_pair_weights(p_i, c_n)
            _od[c_n] = [[_nl[o], _nl[d_], round(float(aff_l15_i[c_n][j]), 3), round(float(aff_rep_i[c_n][j]), 3), round(float(pend_i[c_n][j]), 3), int(dist_i[c_n][j]), round(float(_w[j]), 6), (int(_g[j]) if c_n == "transit_pur" and j < len(_g) else 0)] for j, (o, d_) in enumerate(p_i[c_n])]
        json.dump({"units": u_i, "scale": demand_scale_h, "nodes": [[round(float(G_full.nodes[n]["y"]), 6), round(float(G_full.nodes[n]["x"]), 6)] for n in G_full.nodes], "od": _od}, open(f"od_{rep_i}.json", "w"))
        TRANSIT_EQUIV_UNITS = u_main_v57
        print("OD", rep_i, round(time.time() - _t0x), flush=True)
    raise SystemExit(0)
'''
s=s.replace(a,ins+a).replace('import argparse\n','import argparse, time as _tx\n_t0x = _tx.time()\n',1)
open('v58x.py','w',encoding='utf8').write(s)
