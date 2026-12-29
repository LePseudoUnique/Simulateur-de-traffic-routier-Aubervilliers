"""v65 : accélère le script de la v62 sans changer ses résultats. Usage : patch_v65.py etude_62.py etude_65.py"""
import sys
s = open(sys.argv[1], encoding="utf8").read()


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:120])
    s = s.replace(a, b)


RAPIDE = '''
# ------------------------------------------------------------------ v65 : affectation vectorisée
class _StructureChemins:
    """v65 : graphe d'états de virage construit une fois par réseau (même graphe que `_FastPaths`) ; seuls les temps changent ensuite."""
    _memo = {}

    @classmethod
    def pour(cls, n_nodes, eu, ev, bans):
        cle = (n_nodes, eu.tobytes(), ev.tobytes(), tuple(bans or ()))
        st = cls._memo.get(cle)
        if st is None:
            if len(cls._memo) >= 12:
                cls._memo.pop(next(iter(cls._memo)))
            st = cls._memo[cle] = cls(n_nodes, eu, ev, bans)
        return st

    def __init__(self, n_nodes, eu, ev, bans):
        safe, rest = compute_safe_turn_bans_idx(n_nodes, eu, ev, bans) if bans else (set(), set())
        M_e = len(eu)
        if not rest:
            au, av, ar, n_st = eu, ev, np.arange(M_e, dtype=np.int64), n_nodes
            self.dest_state = np.arange(n_nodes, dtype=np.int64)
        else:
            self.dest_state = np.arange(n_nodes, dtype=np.int64)
            nxt = n_nodes
            for v_r in sorted(rest):
                self.dest_state[v_r] = nxt
                nxt += 1
            arr = np.full(M_e, -1, dtype=np.int64)
            sorties = [[] for _ in range(n_nodes)]
            eul, evl = eu.tolist(), ev.tolist()
            for e in range(M_e):
                sorties[eul[e]].append(e)
                if evl[e] in rest:
                    arr[e] = nxt
                    nxt += 1
            cible = np.where(arr >= 0, arr, ev).tolist()
            lu, lv, lr = list(eul), list(cible), list(range(M_e))
            for e in range(M_e):
                if arr[e] < 0:
                    continue
                lu.append(int(arr[e])); lv.append(int(self.dest_state[evl[e]])); lr.append(-1)
                for f in sorties[evl[e]]:
                    if (e, f) not in safe:
                        lu.append(int(arr[e])); lv.append(cible[f]); lr.append(f)
            au, av, ar, n_st = np.array(lu, dtype=np.int64), np.array(lv, dtype=np.int64), np.array(lr, dtype=np.int64), nxt
        self.n = n_st
        ordre = np.lexsort((np.arange(len(au)), av, au))
        cle = au[ordre] * n_st + av[ordre]
        prem = np.ones(len(cle), dtype=bool)
        prem[1:] = cle[1:] != cle[:-1]
        self.ar = ar[ordre]                       # arc -> tronçon réel (-1 : arc fictif)
        self.debut = np.flatnonzero(prem)         # premier arc de chaque couple (départ, arrivée)
        self.groupe = np.cumsum(prem) - 1
        self.cles = cle[self.debut]
        self.multiples = len(self.debut) < len(cle)
        self.indices = (self.cles % n_st).astype(np.int32)
        self.indptr = np.zeros(n_st + 1, dtype=np.int32)
        np.cumsum(np.bincount(self.cles // n_st, minlength=n_st), out=self.indptr[1:])

    def arbres(self, w, origines):
        """Plus courts chemins depuis `origines` ; renvoie (prédécesseurs, tronçon réel de chaque arc)."""
        w = np.maximum(w, 1e-6)
        aw = np.where(self.ar >= 0, w[self.ar], 1e-9)
        if self.multiples:                        # tronçons parallèles : le plus rapide, puis le premier
            o = np.lexsort((aw, self.groupe))
            sel = o[self.debut]
        else:
            sel = self.debut
        csr = csr_matrix((aw[sel], self.indices, self.indptr), shape=(self.n, self.n))
        _, pred = _sp_dijkstra(csr, directed=True, indices=origines, return_predecessors=True)
        return pred, self.ar[sel]

    def traces(self, pred, reel, lig, src, dst):
        """Tronçons de tous les trajets, à la suite : (tronçons dans l'ordre de parcours, numéro de trajet, trajets reliés)."""
        cur = self.dest_state[dst].copy()
        plat = pred.ravel()
        base = lig.astype(np.int64) * self.n
        relie = (src == dst) | (plat[base + cur] >= 0)
        act = np.flatnonzero(relie & (src != dst))
        cur, base, but = cur[act], base[act], src[act]
        l_e, l_p = [], []
        while len(act):
            prv = plat[base + cur].astype(np.int64)
            l_e.append(reel[np.searchsorted(self.cles, prv * self.n + cur)])
            l_p.append(act)
            suite = prv != but
            act, base, but, cur = act[suite], base[suite], but[suite], prv[suite]
        if not l_e:
            return np.empty(0, dtype=np.int64), np.empty(0, dtype=np.int64), relie
        e, p = np.concatenate(l_e[::-1]), np.concatenate(l_p[::-1])
        o = np.argsort(p, kind="stable")
        e, p = e[o], p[o]
        ok = e >= 0
        return e[ok], p[ok], relie


COEURS = min(8, os.cpu_count() or 1)   # v65 : processus utilisés pour les plus courts chemins (--coeurs)
_EQUIPE = None


def _lot_chemins(st, w, org, lig, src, dst):
    """Un paquet d'origines, calculé dans un autre processus."""
    pred, reel = st.arbres(w, org)
    e, p, ok = st.traces(pred, reel, lig, src, dst)
    return e.astype(np.int32), p.astype(np.int32), ok


def _calculer_lots(taches):
    """Répartit les paquets sur COEURS processus ; sans processus disponible, les calcule ici. Le résultat ne dépend pas du nombre de coeurs."""
    global _EQUIPE, COEURS
    if COEURS > 1 and len(taches) > 1:
        try:
            if _EQUIPE is None:
                _EQUIPE = ProcessPoolExecutor(COEURS)
            return [f.result() for f in [_EQUIPE.submit(_lot_chemins, *t) for t in taches]]
        except (OSError, RuntimeError, PermissionError) as err:
            print(f"  [v65] calcul sur un seul coeur ({type(err).__name__}).")
            COEURS, _EQUIPE = 1, None
    return [_lot_chemins(*t) for t in taches]


class _Cumul:
    """v65 : moyenne MSA par tronçon dans un tableau ; rend un Counter dont les clés sont dans le même ordre que l'ancien calcul."""

    def __init__(self, n, cles):
        self.v, self.cles, self.vus, self.ordre = np.zeros(n), cles, np.zeros(n, dtype=bool), []

    def ajouter(self, idx, poids, msa_w):
        self.v = (1.0 - msa_w) * self.v + msa_w * np.bincount(idx, weights=poids, minlength=len(self.v))
        if len(idx) and not self.vus[idx].all():
            u, pr = np.unique(idx, return_index=True)
            cur = [self.cles[i] for i in u[np.argsort(pr)].tolist()]
            anciens = set(self.ordre)
            self.ordre.extend(e for e in set(self.ordre) | set(cur) if e not in anciens)
            self.vus[u] = True

    def counter(self, rang):
        out = Counter()
        dict.update(out, zip(self.ordre, self.v[[rang[e] for e in self.ordre]].tolist()))
        return out


def _somme(x):
    """Somme de gauche à droite, comme une boucle `+=` (np.sum regroupe les termes et change le dernier chiffre)."""
    return float(np.cumsum(x)[-1]) if len(x) else 0.0


class _Suivi:
    """v65 : parts de trajets par comptage suivi (track_edges), même calcul et même ordre des clés que les dictionnaires d'origine."""

    def __init__(self):
        self.cle = np.empty(0, dtype=np.int64)
        self.rang = np.empty(0, dtype=np.int64)
        self.v = np.empty((0, 0))
        self.n = 0

    def ajouter(self, cle, val, msa_w):
        """cle : clés sans doublon dans l'ordre d'apparition ; val : contributions déjà pondérées, (k, n_colonnes)."""
        if self.v.shape[1] != val.shape[1]:
            self.v = np.empty((0, val.shape[1]))
        self.v = self.v * (1.0 - msa_w)
        pos = np.searchsorted(self.cle, cle)
        connu = pos < len(self.cle)
        connu[connu] = self.cle[pos[connu]] == cle[connu]
        self.v[pos[connu]] += val[connu]
        nv = ~connu
        if nv.any():
            c2 = np.concatenate([self.cle, cle[nv]])
            r2 = np.concatenate([self.rang, self.n + np.flatnonzero(nv)])
            v2 = np.concatenate([self.v, val[nv]])
            o = np.argsort(c2, kind="stable")
            self.cle, self.rang, self.v = c2[o], r2[o], v2[o]
        self.n += len(cle)

    def lignes(self):
        o = np.argsort(self.rang, kind="stable")
        return self.cle[o].tolist(), self.v[o]


def _affectation_rapide(iters, cats, trajets, unit_w, st, nid, edges, dref, cur_w, push_times, scale_mult, len_arr,
                        urb_e, in_e, in_set_eval, eff_excl_mwy, inside_nodes, track_edges):
    """
    v65 : remplace la boucle MSA écrite trajet par trajet. Mêmes chemins, mêmes additions dans le même ordre, donc mêmes résultats au
    dernier chiffre près. `trajets[c]` : liste (origine, destination, gps, poids restant, indice de paire, poids fixe) dans l'ordre d'origine.
    """
    M = len(edges)
    noms_l, nom_id, nom_e = [], {}, np.full(M, -1, dtype=np.int64)
    for i, d in enumerate(dref):
        nm = street_name(d)
        if nm:
            if nm not in nom_id:
                nom_id[nm] = len(noms_l)
                noms_l.append(nm)
            nom_e[i] = nom_id[nm]
    n_nom = max(1, len(noms_l))
    # tous les trajets à la suite, dans l'ordre des catégories
    lst = [(i_c, *t) for i_c, c in enumerate(cats) for t in trajets[c]]
    cat = np.array([t[0] for t in lst], dtype=np.int64)
    src = np.array([nid[t[1]] for t in lst], dtype=np.int64)
    dst = np.array([nid[t[2]] for t in lst], dtype=np.int64)
    rem = np.array([t[4] for t in lst], dtype=float)
    pid = np.array([t[5] for t in lst], dtype=np.int64)
    fix = np.array([t[6] for t in lst], dtype=float)
    wt = np.array([unit_w[c] for c in cats])[cat] * rem if lst else np.empty(0)
    tr = cat == 0
    # les conducteurs guidés et tous les trajets locaux suivent le temps de parcours : un seul calcul par origine
    temps = ~tr | (np.array([t[3] for t in lst], dtype=np.int64) == 1)
    lots = []
    for masque, k_w in ((~temps, "rc"), (temps, "t")):
        q = np.flatnonzero(masque)
        if len(q):
            org, lig = np.unique(src[q], return_inverse=True)
            lots.append((q, org, lig, k_w))
    # paquets de taille voisine, deux par coeur environ
    taille = max(1, int(np.ceil(sum(len(z[1]) for z in lots) / max(1, 2 * COEURS if COEURS > 1 else 1))))
    paquets = []
    for q, org, lig, k_w in lots:
        n_p = max(1, round(len(org) / taille))
        for b in np.array_split(np.arange(len(org)), n_p):
            m_b = (lig >= b[0]) & (lig <= b[-1])
            paquets.append((q[m_b], org[b], lig[m_b] - b[0], k_w))
    touche_bout = np.array([(t[1] in in_set_eval) or (t[2] in in_set_eval) for t in lst], dtype=bool)
    if track_edges:
        s_e, s_i, s_a = [], [], []
        ind = {e: i for i, e in enumerate(edges)}
        for e, z in track_edges.items():
            for i_t, a_t in z:
                if e in ind:
                    s_e.append(ind[e]); s_i.append(i_t); s_a.append(a_t)
        o = np.argsort(np.array(s_e, dtype=np.int64), kind="stable")
        s_e, s_i, s_a = np.array(s_e, dtype=np.int64)[o], np.array(s_i, dtype=np.int64)[o], np.array(s_a, dtype=float)[o]
        s_n = np.bincount(s_e, minlength=M)
        s_d = np.concatenate([[0], np.cumsum(s_n)[:-1]])
        n_i = int(s_i.max()) + 1 if len(s_i) else 1
        suivi, croise = _Suivi(), _Suivi()

    C = {k: _Cumul(M, edges) for k in ["tous", "transit", "croise"] + [("c", c) for c in cats] + [("f", c) for c in cats]}
    C_nom = _Cumul(n_nom, noms_l or [""])
    msa = Counter()
    n_ok = {c: 0 for c in cats}
    q_sim = rho = None

    def moy(cle, x, w):
        msa[cle] = (1.0 - w) * msa[cle] + w * float(x)

    for it in range(iters):
        msa_w = 2.0 / float(it + 2)
        l_e, l_p, relie = [], [], np.zeros(len(lst), dtype=bool)
        for (q, *_), (e, p, ok) in zip(paquets, _calculer_lots([(st, cur_w[k_w], org, lig, src[q], dst[q]) for q, org, lig, k_w in paquets])):
            l_e.append(e.astype(np.int64)); l_p.append(q[p]); relie[q] = ok
        e_f = np.concatenate(l_e) if l_e else np.empty(0, dtype=np.int64)
        p_f = np.concatenate(l_p) if l_p else np.empty(0, dtype=np.int64)
        o = np.argsort(p_f, kind="stable")
        e_f, p_f = e_f[o], p_f[o]
        w_f, c_f, t_f = wt[p_f], cat[p_f], tr[p_f]
        C["tous"].ajouter(e_f, w_f, msa_w)
        C["transit"].ajouter(e_f[t_f], w_f[t_f], msa_w)
        for i_c, c in enumerate(cats):
            m_c = c_f == i_c
            C[("c", c)].ajouter(e_f[m_c], rem[p_f[m_c]], msa_w)
            C[("f", c)].ajouter(e_f[m_c], fix[p_f[m_c]], msa_w)
            r_c = relie & (cat == i_c)
            n_ok[c] = int(r_c.sum())
            moy(("n", c), _somme(rem[r_c]), msa_w)
            moy(("nf", c), _somme(fix[r_c]), msa_w)
        # noms de rues : une seule fois par trajet
        m_n = nom_e[e_f] >= 0
        kn = np.unique(p_f[m_n] * n_nom + nom_e[e_f[m_n]])
        C_nom.ajouter(kn % n_nom, wt[kn // n_nom], msa_w)
        # passage par la commune
        u_f, i_f = urb_e[e_f], in_e[e_f]
        m_urb = np.bincount(p_f[u_f], weights=len_arr[e_f[u_f]], minlength=len(lst))
        m_tous = np.bincount(p_f[i_f], weights=len_arr[e_f[i_f]], minlength=len(lst))
        if eff_excl_mwy:
            touche = croi = m_urb >= MIN_COMMUNE_TOUCH_M
        else:
            touche, croi = touche_bout | (m_tous > 0.0), m_tous > 0.0
        croi = croi & tr & relie
        moy("reseau", _somme(wt[relie]), msa_w)
        moy("commune", _somme(wt[relie & touche]), msa_w)
        moy("tr_total", _somme(wt[relie & tr]), msa_w)
        moy("tr_cross", _somme(wt[croi]), msa_w)
        moy("tr_cross_n", _somme(rem[croi]), msa_w)
        moy("dehors", int((t_f & ~i_f).sum()) if inside_nodes is not None else 0, msa_w)
        m_x = u_f & croi[p_f]
        C["croise"].ajouter(e_f[m_x], rem[p_f[m_x]], msa_w)
        if track_edges:
            nb = s_n[e_f]
            m_t = nb > 0
            nb, e_t, p_t = nb[m_t], e_f[m_t], p_f[m_t]
            pos = np.repeat(s_d[e_t], nb) + np.arange(int(nb.sum())) - np.repeat(np.cumsum(nb) - nb, nb)
            cle = np.repeat(p_t, nb) * n_i + s_i[pos]
            u, pr, inv = np.unique(cle, return_index=True, return_inverse=True)
            a = np.bincount(inv.ravel(), weights=s_a[pos], minlength=len(u))
            o = np.argsort(pr)
            u, a = u[o], a[o]
            suivi.ajouter(u, np.column_stack([msa_w * a, msa_w * a * wt[u // n_i]]), msa_w)
            q_x = np.flatnonzero(croi)
            croise.ajouter(q_x, np.full((len(q_x), 1), msa_w), msa_w)
        q_sim = C["tous"].v * scale_mult
        rho = push_times(q_sim, ecrire=(it == iters - 1))

    rang_e = {e: i for i, e in enumerate(edges)}
    part, flux, croix = {}, {}, {}
    if track_edges:
        cl, v = suivi.lignes()
        for k, (a, f) in zip(cl, v.tolist()):
            t = k // n_i
            cc = (cats[cat[t]], int(pid[t]))
            part.setdefault(cc, {})[k % n_i] = a
            flux.setdefault(cc, {})[k % n_i] = f
        cl, v = croise.lignes()
        croix = {int(pid[t]): x[0] for t, x in zip(cl, v.tolist())}
    return {"rho": rho, "q_sim": q_sim, "msa": msa, "n_ok": n_ok, "part": part, "flux": flux, "croix": croix,
            "noms": C_nom.counter(nom_id or {"": 0}), **{k: c.counter(rang_e) for k, c in C.items()}}


'''
rep("def evaluate(G, pairs_by_cat, peak_hour=False, G_route=None, inside_nodes=None,\n", RAPIDE.lstrip("\n") + "def evaluate(G, pairs_by_cat, peak_hour=False, G_route=None, inside_nodes=None,\n")

