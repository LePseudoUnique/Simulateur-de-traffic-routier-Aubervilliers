"""Ajoute au moteur (inchangé depuis la v62) : plans remplaçables, recalcul des sens uniques, contrôle des filtres. Usage : patch_moteur.py moteur_v62.js regle_s1.js moteur_v64.js"""
import sys
s=open(sys.argv[1],encoding='utf8').read(); r=open(sys.argv[2],encoding='utf8').read()
def rep(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
rep("function evaluateCore(state, periodMode, shiftsArr, l15Active, repOnewayActive, evapRate, edpByCat) {","function evaluateCore(state, periodMode, shiftsArr, l15Active, repOnewayActive, evapRate, edpByCat, itersForce) {")
rep("var iters = isPeak ? Math.max(1, P.bpr_iters) : Math.max(1, P.offpeak_iters);","var iters = itersForce || (isPeak ? Math.max(1, P.bpr_iters) : Math.max(1, P.offpeak_iters));")
rep("        segTrFlow: segTrFlow,\n        gateInH","        segTrFlow: segTrFlow,\n        usageTransit: usageTransit, catEdges: catEdges, catMsaTrips: catMsaTrips.slice(),\n        gateInH")
rep("    var evalCache = {};","    var evalCache = {}, planId = [0, 0, 0, 0], planNo = 0;")
rep("var cacheKey = scIdx + '_' + prdM","var cacheKey = scIdx + 'p' + planId[scIdx] + '_' + prdM")
rep("    return {\n      simulate: simulate,",r+"\n    return {\n      simulate: simulate, planPas: planPas, planPublie: planPublie, traficPlan: traficPlan, evalPlan: evalPlan, poserPlan: poserPlan, controle: controle, raccourcis: raccourcis, etat: buildScenarioState,")
rep("        corridorLen: cGrp.length\n      };","        corridorLen: cGrp.length, grp: cGrp\n      };")
open(sys.argv[3],'w',encoding='utf8').write(s)
