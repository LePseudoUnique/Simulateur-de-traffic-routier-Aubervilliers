"""Ajoute au moteur v59 : évaluation interne exposée, plans remplaçables, recalcul des sens uniques. Usage : patch_moteur.py moteur_v59.js regle_s1.js sortie.js"""
import sys
s=open(sys.argv[1],encoding='utf8').read(); r=open(sys.argv[2],encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
rep("function evaluateCore(state, periodMode, shiftsArr, l15Active, repOnewayActive, evapRate, edpByCat) {","function evaluateCore(state, periodMode, shiftsArr, l15Active, repOnewayActive, evapRate, edpByCat, itersForce) {")
rep("var iters = isPeak ? Math.max(1, P.bpr_iters) : Math.max(1, P.offpeak_iters);","var iters = itersForce || (isPeak ? Math.max(1, P.bpr_iters) : Math.max(1, P.offpeak_iters));")
rep("        segTrFlow: segTrFlow,\n        gateInH","        segTrFlow: segTrFlow,\n        usageTransit: usageTransit, catEdges: catEdges, catMsaTrips: catMsaTrips.slice(),\n        gateInH")
# arrêt de la recherche d'itinéraires dès que toutes les destinations sont atteintes : résultat identique, plus rapide
rep("    function runSingleSourceDijkstra(src, openArr, costArr) {","    var cibleStamp = new Int32Array(N + M + 8), cibleNo = 0, cibleReste = 0;\n    function runSingleSourceDijkstra(src, openArr, costArr) {")
rep("        if (dU > dist[u]) continue;\n","        if (dU > dist[u]) continue;\n        if (cibleStamp[u] === cibleNo) { cibleStamp[u] = 0; if (--cibleReste === 0) break; }\n")
rep("          if (dU > distAug[u]) continue;\n","          if (dU > distAug[u]) continue;\n          if (cibleStamp[u] === cibleNo) { cibleStamp[u] = 0; if (--cibleReste === 0) break; }\n")
rep("            if (useTurnAug) {\n              runSingleSourceDijkstraTurnAug(grp.o","            cibleNo++; cibleReste = 0;\n            for (var cb = 0; cb < grp.items.length; cb++) { var cT = useTurnAug ? destStateAug[grp.items[cb].d] : grp.items[cb].d; if (cibleStamp[cT] !== cibleNo) { cibleStamp[cT] = cibleNo; cibleReste++; } }\n            if (useTurnAug) {\n              runSingleSourceDijkstraTurnAug(grp.o")
rep("    var evalCache = {};","    var evalCache = {}, planId = [0, 0, 0, 0];")
rep("var cacheKey = scIdx + '_' + prdM","var cacheKey = scIdx + 'p' + planId[scIdx] + '_' + prdM")
rep("    return {\n      simulate: simulate,",r+"\n    return {\n      simulate: simulate, planSensUniques: planSensUniques, evalPlan: evalPlan, evalPlan0: evalPlan0, candidats: candidats, relie: relie, traficBase: traficBase, noms: names, poserPlan: poserPlan, etat: buildScenarioState,")
open(sys.argv[3],'w',encoding='utf8').write(s)
