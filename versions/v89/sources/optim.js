/* Plans de sens uniques (v70) : ce fichier sert à la fois à l'étude (node) et au bouton « Actualiser » de la page.
   Un plan est une liste de brins : e = brin fermé, ~e = brin virtuel ouvert (rue déjà à sens unique, inversée). */
const OPT = (() => {
  const nomDe = (S, e) => S.names[S.edges[e < 0 ? ~e : e][14]];
  /* états possibles de chaque rue : vers le nord ou l'est (A), l'inverse (B), ou deux moitiés opposées (AB, BA).
     Les rues de bus, les grands axes, les impasses et les rues de S.plan.hors (trafic compté trop fort) n'y sont pas. Un tronçon = [brin à fermer, brin virtuel à ouvrir ou -1]. */
  function rues(S, open0) {
    const E = S.edges, K = S.plan, N = S.nodes, ix = {}, by = {}, ouv = i => open0 ? open0[i] : (E[i][2] & 1) && (E[i][3] & 1);
    E.forEach((e, i) => (ix[e[0] + '_' + e[1]] ??= []).push(i));
    E.forEach((e, i) => {
      if (!K.t[i] || !ouv(i) || K.bus[i] || e[11] & 4096) return;
      const n = S.names[e[14]]; if (!n || n === '(sans nom)' || /^Impasse/.test(n) || K.hors && K.hors.includes(n)) return;
      const R = ix[e[1] + '_' + e[0]] || [], r = R.find(j => ouv(j));
      if (r != null) { if (K.bus[r] || !K.t[r] || e[0] > e[1]) return; (by[n] ??= []).push({ a: i, b: r, d: 1 }); }
      else { const v = R.find(j => E[j][11] & 4096); if (v != null && !K.bus[v]) (by[n] ??= []).push({ a: i, b: v, d: 0 }); }
    });
    const out = {};
    for (const n in by) {
      const p = by[n].map(q => ({ ...q, o: q.a, y: (N[E[q.a][0]][0] + N[E[q.a][1]][0]) / 2, x: (N[E[q.a][0]][1] + N[E[q.a][1]][1]) / 2 }));
      const sp = k => Math.max(...p.map(q => q[k])) - Math.min(...p.map(q => q[k])), e0 = E[p[0].a];
      const ns = sp('y') > sp('x') * .657 || p.length < 2 && Math.abs(N[e0[1]][0] - N[e0[0]][0]) > .657 * Math.abs(N[e0[1]][1] - N[e0[0]][1]);
      p.sort((u, v) => ns ? u.y - v.y : u.x - v.x);
      p.forEach(q => { const e = E[q.a], d = ns ? N[e[1]][0] - N[e[0]][0] : N[e[1]][1] - N[e[0]][1]; if (d < 0) [q.a, q.b] = [q.b, q.a]; });
      const go = (q, f) => { const g = f ? q.a : q.b, c = f ? q.b : q.a; return q.d ? [c, -1] : g === q.o ? null : [c, g]; }, mk = f => p.map((q, i) => go(q, f(i))).filter(Boolean), h = Math.floor(p.length / 2), V = [['A', mk(() => 1)], ['B', mk(() => 0)]];
      if (p.length >= 2) V.push(['AB', mk(i => i < h)], ['BA', mk(i => i >= h)]);
      const vu = new Set(); out[n] = V.filter(([, l]) => l.length && !vu.has(l.join()) && vu.add(l.join())).map(([v, l]) => ({ v, l }));
    }
    return out;
  }
  /* pose des tronçons un à un ; un tronçon qui isolerait un carrefour reste comme aujourd'hui */
  function acces(S, open0) {
    const E = S.edges, N = S.nodes.length, O = Array.from({ length: N }, () => []), I = Array.from({ length: N }, () => []), op = new Uint8Array(E.length);
    E.forEach((e, i) => { if (open0 ? open0[i] : e[3] & 1) op[i] = 1; O[e[0]].push([e[1], i]); I[e[1]].push([e[0], i]); });
    let A = 0, base = 0, B = 0;
    const nb = () => { const f = G => { const s = new Uint8Array(N), q = [A]; s[A] = 1; while (q.length) { const u = q.pop(); for (const [v, i] of G[u]) if (op[i] && !s[v]) { s[v] = 1; q.push(v); } } return s; }; const a = f(O), b = f(I); let n = 0; for (let i = 0; i < N; i++) n += a[i] & b[i]; return n; };
    for (let t = 0; t < N; t += 7) { if (!S.nodes[t][2]) continue; A = t; const k = nb(); if (k > base) { base = k; B = t; } } A = B; const op0 = op.slice();
    return { base, build(L) { op.set(op0); const o = []; for (const l of L) for (const [c, g] of l) { if (!op[c]) continue; op[c] = 0; if (g >= 0) op[g] = 1; if (nb() < base) { op[c] = 1; if (g >= 0) op[g] = 0; } else { o.push(c); if (g >= 0) o.push(~g); } } return o; } };
  }
  /* plan (liste de brins) -> {rue: tronçons} */
  function parRue(S, brins) {
    const E = S.edges, on = brins.filter(e => e < 0).map(e => ~e), o = {};
    brins.forEach(c => { if (c < 0) return; const g = on.find(j => E[j][0] === E[c][1] && E[j][1] === E[c][0]); (o[nomDe(S, c)] ??= []).push([c, g ?? -1]); });
    return o;
  }
  const LIM = 1, COUT = .25, note = (q, t, k, lim = LIM) => q + 4 * Math.max(0, t - lim) + COUT * k;
  /* adapte un plan à une situation. evalue(brins) -> {q, t, tr} : transit de quartier (%), durée en ville (%), transit par brin.
     fixe : brins que l'utilisateur a modifiés. centres : [[lat, lon]] des changements, ou null pour toute la ville. */
  async function adapter({ S, publie, open0, fixe, centres, evalue, essais = 26, suite = 10, etape = () => {} }) {
    const E = S.edges, V = rues(S, open0), A = acces(S, open0), touche = new Set([...fixe].map(e => nomDe(S, e))), map = parRue(S, publie);
    touche.forEach(n => { delete V[n]; if (map[n]) { map[n] = map[n].filter(([c, g]) => !fixe.has(c) && !fixe.has(g)); if (!map[n].length) delete map[n]; } });
    const ordre = m => Object.keys(m).sort().map(n => m[n]), ev = async m => { const b = A.build(ordre(m)), r = await evalue(b); return { m, b, ...r, J: note(r.q, r.t, Object.keys(m).length) }; };
    const loin = l => centres && Math.min(...l.map(([c]) => { const a = S.nodes[E[c][0]]; return Math.min(...centres.map(z => Math.hypot((z[0] - a[0]) * 111195, (z[1] - a[1]) * 73100))); })) > 700;
    let cur = await ev(map); const C = [];
    for (const n in V) for (const { l } of V[n]) {
      if (loin(l) || map[n] && map[n].join() === l.join()) continue;
      C.push({ n, l, w: l.reduce((s, [c]) => s + (cur.tr[c] || 0) * E[c][4], 0) * (map[n] ? 1.5 : 1) });
    }
    const sans = Object.keys(map).filter(n => !touche.has(n) && !loin(map[n])).map(n => ({ n, l: null }));
    C.sort((a, b) => b.w - a.w); const L = [...sans.slice(0, 8), ...C.filter(c => c.w > 0)].slice(0, essais);
    const poser = (m, c) => { const o = { ...m }; if (c.l) o[c.n] = c.l; else delete o[c.n]; return o; };
    /* etape(nom, numéro, total) : pour suivre l'avancement */
    let no = 0; for (const c of L) { etape('rues', ++no, L.length); const x = await ev(poser(cur.m, c)); c.g = x.J - cur.J; }
    L.sort((a, b) => a.g - b.g); let k = 0; const vu = new Set(), reste = Math.min(suite, new Set(L.filter(c => c.g <= -.3).map(c => c.n)).size);
    etape('ensemble', 0, reste);
    for (const c of L) { if (c.g > -.3 || k >= suite) break; if (vu.has(c.n)) continue; k++; etape('ensemble', Math.min(k, reste), reste); const x = await ev(poser(cur.m, c)); if (x.J < cur.J - .3) { cur = x; vu.add(c.n); } }
    return { brins: cur.b, q: cur.q, t: cur.t };
  }
  /* cherche des sens uniques pour toute la ville, sans liste préparée (maquette, 27 décembre 2026).
     evalue(plans, it) -> [{q, t, tr}] : chaque plan (liste de brins) est comparé à la ville sans aucun changement ; it = finesse du calcul.
     lim : allongement des trajets accepté (%), selon le niveau choisi ; au-delà, chaque point compte comme 4 points de transit.
     laisse : noms des rues que l'utilisateur ne veut pas voir changer.
     fixe : brins imposés (rue changée à la main, filtres), jamais touchés. max : nombre de rues au plus.
     À chaque tour : essai rapide de chaque rue candidate, puis essai des meilleures ensemble, avec un calcul plus fin. */
  async function chercher({ S, open0, fixe, evalue, departs = [], laisse = [], lim = LIM, vus = {}, max = 12, tours = 2, large = 28, etape = () => {} }) {
    const E = S.edges, V = rues(S, open0), A = acces(S, open0), touche = new Set([...[...fixe].map(e => nomDe(S, e)), ...laisse]), FIN = 25, VITE = 12, SEUIL = .4;
    touche.forEach(n => delete V[n]);
    const pose = m => { const l = Object.values(m); return A.build([...l, ...l]); }, J = (r, m) => note(r.q, r.t, Object.keys(m).length, lim);
    /* points de départ : rien, et des plans déjà étudiés (sans les rues imposées, coupés à max rues). On garde le meilleur dans la situation choisie. */
    const D0 = [{}, ...departs.map(m => Object.fromEntries(Object.entries(m).filter(([n]) => !touche.has(n)).slice(0, max)))].filter((m, i) => !i || Object.keys(m).length);
    etape('depart', 0, tours, 0); const X0 = (await evalue(D0.map(pose), FIN)).map((r, i) => ({ m: D0[i], b: pose(D0[i]), ...r, J: J(r, D0[i]), i }));
    const depart = X0[0], suivi = X0.map(x => ['départ', Object.keys(x.m).length, x.q, x.t]); let cur = X0.slice().sort((a, b) => a.J - b.J)[0], G = new Map(Object.entries(vus)); const origine = cur;
    for (let k = 0; k < tours; k++) {
      const C = [];
      for (const n in V) for (const { v, l } of V[n]) {
        if (cur.m[n] && cur.m[n].join() === l.join()) continue;
        const w = l.reduce((s, [c, g]) => s + ((cur.tr[c] || 0) + (g >= 0 ? cur.tr[g] || 0 : 0)) * E[c][4], 0) * (cur.m[n] ? 1.5 : 1), id = n + v, g = G.get(id);
        /* au premier passage, on saute ce qu'une recherche précédente a déjà jugé inutile : relancer continue au lieu de recommencer */
        if (w > 0 && !(g > (k ? 1.5 : .3))) C.push({ n, l, id, w, g });
      }
      /* premier tour : les rues où passe le plus de transit. Ensuite : les plus prometteuses, puis celles où le transit s'est reporté */
      C.sort((a, b) => k ? (a.g ?? -.5) - (b.g ?? -.5) || b.w - a.w : b.w - a.w); C.splice(k ? Math.ceil(large * .45) : large);
      const [z] = await evalue([cur.b], VITE), j0 = J(z, cur.m), P = C.map(c => ({ ...cur.m, [c.n]: c.l }));
      const noms = Object.keys(cur.m), sorties = noms.map(n => { const m = { ...cur.m }; delete m[n]; return m; });
      const tous = [...P, ...sorties], R = []; for (let i = 0; i < tous.length; i += 4) { etape('essai', k + 1, tours, i / tous.length); R.push(...await evalue(tous.slice(i, i + 4).map(pose), VITE)); }
      C.forEach((c, i) => { c.g = J(R[i], P[i]) - j0; G.set(c.id, c.g); });
      const SO = noms.map((n, i) => ({ n, m: sorties[i], g: J(R[C.length + i], sorties[i]) - j0 })).sort((a, b) => a.g - b.g), S_ = SO[0];
      const vu = new Set(), bon = C.filter(c => c.g < -SEUIL).sort((a, b) => a.g - b.g).filter(c => !vu.has(c.n) && vu.add(c.n)), essais = [];
      /* au-delà du nombre de rues permis, la moins utile sort */
      const tient = (m, neuf) => { m = { ...m }; for (const o of SO) { if (Object.keys(m).length <= max) break; if (m[o.n] && !neuf.has(o.n)) delete m[o.n]; } return m; };
      let m = cur.m; const neuf = new Set(); for (const c of bon.slice(0, 6)) { neuf.add(c.n); m = { ...m, [c.n]: c.l }; const t = tient(m, neuf); if (Object.keys(t).length <= max) essais.push(t); }
      if (bon[1]) essais.push(tient({ ...cur.m, [bon[1].n]: bon[1].l }, new Set([bon[1].n])));
      if (S_ && S_.g < SEUIL) { essais.push(S_.m); if (bon[0] && bon[0].n !== S_.n) { const q = { ...S_.m, [bon[0].n]: bon[0].l }; essais.push(tient(q, new Set([bon[0].n]))); } }
      if (!essais.length) break;
      etape('ensemble', k + 1, tours, 1); const X = (await evalue(essais.map(pose), FIN)).map((r, i) => ({ m: essais[i], b: pose(essais[i]), ...r, J: J(r, essais[i]) })).sort((a, b) => a.J - b.J)[0];
      suivi.push([Object.keys(X.m).length, X.q, X.t]);
      if (X.J >= cur.J - .2) { bon.slice(0, 3).forEach(c => G.set(c.id, 1)); if (cur.rate) break; cur = { ...cur, rate: 1 }; continue; }
      cur = X;
    }
    return { essais: Object.fromEntries(G), brins: cur.b, rues: cur.m, origine: { brins: origine.b, i: origine.i }, q: cur.q, t: cur.t, depart: { q: depart.q, t: depart.t }, suivi };
  }
  return { rues, acces, parRue, note, adapter, chercher, nomDe };
})();
if (typeof module !== 'undefined') module.exports = OPT;
