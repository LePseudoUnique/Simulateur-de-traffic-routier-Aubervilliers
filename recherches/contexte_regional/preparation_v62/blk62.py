def communes62():
    """v62 : code Insee -> (nom, lon, lat, diffus)."""
    if not COMMUNES62:
        df = pd.read_csv(COMMUNES_62_CSV, sep=";", dtype={"code": str})
        COMMUNES62.update({r.code: (r.nom, float(r.lon), float(r.lat), int(r.diffus)) for r in df.itertuples()})
    return COMMUNES62


def groupe62(code):
    """v62 : regroupement affiché d'une commune."""
    c = str(code)
    if c in ("CDG", "95527", "93073", "77291", "77282"):
        return "Roissy"
    if c[:3] == "751":
        return "Paris"
    return {"93": "Seine-Saint-Denis", "95": "Val-d'Oise", "92": "Hauts-de-Seine", "94": "Val-de-Marne", "77": "Seine-et-Marne",
            "78": "Yvelines", "91": "Essonne"}.get(c[:2], "Hors Île-de-France")


def load_flux_regionaux(cat):
    if not (USE_FLUX_REGIONAUX and os.path.exists(FLUX_REGIONAUX_CSV)):
        return None
    if "df" not in _DEM62:
        _DEM62["df"] = pd.read_csv(FLUX_REGIONAUX_CSV, sep=";", dtype={"commune_o": str, "commune_d": str})
    df = _DEM62["df"]
    df = df[df.categorie == cat]
    return df if len(df) else None


def _territoires57(ext_pool, G):
    """v62 : nœuds extérieurs du réseau détaillé -> commune voisine dont le centre est le plus proche (1 800 m au plus)."""
    com = communes62()
    detail = {n for u, v, d in G.edges(data=True) if not d.get("regionale") for n in (u, v)}
    ctr = [(k, v[1], v[2]) for k, v in com.items() if v[3]]
    terr = {k: [] for k, _, _ in ctr}
    for i, n in enumerate(ext_pool):
        if n not in detail:
            continue
        ds = [math.hypot((G.nodes[n]["x"] - x) * 73.2, (G.nodes[n]["y"] - y) * 111.3) for _, x, y in ctr]
        j = int(np.argmin(ds)) if ds else -1
        if j >= 0 and ds[j] <= 1.8:
            terr[ctr[j][0]].append(i)
    return terr


def flux_gate_weights(cat, ext_pool, G_ref):
    """v62 : poids des points extérieurs pour les échanges, proportionnels aux trajets tous motifs de chaque commune."""
    df = load_flux_regionaux(cat)
    if df is None:
        return None
    side, com = ("s", "commune_d") if cat == "sortant" else ("e", "commune_o")
    pos = {n: i for i, n in enumerate(ext_pool)}
    w = np.zeros(len(ext_pool))
    terr = _territoires57(ext_pool, G_ref)
    parts = {}
    for r in df.itertuples():
        c = getattr(r, com)
        if getattr(r, f"dif_{side}") and terr.get(c):
            idx = terr[c]
        else:
            idx = [pos[getattr(r, f"node_{side}")]] if getattr(r, f"node_{side}") in pos else []
        for i in idx:
            q = float(r.veh_jour) / len(idx)
            w[i] += q
            parts.setdefault(ext_pool[i], Counter())[c] += q
    ECHANGE_COM62[cat] = {n: dict(p) for n, p in parts.items()}
    return w.tolist() if w.sum() > 0 else None
