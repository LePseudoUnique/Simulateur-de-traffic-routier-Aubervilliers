    /* v63 (essai) : règle S1 de la v58 (scenario1), portée dans la page et recalculable sur n'importe quel réseau de départ.
       K = simNet.plan : {t:[1 si rue traversante candidate], b:[quartier], r:[1 si résidentielle ou non classée]} par brin.
       ctx = {regles, rep, parvis, fixe:{indices de brins à ne pas toucher}} ; sources = moteurs dont on moyenne le trafic (un par tirage). */
    var NB_RUES = 10, VAGUES = 3, ITER_VAGUE = 7, PART_MAX = 0.16;
    function traficBase(state, rep, iters) {
      var ev = evaluateCore(state, 'peak', [0, 0, 0, 0], false, rep, undefined, computeEdpPairFactors(0, 0, rep), iters);
      var loc = new Float64Array(M), w = [0, 0.2, 0.2, 0.6];
      for (var c = 1; c < 4; c++) { var d = ev.catMsaTrips[c]; if (d > 0) for (var e = 0; e < M; e++) loc[e] += P.transit_equiv_units * w[c] * ev.catEdges[c][e] / d; }
      return { tr: ev.usageTransit, loc: loc, u: P.transit_equiv_units };
    }
    var edpMemo = {};
    function edpPlan(sc, rep) { var k = sc + '_' + rep; return edpMemo[k] || (edpMemo[k] = computeEdpPairFactors(sc, 0, rep)); }
    function evalPlan0() { var ev = evaluateCore(buildScenarioState(0, null, false, false), 'peak', [0, 0, 0, 0], false, false, undefined, edpPlan(0, false)); return { q: ev.vkmTrQuartiers, t: ev.times[3], v: ev.vehCommuneH }; }
    function evalPlan(brins, ctx) { /* pointe, sans report de dissuasion : sert seulement à classer les plans */
      var st = buildScenarioState(0, ctx.regles || [], !!ctx.rep, !!ctx.parvis);
      brins.forEach(function (e) { st.openEval[e] = 0; st.openLoc[e] = 0; });
      var ev = evaluateCore(st, 'peak', [0, 0, 0, 0], false, !!ctx.rep, undefined, edpPlan(1, !!ctx.rep));
      return { q: ev.vkmTrQuartiers, t: ev.times[3], v: ev.vehCommuneH };
    }
    function candidats(ctx) { /* rues à double sens, hors bus et hors brins fixés ; 4 façons de les orienter ; chaque carrefour reste relié */
      var K = simNet.plan, st = buildScenarioState(0, ctx.regles || [], !!ctx.rep, !!ctx.parvis), open = st.openLoc, by = {}, out = [], fixe = ctx.fixe || {};
      for (var e = 0; e < M; e++) if (K.t[e] && !K.bus[e] && !fixe[e] && open[e]) {
        var L = edgeRevList[e], r = -1; if (L) for (var i = 0; i < L.length; i++) if (open[L[i]] && !K.bus[L[i]]) { r = L[i]; break; }
        if (r > e) (by[edgeNameIdx[e]] = by[edgeNameIdx[e]] || []).push([e, r]);
      }
      for (var nm in by) {
        var p = by[nm], y = p.map(function (z) { return (nodeLat[edgeU[z[0]]] + nodeLat[edgeV[z[0]]]) / 2; }), x = p.map(function (z) { return (nodeLon[edgeU[z[0]]] + nodeLon[edgeV[z[0]]]) / 2; });
        var ns = Math.max.apply(0, y) - Math.min.apply(0, y) > (Math.max.apply(0, x) - Math.min.apply(0, x)) * 0.657, o = p.map(function (_, i) { return i; }).sort(function (a, b) { return ns ? y[a] - y[b] : x[a] - x[b]; });
        for (var m = 0; m < (p.length >= 3 ? 4 : 2); m++) out.push({ nom: +nm, mode: m, brins: o.map(function (j, i) {
          var e = p[j][0], d = ns ? nodeLat[edgeV[e]] - nodeLat[edgeU[e]] : nodeLon[edgeV[e]] - nodeLon[edgeU[e]], s = (m & 1 ? 1 : -1) * (m >= 2 && i >= Math.floor(p.length / 2) ? -1 : 1);
          return d * s < 0 ? p[j][0] : p[j][1]; }) });
      }
      return out;
    }
    function relie(brins, ctx) { /* retire du plan les brins qui isoleraient un carrefour */
      var st = buildScenarioState(0, ctx.regles || [], !!ctx.rep, !!ctx.parvis), open = st.openLoc, base = nbRelies(open);
      return brins.filter(function (e) { open[e] = 0; if (nbRelies(open) < base) { open[e] = 1; return false; } return true; });
    }
    function nbRelies(open) {
      var F = new Uint8Array(N), B = new Uint8Array(N), q = [bfsAnchor], n = 0, u, x; F[bfsAnchor] = 1;
      while (q.length) { u = q.pop(); for (x = headOut[u]; x !== -1; x = nextOut[x]) if (open[x] && !F[edgeV[x]]) { F[edgeV[x]] = 1; q.push(edgeV[x]); } }
      q = [bfsAnchor]; B[bfsAnchor] = 1;
      while (q.length) { u = q.pop(); for (x = headIn[u]; x !== -1; x = nextIn[x]) if (open[x] && !B[edgeU[x]]) { B[edgeU[x]] = 1; q.push(edgeU[x]); } }
      for (u = 0; u < N; u++) n += F[u] & B[u]; return n;
    }
    function poserPlan(sc, brins) {
      var bit = 1 << sc, off = {};
      brins.forEach(function (e) { off[e] = 1; });
      for (var e = 0; e < M; e++) {
        edgeOpenMask[e] = (edgeOpenMask[e] & ~bit) | (((edgeOpenMask[e] & 1) && !off[e]) ? bit : 0);
        edgeLocMask[e] = (edgeLocMask[e] & ~bit) | (((edgeLocMask[e] & 1) && !off[e]) ? bit : 0);
      }
      planId[sc]++;
    }
    function planSensUniques(ctx, trafic) {
      var K = simNet.plan, st = buildScenarioState(0, ctx.regles || [], !!ctx.rep, !!ctx.parvis), open = st.openLoc, removed = [], actives = [], seenA = {}, fixe = ctx.fixe || {};
      trafic = trafic || function (state, iters) { return traficBase(state, !!ctx.rep, iters); };
      var base = accessibles(), byName = {};
      for (var e = 0; e < M; e++) if (K.t[e] && open[e] && !fixe[e] && !(ctx.bus && K.bus[e])) (byName[edgeNameIdx[e]] = byName[edgeNameIdx[e]] || []).push(e);
      function accessibles() { return nbRelies(open); }
      function rev(e) { var L = edgeRevList[e]; if (L) for (var i = 0; i < L.length; i++) if (open[L[i]]) return L[i]; return -1; }
      function couper(e, nm) { open[e] = 0; if (accessibles() < base) { open[e] = 1; return false; } st.openEval[e] = 0; removed.push(e); return true; }
      var t = trafic(st, 0);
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
        if (w < VAGUES - 1 && actives.length < NB_RUES) t = trafic(st, ITER_VAGUE);
      }
      return { brins: removed, rues: actives.map(function (i) { return names[i]; }) };
    }
