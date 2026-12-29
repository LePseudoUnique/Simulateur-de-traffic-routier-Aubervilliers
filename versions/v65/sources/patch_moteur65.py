"""v65 : accélère la recherche des trajets du moteur v64, sans changer les résultats. Usage : patch_moteur65.py moteur_v64.js moteur_v65.js"""
import sys
s = open(sys.argv[1], encoding="utf8").read()


def rep(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:90])
    s = s.replace(a, b)


# 1) recherches communes : une seule par départ pour tous les trajets qui suivent le temps de parcours
rep("    function evaluateCore(state, periodMode,", r"""    /* v65 : recherche guidée vers les arrivées (A*). La borne d'un carrefour est le temps minimal qui le sépare d'une arrivée, routes sans
       trafic local et toutes rues ouvertes : jamais plus que le vrai temps, donc le trajet trouvé reste le plus court. */
    var recherches = null, nbTrajets = 0;
    function preparerRecherches() {
      var par = {}; recherches = [];
      for (var c = 0; c < 4; c++) groupedOd[c].forEach(function (g) {
        var k = g.o + ((c === 0 && g.g !== 1) ? 'r' : 't'), r = par[k];
        if (!r) recherches.push(r = par[k] = { o: g.o, r: c === 0 && g.g !== 1, dests: [], trajets: [] });
        g.items.forEach(function (it) { it.n = nbTrajets++; if (r.dests.indexOf(it.d) < 0) r.dests.push(it.d); r.trajets.push(it); });
      });
    }
    var bornesPar = (createTrafficEngine.bornes = createTrafficEngine.bornes || new WeakMap());
    function bornes(isPeak) { /* partagées entre les moteurs d'un même réseau */
      var B = bornesPar.get(simNet.edges); if (!B) bornesPar.set(simNet.edges, B = {});
      var k = isPeak ? 'pk' : 'off'; if (B[k]) return B[k];
      var t = new Float64Array(M), r = new Float64Array(M), jm = Math.min(1, P.oneway_static_jdel_factor) * Math.min(1, P.rep_oneway_jdel_factor, P.rep_vhugo_jdel_factor);
      for (var e = 0; e < M; e++) {
        var rho = Math.min(P.rho_cap, (isPeak ? edgeBgPk[e] : edgeBgOff[e]) * (1 - Math.max(0, P.l15_bg_relief || 0))), st = (edgeFlags[e] & 4) !== 0;
        var f = st ? 1 + P.str_a * Math.pow(rho, P.str_b) + P.str_c * Math.pow(Math.max(0, rho - P.str_rho0), 3) : 1 + P.loc_a * Math.pow(rho, P.loc_b) + P.loc_c * Math.pow(Math.max(0, rho - P.loc_rho0), 2);
        t[e] = (edgeLen[e] / (Math.max(5, edgeSpd0[e], edgeSpd3[e]) / 3.6) * f + edgeJDel[e] * jm) * (1 - 1e-6);
        r[e] = P.hierarchy_weight > 0 ? t[e] * Math.max(0.2, 1 + P.hierarchy_weight * edgeHPen[e]) : t[e];
      }
      return (B[k] = { t: t, r: r, ht: {}, hr: {} });
    }
    function versArrivee(cout, d) { /* temps minimal de chaque carrefour vers d */
      var D = new Float64Array(N).fill(1e30), H = [d], F = [0], h = new Float32Array(N); D[d] = 0;
      while (H.length) {
        var u = H[0], f = F[0], ln = H.pop(), lf = F.pop(), n = H.length, i = 0;
        if (n) { for (;;) { var l = 2 * i + 1; if (l >= n) break; if (l + 1 < n && F[l + 1] < F[l]) l++; if (lf <= F[l]) break; H[i] = H[l]; F[i] = F[l]; i = l; } H[i] = ln; F[i] = lf; }
        if (f > D[u]) continue;
        for (var e = headIn[u]; e !== -1; e = nextIn[e]) {
          var v = edgeU[e], nd = f + cout[e];
          if (nd < D[v]) { D[v] = nd; i = H.length; H.push(v); F.push(nd); while (i > 0) { var p = (i - 1) >> 1; if (F[p] <= nd) break; H[i] = H[p]; F[i] = F[p]; i = p; } H[i] = v; F[i] = nd; }
        }
      }
      for (var x = 0; x < N; x++) h[x] = D[x] * (1 - 1e-6);
      return h;
    }
    function evaluateCore(state, periodMode,""")
