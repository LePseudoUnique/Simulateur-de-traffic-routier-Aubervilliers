def com62_paires(p):
    """v62 : pour chaque paire, liste [(commune d'origine, commune de destination, part)] (part de plus forte à plus faible)."""
    out = {c: [] for c in ("transit_pur", "echange_sortant", "echange_entrant", "interne")}
    for a_n, b_n in p.get("transit_pur", []):
        f = FLUX_FAM_COUPLE.get((a_n, b_n)) or {}
        t = sum(f.values()) or 1.0
        out["transit_pur"].append([(o, d, round(float(q / t), 4)) for (o, d), q in sorted(f.items(), key=lambda x: -x[1])])
    for cat, cle, ext in (("echange_sortant", "sortant", 1), ("echange_entrant", "entrant", 0)):
        for pr in p.get(cat, []):
            f = (ECHANGE_COM62.get(cle) or {}).get(pr[ext]) or {}
            t = sum(f.values()) or 1.0
            top = sorted(f.items(), key=lambda x: -x[1])[:12]
            out[cat].append([(("93001", c) if ext else (c, "93001")) + (round(float(q / t), 4),) for c, q in top])
    out["interne"] = [[("93001", "93001", 1.0)] for _ in p.get("interne", [])]
    return out


def champs_com62(com, idx):
    """v62 : (indice commune d'origine, indice commune de destination) de la part principale d'une paire ; -1 si inconnu."""
    return [idx.get(com[0][0], -1), idx.get(com[0][1], -1)] if com else [-1, -1]


def liste_communes62():
    """v62 : communes dans l'ordre du fichier, et indice par code."""
    com = communes62()
    lst = [{"code": k, "nom": v[0], "lat": round(v[2], 4), "lon": round(v[1], 4), "groupe": groupe62(k)} for k, v in com.items()]
    return lst, {c["code"]: i for i, c in enumerate(lst)}


def bilan62(G0, G_full, p, com, ev_kw, u):
    """v62 : véhicules par jour par commune (transit traversant) et par arête intérieure (communes d'origine), en S0 à la pointe."""
    aretes = [e for e in G0.edges(keys=True)]
    trk = {e: [(i, 1.0)] for i, e in enumerate(aretes)}
    ev = evaluate(G0, p, track_edges=trk, transit_units=u, **ev_kw)
    f = PEAK_DEMAND_FACTOR * ev_kw["demand_scale_h"] / K_PEAK_TO_DAILY
    par_a = {}
    for (c_n, p_i), dd in ev["track_flow"].items():
        for i, q in dd.items():
            z = par_a.setdefault(i, Counter())
            for co, _, sh in com[c_n][p_i]:
                z[co] += q * f * sh
    w = np.array(get_cat_pair_weights(p, "transit_pur"), float)
    vol = w / w.sum() * u * f
    tra_o, tra_d = Counter(), Counter()
    for p_i, sh_c in (ev.get("track_cross") or {}).items():
        for co, cd, sh in com["transit_pur"][p_i]:
            tra_o[co] += float(vol[p_i] * sh_c * sh)
            tra_d[cd] += float(vol[p_i] * sh_c * sh)
    return {"transit_o": {k: round(v, 1) for k, v in tra_o.items()}, "transit_d": {k: round(v, 1) for k, v in tra_d.items()},
            "aretes": [[str(aretes[i][0]), str(aretes[i][1]), int(aretes[i][2]), {k: round(float(v), 1) for k, v in z.items()}] for i, z in par_a.items()]}
