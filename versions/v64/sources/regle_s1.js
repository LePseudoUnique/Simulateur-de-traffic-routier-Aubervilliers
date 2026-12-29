    /* v64 : règle des sens uniques (scenario1 du script Python, inchangée depuis la v58), portée dans la page et recalculable sur n'importe quel réseau de départ.
       K = simNet.plan, par brin : t rue traversante candidate, b quartier, r résidentielle ou non classée, bus ligne de bus, a grand axe.
       ctx = {regles, rep, parvis, l15, bus: true (rues de bus intouchables)} ; les rues déjà modifiées à la main ne sont pas touchées. */
    var NB_RUES = 10, VAGUES = 3, ITER_VAGUE = 7, PART_MAX = 0.16;
    function traficBase(state, rep, iters, l15) {
      var ev = evaluateCore(state, 'peak', [0, 0, 0, 0], !!l15, rep, undefined, computeEdpPairFactors(0, 0, rep), iters);
      var loc = new Float64Array(M), w = [0, 0.2, 0.2, 0.6];
      for (var c = 1; c < 4; c++) { var d = ev.catMsaTrips[c]; if (d > 0) for (var e = 0; e < M; e++) loc[e] += P.transit_equiv_units * w[c] * ev.catEdges[c][e] / d; }
      return { tr: ev.usageTransit, loc: loc, u: P.transit_equiv_units };
    }
    var edpMemo = {};
    function edpPlan(sc, rep) { var k = sc + '_' + rep; return edpMemo[k] || (edpMemo[k] = computeEdpPairFactors(sc, 0, rep)); }
    function etatPlan(brins, ctx) {
      var st = buildScenarioState(0, ctx.regles || [], !!ctx.rep, !!ctx.parvis);
      brins.forEach(function (e) { st.openEval[e] = 0; st.openLoc[e] = 0; });
      return st;
    }
    function traficPlan(brins, ctx, iters) { return traficBase(etatPlan(brins, ctx), !!ctx.rep, iters, ctx.l15); }
    function evalPlan(brins, ctx) { /* pointe, sans report de dissuasion : sert seulement à comparer deux plans */
      var ev = evaluateCore(etatPlan(brins, ctx), 'peak', [0, 0, 0, 0], !!ctx.l15, !!ctx.rep, undefined, edpPlan(1, !!ctx.rep));
      return { q: ev.vkmTrQuartiers, t: ev.times[3], v: ev.vehCommuneH };
    }
    function brinsRegles(regles) { /* brins des rues modifiées à la main */
      var o = {};
      (regles || []).forEach(function (r) {
        var m = null; if (!(r.scope === 'street' && r.nameIdx >= 0)) { m = {}; (corridorCats[r.catIdx] || [r.catIdx]).forEach(function (c) { m[c] = 1; }); }
        for (var e = 0; e < M; e++) if (m ? m[edgeCatIdx[e]] : edgeNameIdx[e] === r.nameIdx) o[e] = 1;
      });
      return o;
    }
    function relies(open) { /* carrefours joignables et quittables en voiture */
      var F = new Uint8Array(N), B = new Uint8Array(N), q = [bfsAnchor], u, x, n; F[bfsAnchor] = 1;
      while (q.length) { u = q.pop(); for (x = headOut[u]; x !== -1; x = nextOut[x]) if (open[x] && !F[edgeV[x]]) { F[edgeV[x]] = 1; q.push(edgeV[x]); } }
      q = [bfsAnchor]; B[bfsAnchor] = 1;
      while (q.length) { u = q.pop(); for (x = headIn[u]; x !== -1; x = nextIn[x]) if (open[x] && !B[edgeU[x]]) { B[edgeU[x]] = 1; q.push(edgeU[x]); } }
      for (u = 0; u < N; u++) F[u] &= B[u]; return F;
    }
    function nbRelies(open) { var F = relies(open), n = 0; for (var u = 0; u < N; u++) n += F[u]; return n; }
    var masques = null;
    function poserPlan(sc, brins) { /* brins = null : retour au plan publié */
      var bit = 1 << sc, off = {}, e;
      if (!masques) masques = [edgeOpenMask.slice(), edgeLocMask.slice()];
      if (brins) brins.forEach(function (x) { off[x] = 1; });
      for (e = 0; e < M; e++) {
        edgeOpenMask[e] = (edgeOpenMask[e] & ~bit) | (brins ? (((masques[0][e] & 1) && !off[e]) ? bit : 0) : masques[0][e] & bit);
        edgeLocMask[e] = (edgeLocMask[e] & ~bit) | (brins ? (((masques[1][e] & 1) && !off[e]) ? bit : 0) : masques[1][e] & bit);
      }
      planId[sc] = ++planNo;
    }
    function planPublie() { var m = masques ? masques[0] : edgeOpenMask, o = []; for (var e = 0; e < M; e++) if ((m[e] & 1) && !(m[e] & 2)) o.push(e); return o; }
    /* générateur : rend {brins, iters} quand il lui faut le trafic du réseau en cours, reçoit {tr, loc, u} (moyenne de plusieurs tirages) */
    function* planPas(ctx) {
      var K = simNet.plan, st = buildScenarioState(0, ctx.regles || [], !!ctx.rep, !!ctx.parvis), open = st.openLoc, removed = [], actives = [], seenA = {}, fixe = brinsRegles(ctx.regles);
      var base = accessibles(), byName = {};
      for (var e = 0; e < M; e++) if (K.t[e] && open[e] && !fixe[e] && !(ctx.bus && K.bus[e])) (byName[edgeNameIdx[e]] = byName[edgeNameIdx[e]] || []).push(e);
      function accessibles() { return nbRelies(open); }
      function rev(e) { var L = edgeRevList[e]; if (L) for (var i = 0; i < L.length; i++) if (open[L[i]]) return L[i]; return -1; }
      function couper(e, nm) { open[e] = 0; if (accessibles() < base) { open[e] = 1; return false; } st.openEval[e] = 0; removed.push(e); return true; }
      var t = yield { brins: [], iters: 0 };
      for (var w = 0; w < VAGUES && actives.length < NB_RUES; w++) {
        var quota = Math.ceil((NB_RUES - actives.length) / (VAGUES - w)), cap = 0.55 * PART_MAX * t.u, S = [];
        for (var nm in byName) {
          if (seenA[nm]) continue;
          var sc = 0, ml = 0, mt = 0;
          byName[nm].forEach(function (e) {
            var c = t.tr[e]; if (!open[e] || rev(e) < 0 || c <= 0.05) return;
            var l = t.loc[e], q = c / (c + l + 1e-6); ml = Math.max(ml, l); mt = Math.max(mt, c);
            sc += c * q * q * (K.b[e] > 0 ? 1.35 : 1) * (K.r[e] ? 1.30 : 1.05);
          });
          if (sc > 0 && (ml <= cap || (ml <= 1.6 * cap && mt >= 1.35 * ml))) S.push([nm, sc]);
        }
        S.sort(function (a, b) { return b[1] - a[1]; });
        for (var k = 0, placed = 0; k < S.length && placed < quota; k++) {
          var seen = {}, pr = [], nmK = S[k][0], x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9;
          byName[nmK].forEach(function (e) {
            var a = edgeU[e], b = edgeV[e], key = Math.min(a, b) + '_' + Math.max(a, b), r = open[e] ? rev(e) : -1; if (r < 0 || seen[key]) return; seen[key] = 1;
            var y = (nodeLat[a] + nodeLat[b]) / 2, x = (nodeLon[a] + nodeLon[b]) / 2; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); pr.push({ e: e, r: r, x: x, y: y });
          });
          if (!pr.length) continue;
          var ns = (y1 - y0) > (x1 - x0) * 0.657, f = 0, bk = 0;
          var da = function (e) { return ns ? nodeLat[edgeV[e]] - nodeLat[edgeU[e]] : nodeLon[edgeV[e]] - nodeLon[edgeU[e]]; };
          pr.sort(function (a, b) { return ns ? a.y - b.y : a.x - b.x; });
          pr.forEach(function (p) { if (da(p.e) >= 0) { f += t.tr[p.e]; bk += t.tr[p.r]; } else { bk += t.tr[p.e]; f += t.tr[p.r]; } });
          var anti = f >= bk ? -1 : 1, ok = false;
          pr.forEach(function (p, i) {
            var sg = anti * (pr.length >= 3 && i >= Math.floor(pr.length / 2) ? -1 : 1), cut = da(p.e) * sg < 0 ? p.e : p.r, oth = cut === p.e ? p.r : p.e;
            if (couper(cut)) ok = true; else if (t.tr[oth] > 0.15 && couper(oth)) ok = true;
          });
          if (ok) { seenA[nmK] = 1; actives.push(+nmK); placed++; }
        }
        if (w < VAGUES - 1 && actives.length < NB_RUES) t = yield { brins: removed.slice(), iters: ITER_VAGUE };
      }
      return { brins: removed, rues: actives.map(function (i) { return names[i]; }) };
    }
    /* Contrôle des filtres (portage de `verifier`, plan_quartiers_61.py) : trajets par les petites rues, passant par la commune,
       qui relient deux axes de noms différents. Liste de {de, vers, brins}. Vide = plan étanche. */
    function raccourcis(open) {
      var K = simNet.plan, ax = [], par = [], succ = [], e, u, v, i, out = [];
      function rac(x) { while (par[x] !== x) x = par[x] = par[par[x]]; return x; }
      for (u = 0; u < N; u++) { ax.push(null); par.push(u); succ.push([]); }
      for (e = 0; e < M; e++) if (open[e] && edgeU[e] !== edgeV[e]) {
        u = edgeU[e]; v = edgeV[e];
        if (!K.a[e]) { succ[u].push([v, e]); continue; }
        var nm = names[edgeNameIdx[e]] || '';
        if (!nm || nm === '(sans nom)') { par[rac(u)] = rac(v); ax[u] = ax[u] || {}; ax[v] = ax[v] || {}; ax[u]['?'] = ax[v]['?'] = 1; }
        else nm.split(' / ').forEach(function (n) { [u, v].forEach(function (x) { (ax[x] = ax[x] || {})[n] = 1; }); });
      }
      for (u = 0; u < N; u++) if (ax[u] && ax[u]['?']) { delete ax[u]['?']; ax[u]['?' + rac(u)] = 1; }
      function commun(a, b) { for (var k in ax[a]) if (ax[b][k]) return true; return false; }
      function coeur(a, b) { return !!(simNet.nodes[a][2] || simNet.nodes[b][2]); }
      function nomAxe(a) { for (var k in ax[a]) if (k[0] !== '?') return k; return null; }
      for (var s = 0; s < N; s++) {
        if (!ax[s] || !succ[s].length) continue;
        var pr = {}, q = [2 * s], rate = {}, nr = 0; pr[2 * s] = [-1, -1];
        for (i = 0; i < q.length; i++) {
          u = q[i] >> 1; if (u !== s && ax[u]) continue;
          succ[u].forEach(function (z) { var w = 2 * z[0] + ((q[i] & 1) || coeur(u, z[0]) ? 1 : 0); if (!(w in pr) && z[0] !== s) { pr[w] = [q[i], z[1]]; q.push(w); } });
        }
        q.forEach(function (w) {
          var t = w >> 1; if (!(w & 1) || t === s || !ax[t] || commun(s, t)) return;
          var ch = [], x = w, vus = {}, ok = false; while (pr[x][0] >= 0) { ch.push(pr[x][1]); x = pr[x][0]; } ch.reverse();
          var p = [], pos = {}; pos[s] = 0; /* on retire les crochets */
          ch.forEach(function (b) { var y = edgeV[b]; if (y in pos) { while (p.length > pos[y]) delete pos[edgeV[p.pop()]]; pos[y] = p.length; } else { p.push(b); pos[y] = p.length; } });
          p.forEach(function (b) { if (coeur(edgeU[b], edgeV[b])) ok = true; });
          if (ok) out.push({ de: nomAxe(s), vers: nomAxe(t), brins: p }); else { rate[t] = 1; nr++; }
        });
        var pile = nr ? [[s, []]] : [], n = 0;
        while (pile.length && nr && n < 300000) {
          var h = pile.pop(); n++;
          succ[h[0]].forEach(function (z) {
            if (z[0] === s || h[1].some(function (b) { return edgeV[b] === z[0]; })) return;
            var c = h[1].concat(z[1]);
            if (!ax[z[0]]) { pile.push([z[0], c]); return; }
            if (rate[z[0]] && c.some(function (b) { return coeur(edgeU[b], edgeV[b]); })) { delete rate[z[0]]; nr--; out.push({ de: nomAxe(s), vers: nomAxe(z[0]), brins: c }); }
          });
        }
      }
      return out;
    }
    /* Contrôles après une modification à la main : raccourcis rouverts (filtres) et carrefours de la commune devenus inaccessibles. */
    function controle(sc, regles, rep, parvis) {
      var a = buildScenarioState(sc, regles, rep, parvis).openEval, b = relies(buildScenarioState(sc, [], rep, parvis).openEval), c = relies(a), perdus = [];
      for (var u = 0; u < N; u++) if (b[u] && !c[u] && simNet.nodes[u][2]) perdus.push(u);
      return { perdus: perdus, raccourcis: sc >= 2 ? raccourcis(a) : null };
    }
