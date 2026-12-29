/* Trajets d'adresse à adresse (v75). Aucun calcul de trafic ici : on lit les temps de passage et les rues ouvertes que le moteur vient de calculer
   (tt, un temps par brin, 1e9 = fermé). Toute rue fermée, inversée ou ajoutée par un plan ou à la main est donc prise en compte sans autre réglage.
   Le même code sert à la page et aux contrôles (sources/tests/trajets76.js). */
const TRAJET = {
  /* choix, pas mesures : distance maximale entre une adresse et sa rue dans le modèle ; poids d'une partie à finir à pied ; écart de durée trop petit pour être annoncé */
  R: { rue: 150, pied: 3, ecart: { s: 20, part: .05 } },
  norme: s => s.replace(/œ/gi, 'oe').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim(),
  dist: (a, b) => Math.hypot((a[0] - b[0]) * 111195, (a[1] - b[1]) * 73100),
  preparer(S, C) {
    const E = S.edges, N = S.nodes, sort = N.map(() => []), entre = N.map(() => []), par = C.map(() => []), sens = new Int8Array(E.length);
    E.forEach((e, i) => { sort[e[0]].push(i); entre[e[1]].push(i); });
    const pose = (i, k) => { const a = N[E[i][0]], c = C[k].coords; sens[i] = TRAJET.dist(a, c[0]) <= TRAJET.dist(a, c.at(-1)) ? 1 : -1; par[k].push(i); };
    const cle = {}; E.forEach((e, i) => { if (e[13] >= 0) { pose(i, e[13]); cle[e[0] + '_' + e[1]] = e[13]; } });
    /* brin virtuel : sens inverse d'une rue à sens unique, sans tronçon à lui */
    const cat = E.map(e => e[13] >= 0 ? e[13] : cle[e[1] + '_' + e[0]] ?? -1); E.forEach((e, i) => { if (e[13] < 0 && cat[i] >= 0) pose(i, cat[i]); });
    const noms = C.map(c => c.nom === '(sans nom)' ? [] : c.nom.split(' / ').map(TRAJET.norme)), roul = C.map((c, k) => par[k].some(i => !(E[i][11] & 2)) && !/Tunnel|Autoroute/.test(c.nom));
    return { E, N, C, sort, entre, par, sens, cat, noms, roul, bans: S.forbidden_turns || [] };
  },
  /* la rue la plus proche d'un point ; la rue qui porte le nom de l'adresse est préférée */
  accroche(R, la, lo, nom) {
    const x = p => [(p[0] - la) * 111195, (p[1] - lo) * 73100], nn = nom ? TRAJET.norme(nom) : null; let a = null, b = null;
    R.C.forEach((c, k) => {
      if (!R.roul[k] || Math.abs(c.lat - la) > .02 || Math.abs(c.lon - lo) > .03) return;
      let l = 0, best = null; const c0 = c.coords;
      for (let j = 1; j < c0.length; j++) { const p = x(c0[j - 1]), q = x(c0[j]), dx = q[0] - p[0], dy = q[1] - p[1], L2 = dx * dx + dy * dy, t = L2 ? Math.max(0, Math.min(1, -(p[0] * dx + p[1] * dy) / L2)) : 0, d = Math.hypot(p[0] + t * dx, p[1] + t * dy), L = Math.sqrt(L2); if (!best || d < best.d) best = { d, l: l + t * L, p: [c0[j - 1][0] + t * (c0[j][0] - c0[j - 1][0]), c0[j - 1][1] + t * (c0[j][1] - c0[j - 1][1])] }; l += L; }
      if (!best) return; const r = { i: k, d: best.d, t: l ? best.l / l : 0, p: best.p }; if (!b || r.d < b.d) b = r; if (nn && R.noms[k].includes(nn) && (!a || r.d < a.d)) a = r;
    });
    return a && a.d <= TRAJET.R.rue ? { ...a, sa: true } : b && { ...b, sa: !nn };
  },
  /* points de départ ou d'arrivée : brins du tronçon, avec la part déjà parcourue dans le sens du brin */
  pose: (R, a) => R.par[a.i].map(e => ({ e, t: R.sens[e] > 0 ? a.t : 1 - a.t })),
  vide: e => e[4] / (Math.max(5, e[5]) / 3.6) + e[4] * (e[21] || 0),
  /* Adresse dans une rue fermée. Filtre : on y entre par un des deux bouts. Travaux : on s'arrête au bord, le reste à pied, au besoin sur plusieurs tronçons.
     grp(i) = tronçons entre deux carrefours, pied(i) = vrai si la rue est vraiment fermée. Rend une liste d'ensembles à essayer, du plus petit au plus grand. */
  acces(R, i, tt, grp, pied) {
    if (R.par[i].some(e => tt[e] < 1e8)) return [new Map()];
    const m = new Map(), l = [], ajoute = k => { if (R.par[k].some(e => tt[e] < 1e8)) return false; let n = false; R.par[k].forEach(e => { const x = R.E[e]; if (!(x[11] & (2 | 1024 | 4096)) && (x[2] & 1 || !R.par[k].some(f => R.E[f][2] & 1)) && !m.has(e)) { m.set(e, pied(k)); n = true; } }); return n; };
    let bord = grp(i); if (!bord.includes(i)) bord = [i]; bord.forEach(ajoute); if (!m.size) R.par[i].forEach(e => m.set(e, pied(i))); l.push(new Map(m));
    for (let tour = 0; tour < 6 && pied(i); tour++) { const n = new Set([...m.keys()].flatMap(e => [R.E[e][0], R.E[e][1]])); let plus = false; for (const u of n) for (const e of [...R.sort[u], ...R.entre[u]]) { const k = R.cat[e]; if (k >= 0 && pied(k) && ajoute(k)) plus = true; } if (!plus) break; l.push(new Map(m)); }
    return l;
  },
  /* o = {tt, bans, dep, arr, crit: 's' (durée) ou 'm' (distance), libre: Map brin -> à pied ?}. Recherche sur les brins, pour respecter les interdictions de tourner. Demi-tour seulement en bout d'impasse. */
  chemin(R, o) {
    const E = R.E, M = E.length, lib = o.libre || new Map(), tt = o.tt, ouv = e => tt[e] < 1e8 || lib.has(e), met = o.crit === 'm';
    const temps = e => tt[e] < 1e8 ? tt[e] : TRAJET.vide(E[e]), att = e => tt[e] < 1e8 ? Math.max(0, tt[e] - TRAJET.vide(E[e])) : 0, file = e => E[e][22] > 0 || att(e) > 0 ? att(e) : 0;
    /* t0 à t1 : l'attente au bout de la rue ne compte que si on va jusqu'au bout */
    const secs = (e, a, b) => (b - a) * (temps(e) - file(e)) + (b >= 1 ? file(e) : 0), cout = (e, a, b) => (lib.get(e) && tt[e] >= 1e8 ? TRAJET.R.pied : 1) * (met ? E[e][4] * (b - a) + 1e-4 * secs(e, a, b) : secs(e, a, b));
    const ban = new Set(); R.bans.concat(o.bans || []).forEach(([a, b]) => { if (ouv(a) && ouv(b)) ban.add(a * M + b); });
    const suite = e => { const l = R.sort[E[e][1]].filter(ouv), b = l.filter(f => E[f][1] !== E[e][0]), c = b.filter(f => !ban.has(e * M + f)); return c.length ? c : b.length ? b : l; };
    const D = new Float64Array(M).fill(1e30), P = new Int32Array(M).fill(-1), T0 = new Float64Array(M), F = new Uint8Array(M), H = [];
    const mettre = (k, e) => { let i = H.push([k, e]) - 1; while (i) { const p = i - 1 >> 1; if (H[p][0] <= k) break; H[i] = H[p]; i = p; } H[i] = [k, e]; };
    const tirer = () => { const r = H[0], x = H.pop(), n = H.length; if (n) { let i = 0; for (;;) { let j = 2 * i + 1; if (j >= n) break; if (j + 1 < n && H[j + 1][0] < H[j][0]) j++; if (H[j][0] >= x[0]) break; H[i] = H[j]; i = j; } H[i] = x; } return r; };
    const but = new Map(); o.arr.forEach(a => { if (ouv(a.e)) but.set(a.e, a.t); });
    let best = 1e30, fin = null; const essai = (c, e, prec, t0) => { if (c < best) { best = c; fin = { e, prec, t0 }; } };
    for (const { e, t } of o.dep) { if (!ouv(e)) continue; const c = cout(e, t, 1); if (c < D[e]) { D[e] = c; T0[e] = t; mettre(c, e); } if (but.has(e) && but.get(e) >= t) essai(cout(e, t, but.get(e)), e, -1, t); }
    while (H.length) {
      const [k, e] = tirer(); if (F[e]) continue; F[e] = 1; if (k >= best) break;
      for (const f of suite(e)) { if (but.has(f)) essai(k + cout(f, 0, but.get(f)), f, e, 0); const c = k + cout(f, 0, 1); if (c < D[f]) { D[f] = c; P[f] = e; T0[f] = 0; mettre(c, f); } }
    }
    if (!fin) return null;
    const b = [[fin.e, fin.t0, but.get(fin.e)]]; for (let e = fin.prec; e >= 0; e = P[e]) b.push([e, T0[e], 1]); b.reverse();
    const r = { brins: b, s: 0, m: 0, pied: 0 }; b.forEach(([e, a, z]) => { const l = E[e][4] * (z - a); if (lib.get(e) && tt[e] >= 1e8) r.pied += l; else { r.m += l; r.s += secs(e, a, z); } }); return r;
  },
  /* essaie les accès du plus petit au plus grand */
  trouver(R, o, A, B) { for (let k = 0; k < Math.max(A.length, B.length); k++) { const x = TRAJET.chemin(R, { ...o, libre: new Map([...A[Math.min(k, A.length - 1)], ...B[Math.min(k, B.length - 1)]]) }); if (x) return x; } return null; },
  trace(R, [e, a, z]) {
    const k = R.cat[e], c = k < 0 ? [R.N[R.E[e][0]].slice(0, 2), R.N[R.E[e][1]].slice(0, 2)] : R.sens[e] > 0 ? R.C[k].coords : R.C[k].coords.slice().reverse(), L = [0]; for (let j = 1; j < c.length; j++) L[j] = L[j - 1] + TRAJET.dist(c[j - 1], c[j]);
    const T = L.at(-1), en = l => { let j = 1; while (j < c.length - 1 && L[j] < l) j++; const u = L[j] > L[j - 1] ? (l - L[j - 1]) / (L[j] - L[j - 1]) : 0; return [c[j - 1][0] + u * (c[j][0] - c[j - 1][0]), c[j - 1][1] + u * (c[j][1] - c[j - 1][1])]; };
    return [en(a * T), ...c.filter((_, j) => L[j] > a * T + .01 && L[j] < z * T - .01), en(z * T)];
  },
  /* rues suivies, dans l'ordre, avec leur longueur */
  rues(R, b) { const o = []; b.forEach(([e, a, z]) => { const k = R.cat[e], n = k < 0 ? '(sans nom)' : R.C[k].nom.split(' / ')[0], l = R.E[e][4] * (z - a); o.at(-1)?.[0] === n ? o.at(-1)[1] += l : o.push([n, l]); }); return o; },
  /* un écart de durée est annoncé s'il dépasse les deux seuils */
  net: (a, b) => { const d = b - a; return Math.abs(d) < Math.max(TRAJET.R.ecart.s, TRAJET.R.ecart.part * a) ? 0 : Math.sign(d); }
};
if (typeof module !== 'undefined') module.exports = TRAJET;