rep("      function runSingleSourceDijkstraTurnAug(src, costArr) {", r"""      var noeudEtat = null, arcCout = null, tamponH = null, marqueH = null, marqueG = null, tour = 0, chemE = null, chemDeb = null, chemFin = null, Bo = null;
      function preparerRapide() {
        if (!recherches) preparerRecherches();
        noeudEtat = new Int32Array(nAugStates); var a, u;
        for (u = 0; u < N; u++) { noeudEtat[u] = u; noeudEtat[destStateAug[u]] = u; }
        for (a = 0; a < augTo.length; a++) if (augRealE[a] >= 0) noeudEtat[augTo[a]] = edgeV[augRealE[a]];
        arcCout = new Float64Array(augTo.length); tamponH = new Float64Array(nAugStates); marqueG = new Int32Array(nAugStates);
        chemE = new Int32Array(65536); chemDeb = new Int32Array(nbTrajets); chemFin = new Int32Array(nbTrajets);
        /* sécurité : si une borne dépassait un temps réel, la recherche redevient celle d'origine (sans guidage) */
        Bo = bornes(isPeak); for (var e = 0; e < M; e++) if (openEval[e] && !(curTt[e] >= Bo.t[e])) { Bo = null; break; }
      }
      function chercherTous() {
        var na = augTo.length, a, pos = 0, tCout = null;
        for (var ph = 0; ph < 2; ph++) {
          var cout = ph ? routeCost : curTt;
          for (a = 0; a < na; a++) { var re = augRealE[a]; arcCout[a] = re >= 0 ? Math.max(1e-6, cout[re]) : 1e-9; }
          for (var ri = 0; ri < recherches.length; ri++) {
            var R = recherches[ri]; if (R.r !== !!ph) continue;
            var hs = []; if (Bo) { var memo = ph ? Bo.hr : Bo.ht, co = ph ? Bo.r : Bo.t; for (a = 0; a < R.dests.length; a++) hs.push(memo[R.dests[a]] || (memo[R.dests[a]] = versArrivee(co, R.dests[a]))); }
            guider(R.o, R.dests, hs);
            for (var ti = 0; ti < R.trajets.length; ti++) {
              var it = R.trajets[ti], cur = destStateAug[it.d], deb = pos, garde = 0; chemDeb[it.n] = -1;
              if (it.d === R.o || marqueG[cur] !== tour) continue;
              while (cur !== R.o && garde++ < nAugStates + 4) {
                var pe = prevRealEAug[cur]; cur = prevStateAug[cur]; if (pe < 0) continue;
                if (pos === chemE.length) { var z = new Int32Array(pos * 2); z.set(chemE); chemE = z; }
                chemE[pos++] = pe;
              }
              chemDeb[it.n] = deb; chemFin[it.n] = pos;
            }
          }
        }
      }
      function guider(src, dests, hs) {
        var HN = heapNode, HD = heapDist, g = distAug, pS = prevStateAug, pE = prevRealEAug, mk = marqueG, tH = tamponH, to = augTo, rE = augRealE, aC = arcCout, hd = augHead, fn = augNext, nE = noeudEtat, nh = hs.length, h0 = nh ? hs[0] : null;
        var T = ++tour, n = 1, reste = 0, i, j, a, u, v, f, x, h;
        stopId62++; for (i = 0; i < dests.length; i++) { j = destStateAug[dests[i]]; if (stopMark62[j] !== stopId62) { stopMark62[j] = stopId62; reste++; } }
        g[src] = 0; mk[src] = T; tH[src] = 0; pS[src] = -1; HN[0] = src; HD[0] = 0;
        while (n > 0) {
          u = HN[0]; f = HD[0]; n--;
          if (n > 0) { var ln = HN[n], lf = HD[n]; i = 0; var half = n >> 1; while (i < half) { j = 2 * i + 1; if (j + 1 < n && HD[j + 1] < HD[j]) j++; if (lf <= HD[j]) break; HN[i] = HN[j]; HD[i] = HD[j]; i = j; } HN[i] = ln; HD[i] = lf; }
          var gu = g[u]; if (f > gu + tH[u]) continue;
          if (stopMark62[u] === stopId62) { stopMark62[u] = 0; if (--reste === 0) break; }
          for (a = hd[u], j = fn[u]; a < j; a++) {
            v = to[a]; x = gu + aC[a];
            if (mk[v] === T) { if (!(x < g[v])) continue; h = tH[v]; }
            else { mk[v] = T; h = 0; if (nh) { var w = nE[v]; h = h0[w]; for (i = 1; i < nh; i++) if (hs[i][w] < h) h = hs[i][w]; } tH[v] = h; }
            g[v] = x; pS[v] = u; pE[v] = rE[a]; f = x + h;
            if (n + 1 >= HN.length) { var a1 = new Int32Array(HN.length * 2), a2 = new Float64Array(HN.length * 2); a1.set(HN); a2.set(HD); heapNode = HN = a1; heapDist = HD = a2; }
            i = n++; while (i > 0) { var p = (i - 1) >> 1; if (HD[p] <= f) break; HN[i] = HN[p]; HD[i] = HD[p]; i = p; } HN[i] = v; HD[i] = f;
          }
        }
      }

      function runSingleSourceDijkstraTurnAug(src, costArr) {""")