rep("from collections import Counter\n", "from collections import Counter\nfrom concurrent.futures import ProcessPoolExecutor\n")
rep("""    ap.add_argument("--refresh", action="store_true", help="retélécharger le réseau OSM")
""", """    ap.add_argument("--coeurs", type=int, default=COEURS, help="v65 : nb de coeurs utilisés (défaut : tous, 8 au plus) ; sans effet sur les résultats")
    ap.add_argument("--refresh", action="store_true", help="retélécharger le réseau OSM")
""")
rep("""    FAST_PATHS = not a.chemins_nx
""", """    FAST_PATHS = not a.chemins_nx
    globals()["COEURS"] = max(1, int(a.coeurs))
""")
rep("""    def push_times(q_sim):
""", """    def push_times(q_sim, ecrire=True):
""")
rep("""        for d, tv, rv in zip(dref, t.tolist(), rc.tolist()):
            d["travel_time"] = tv
            d["route_cost"] = rv
        return rho
""", """        if ecrire:   # v65 : les attributs du graphe ne servent qu'à la fin (ou au moteur networkx)
            for d, tv, rv in zip(dref, t.tolist(), rc.tolist()):
                d["travel_time"] = tv
                d["route_cost"] = rv
        return rho
""")
rep("""    rho = push_times(np.zeros(M))

    for it in range(iters):
""", """    rho = push_times(np.zeros(M), ecrire=not FAST_PATHS)

    if FAST_PATHS:   # v65 : même calcul, par tableaux ; la boucle d'origine ci-dessous reste la référence (--chemins-nx)
        trajets = {}
        for c_name in cats:
            pairs = pairs_by_cat.get(c_name, [])
            aff_list = pair_l15_aff.get(c_name) or [0.0] * len(pairs)
            rep_aff_list = pair_rep_aff.get(c_name) or [0.0] * len(pairs)
            ms_rate = float(modal_shift_by_cat.get(c_name, 0.0))
            l15_cap_max = float(L15_MAX_CAPTURE.get(c_name, 0.0)) if ligne_15 else 0.0
            rep_cap = (float(REP_CORRIDOR_MAX_CAPTURE.get(c_name, 0.0)) * capture_factor(rep_dt_bus_rel_v)) if republique_ow else 0.0
            edp_list = pair_edp_pull.get(c_name) if pair_edp_pull else None
            evap_f_cat = evap_rate_v if (c_name == "transit_pur" and evap_rate_v > 0.0) else 0.0
            w_base_c = cat_pair_base_w[c_name]
            w_sum_c = max(1e-9, float(sum(w_base_c)) if w_base_c else 1.0)
            pend_list = pair_pend_cos.get(c_name) or [0.0] * len(pairs)
            if pend_sign != 0.0 and c_name == "transit_pur" and pairs:
                raw_dir_w = [max(0.35, 1.0 + pend_sign * PENDULAR_DIR_BOOST * float(pend_list[idx_p] if idx_p < len(pend_list) else 0.0)) for idx_p in range(len(pairs))]
                mean_dw = (float(sum(wd * wb for wd, wb in zip(raw_dir_w, w_base_c))) / w_sum_c) or 1.0
                dir_w_list = [round(w_d / mean_dw, 6) for w_d in raw_dir_w]
            else:
                dir_w_list = [1.0] * len(pairs)
            shiftable_f = (1.0 - FREIGHT_INCOMPRESSIBLE_SHARE) if c_name != "interne" else (1.0 - 0.5 * FREIGHT_INCOMPRESSIBLE_SHARE)
            g_flags = (getattr(pairs_by_cat, "guided", None) or []) if c_name == "transit_pur" else []
            by_orig = {}
            for idx_p, (o, dest) in enumerate(pairs):
                wb_p = float(w_base_c[idx_p]) if idx_p < len(w_base_c) else 1.0
                aff = float(aff_list[idx_p]) if idx_p < len(aff_list) else 0.0
                r_aff = float(rep_aff_list[idx_p]) if idx_p < len(rep_aff_list) else 0.0
                d_mult = dir_w_list[idx_p]
                edp_pull = float(edp_list[idx_p]) if (edp_list is not None and idx_p < len(edp_list)) else 0.0
                l15_cap = l15_cap_max * capture_factor(L15_GT_REL_GAIN * aff) if ligne_15 else 0.0
                rem_f = (
                    wb_p
                    * d_mult
                    * (1.0 - shiftable_f * ms_rate)
                    * (1.0 - shiftable_f * edp_pull)
                    * (1.0 - shiftable_f * l15_cap * aff)
                    * (1.0 - shiftable_f * rep_cap * r_aff)
                    * (1.0 - evap_f_cat)
                )
                g_f = int(g_flags[idx_p]) if idx_p < len(g_flags) else 0
                if o in nid and dest in nid:
                    by_orig.setdefault((o, g_f), []).append((o, dest, g_f, rem_f, idx_p, wb_p * d_mult))
            trajets[c_name] = [t for lot in by_orig.values() for t in lot]
        in_e_r = np.array([(u in in_set_eval) and (v in in_set_eval) for u, v, _ in edges], dtype=bool)
        R = _affectation_rapide(
            iters, cats, trajets, cat_unit_weight, _StructureChemins.pour(n_nodes, eu, ev, turn_bans_idx_eval), nid, edges, dref,
            cur_w, push_times, scale_mult, len_arr, in_e_r & ~(mwy_only & eff_excl_mwy), in_e_r, in_set_eval, eff_excl_mwy,
            inside_nodes, track_edges,
        )
        rho, q_sim, cat_n_ok, msa_r = R["rho"], R["q_sim"], R["n_ok"], R["msa"]
        usage_edges, usage_transit_edges, usage_names, tr_cross_edge_counts = R["tous"], R["transit"], R["noms"], R["croise"]
        cat_edge_counts = {c_name: R[("c", c_name)] for c_name in cats}
        fix_edge_counts = {c_name: R[("f", c_name)] for c_name in cats}
        cat_msa_trips = {c_name: msa_r[("n", c_name)] for c_name in cats}
        fix_msa_trips = {c_name: msa_r[("nf", c_name)] for c_name in cats}
        veh_reseau_eq, veh_commune_eq, tr_total_eq = msa_r["reseau"], msa_r["commune"], msa_r["tr_total"]
        tr_cross_eq, tr_cross_msa_trips, outside_transit_steps = msa_r["tr_cross"], msa_r["tr_cross_n"], msa_r["dehors"]
        track_share, track_flow, track_cross = R["part"], R["flux"], R["croix"]

    for it in range(0 if FAST_PATHS else iters):
""")

