# v69 : files d'attente aux feux et débordement sur la rue précédente. usage : patch_js.py entree.js sortie.js
import sys
s=open(sys.argv[1]).read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:60]);s=s.replace(a,b)
r('''      var busInNodes = new Float64Array(N);
''','''      var busInNodes = new Float64Array(N);
      /* v69 : files d'attente. Une approche est « à feu » si son délai de base est celui d'un feu (12 s) ou d'un croisement d'axes (8 s) */
      var FILES = P.file_kappa_axe > 0, aFeu = new Uint8Array(M), capF = new Float64Array(M), refus = new Float64Array(M), outAll = new Float64Array(N), perte = new Float64Array(N), fileH = P.file_periode_h || 1.0, retardBus = new Float64Array(M);
      if (FILES) for (var ef = 0; ef < M; ef++) {
        aFeu[ef] = (edgeJDel[ef] === 12.0 || edgeJDel[ef] === 8.0) && (edgeFlags[ef] & 2) === 0 ? 1 : 0;
        capF[ef] = Math.max(50.0, cap[ef] * ((edgeFlags[ef] & 4) !== 0 ? P.file_kappa_axe : P.file_kappa_locale) * (rawEdges[ef][20] || 1.0)); retardBus[ef] = rawEdges[ef][19] || 0.0;
      }
''')
r('''        for (i = 0; i < M; i++) {
          if (!openEval[i]) { outTt[i] = 1e9; continue; }
          var rho = rhoArr[i];''','''        if (FILES) {
          /* une file plus longue que la rue bloque une partie du carrefour amont, à proportion des voitures qui vont vers cette rue */
          for (n = 0; n < N; n++) { outAll[n] = 0.0; perte[n] = 0.0; }
          for (i = 0; i < M; i++) if (openEval[i]) outAll[edgeU[i]] += qTot[i];
          for (var tour = 0; tour < 3; tour++) {
            for (n = 0; n < N; n++) refus[n] = 0.0;
            for (i = 0; i < M; i++) {
              if (!openEval[i] || !aFeu[i]) continue;
              var cE = capF[i] * (1.0 - Math.min(P.file_perte_max, perte[edgeV[i]])), xE = qTot[i] / cE;
              if (xE <= 1.0) continue;
              var stock = 0.5 * (qTot[i] - cE) * fileH * P.file_m_par_voiture / Math.max(1.0, edgeLanes[i] || 1.0);
              refus[edgeU[i]] += (qTot[i] / Math.max(1.0, outAll[edgeU[i]])) * Math.min(1.0, stock / Math.max(20.0, edgeLen[i])) * (1.0 - 1.0 / xE);
            }
            for (n = 0; n < N; n++) perte[n] = refus[n];
          }
        }
        for (i = 0; i < M; i++) {
          if (!openEval[i]) { outTt[i] = 1e9; continue; }
          var rho = rhoArr[i];''')
r('''          var t = tMove[i] * fac + jDelEff[i];
''','''          var t;
          if (FILES && aFeu[i]) {
            /* feu : attente du rouge puis file (formule du Highway Capacity Manual), à la place du terme de sursaturation */
            fac = isStruct ? 1.0 + P.str_a * Math.pow(Math.min(1.0, rho), P.str_b) : 1.0 + P.loc_a * Math.pow(Math.min(1.0, rho), P.loc_b);
            var cF = capF[i] * (1.0 - Math.min(P.file_perte_max, perte[edgeV[i]])), xF = Math.min(P.file_x_max, qTot[i] / cF);
            t = tMove[i] * fac + jDelEff[i] * 0.5 / (1.0 - 0.5 * Math.min(1.0, xF)) * 1.0 + jDelEff[i] * 0.5
              + 900.0 * fileH * ((xF - 1.0) + Math.sqrt((xF - 1.0) * (xF - 1.0) + 4.0 * xF / (cF * fileH)));
          } else t = tMove[i] * fac + jDelEff[i];
''')
r('''      var meanRhoTr = 0.0;
''','''      /* v69 : retard en plus relevé sur les horaires de bus, proportionnel au trafic. Il compte dans les durées, pas dans le choix de la route, déjà calé sur les comptages */
      if (FILES) for (var er = 0; er < M; er++) if (openEval[er]) curTt[er] += Math.min(P.file_retard_max_s, retardBus[er] * qTot[er]);

      var meanRhoTr = 0.0;
''')
if len(sys.argv)>3:   # moteur de la page : durée du même trajet sans aucun bouchon, pour afficher le temps perdu
    r('''          times[c2] = totFix / fixMsaTrips[c2];
''','''          times[c2] = totFix / fixMsaTrips[c2];
          var totVide = 0.0;
          for (var env = 0; env < M; env++) if (feArr[env] > 0) totVide += feArr[env] * (tMove[env] + jDelEff[env]);
          timesVide[c2] = totVide / fixMsaTrips[c2];
''')
    r('''      var timesRestants = [0.0, 0.0, 0.0, 0.0];
''','''      var timesRestants = [0.0, 0.0, 0.0, 0.0];
      var timesVide = [0.0, 0.0, 0.0, 0.0];
''')
    r('''        timesRestants: timesRestants,
''','''        timesRestants: timesRestants, timesVide: timesVide,
''')
open(sys.argv[2],'w').write(s)