rep("      computeTimes(usageEdges, scaleMultAll, curTt);\n\n      for (var it = 0; it < iters; it++) {", "      computeTimes(usageEdges, scaleMultAll, curTt);\n      if (useTurnAug) preparerRapide();\n\n      for (var it = 0; it < iters; it++) {")
rep("        for (var c = 0; c < 4; c++) {\n          var unitW", "        if (useTurnAug) chercherTous();\n        for (var c = 0; c < 4; c++) {\n          var unitW")
i = s.index("            if (useTurnAug) {\n              /* v62 : arrêt dès que"); j = s.index("            var items = grp.items;", i)
s = s[:i] + "            if (!useTurnAug) runSingleSourceDijkstra(grp.o, openEval, activeWeight);\n" + s[j:]
rep("              var tDst = useTurnAug ? destStateAug[dst] : dst;\n              if (dst === grp.o || (useTurnAug ? (prevStateAug[tDst] === -1) : (prevEdge[dst] === -1))) continue;",
    "              if (dst === grp.o || (useTurnAug ? (chemDeb[dstObj.n] < 0) : (prevEdge[dst] === -1))) continue;")
i = s.index("              var curSt = tDst;\n"); j = s.index("                var uIn = nodeInside[edgeU[pe]] !== 0;", i)
s = s[:i] + """              var curSt = dst, iCh = useTurnAug ? chemDeb[dstObj.n] : 0, fCh = useTurnAug ? chemFin[dstObj.n] : 0, guard = 0;
              while (useTurnAug ? iCh < fCh : (curSt !== grp.o && guard < N)) {
                guard++;
                var pe;
                if (useTurnAug) pe = chemE[iCh++];
                else {
                  pe = prevEdge[curSt];
                  if (pe === -1) break;
                  curSt = edgeU[pe];
                }
""" + s[j:]
# l'ancienne recherche avec virages n'est plus appelée
i = s.index("      function runSingleSourceDijkstraTurnAug(src, costArr) {"); j = s.index("      computeTimes(usageEdges, scaleMultAll, curTt);\n      if (useTurnAug) preparerRapide();", i)
s = s[:i] + s[j:]
s = s.replace("marqueH = null, ", "").replace(", tCout = null;", ";")
open(sys.argv[2], "w", encoding="utf8").write(s)