# tirages de trajets (remplace la copie séparée extraction_tirages_62.py)
rep("""    ap.add_argument("--coeurs",""", """    ap.add_argument("--tirages", default=None, metavar="0-16", help="v65 : écrit seulement les tirages de trajets demandés (od_N.json, et meta.json avec le tirage 0), puis s'arrête")
    ap.add_argument("--dossier-tirages", default="tirages", help="v65 : dossier de sortie de --tirages")
    ap.add_argument("--coeurs",""")
rep("""        for axe in sorted({cb["axe"] for cb in cibles_v57 if not cb["systra"]}):
""", """        for axe in ([] if a.tirages else sorted({cb["axe"] for cb in cibles_v57 if not cb["systra"]})):
""")
rep("""    G2, filters = scenario2_quartiers(G0, G_full)   # v61""", """    if a.tirages:   # v65
        d_t, _, f_t = a.tirages.partition("-")
        os.makedirs(a.dossier_tirages, exist_ok=True)
        rang_n = {n: i for i, n in enumerate(G_full.nodes)}

        def _ecrire(nom, x):
            with open(os.path.join(a.dossier_tirages, nom), "w") as fh:
                json.dump(x, fh)

        for rep_i in range(int(d_t), int(f_t or d_t) + 1):
            u_i = TRANSIT_EQUIV_UNITS
            if rep_i == 0:
                p_i, aff_l15_i, aff_rep_i, pend_i = pairs_by_cat, pair_l15_aff, pair_rep_aff, pair_pend_cos
                FLUX_FAM_COUPLE.clear()
                FLUX_FAM_COUPLE.update(FAM_MAIN62[0])
                ECHANGE_COM62.update(FAM_MAIN62[1])
                _ecrire("meta.json", {
                    "E": {f"{rang_n[u]}_{rang_n[v]}": [
                        1 if _is_through_candidate(d) else 0, sorted(hw_types(d)), edge_block.get(frozenset((u, v)), -1), street_name(d), int(u in inside and v in inside),
                        int(is_bus_corridor(d)), float(use0.get((u, v, k), 0)), float(local_use0.get((u, v, k), 0)), k] for u, v, k, d in G0.edges(keys=True, data=True)},
                    "streets1": streets1, "oneway": [[rang_n[u], rang_n[v], s] for u, v, k, s in oneway_edges], "g0nodes": [rang_n[n] for n in G0.nodes],
                    "parallel": [[rang_n[u], rang_n[v], k] for u, v, k in G0.edges(keys=True) if k], "pi": [[rang_n[u], rang_n[v]] for u, v, k in (rep_info.get("parvis") or [])],
                    "units": TRANSIT_EQUIV_UNITS})
            else:
                p_i = build_pairs(G0, G_full=G_full, inside_nodes=inside, pois=pois, seed=SEED + 101 * rep_i, verbose=False, skip_bg_annot=True)
                for tour_i in range(2):
                    aff_l15_i = compute_pairs_l15_affinities(G_full, p_i, poly=poly)
                    aff_rep_i = compute_pairs_rep_affinities(G_full, p_i)
                    pend_i = compute_pairs_pendular_cos(G_full, p_i)
                    if tour_i:
                        break
                    w_i, u_i, _ = _ajuster_v57(p_i, aff_l15_i, aff_rep_i, pend_i, cibles_v57)
                    p_i.weights.update(w_i)
                    u_i, n_ri = elaguer_transit(p_i, u_i)
                    if not n_ri:
                        break
            com_i, (_, com_ix) = com62_paires(p_i), liste_communes62()
            bil = bilan62(G0, G_full, p_i, com_i, dict(
                peak_hour=True, G_route=G_full, inside_nodes=inside, modal_shift_by_cat={}, hierarchy_weight=HIERARCHY_REDIRECTION_WEIGHT, demand_scale_h=demand_scale_h,
                iters_override=BPR_ITERS, pair_l15_aff=aff_l15_i, pair_rep_aff=aff_rep_i, pair_pend_cos=pend_i, rep_info=rep_info, period_mode="peak"), u_i)
            dist_i, gps_i, od_i = compute_pairs_od_distances(G_full, p_i), getattr(p_i, "guided", None) or [], {}
            for c_n in ("transit_pur", "echange_sortant", "echange_entrant", "interne"):
                w_n = get_cat_pair_weights(p_i, c_n)
                od_i[c_n] = [[rang_n[o], rang_n[d_], round(float(aff_l15_i[c_n][j]), 3), round(float(aff_rep_i[c_n][j]), 3), round(float(pend_i[c_n][j]), 3), int(dist_i[c_n][j]),
                              round(float(w_n[j]), 6), (int(gps_i[j]) if c_n == "transit_pur" and j < len(gps_i) else 0), *champs_com62(com_i[c_n][j], com_ix)] for j, (o, d_) in enumerate(p_i[c_n])]
            _ecrire(f"od_{rep_i}.json", {
                "units": u_i, "scale": demand_scale_h, "nodes": [[round(float(G_full.nodes[n]["y"]), 6), round(float(G_full.nodes[n]["x"]), 6)] for n in G_full.nodes], "od": od_i,
                "od_communes": {c_n: {str(j): [[com_ix[o], com_ix[d_], sh] for o, d_, sh in z] for j, z in enumerate(zz) if len(z) > 1} for c_n, zz in com_i.items()}, "bilan": bil})
            print(f"Tirage {rep_i} écrit.", flush=True)
        return
    G2, filters = scenario2_quartiers(G0, G_full)   # v61""")
i = s.index("Version 62 : Contexte régional commune par commune")
s = s[:i] + """Version 65 : même calcul que la v62, plus rapide (résultats identiques) :
  1. Les trajets sont suivis et additionnés par tableaux (`_affectation_rapide`) au lieu d'être parcourus rue par rue. La boucle d'origine
     reste disponible avec `--chemins-nx`.
  2. Les plus courts chemins sont répartis sur les coeurs de l'ordinateur (`--coeurs`), sans effet sur les résultats.
  3. `--tirages 0-16` écrit les tirages de trajets, sans copie séparée du script.

""" + s[i:]
open(sys.argv[2], "w", encoding="utf8").write(s)
