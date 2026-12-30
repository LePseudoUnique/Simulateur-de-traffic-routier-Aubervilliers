  /* opt.page (v77) : pour la page seulement. Le calcul annexe « en journée » fait avec chaque heure de pointe est sauté, car la page ne l'affiche jamais
     (offEv = null), et la mémoire des anciens résultats est limitée. Les autres programmes (situations.js...) n'utilisent pas cette option. */
  function createTrafficEngine(simNet, catalogLen, opt) {
    var pourPage = !!(opt && opt.page);
    var nodes = simNet.nodes;
    var names = simNet.names;
    var rawEdges = simNet.edges;
    var od = simNet.od;
    var P = simNet.params;

    var N = nodes.length;
    var M = rawEdges.length;

    var nodeLat = new Float64Array(N);
    var nodeLon = new Float64Array(N);
    var nodeInside = new Uint8Array(N);
    for (var i = 0; i < N; i++) {
      nodeLat[i] = nodes[i][0];
      nodeLon[i] = nodes[i][1];
      nodeInside[i] = nodes[i][2];
    }

    var edgeU = new Int32Array(M);
    var edgeV = new Int32Array(M);
    var edgeOpenMask = new Uint8Array(M);
    var edgeLocMask = new Uint8Array(M);
    var edgeLen = new Float64Array(M);
    var edgeSpd0 = new Float64Array(M);
    var edgeSpd3 = new Float64Array(M);
    var edgeLent = new Float64Array(M);
    var edgeJDel = new Float64Array(M);
    var edgeCapL = new Float64Array(M);
    var edgeLanes = new Float64Array(M);
    var edgeDefL = new Float64Array(M);
    var edgeFlags = new Uint32Array(M);
    var edgeHPen = new Float64Array(M);
    var edgeCatIdx = new Int32Array(M);
    var edgeNameIdx = new Int32Array(M);
    var edgeCap2 = new Float64Array(M);
    var edgeCap1 = new Float64Array(M);
    var edgeBgOff = new Float64Array(M);
    var edgeBgPk = new Float64Array(M);

    var headOut = new Int32Array(N);
    for (var n = 0; n < N; n++) headOut[n] = -1;
    var nextOut = new Int32Array(M);

    var dirPairMap = {};
    for (var e = 0; e < M; e++) {
      var r = rawEdges[e];
      var u = r[0], v = r[1];
      edgeU[e] = u;
      edgeV[e] = v;
      edgeOpenMask[e] = r[2];
      edgeLocMask[e] = r[3];
      edgeLen[e] = r[4];
      edgeSpd0[e] = r[5];
      edgeSpd3[e] = r[6];
      edgeLent[e] = r[21] || 0.0;
      edgeJDel[e] = r[7];
      edgeCapL[e] = r[8];
      edgeLanes[e] = r[9];
      edgeDefL[e] = r[10];
      edgeFlags[e] = r[11];
      edgeHPen[e] = r[12];
      edgeCatIdx[e] = r[13];
      edgeNameIdx[e] = r[14];
      edgeCap2[e] = r[15];
      edgeCap1[e] = r[16];
      edgeBgOff[e] = r[17];
      edgeBgPk[e] = r[18];

      nextOut[e] = headOut[u];
      headOut[u] = e;

      var keyUV = u + '_' + v;
      if (!dirPairMap[keyUV]) dirPairMap[keyUV] = [];
      dirPairMap[keyUV].push(e);
    }

    var edgeRevList = new Array(M);
    for (var e2 = 0; e2 < M; e2++) {
      var revKey = edgeV[e2] + '_' + edgeU[e2];
      edgeRevList[e2] = dirPairMap[revKey] || null;
    }

    /* Indices des rues liées à la Rue du Landy et longueur de référence de l'Avenue de la République */
    var isLandyName = new Uint8Array(Math.max(1, names.length));
    var isRepName = new Uint8Array(Math.max(1, names.length));
    for (var ni0 = 0; ni0 < names.length; ni0++) {
      var nl = String(names[ni0] || '').toLowerCase();
      if (nl.indexOf('landy') >= 0 && nl.indexOf('tunnel') < 0 && nl.indexOf('autoroute') < 0) {
        isLandyName[ni0] = 1;
      }
      var nNorm = nl.replace(/[éèêë]/g, 'e');
      if (nNorm.indexOf('republique') >= 0 && (nNorm.indexOf('avenue') >= 0 || nNorm.indexOf('av.') >= 0 || nNorm.indexOf('av ') >= 0)) {
        isRepName[ni0] = 1;
      }
    }
    var repAxisLen = 0.0;
    for (var er0 = 0; er0 < M; er0++) {
      if ((edgeFlags[er0] & 128) !== 0) repAxisLen += edgeLen[er0];
    }

    /* v54 : pré-calcul topologique des corridors inter-carrefours (degré != 2), listes entrantes & ancre BFS */
    var headIn = new Int32Array(N);
    for (var niIn = 0; niIn < N; niIn++) headIn[niIn] = -1;
    var nextIn = new Int32Array(M);
    var undirNbrs = new Array(N);
    var incCatsByNode = new Array(N);
    for (var niU = 0; niU < N; niU++) { undirNbrs[niU] = []; incCatsByNode[niU] = []; }
    var catEndpoints = new Array(catalogLen);
    var catBidirS0 = new Uint8Array(catalogLen);
    var catFwdVec = new Float64Array(catalogLen * 2);
    for (var eTop = 0; eTop < M; eTop++) {
      var uT = edgeU[eTop], vT = edgeV[eTop];
      nextIn[eTop] = headIn[vT];
      headIn[vT] = eTop;
      var cT = edgeCatIdx[eTop];
      if ((edgeFlags[eTop] & (1024 | 4096)) === 0) {
        if (undirNbrs[uT].indexOf(vT) < 0) undirNbrs[uT].push(vT);
        if (undirNbrs[vT].indexOf(uT) < 0) undirNbrs[vT].push(uT);
        if (cT >= 0 && cT < catalogLen) {
          if (incCatsByNode[uT].indexOf(cT) < 0) incCatsByNode[uT].push(cT);
          if (incCatsByNode[vT].indexOf(cT) < 0) incCatsByNode[vT].push(cT);
          if (!catEndpoints[cT]) {
            catEndpoints[cT] = [uT, vT];
            catFwdVec[cT * 2] = (nodeLon[vT] - nodeLon[uT]) * 0.657;
            catFwdVec[cT * 2 + 1] = nodeLat[vT] - nodeLat[uT];
          } else if (catEndpoints[cT][0] === vT && catEndpoints[cT][1] === uT) {
            catBidirS0[cT] = 1;
          }
        }
      }
    }
    var isJunctionNode = new Uint8Array(N);
    var g0JuncNodes = [];
    var bfsAnchor = -1;
    for (var nj0 = 0; nj0 < N; nj0++) {
      if (undirNbrs[nj0].length !== 2) isJunctionNode[nj0] = 1;
      if (nodeInside[nj0] && isJunctionNode[nj0]) {
        var hasG0E = false, hasStructE = false;
        for (var eoJ = headOut[nj0]; eoJ !== -1; eoJ = nextOut[eoJ]) {
          if ((edgeOpenMask[eoJ] & 1) !== 0 && (edgeFlags[eoJ] & 8) !== 0) {
            hasG0E = true;
            if ((edgeFlags[eoJ] & 4) !== 0) hasStructE = true;
          }
        }
        if (hasG0E) {
          g0JuncNodes.push(nj0);
          if (bfsAnchor < 0 && hasStructE) bfsAnchor = nj0;
        }
      }
    }
    if (bfsAnchor < 0 && g0JuncNodes.length > 0) bfsAnchor = g0JuncNodes[0];

    /* Regroupe tous les sous-brins consécutifs entre deux vrais carrefours (isJunctionNode === 1) */
    var corridorCats = new Array(catalogLen);
    for (var ciC = 0; ciC < catalogLen; ciC++) {
      var epC = catEndpoints[ciC];
      if (!epC) { corridorCats[ciC] = [ciC]; continue; }
      var grpSet = [ciC];
      var qN = [];
      if (!isJunctionNode[epC[0]]) qN.push(epC[0]);
      if (!isJunctionNode[epC[1]]) qN.push(epC[1]);
      var seenN = {};
      seenN[epC[0]] = 1; seenN[epC[1]] = 1;
      while (qN.length > 0) {
        var curN = qN.pop();
        var cList = incCatsByNode[curN];
        for (var kC = 0; kC < cList.length; kC++) {
          var nbCat = cList[kC];
          if (grpSet.indexOf(nbCat) < 0) grpSet.push(nbCat);
          var epNb = catEndpoints[nbCat];
          if (epNb) {
            for (var z = 0; z < 2; z++) {
              var nxtN = epNb[z];
              if (!seenN[nxtN]) {
                seenN[nxtN] = 1;
                if (!isJunctionNode[nxtN]) qN.push(nxtN);
              }
            }
          }
        }
      }
      corridorCats[ciC] = grpSet;
    }

    var bfsQueue = new Int32Array(N + 4);
    var bfsSeenF = new Uint8Array(N);
    var bfsSeenB = new Uint8Array(N);
    function countMutuallyReachableJuncs(openArr) {
      if (bfsAnchor < 0 || g0JuncNodes.length === 0) return g0JuncNodes.length;
      for (var i = 0; i < N; i++) { bfsSeenF[i] = 0; bfsSeenB[i] = 0; }
      var qh = 0, qt = 0;
      bfsSeenF[bfsAnchor] = 1; bfsQueue[qt++] = bfsAnchor;
      while (qh < qt) {
        var u = bfsQueue[qh++];
        for (var eo = headOut[u]; eo !== -1; eo = nextOut[eo]) {
          if (!openArr[eo]) continue;
          var v = edgeV[eo];
          if (!bfsSeenF[v]) { bfsSeenF[v] = 1; bfsQueue[qt++] = v; }
        }
      }
      qh = 0; qt = 0;
      bfsSeenB[bfsAnchor] = 1; bfsQueue[qt++] = bfsAnchor;
      while (qh < qt) {
        var v2 = bfsQueue[qh++];
        for (var ei = headIn[v2]; ei !== -1; ei = nextIn[ei]) {
          if (!openArr[ei]) continue;
          var u2 = edgeU[ei];
          if (!bfsSeenB[u2]) { bfsSeenB[u2] = 1; bfsQueue[qt++] = u2; }
        }
      }
      var okCnt = 0;
      for (var j = 0; j < g0JuncNodes.length; j++) {
        var jn = g0JuncNodes[j];
        if (bfsSeenF[jn] && bfsSeenB[jn]) okCnt++;
      }
      return okCnt;
    }
    var baseS0Open = new Uint8Array(M);
    for (var eB0 = 0; eB0 < M; eB0++) baseS0Open[eB0] = (edgeOpenMask[eB0] & 1) ? 1 : 0;
    var baseReachableJuncs = Math.max(1, countMutuallyReachableJuncs(baseS0Open));

    var CATS = ['transit_pur', 'echange_sortant', 'echange_entrant', 'interne'];
    var groupedOd = [];
    var catPairCounts = [];
    var catWeightSums = [1.0, 1.0, 1.0, 1.0];
    var catMeanAff = [0.0, 0.0, 0.0, 0.0];
    var catMeanAffEff = [0.0, 0.0, 0.0, 0.0]; /* v46 : moyenne pondérée par catégorie de capture_factor(dt) * aff */
    var catMeanRepAff = [0.0, 0.0, 0.0, 0.0];
    for (var c = 0; c < 4; c++) {
      var pairs = od[CATS[c]] || [];
      catPairCounts.push(Math.max(1, pairs.length));
      var sumAff = 0.0, sumAffEff = 0.0, sumRepAff = 0.0, sumWBase = 0.0;
      var byO = {};
      var origList = [];
      var rawHpmW = new Float64Array(Math.max(1, pairs.length));
      var rawHpsW = new Float64Array(Math.max(1, pairs.length));
      var sumHpm = 0.0, sumHps = 0.0;
      for (var pi0 = 0; pi0 < pairs.length; pi0++) {
        var pCos0 = pairs[pi0].length > 4 ? pairs[pi0][4] : 0.0;
        var wB0 = (pairs[pi0].length > 6 && pairs[pi0][6] > 0) ? pairs[pi0][6] : 1.0;
        var wM = (c === 0) ? Math.max(0.35, 1.0 + P.pendular_dir_boost * pCos0) : 1.0;
        var wS = (c === 0) ? Math.max(0.35, 1.0 - P.pendular_dir_boost * pCos0) : 1.0;
        rawHpmW[pi0] = wM;
        rawHpsW[pi0] = wS;
        sumWBase += wB0;
        sumHpm += wM * wB0;
        sumHps += wS * wB0;
      }
      var meanHpm = sumWBase > 0 ? (sumHpm / sumWBase) : 1.0;
      var meanHps = sumWBase > 0 ? (sumHps / sumWBase) : 1.0;
      for (var pi = 0; pi < pairs.length; pi++) {
        var o = pairs[pi][0], d = pairs[pi][1];
        var aff = pairs[pi].length > 2 ? pairs[pi][2] : 0.0;
        var rAff = pairs[pi].length > 3 ? pairs[pi][3] : 0.0;
        var distM = pairs[pi].length > 5 ? pairs[pi][5] : 0.0; /* v47 : distance OD à vol d'oiseau (m) pour le logit EDP */
        var wBase = (pairs[pi].length > 6 && pairs[pi][6] > 0) ? pairs[pi][6] : 1.0; /* v54 : poids capillaire */
        var affEff = aff * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * (P.l15_gt_rel_gain || 0.30) * aff)); /* v46 : aff * capture_factor(dt) */
        sumAff += aff * wBase;
        sumAffEff += affEff * wBase;
        sumRepAff += rAff * wBase;
        var gF = (c === 0 && pairs[pi].length > 7 ) ? (pairs[pi][7] | 0) : 0; /* v57 : profil (1 = guidé GPS) */
        var oKey = o + '|' + gF;
        if (!byO[oKey]) {
          byO[oKey] = [];
          origList.push([o, gF, oKey]);
        }
        byO[oKey].push({
          d: d,
          wBase: wBase,
          aff: aff,
          rAff: rAff,
          distM: distM,
          idx: pi, /* v47 : index dans la catégorie (lookup edpByCat) */
          wHpm: Math.round((rawHpmW[pi] / meanHpm) * 1e6) / 1e6,
          wHps: Math.round((rawHpsW[pi] / meanHps) * 1e6) / 1e6
        });
      }
      catWeightSums[c] = sumWBase > 0 ? sumWBase : 1.0;
      catMeanAff[c] = sumWBase > 0 ? (sumAff / sumWBase) : 0.0;
      catMeanAffEff[c] = sumWBase > 0 ? (sumAffEff / sumWBase) : 0.0;
      catMeanRepAff[c] = sumWBase > 0 ? (sumRepAff / sumWBase) : 0.0;
      var groups = [];
      for (var oi = 0; oi < origList.length; oi++) {
        var orig = origList[oi];
        groups.push({ o: orig[0], g: orig[1], items: byO[orig[2]] });
      }
      groupedOd.push(groups);
    }

    /* v93 : rang de chaque couple de trajets, toutes catégories à la suite */
    var debCat = [0, 0, 0, 0], nbCouples = 0;
    for (var cp0 = 0; cp0 < 4; cp0++) { debCat[cp0] = nbCouples; nbCouples += (od[CATS[cp0]] || []).length; }
    /* v93 : le trafic de fond est un nombre de voitures fixe, calé sur la ville de référence. Jusqu'à la v92 il était recalculé avec la capacité
       du scénario : mettre une rue à sens unique changeait le nombre de voitures de fond. */
    var capFond = new Float64Array(M);
    for (var ecf = 0; ecf < M; ecf++) {
      var rvf = false, lrf = edgeRevList[ecf];
      if (lrf && edgeU[ecf] !== edgeV[ecf]) for (var kf = 0; kf < lrf.length; kf++) if (edgeOpenMask[lrf[kf]] & 1) { rvf = true; break; }
      capFond[ecf] = Math.max(50.0, ((edgeFlags[ecf] & 1) !== 0 || !rvf) ? edgeCap1[ecf] : edgeCap2[ecf]);
    }

    var dist = new Float64Array(N);
    var prevEdge = new Int32Array(N);
    var heapNode = new Int32Array(N + 8);
    var heapDist = new Float64Array(N + 8);
    var seenNameStamp = new Int32Array(Math.max(1, names.length));
    var stampCounter = 1;

    function runSingleSourceDijkstra(src, openArr, costArr) {
      for (var i = 0; i < N; i++) {
        dist[i] = 1e30;
        prevEdge[i] = -1;
      }
      dist[src] = 0.0;
      var hSize = 1;
      heapNode[0] = src;
      heapDist[0] = 0.0;

      while (hSize > 0) {
        var u = heapNode[0];
        var dU = heapDist[0];
        hSize--;
        if (hSize > 0) {
          var lastN = heapNode[hSize];
          var lastD = heapDist[hSize];
          var idx = 0;
          var half = hSize >> 1;
          while (idx < half) {
            var left = (idx << 1) + 1;
            var right = left + 1;
            var best = left;
            if (right < hSize && heapDist[right] < heapDist[left]) best = right;
            if (lastD <= heapDist[best]) break;
            heapNode[idx] = heapNode[best];
            heapDist[idx] = heapDist[best];
            idx = best;
          }
          heapNode[idx] = lastN;
          heapDist[idx] = lastD;
        }

        if (dU > dist[u]) continue;

        for (var e = headOut[u]; e !== -1; e = nextOut[e]) {
          if (!openArr[e]) continue;
          var v = edgeV[e];
          var nd = dU + costArr[e];
          if (nd < dist[v]) {
            dist[v] = nd;
            prevEdge[v] = e;
            var cur = hSize++;
            if (cur >= heapNode.length) {
              var nHN = new Int32Array(heapNode.length * 2);
              var nHD = new Float64Array(heapDist.length * 2);
              nHN.set(heapNode);
              nHD.set(heapDist);
              heapNode = nHN;
              heapDist = nHD;
            }
            while (cur > 0) {
              var parent = (cur - 1) >> 1;
              if (heapDist[parent] <= nd) break;
              heapNode[cur] = heapNode[parent];
              heapDist[cur] = heapDist[parent];
              cur = parent;
            }
            heapNode[cur] = v;
            heapDist[cur] = nd;
          }
        }
      }
    }

    function getFixedCatUnitsJs() {
      var locTot = P.local_ref_equiv_units || 20.0;
      var trU = (typeof P.transit_equiv_units === 'number') ? P.transit_equiv_units : 80.0;
      var sp = P.insee_local_split || [0.426, 0.434, 0.140];
      return [trU, locTot * sp[0], locTot * sp[1], locTot * sp[2]];
    }

    function getFixedSharesJs() {
      var u = getFixedCatUnitsJs();
      var tot = Math.max(1e-9, u[0] + u[1] + u[2] + u[3]);
      return [u[0] / tot, u[1] / tot, u[2] / tot, u[3] / tot];
    }

    /* v73 : etatSeul = l'état étudié de la ville (bit 16, ex. fermeture définitive) n'est pas la référence (bit 1). ref = vrai : la référence. */
    var etatSeul = !!P.etat_seul, bitBase = etatSeul ? 16 : 1;
    function buildScenarioState(scIdx, liveRulesList, repOnewayActive, repParvisActive, ref) {
      var openEval = new Uint8Array(M);
      var openLoc = new Uint8Array(M);
      var spd = new Float64Array(M);
      var bit = (scIdx === 0 && !ref) ? bitBase : 1 << scIdx;

      for (var e = 0; e < M; e++) {
        openEval[e] = (edgeOpenMask[e] & bit) ? 1 : 0;
        openLoc[e] = (edgeLocMask[e] & bit) ? 1 : 0;
        spd[e] = (!ref && planDose[scIdx]) ? (planDose[scIdx].lent[e] ? edgeSpd3[e] : edgeSpd0[e]) : (scIdx === 3) ? edgeSpd3[e] : edgeSpd0[e];
      }

      function endpointStillConnected(eCut, arr) {
        var uC = edgeU[eCut], vC = edgeV[eCut];
        var uHasOut = false, vHasIn = false;
        for (var eo = headOut[uC]; eo !== -1; eo = nextOut[eo]) {
          if (eo !== eCut && arr[eo]) { uHasOut = true; break; }
        }
        if (!uHasOut) return false;
        for (var ei2 = 0; ei2 < M; ei2++) {
          if (ei2 !== eCut && arr[ei2] && edgeV[ei2] === vC) { vHasIn = true; break; }
        }
        return vHasIn;
      }

      /* Projet RD 20 : coupe le sens auto 4-Chemins -> Mairie (voie réservée BUS) + apaisement Mairie -> 4-Chemins */
      if (repOnewayActive) {
        for (var er = 0; er < M; er++) {
          if ((edgeFlags[er] & 64) !== 0) {
            var inG0r = (edgeFlags[er] & 8) !== 0;
            if (endpointStillConnected(er, openEval)) openEval[er] = 0;
            if (!inG0r || endpointStillConnected(er, openLoc)) openLoc[er] = 0;
          } else if ((edgeFlags[er] & 128) !== 0) {
            spd[er] = Math.min(spd[er], P.rep_calm_kmh);
          }
        }
        /* Variante étude de pôle M15 : ouverture du sens de report Ouest->Est sur rue Ferragus + piétonnisation parvis Mairie */
        if (repParvisActive) {
          for (var efv = 0; efv < M; efv++) {
            if ((edgeFlags[efv] & 1024) !== 0) {
              openEval[efv] = 1;
              if ((edgeFlags[efv] & 8) !== 0) openLoc[efv] = 1;
            }
          }
          for (var epv = 0; epv < M; epv++) {
            if ((edgeFlags[epv] & 512) !== 0) {
              var inG0p = (edgeFlags[epv] & 8) !== 0;
              if (endpointStillConnected(epv, openEval)) openEval[epv] = 0;
              if (!inG0p || endpointStillConnected(epv, openLoc)) openLoc[epv] = 0;
            }
          }
        }
      }

      var blockedRules = {};
      if (liveRulesList && liveRulesList.length > 0) {
        for (var ri = 0; ri < liveRulesList.length; ri++) {
          var rule = liveRulesList[ri];
          var targetCatMap = null;
          if (!(rule.scope === 'street' && rule.nameIdx >= 0) && rule.catIdx >= 0 && rule.catIdx < catalogLen) {
            targetCatMap = {};
            var cGrp = corridorCats[rule.catIdx] || [rule.catIdx];
            for (var cg = 0; cg < cGrp.length; cg++) targetCatMap[cGrp[cg]] = 1;
          }
          var matchedEdges = [];
          var sxx = 0.0, sxy = 0.0, syy = 0.0;
          for (var e2 = 0; e2 < M; e2++) {
            if ((edgeFlags[e2] & 1024) !== 0) continue;
            var match = (rule.scope === 'street' && rule.nameIdx >= 0)
              ? (edgeNameIdx[e2] === rule.nameIdx)
              : !!(targetCatMap && targetCatMap[edgeCatIdx[e2]]);
            if (!match) continue;
            matchedEdges.push(e2);
            if ((edgeFlags[e2] & 4096) === 0) {
              var dx0 = (nodeLon[edgeV[e2]] - nodeLon[edgeU[e2]]) * 0.657;
              var dy0 = nodeLat[edgeV[e2]] - nodeLat[edgeU[e2]];
              sxx += dx0 * dx0; sxy += dx0 * dy0; syy += dy0 * dy0;
            }
          }
          if (!matchedEdges.length) continue;

          var bakEval = new Uint8Array(matchedEdges.length);
          var bakLoc = new Uint8Array(matchedEdges.length);
          var bakSpd = new Float64Array(matchedEdges.length);
          for (var bi = 0; bi < matchedEdges.length; bi++) {
            var em0 = matchedEdges[bi];
            bakEval[bi] = openEval[em0]; bakLoc[bi] = openLoc[em0]; bakSpd[bi] = spd[em0];
          }

          var dirc = rule.direction || 'ns';
          var wantX = (dirc === 'we') ? 1.0 : ((dirc === 'ew') ? -1.0 : 0.0);
          var wantY = (dirc === 'sn') ? 1.0 : ((dirc === 'ns') ? -1.0 : 0.0);
          var tr = sxx + syy;
          var det = sxx * syy - sxy * sxy;
          var lam1 = 0.5 * tr + Math.sqrt(Math.max(0.0, 0.25 * tr * tr - det));
          var axX = wantX, axY = wantY;
          if (tr > 1e-12) {
            var vx = (Math.abs(sxy) > 1e-12) ? sxy : ((sxx >= syy) ? 1.0 : 0.0);
            var vy = (Math.abs(sxy) > 1e-12) ? (lam1 - sxx) : ((sxx >= syy) ? 0.0 : 1.0);
            var vn = Math.hypot(vx, vy) || 1.0;
            vx /= vn; vy /= vn;
            var proj = vx * wantX + vy * wantY;
            if (Math.abs(proj) >= 0.22) {
              axX = (proj >= 0) ? vx : -vx;
              axY = (proj >= 0) ? vy : -vy;
            }
          }

          for (var mi = 0; mi < matchedEdges.length; mi++) {
            var eM = matchedEdges[mi];
            var inG0 = (edgeFlags[eM] & 8) !== 0;
            var isVirtRev = (edgeFlags[eM] & 4096) !== 0;
            var isMwy = (edgeFlags[eM] & 2) !== 0;
            if (rule.action === 'filter') {
              if (!isMwy) {
                openEval[eM] = 0;
                openLoc[eM] = 0;
              }
            } else if (rule.action === 'calm20') {
              spd[eM] = Math.min(spd[eM], P.apaise_kmh);
            } else if (rule.action === 'reopen') {
              if (!isVirtRev) {
                openEval[eM] = 1;
                if (inG0) openLoc[eM] = 1;
                spd[eM] = edgeSpd0[eM];
              } else {
                openEval[eM] = 0;
                openLoc[eM] = 0;
              }
            } else if (rule.action === 'twoway') {
              openEval[eM] = 1;
              if (inG0) openLoc[eM] = 1;
              spd[eM] = edgeSpd0[eM];
            } else if (rule.action === 'oneway') {
              if (isMwy) continue;
              var dxE = (nodeLon[edgeV[eM]] - nodeLon[edgeU[eM]]) * 0.657;
              var dyE = nodeLat[edgeV[eM]] - nodeLat[edgeU[eM]];
              var dotAxis = dxE * axX + dyE * axY;
              if (Math.abs(dotAxis) < 1e-9) dotAxis = dxE * wantX + dyE * wantY;
              if (dotAxis < 0) {
                openEval[eM] = 0;
                openLoc[eM] = 0;
              } else {
                openEval[eM] = 1;
                if (inG0) openLoc[eM] = 1;
              }
            }
          }

          if (rule.action === 'filter' || rule.action === 'oneway') {
            var reachNow = countMutuallyReachableJuncs(openEval);
            if (reachNow < Math.floor(0.90 * baseReachableJuncs)) {
              for (var rbi = 0; rbi < matchedEdges.length; rbi++) {
                var emR = matchedEdges[rbi];
                openEval[emR] = bakEval[rbi]; openLoc[emR] = bakLoc[rbi]; spd[emR] = bakSpd[rbi];
              }
              blockedRules[rule.key] = "Coupure annulée : isolerait un secteur entier sans itinéraire de sortie (" + reachNow + "/" + baseReachableJuncs + " carrefours reliés).";
            }
          }
        }
      }

      return { openEval: openEval, openLoc: openLoc, spd: spd, blockedRules: blockedRules, bans: ref ? null : planBans[scIdx] }; /* v74 : interdictions de tourner propres au plan, jamais appliquées à la référence */
    }

    /* v65 : recherche guidée vers les arrivées (A*). La borne d'un carrefour est le temps minimal qui le sépare d'une arrivée, routes sans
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
        if (rawEdges[e][22] > 0) rho = Math.min(rho, st ? P.str_rho0 : P.loc_rho0); /* entrée à feu : pas de terme de sursaturation, la file le remplace */
        var f = st ? 1 + P.str_a * Math.pow(rho, P.str_b) + P.str_c * Math.pow(Math.max(0, rho - P.str_rho0), 3) : 1 + P.loc_a * Math.pow(rho, P.loc_b) + P.loc_c * Math.pow(Math.max(0, rho - P.loc_rho0), 2);
        t[e] = ((edgeLen[e] / (Math.max(5, edgeSpd0[e], edgeSpd3[e]) / 3.6) + edgeLen[e] * edgeLent[e]) * f + (rawEdges[e][22] > 0 ? 0.5 * P.feu_cycle_s * Math.pow(1 - rawEdges[e][23], 2) : edgeJDel[e]) * jm) * (1 - 1e-6);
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
    function evaluateCore(state, periodMode, shiftsArr, l15Active, repOnewayActive, evapPaires, edpByCat, itersForce, marque) {
      /* v93 : evapPaires = part de chaque couple supposée disparaître (demande « forte ») ; marque = numéro (1, 2...) des brins dont on veut savoir quels couples les empruntent, 0 ailleurs */
      var sansReport = !!state.sansReport;
      var prdM = periodMode || 'peak';
      var isPeak = (prdM !== 'offpeak');
      var exclMwy = (P.exclude_mwy_commune !== false);
      var minTouchM = P.min_commune_touch_m || 200.0;
      var openEval = state.openEval;
      var spd = state.spd;

      var tMove = new Float64Array(M);
      var cap = new Float64Array(M);
      var bg = new Float64Array(M);
      var jDelEff = new Float64Array(M);
      var revIdx = new Int32Array(M);
      var isOne = new Uint8Array(M);
      var latConfW = new Float64Array(M);
      var extraHPen = new Float64Array(M);

      for (var e = 0; e < M; e++) {
        var s = Math.max(5.0, spd[e]);
        tMove[e] = edgeLen[e] / (s / 3.6) + edgeLen[e] * edgeLent[e]; /* v73 : lenteur des rues locales, en s/m */
        var rv = -1;
        var revs = edgeRevList[e];
        if (revs && edgeU[e] !== edgeV[e]) {
          for (var rIdx = 0; rIdx < revs.length; rIdx++) {
            if (openEval[revs[rIdx]]) { rv = revs[rIdx]; break; }
          }
        }
        revIdx[e] = rv;
        var osmOne = (edgeFlags[e] & 1) !== 0;
        var isStructE = (edgeFlags[e] & 4) !== 0;
        var one = osmOne || (rv < 0);
        isOne[e] = one ? 1 : 0;
        var isRepKeep = (edgeFlags[e] & 128) !== 0;
        var isRepVHugo = (edgeFlags[e] & 256) !== 0;
        var rawCap = one ? edgeCap1[e] : edgeCap2[e];
        if (repOnewayActive && isRepKeep) {
          /* 1 seule voie auto conservée (l'autre file est dédiée aux BUS à contre-sens + piste cyclable 2 sens rive SO) */
          rawCap = edgeCap2[e] * P.rep_keep_cap_factor;
        }
        cap[e] = Math.max(50.0, rawCap);
        var bgMult = (l15Active && ((edgeFlags[e] & 32) !== 0)) ? (1.0 - P.l15_bg_relief) : 1.0;
        bg[e] = openEval[e] ? ((isPeak ? edgeBgPk[e] : edgeBgOff[e]) * capFond[e] * bgMult) : 0.0;
        var jMult = (((edgeFlags[e] & 16) !== 0) && one && (edgeJDel[e] < 10.0)) ? P.oneway_static_jdel_factor : 1.0;
        if (repOnewayActive) {
          if (isRepKeep && one) jMult *= P.rep_oneway_jdel_factor;
          else if (isRepVHugo && !isRepKeep) jMult *= P.rep_vhugo_jdel_factor;
        }
        jDelEff[e] = edgeJDel[e] * jMult;
        latConfW[e] = one ? P.oneway_shear_factor : 1.0;
        var sbOw = (!isStructE) && one && (!osmOne);
        var calmE = (!isStructE) && (s <= 21.0);
        extraHPen[e] = (sbOw ? P.sb_oneway_transit_pen : 0.0) + (calmE ? P.calm_transit_pen : 0.0);
      }

      var qTot = new Float64Array(M);
      var rhoArr = new Float64Array(M);
      var inAll = new Float64Array(N);
      var inLoc = new Float64Array(N);
      var outLoc = new Float64Array(N);
      var busInNodes = new Float64Array(N);
      /* v69 : files d'attente. Une approche est « à feu » si son délai de base est celui d'un feu (12 s) ou d'un croisement d'axes (8 s) */
      var partChoix = P.file_part_choix == null ? 0 : P.file_part_choix, FILES = P.file_kappa_axe > 0, aFeu = new Uint8Array(M), capF = new Float64Array(M), refus = new Float64Array(M), outAll = new Float64Array(N), perte = new Float64Array(N), fileH = P.file_periode_h || 1.0, retardBus = new Float64Array(M), rouge = new Float64Array(M), partV = new Float64Array(M);
      if (FILES) for (var ef = 0; ef < M; ef++) {
        /* v73 : chaque entrée de carrefour à feu a son vert. rawEdges[22] = voitures par heure qui passent, [23] = part de vert dans le cycle */
        aFeu[ef] = rawEdges[ef][22] > 0 ? 1 : 0; capF[ef] = Math.max(30.0, rawEdges[ef][22] || 0.0); retardBus[ef] = rawEdges[ef][19] || 0.0;
        rouge[ef] = aFeu[ef] ? 0.5 * P.feu_cycle_s * Math.pow(1.0 - rawEdges[ef][23], 2) * jDelEff[ef] / Math.max(0.1, edgeJDel[ef]) : 0.0; partV[ef] = rawEdges[ef][23] || 0.0;
      }
      if (repOnewayActive) {
        var qBusContra = isPeak ? P.rep_bus_uvp_peak : P.rep_bus_uvp_offpeak;
        for (var eb = 0; eb < M; eb++) {
          if ((edgeFlags[eb] & 64) !== 0) {
            busInNodes[edgeV[eb]] += qBusContra;
          }
        }
      }

      function computeTimes(usage, scaleMult, outTt) {
        var i, n;
        for (n = 0; n < N; n++) { inAll[n] = busInNodes[n]; inLoc[n] = 0.0; outLoc[n] = 0.0; }
        for (i = 0; i < M; i++) {
          if (!openEval[i]) { qTot[i] = 0.0; rhoArr[i] = 0.0; continue; }
          var q = usage[i] * scaleMult + bg[i];   // v62 : fond régional figé sur S0, une voiture renvoyée sur l'A1 s'y ajoute
          qTot[i] = q;
          var r = q / cap[i];
          if (r > P.rho_cap) r = P.rho_cap;
          rhoArr[i] = r;
          inAll[edgeV[i]] += q;
          if ((edgeFlags[i] & 4) === 0) {
            var qw = q * latConfW[i];
            inLoc[edgeV[i]] += qw;
            outLoc[edgeU[i]] += qw;
          }
        }
        if (FILES) {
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
          var rho = rhoArr[i];
          var isStruct = (edgeFlags[i] & 4) !== 0;
          var fac;
          if (isStruct) {
            fac = 1.0 + P.str_a * Math.pow(rho, P.str_b) + P.str_c * Math.pow(Math.max(0.0, rho - P.str_rho0), 3);
          } else {
            fac = 1.0 + P.loc_a * Math.pow(rho, P.loc_b) + P.loc_c * Math.pow(Math.max(0.0, rho - P.loc_rho0), 2);
          }
          var t;
          if (FILES && aFeu[i]) {
            /* feu : attente du rouge puis file (formule du Highway Capacity Manual), à la place du terme de sursaturation */
            fac = isStruct ? 1.0 + P.str_a * Math.pow(Math.min(1.0, rho), P.str_b) : 1.0 + P.loc_a * Math.pow(Math.min(1.0, rho), P.loc_b);
            var cF = capF[i] * (1.0 - Math.min(P.file_perte_max, perte[edgeV[i]])), xF = Math.min(P.file_x_max, qTot[i] / cF);
            t = tMove[i] * fac + rouge[i] / (1.0 - partV[i] * Math.min(1.0, xF))
              + 900.0 * fileH * ((xF - 1.0) + Math.sqrt((xF - 1.0) * (xF - 1.0) + 4.0 * xF / (cF * fileH)));
          } else t = tMove[i] * fac + jDelEff[i];
          var rr = revIdx[i];
          if (((edgeFlags[i] & 16) !== 0) && rr >= 0) {
            var rhoOpp = Math.min(P.rho_cap, qTot[rr] / cap[rr]);
            t += tMove[i] * P.cross_k * rhoOpp * (1.0 + P.cross_rho * rho);
          }
          var vv = edgeV[i];
          if (isStruct) {
            if ((edgeFlags[i] & 2) === 0) {
              var qLat = inLoc[vv] + outLoc[vv];
              t += Math.min(P.shear_max, P.shear_t0 * Math.pow(qLat / P.shear_qref, P.shear_exp) * (P.shear_base + P.shear_rho * rho));
            }
          } else {
            var qConf = Math.max(0.0, inAll[vv] - qTot[i]);
            var cf = Math.min(P.conf_max, P.conf_t0 * Math.pow(qConf / P.conf_qref, P.shear_exp) * (P.shear_base + P.shear_rho * rho));
            t += cf * (isOne[i] ? P.oneway_junction_factor : 1.0);
          }
          outTt[i] = FILES ? t + partChoix * Math.min(P.file_retard_max_s, retardBus[i] * qTot[i]) : t;
        }
      }

      var curTt = new Float64Array(M);
      var routeCost = new Float64Array(M);
      var hWeight = P.hierarchy_weight;

      var iters = itersForce || (isPeak ? Math.max(1, P.bpr_iters) : Math.max(1, P.offpeak_iters));
      var demandMult = isPeak ? P.peak_demand_factor : P.offpeak_demand_factor;
      var scaleMultAll = demandMult * P.demand_scale_h;

      var usageEdges = new Float64Array(M);
      var usageTransit = new Float64Array(M);
      var usageNames = new Float64Array(Math.max(1, names.length));
      var catEdges = [
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M)
      ];
      var catMsaTrips = [0.0, 0.0, 0.0, 0.0];
      /* v58 : mêmes trajets qu'en S0 (poids constants), pour un temps moyen comparable entre scénarios */
      var fixEdges = [new Float64Array(M), new Float64Array(M), new Float64Array(M), new Float64Array(M)];
      var curFixEdges = [new Float64Array(M), new Float64Array(M), new Float64Array(M), new Float64Array(M)];
      var fixMsaTrips = [0.0, 0.0, 0.0, 0.0];
      var catNOk = [0, 0, 0, 0];
      var vehReseauEq = 0.0;
      var vehCommuneEq = 0.0;
      var trTotalEq = 0.0;
      var trCrossEq = 0.0;
      var trCrossMsaTrips = 0.0;
      var trCrossEdges = new Float64Array(M);
      var curTrCrossEdges = new Float64Array(M);
      var catUnitsArr = getFixedCatUnitsJs();
      var prdMults = (prdM === 'hpm') ? (P.part_sens_matin || [1.0, 1.0, 1.0, 1.0])
                   : ((prdM === 'hps') ? (P.part_sens_soir || [1.0, 1.0, 1.0, 1.0]) : [1.0, 1.0, 1.0, 1.0]);
      var freightFloor = (typeof P.freight_incompressible_share === 'number') ? P.freight_incompressible_share : 0.18;

      var curUsageEdges = new Float64Array(M);
      var curUsageTransit = new Float64Array(M);
      var curUsageNames = new Float64Array(Math.max(1, names.length));
      var curCatEdges = [
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M),
        new Float64Array(M)
      ];

      /* v55 (SRC-26) : graphe d'états de virage sélectif côté navigateur (parité exacte avec _FastPaths Python) */
      var rawTurnBans = simNet.forbidden_turns || []; if (state.bans && state.bans.length) rawTurnBans = rawTurnBans.concat(state.bans);
      var useTurnAug = false;
      var destStateAug = null;
      var augHead = null, augNext = null, augTo = null, augRealE = null;
      var nAugStates = N;
      var stopMark62 = null, stopId62 = 0, stopN62 = 0;
      var distAug = null, prevStateAug = null, prevRealEAug = null;
      if (rawTurnBans.length > 0) {
        var rawBanMap = {};
        var validRawBans = [];
        for (var tbi = 0; tbi < rawTurnBans.length; tbi++) {
          var eiB = rawTurnBans[tbi][0], eoB = rawTurnBans[tbi][1];
          if (eiB >= 0 && eiB < M && eoB >= 0 && eoB < M && openEval[eiB] && openEval[eoB] && edgeV[eiB] === edgeU[eoB]) {
            var bk0 = eiB + '_' + eoB;
            if (!rawBanMap[bk0]) {
              rawBanMap[bk0] = 1;
              validRawBans.push(rawTurnBans[tbi]);
            }
          }
        }
        if (validRawBans.length > 0) {
          var outByU = new Array(N);
          for (var nu0 = 0; nu0 < N; nu0++) outByU[nu0] = [];
          for (var eOrd = 0; eOrd < M; eOrd++) {
            if (openEval[eOrd]) outByU[edgeU[eOrd]].push(eOrd);
          }
          var safeBanMap = {};
          var isRestNode = new Uint8Array(N);
          var nRestN = 0;
          for (var sbi = 0; sbi < validRawBans.length; sbi++) {
            var eiS = validRawBans[sbi][0], eoS = validRawBans[sbi][1];
            var vMid = edgeV[eiS], uPrv = edgeU[eiS];
            var outsV = outByU[vMid];
            var hasAltExit = false;
            for (var ovi = 0; ovi < outsV.length; ovi++) {
              var fAlt = outsV[ovi];
              if (fAlt !== eoS && edgeV[fAlt] !== uPrv && !rawBanMap[eiS + '_' + fAlt]) {
                hasAltExit = true;
                break;
              }
            }
            if (hasAltExit) {
              safeBanMap[eiS + '_' + eoS] = 1;
              if (!isRestNode[vMid]) { isRestNode[vMid] = 1; nRestN++; }
            }
          }
          if (nRestN > 0) {
            useTurnAug = true;
            destStateAug = new Int32Array(N);
            var nxtSt = N;
            for (var vr = 0; vr < N; vr++) {
              destStateAug[vr] = isRestNode[vr] ? (nxtSt++) : vr;
            }
            var arrStateE = new Int32Array(M);
            for (var ea = 0; ea < M; ea++) {
              arrStateE[ea] = (openEval[ea] && isRestNode[edgeV[ea]]) ? (nxtSt++) : -1;
            }
            nAugStates = nxtSt;
            var adjBuckets = new Array(nAugStates);
            for (var ab = 0; ab < nAugStates; ab++) adjBuckets[ab] = [];
            for (var eDep = 0; eDep < M; eDep++) {
              if (!openEval[eDep]) continue;
              var uD = edgeU[eDep], vD = edgeV[eDep];
              var tgtD = isRestNode[vD] ? arrStateE[eDep] : vD;
              adjBuckets[uD].push(tgtD, eDep);
            }
            for (var eIn = 0; eIn < M; eIn++) {
              var sE = arrStateE[eIn];
              if (sE < 0) continue;
              var vIn = edgeV[eIn];
              adjBuckets[sE].push(destStateAug[vIn], -1);
              var outsIn = outByU[vIn];
              for (var foI = 0; foI < outsIn.length; foI++) {
                var fOut = outsIn[foI];
                if (safeBanMap[eIn + '_' + fOut]) continue;
                var vfO = edgeV[fOut];
                var tgtF = isRestNode[vfO] ? arrStateE[fOut] : vfO;
                adjBuckets[sE].push(tgtF, fOut);
              }
            }
            var totArcs = 0;
            for (var st0 = 0; st0 < nAugStates; st0++) totArcs += (adjBuckets[st0].length >> 1);
            augHead = new Int32Array(nAugStates);
            var augEnd = new Int32Array(nAugStates);
            augTo = new Int32Array(totArcs);
            augRealE = new Int32Array(totArcs);
            var ptrA = 0;
            for (var st1 = 0; st1 < nAugStates; st1++) {
              augHead[st1] = ptrA;
              var bkt = adjBuckets[st1];
              for (var bi2 = 0; bi2 < bkt.length; bi2 += 2) {
                augTo[ptrA] = bkt[bi2];
                augRealE[ptrA] = bkt[bi2 + 1];
                ptrA++;
              }
              augEnd[st1] = ptrA;
            }
            augNext = augEnd;
            distAug = new Float64Array(nAugStates);
            stopMark62 = new Int32Array(nAugStates);
            prevStateAug = new Int32Array(nAugStates);
            prevRealEAug = new Int32Array(nAugStates);
          }
        }
      }

      var noeudEtat = null, arcCout = null, tamponH = null, marqueG = null, tour = 0, chemE = null, chemDeb = null, chemFin = null, Bo = null;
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
        var na = augTo.length, a, pos = 0;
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

      /* v93 : suivi de la convergence et de chaque couple. flR = trafic qui choisit sa route avec la pénalité de hiérarchie (transit non guidé) */
      var flR = new Float64Array(M), curR = new Float64Array(M), ecart = 1.0, suiviQ = [], suiviT = [];
      var nP = nbCouples, pP = new Float64Array(nP), pV = new Float64Array(nP), pE = new Float64Array(nP), pL = new Float64Array(nP), pB = new Float64Array(nP);
      var vuM = new Int32Array(marque ? 1 + marque.reduce(function (a, b) { return Math.max(a, b); }, 1) : 1), nVuM = 0;
      var pX = new Float64Array(nP), pQ = new Float64Array(nP), pD = new Float64Array(nP), nMarq = marque ? marque.reduce(function (a, b) { return Math.max(a, b); }, 1) : 1, pA = marque ? new Float64Array(nP * nMarq) : null, pT = new Float64Array(nP);
      computeTimes(usageEdges, scaleMultAll, curTt);
      if (useTurnAug) preparerRapide();

      for (var it = 0; it < iters; it++) {
        var msaW = 2.0 / (it + 2.0);
        var keepW = 1.0 - msaW;

        for (var ei = 0; ei < M; ei++) {
          routeCost[ei] = (hWeight > 0)
            ? (curTt[ei] * Math.max(0.2, 1.0 + hWeight * (edgeHPen[ei] + extraHPen[ei])))
            : curTt[ei];
          curUsageEdges[ei] = 0.0;
          curUsageTransit[ei] = 0.0;
          curCatEdges[0][ei] = 0.0;
          curCatEdges[1][ei] = 0.0;
          curCatEdges[2][ei] = 0.0;
          curCatEdges[3][ei] = 0.0;
          curTrCrossEdges[ei] = 0.0;
        }
        for (var cf0 = 0; cf0 < 4; cf0++) curFixEdges[cf0].fill(0.0);
        curR.fill(0.0); var coutMin = 0.0;
        for (var kp = 0; kp < nP; kp++) { pX[kp] *= keepW; pQ[kp] *= keepW; pD[kp] *= keepW; }
        if (pA) for (var ka = 0; ka < pA.length; ka++) pA[ka] *= keepW;
        for (var ni = 0; ni < curUsageNames.length; ni++) curUsageNames[ni] = 0.0;
        var curVehReseauEq = 0.0;
        var curVehCommuneEq = 0.0;
        var curTrTotalEq = 0.0;
        var curTrCrossEq = 0.0;
        var curTrCrossTrips = 0.0;

        if (useTurnAug) chercherTous();
        for (var c = 0; c < 4; c++) {
          var unitW = (catUnitsArr[c] * prdMults[c]) / catWeightSums[c];
          var msRate = shiftsArr[c] || 0.0;
          /* v46 : les plafonds de captation deviennent des asymptotes pilotées par le gain de temps relatif (SRC-19) */
          var l15CapMax = l15Active && !sansReport ? (P.l15_max_capture[c] || 0.0) : 0.0;
          var repCapMax = repOnewayActive && !sansReport ? (P.rep_corridor_max_capture[c] || 0.0) : 0.0;
          var repCapP = repOnewayActive ? (repCapMax * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * Math.max(0.0, P.rep_dt_bus_rel || 0.0)))) : 0.0;
          var activeWeight = (c === 0) ? routeCost : curTt;
          var groups = groupedOd[c];
          var nOk = 0;
          var remSum = 0.0;
          var fixSum = 0.0;

          for (var gi = 0; gi < groups.length; gi++) {
            var grp = groups[gi];
            activeWeight = (c === 0 && grp.g !== 1) ? routeCost : curTt;
            if (!useTurnAug) runSingleSourceDijkstra(grp.o, openEval, activeWeight);
            var items = grp.items;
            for (var di = 0; di < items.length; di++) {
              var dstObj = items[di];
              var dst = dstObj.d;
              if (dst === grp.o || (useTurnAug ? (chemDeb[dstObj.n] < 0) : (prevEdge[dst] === -1))) continue;
              nOk++;
              var dirW = (prdM === 'hpm') ? dstObj.wHpm : ((prdM === 'hps') ? dstObj.wHps : 1.0);
              var shiftableF = (c !== 3) ? (1.0 - freightFloor) : (1.0 - 0.5 * freightFloor);
              var l15CapP = l15Active ? (l15CapMax * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * (P.l15_gt_rel_gain || 0.30) * dstObj.aff))) : 0.0;
              /* v48 : pull EDP incrémental par paire (SRC-20) et push TC scalaire combinés en vraie forme produit */
              var edpPull = (edpByCat && edpByCat[c] && dstObj.idx !== undefined && edpByCat[c][dstObj.idx] !== undefined) ? edpByCat[c][dstObj.idx] : 0.0;
              /* v93 : trajets retirés par l'allongement OU par la suppression de la rue, le plus fort des deux, jamais les deux à la fois */
              var kP = debCat[c] + dstObj.idx, fRet = 1.0 - Math.max(shiftableF * msRate, evapPaires ? evapPaires[kP] : 0.0);
              var fVel = 1.0 - shiftableF * edpPull, fL15 = 1.0 - shiftableF * l15CapP * dstObj.aff, fBus = 1.0 - shiftableF * repCapP * dstObj.rAff;
              var remF = (dstObj.wBase || 1.0) * dirW * fRet * fVel * fL15 * fBus;
              pP[kP] = (dstObj.wBase || 1.0) * dirW * unitW; pE[kP] = fRet; pV[kP] = fVel; pL[kP] = fL15; pB[kP] = fBus;
              var dCh = 0.0, qCh = 0.0, parR = activeWeight === routeCost; nVuM++;
              remSum += remF;
              var fixF = (dstObj.wBase || 1.0) * dirW;
              fixSum += fixF;
              var wTrip = unitW * remF;
              curVehReseauEq += wTrip;
              if (c === 0) curTrTotalEq += wTrip;
              var touchesCommune = false;
              var communeUrbM = 0.0;
              var communeAnyM = 0.0;
              var crossesInside = false;
              var pathUrbList = (c === 0) ? [] : null;
              stampCounter++;
              var curSt = dst, iCh = useTurnAug ? chemDeb[dstObj.n] : 0, fCh = useTurnAug ? chemFin[dstObj.n] : 0, guard = 0;
              while (useTurnAug ? iCh < fCh : (curSt !== grp.o && guard < N)) {
                guard++;
                var pe;
                if (useTurnAug) pe = chemE[iCh++];
                else {
                  pe = prevEdge[curSt];
                  if (pe === -1) break;
                  curSt = edgeU[pe];
                }
                var uIn = nodeInside[edgeU[pe]] !== 0;
                var vIn = nodeInside[edgeV[pe]] !== 0;
                var isMwyE = (edgeFlags[pe] & 2048) !== 0;
                if (uIn && vIn) {
                  communeAnyM += edgeLen[pe];
                  if (!(exclMwy && isMwyE)) {
                    communeUrbM += edgeLen[pe];
                    if (c === 0) pathUrbList.push(pe);
                  }
                }
                curUsageEdges[pe] += wTrip;
                coutMin += wTrip * activeWeight[pe]; if (parR) curR[pe] += wTrip;
                dCh += edgeLen[pe]; if (uIn && vIn && (edgeFlags[pe] & 4) === 0) qCh += edgeLen[pe]; if (marque && marque[pe] && vuM[marque[pe]] !== nVuM) { vuM[marque[pe]] = nVuM; pA[kP * nMarq + marque[pe] - 1] += msaW; }
                curCatEdges[c][pe] += remF;
                curFixEdges[c][pe] += fixF;
                if (c === 0) curUsageTransit[pe] += wTrip;
                var nmI = edgeNameIdx[pe];
                if (nmI >= 0 && seenNameStamp[nmI] !== stampCounter) {
                  seenNameStamp[nmI] = stampCounter;
                  curUsageNames[nmI] += wTrip;
                }
              }
              if (exclMwy) {
                touchesCommune = (communeUrbM >= minTouchM);
                crossesInside = (communeUrbM >= minTouchM);
              } else {
                touchesCommune = ((nodeInside[grp.o] !== 0) || (nodeInside[dst] !== 0) || (communeAnyM > 0.0));
                crossesInside = (communeAnyM > 0.0);
              }
              pD[kP] += msaW * dCh; pQ[kP] += msaW * qCh; if (crossesInside) pX[kP] += msaW;
              if (touchesCommune) curVehCommuneEq += wTrip;
              if (c === 0 && crossesInside) {
                curTrCrossEq += wTrip;
                curTrCrossTrips += remF;
                for (var pui = 0; pui < pathUrbList.length; pui++) {
                  curTrCrossEdges[pathUrbList[pui]] += remF;
                }
              }
            }
          }
          catNOk[c] = nOk;
          catMsaTrips[c] = keepW * catMsaTrips[c] + msaW * remSum;
          fixMsaTrips[c] = keepW * fixMsaTrips[c] + msaW * fixSum;
        }

        if (it > 0) { /* écart relatif : coût des routes suivies moins coût des meilleures routes du moment */
          var coutTot = 0.0; for (var eg = 0; eg < M; eg++) if (usageEdges[eg] > 0) coutTot += flR[eg] * routeCost[eg] + (usageEdges[eg] - flR[eg]) * curTt[eg];
          ecart = coutTot > 0 ? Math.max(0.0, (coutTot - coutMin) / coutTot) : 0.0;
        }
        for (var ek = 0; ek < M; ek++) flR[ek] = keepW * flR[ek] + msaW * curR[ek];
        for (var ej = 0; ej < M; ej++) {
          usageEdges[ej] = keepW * usageEdges[ej] + msaW * curUsageEdges[ej];
          usageTransit[ej] = keepW * usageTransit[ej] + msaW * curUsageTransit[ej];
          catEdges[0][ej] = keepW * catEdges[0][ej] + msaW * curCatEdges[0][ej];
          catEdges[1][ej] = keepW * catEdges[1][ej] + msaW * curCatEdges[1][ej];
          catEdges[2][ej] = keepW * catEdges[2][ej] + msaW * curCatEdges[2][ej];
          catEdges[3][ej] = keepW * catEdges[3][ej] + msaW * curCatEdges[3][ej];
          for (var cf1 = 0; cf1 < 4; cf1++) fixEdges[cf1][ej] = keepW * fixEdges[cf1][ej] + msaW * curFixEdges[cf1][ej];
          trCrossEdges[ej] = keepW * trCrossEdges[ej] + msaW * curTrCrossEdges[ej];
        }
        for (var nj = 0; nj < usageNames.length; nj++) {
          usageNames[nj] = keepW * usageNames[nj] + msaW * curUsageNames[nj];
        }
        vehReseauEq = keepW * vehReseauEq + msaW * curVehReseauEq;
        vehCommuneEq = keepW * vehCommuneEq + msaW * curVehCommuneEq;
        trTotalEq = keepW * trTotalEq + msaW * curTrTotalEq;
        trCrossEq = keepW * trCrossEq + msaW * curTrCrossEq;
        trCrossMsaTrips = keepW * trCrossMsaTrips + msaW * curTrCrossTrips;

        computeTimes(usageEdges, scaleMultAll, curTt);
        if (it >= iters - 10) { /* les deux résultats mis en avant, à chacune des dix dernières étapes */
          var qSu = 0.0, tSu = 0.0;
          for (var ez = 0; ez < M; ez++) {
            if (usageTransit[ez] > 0 && nodeInside[edgeU[ez]] && nodeInside[edgeV[ez]] && (edgeFlags[ez] & 4) === 0) qSu += usageTransit[ez] * edgeLen[ez];
            if (fixEdges[3][ez] > 0) tSu += fixEdges[3][ez] * curTt[ez];
          }
          suiviQ.push(qSu); suiviT.push(tSu / Math.max(1e-9, fixMsaTrips[3]));
        }
      }
      var amplitude = function (l) { var a = Math.min.apply(null, l), b = Math.max.apply(null, l); return b > 1e-9 ? (b - a) / b : 0.0; };
      var conv = { etapes: iters, ecart: ecart, dq: amplitude(suiviQ), dt: amplitude(suiviT) };
      conv.ok = conv.ecart <= (P.conv_ecart_max || 0.001) && conv.dq <= (P.conv_dq_max || 0.01) && conv.dt <= (P.conv_dt_max || 0.002) ? 1 : 0;

      /* retard en plus relevé sur les horaires de bus, proportionnel au trafic : il compte en entier dans les durées, et pour la part file_part_choix dans le choix de la route */
      if (FILES) for (var er = 0; er < M; er++) if (openEval[er]) curTt[er] += (1 - partChoix) * Math.min(P.file_retard_max_s, retardBus[er] * qTot[er]);

      /* v93 : durée de chaque couple sur sa meilleure route à la fin du calcul (à l'équilibre, toutes les routes suivies ont ce même coût) */
      if (useTurnAug) {
        for (var ef9 = 0; ef9 < M; ef9++) routeCost[ef9] = hWeight > 0 ? curTt[ef9] * Math.max(0.2, 1.0 + hWeight * (edgeHPen[ef9] + extraHPen[ef9])) : curTt[ef9];
        chercherTous();
        for (var c9 = 0; c9 < 4; c9++) groupedOd[c9].forEach(function (g) { g.items.forEach(function (x) {
          var t9 = 0.0; if (chemDeb[x.n] < 0) return; for (var i9 = chemDeb[x.n]; i9 < chemFin[x.n]; i9++) t9 += curTt[chemE[i9]];
          pT[debCat[c9] + x.idx] = t9;
        }); });
      }
      var nonServis = 0.0;
      for (var c8 = 0; c8 < 4; c8++) nonServis += catUnitsArr[c8] * prdMults[c8] * (1.0 - Math.min(1.0, (c8 === 0 && prdM !== 'peak' && prdM !== 'offpeak' ? 1.0 : fixMsaTrips[c8] / catWeightSums[c8])));
      var meanRhoTr = 0.0;
      var totTrW = 0.0, sumRhoW = 0.0;
      var inMailleTr = 0.0;
      var vkmTrQuartiers = 0.0, vkmTousQuartiers = 0.0; /* v93 : toutes les voitures, mêmes rues que le transit de quartier */
      var repFlowLen = 0.0;
      for (var em = 0; em < M; em++) {
        if ((edgeFlags[em] & 192) !== 0 && usageEdges[em] > 0) {
          repFlowLen += usageEdges[em] * edgeLen[em];
        }
        if (usageEdges[em] > 0 && nodeInside[edgeU[em]] && nodeInside[edgeV[em]] && ((edgeFlags[em] & 4) === 0)) vkmTousQuartiers += usageEdges[em] * scaleMultAll * edgeLen[em] / 1000.0;
        var trFlow = usageTransit[em];
        if (trFlow > 0) {
          sumRhoW += rhoArr[em] * trFlow * edgeLen[em]; /* v93 : pondéré par la longueur ; avant, une rue découpée en dix tronçons comptait dix fois */
          totTrW += trFlow * edgeLen[em];
          if (((edgeFlags[em] & 8) !== 0) && ((edgeFlags[em] & 4) === 0)) {
            inMailleTr += trFlow * edgeLen[em];
          }
          if (nodeInside[edgeU[em]] && nodeInside[edgeV[em]] && ((edgeFlags[em] & 4) === 0)) {
            vkmTrQuartiers += trFlow * scaleMultAll * edgeLen[em] / 1000.0;
          }
        }
      }
      if (totTrW > 0) meanRhoTr = sumRhoW / totTrW;

      var times = [0.0, 0.0, 0.0, 0.0];
      var timesRestants = [0.0, 0.0, 0.0, 0.0];
      var timesVide = [0.0, 0.0, 0.0, 0.0];
      var partRestante = [1.0, 1.0, 1.0, 1.0];
      for (var c2 = 0; c2 < 4; c2++) {
        var denom = catMsaTrips[c2];
        if (denom > 0) {
          var totT = 0.0;
          var ceArr = catEdges[c2];
          for (var en = 0; en < M; en++) {
            if (ceArr[en] > 0) totT += ceArr[en] * curTt[en];
          }
          timesRestants[c2] = totT / denom;
          var totFix = 0.0;
          var feArr = fixEdges[c2];
          for (var enf = 0; enf < M; enf++) {
            if (feArr[enf] > 0) totFix += feArr[enf] * curTt[enf];
          }
          times[c2] = totFix / fixMsaTrips[c2];
          var totVide = 0.0;
          for (var env = 0; env < M; env++) if (feArr[env] > 0) totVide += feArr[env] * (tMove[env] + jDelEff[env]);
          timesVide[c2] = totVide / fixMsaTrips[c2];
          partRestante[c2] = denom / fixMsaTrips[c2];
        }
      }

      var transitCommuneS = 0.0;
      if (trCrossMsaTrips > 1e-6) {
        var totInTrT = 0.0;
        var ceTr = exclMwy ? trCrossEdges : catEdges[0];
        for (var eti = 0; eti < M; eti++) {
          if (ceTr[eti] > 0 && nodeInside[edgeU[eti]] && nodeInside[edgeV[eti]]) {
            if (exclMwy && ((edgeFlags[eti] & 2048) !== 0)) continue;
            totInTrT += ceTr[eti] * curTt[eti];
          }
        }
        transitCommuneS = totInTrT / trCrossMsaTrips;
      }

      /* Loi de Little exacte évaluée sur l'état MSA final convergé (identique à Python) */
      var urbVkmFinalH = 0.0;
      var urbVhtFinalH = 0.0;
      for (var eu2 = 0; eu2 < M; eu2++) {
        if (nodeInside[edgeU[eu2]] && nodeInside[edgeV[eu2]] && !(exclMwy && ((edgeFlags[eu2] & 2048) !== 0))) {
          var qEh = usageEdges[eu2] * scaleMultAll;
          if (qEh > 0.0) {
            urbVkmFinalH += qEh * (edgeLen[eu2] / 1000.0);
            urbVhtFinalH += qEh * (curTt[eu2] / 3600.0);
          }
        }
      }
      var trCrossShare = catMsaTrips[0] > 1e-6 ? (trCrossMsaTrips / catMsaTrips[0]) : 0.0;

      var totUnitsEff = Math.max(1e-9, catUnitsArr[0] + catUnitsArr[1] + catUnitsArr[2] + catUnitsArr[3]);
      var effSharesW = [
        catUnitsArr[0] / totUnitsEff,
        catUnitsArr[1] / totUnitsEff,
        catUnitsArr[2] / totUnitsEff,
        catUnitsArr[3] / totUnitsEff
      ];
      var allWeighted = (
        effSharesW[0] * times[0] +
        effSharesW[1] * times[1] +
        effSharesW[2] * times[2] +
        effSharesW[3] * times[3]
      );

      var segFlow = new Float64Array(catalogLen);
      var segTrFlow = new Float64Array(catalogLen);
      /* v70 : pour le calque « Bouchons », temps de passage et temps sur rue vide, dans le sens où l'on perd le plus de temps */
      var segTemps = new Float64Array(catalogLen), segVide = new Float64Array(catalogLen), segPerte = new Float64Array(catalogLen).fill(-1), segSens = new Int32Array(catalogLen).fill(-1);
      for (var ep = 0; ep < M; ep++) {
        var ci = edgeCatIdx[ep];
        if (ci >= 0 && ci < catalogLen) {
          segFlow[ci] += usageEdges[ep];
          segTrFlow[ci] += usageTransit[ep];
          if (openEval[ep]) { var tv0 = tMove[ep] + jDelEff[ep], pt0 = Math.max(0, curTt[ep] - tv0); if (pt0 > segPerte[ci]) { segPerte[ci] = pt0; segTemps[ci] = tv0 + pt0; segVide[ci] = tv0; segSens[ci] = ep; } }
        }
      }

      var bGates = simNet.border_gates || [];
      var gateInH = new Float64Array(bGates.length);
      var gateOutH = new Float64Array(bGates.length);
      for (var bgI = 0; bgI < bGates.length; bgI++) {
        var gObj = bGates[bgI];
        var sInG = 0.0, sOutG = 0.0;
        for (var gi1 = 0; gi1 < gObj.in_e.length; gi1++) sInG += usageEdges[gObj.in_e[gi1]] * scaleMultAll;
        for (var go1 = 0; go1 < gObj.out_e.length; go1++) sOutG += usageEdges[gObj.out_e[go1]] * scaleMultAll;
        gateInH[bgI] = sInG;
        gateOutH[bgI] = sOutG;
      }

      var landyFlow = 0.0;
      var repFallbackFlow = 0.0;
      var nameIdxList = [];
      for (var nk = 0; nk < names.length; nk++) {
        if (usageNames[nk] > 0.01) {
          nameIdxList.push(nk);
          if (isLandyName[nk]) landyFlow += usageNames[nk];
          if (isRepName[nk]) repFallbackFlow += usageNames[nk];
        }
      }
      var republiqueFlow = (repAxisLen > 1.0) ? (repFlowLen / repAxisLen) : repFallbackFlow;
      /* Temps commercial BUS dans le sens Quatre-Chemins -> Mairie (voie réservée RD 20 vs chaussée mixte S0) */
      var busRep4cMairieS = 0.0;
      var hasRepForbid = false;
      var qBusNow = isPeak ? P.rep_bus_uvp_peak : P.rep_bus_uvp_offpeak;
      var rhoBusNow = Math.min(0.5, qBusNow / 600.0);
      for (var ebr = 0; ebr < M; ebr++) {
        if ((edgeFlags[ebr] & 64) !== 0) {
          hasRepForbid = true;
          if (!repOnewayActive && openEval[ebr]) {
            var spdCar = Math.max(5.0, spd[ebr]);
            var tCarMove = Math.max(0.0, curTt[ebr] - edgeJDel[ebr]);
            var tCarFree = edgeLen[ebr] / (spdCar / 3.6);
            var congRatioC = Math.max(1.0, tCarMove / Math.max(0.1, tCarFree));
            var tBusBase = edgeLen[ebr] / (Math.min(spdCar, P.rep_bus_mixed_max_kmh) / 3.6);
            busRep4cMairieS += tBusBase * (1.0 + 0.85 * (congRatioC - 1.0)) + edgeJDel[ebr];
          } else {
            busRep4cMairieS += (edgeLen[ebr] / (P.rep_bus_free_kmh / 3.6)) * (1.0 + 0.15 * rhoBusNow) + P.rep_bus_signal_factor * edgeJDel[ebr];
          }
        }
      }
      if (hasRepForbid) busRep4cMairieS += P.rep_bus_stop_dwell_s;
      nameIdxList.sort(function (a, b) { return usageNames[b] - usageNames[a]; });
      var top5 = [];
      for (var tk = 0; tk < Math.min(5, nameIdxList.length); tk++) {
        var idxN = nameIdxList[tk];
        top5.push({ nom: names[idxN], val: usageNames[idxN] });
      }

      return {
        times: times,
        timesRestants: timesRestants, timesVide: timesVide,
        partRestante: partRestante,
        nOk: catNOk.slice(),
        allWeighted: allWeighted,
        meanRhoTransit: meanRhoTr,
        inMailleTransit: inMailleTr,
        totTrSteps: totTrW,
        transitCommuneS: transitCommuneS,
        trCrossShare: trCrossShare,
        vehTrReseauH: trTotalEq * scaleMultAll,
        vkmTrQuartiers: vkmTrQuartiers,
        vkmTousQuartiers: vkmTousQuartiers,
        vehReseauH: vehReseauEq * scaleMultAll,
        vehCommuneH: vehCommuneEq * scaleMultAll,
        vehLocauxH: Math.max(0.0, vehReseauEq - trTotalEq) * scaleMultAll,
        vehKmUrbainH: urbVkmFinalH,
        stockVehUrbain: urbVhtFinalH,
        vitMoyUrbaineKmh: urbVhtFinalH > 1e-4 ? (urbVkmFinalH / urbVhtFinalH) : 0.0,
        landyFlow: landyFlow,
        republiqueFlow: republiqueFlow,
        busRep4cMairieS: busRep4cMairieS,
        scaleMult: scaleMultAll,
        tt: curTt.slice(),
        segFlow: segFlow,
        segTrFlow: segTrFlow, segTemps: segTemps, segVide: segVide, segPerte: segPerte, segSens: segSens,
        usageTransit: usageTransit, usageEdges: usageEdges, catEdges: catEdges, catMsaTrips: catMsaTrips.slice(),
        conv: conv, vehNonServisH: Math.max(0.0, nonServis) * scaleMultAll,
        couples: { deb: debCat, p: pP, retrait: pE, velo: pV, l15: pL, bus: pB, x: pX, q: pQ, dist: pD, duree: pT, a: pA },
        gateInH: gateInH,
        gateOutH: gateOutH,
        top5: top5
      };
    }

    var CAT_SHIFT_MULTS = [1.00, 0.75, 0.85, 1.10];
    var evalCache = {}, recents = [], planId = ['', '', '', ''], planBans = [null, null, null, null], planDose = [null, null, null, null];

    function computeExogenousPulls(scIdx, nCustomRules, repOnewayActive) {
      /* v47 : la bascule EDP (vélo/trottinette) est un logit par paire (computeEdpPairFactors) ; les pulls
         scalaires restants se limitent au bonus des aménagements manuels (flux locaux/échanges, c > 0). */
      var liveBonus = 0.0; /* v81 : une rue modifiée à la main ne retire plus de trajets d'office (1,2 % par rue avant, sans source) */
      return [
        0.0,
        Math.min(P.modal_shift_max, Math.max(0.0, liveBonus * CAT_SHIFT_MULTS[1])),
        Math.min(P.modal_shift_max, Math.max(0.0, liveBonus * CAT_SHIFT_MULTS[2])),
        Math.min(P.modal_shift_max, Math.max(0.0, liveBonus * CAT_SHIFT_MULTS[3]))
      ];
    }

    /* v48 : logit EDP incrémental par sous-flottes (vélo + trottinette électrique) & confort RD 20 spatialisé
       — miroir exact bit-à-bit des helpers Python (SRC-20). */
    function fBikeDist(dM) {
      var d = dM / 1000.0;
      if (d <= (P.edp_bike_min_km || 3.0)) return 1.0;
      if (d >= (P.edp_bike_max_km || 6.0)) return 0.0;
      return ((P.edp_bike_max_km || 6.0) - d) / ((P.edp_bike_max_km || 6.0) - (P.edp_bike_min_km || 3.0));
    }
    function fTrotDist(dM) {
      var d = dM / 1000.0;
      if (d <= (P.trot_min_km || 4.0)) return 1.0;
      if (d >= (P.trot_max_km || 8.0)) return 0.0;
      return ((P.trot_max_km || 8.0) - d) / ((P.trot_max_km || 8.0) - (P.trot_min_km || 4.0));
    }
    function edpModeLogitShare(dM, vKmh, kComfort) {
      var dKm = Math.max(0.05, dM / 1000.0);
      var tCar = dKm / (P.car_ref_speed_kmh || 16.0) * 60.0 + (P.car_access_min || 3.0);
      var tMode = dKm / Math.max(1.0, vKmh) * 60.0 * kComfort + (P.edp_access_min || 2.5);
      var z = Math.max(-60.0, Math.min(60.0, (P.theta_edp || 0.80) * (tMode - tCar)));
      return 1.0 / (1.0 + Math.exp(z));
    }
    function edpIncrementalUnit(dM, kEff) {
      if (dM <= 0.0) return 0.0;
      var k0 = (P.edp_comfort || [1.25, 1.16, 1.08, 1.02])[0] || 1.25;
      if (kEff >= k0 - 1e-12) return 0.0;
      var w = (P.edp_w_trott === undefined) ? 0.45 : P.edp_w_trott;
      var phi = (P.edp_phi_car === undefined) ? 0.71 : P.edp_phi_car;
      var vBike = P.edp_v_bike || 13.5;
      var vTrot = P.edp_v_trott || 18.0;
      var fb = fBikeDist(dM);
      var ft = fTrotDist(dM);
      var dpBike = fb > 0.0 ? (Math.max(0.0, edpModeLogitShare(dM, vBike, kEff) - edpModeLogitShare(dM, vBike, k0)) * fb) : 0.0;
      var dpTrot = ft > 0.0 ? (phi * Math.max(0.0, edpModeLogitShare(dM, vTrot, kEff) - edpModeLogitShare(dM, vTrot, k0)) * ft) : 0.0;
      return (1.0 - w) * dpBike + w * dpTrot;
    }
    function normNiveauVelo(niveau) {
      return (P.edp_lambda_levels && P.edp_lambda_levels[niveau]) ? niveau : (P.niveau_velo || 'central');
    }
    /* curseurs : le report vers le vélo des plans publiés est pris en proportion de ce qui est posé (hypothèse).
       parts = [sens uniques, filtres, 20 km/h], de 0 à 1. Sens uniques et filtres : le plus fort des deux, jamais la somme. */
    function computeEdpPairFactors(scIdx, nCustomRules, repOnewayActive, niveauVelo) {
      var dose = planDose[scIdx];
      if (!dose) return edpPublie(scIdx, nCustomRules, repOnewayActive, niveauVelo);
      var F = [0, 1, 2, 3].map(function (s) { return edpPublie(s, nCustomRules, repOnewayActive, niveauVelo); }), p = dose.parts;
      return F[0].map(function (l, c) { return l.map(function (z, i) {
        var g = function (s) { return Math.max(0, F[s][c][i] - z); };
        return Math.max(z, z + Math.max(p[0] * g(1), p[1] * g(2)) + p[2] * (F[3][c][i] - F[2][c][i]));
      }); });
    }
    function edpPublie(scIdx, nCustomRules, repOnewayActive, niveauVelo) {
      var lamTab = (P.edp_lambda_levels && P.edp_lambda_levels[normNiveauVelo(niveauVelo)]) || P.edp_lambda;
      var out = [];
      var kArr = P.edp_comfort || [1.25, 1.16, 1.08, 1.02];
      var kBase = kArr[Math.max(0, Math.min(3, scIdx))] || 1.25;
      var kRepMin = P.edp_rep_comfort || 0.93;
      for (var c = 0; c < 4; c++) {
        var pairs = od[CATS[c]] || [];
        var asc = (P.edp_asc || [0, 0.16, 0.16, 0.30])[c] || 0.0;
        var lam = (lamTab && lamTab[scIdx] && lamTab[scIdx][c] !== undefined) ? lamTab[scIdx][c] : 1.0;
        var arr = [];
        for (var i = 0; i < pairs.length; i++) {
          var dM = pairs[i].length > 5 ? pairs[i][5] : 0.0;
          var v = 0.0;
          if (asc > 0.0 && lam > 0.0 && dM > 0.0) {
            var rAff = (repOnewayActive && pairs[i].length > 3) ? Math.min(1.0, Math.max(0.0, pairs[i][3])) : 0.0;
            var kEff = (repOnewayActive && rAff > 0.0) ? (kBase * (1.0 - (1.0 - kRepMin) * rAff)) : kBase;
            var uInc = edpIncrementalUnit(dM, kEff);
            if (uInc > 0.0) v = Math.min(asc, lam * uInc);
          }
          arr.push(Math.round(v * 1e6) / 1e6);
        }
        out.push(arr);
      }
      return out;
    }

    function computeEndogenousPushes(exoEv, refEv, isPeak) {
      /* v46 : le « bonus ratrun » (report modal) est supprimé — l'évaporation de Cairns est un retrait de
         demande appliqué dans solveEquilibriumWithWardrop/evaluateCore, pas un report vers un mode. */
      var rhoDiff = Math.max(0.0, exoEv.meanRhoTransit - Math.max(0.65, refEv.meanRhoTransit));
      var pushes = [0.0, 0.0, 0.0, 0.0];
      for (var c = 0; c < 4; c++) {
        var notFaster = exoEv.times[c] >= refEv.times[c] * 0.999;
        var pen = Math.max(0.0, (exoEv.times[c] / Math.max(1.0, refEv.times[c])) - 1.0);
        var pushTime = P.modal_shift_elasticity * Math.max(0.0, pen - P.modal_shift_threshold) * CAT_SHIFT_MULTS[c];
        var pushCong = 0.0; /* v93 : retiré. La congestion est déjà dans la durée du trajet : l'ajouter comptait deux fois la même gêne. Le seuil n'était franchi dans aucun cas publié. */
        pushes[c] = pushTime + pushCong;
      }
      return pushes;
    }

    /* v93 : trois hypothèses sur les trajets en voiture qui disparaissent.
       aucune  : aucun trajet retiré, ni par l'allongement, ni vers le vélo, le bus ou la ligne 15. Seules les routes changent.
       moderee : réglage publié depuis la v58. Retrait selon l'allongement (élasticité), plus les reports supposés vers le vélo, le bus, la ligne 15.
       forte   : comme « moderee », et au moins P.evap_forte des trajets qui passaient par une rue fermée ou mise en sens unique disparaissent.
       Le déclencheur d'évaporation des versions 46 à 92 demandait +15 % sur la durée moyenne de trajets régionaux de 45 minutes : il ne s'est jamais déclenché dans un cas publié. Il est retiré. */
    function partDisparue(scState, prdM, taux) {
      var ref = buildScenarioState(0, null, false, false, true), m = new Uint8Array(M), n = 0;
      for (var e = 0; e < M; e++) if (ref.openEval[e] && !scState.openEval[e]) { m[e] = 1; n++; }
      if (!n) return null;
      var a = evaluateCore(ref, prdM, [0, 0, 0, 0], false, false, null, computeEdpPairFactors(0, 0, false), undefined, m).couples.a;
      return a.map(function (x) { return taux * x; });
    }
    function solveEquilibriumWithWardrop(scState, periodMode, refEv, scIdx, nCustom, l15Active, repOnewayActive, wardropMode, niveauVelo, demande) {
      var prdM = periodMode || 'peak';
      var isPeak = (prdM !== 'offpeak');
      var wMode = wardropMode || P.wardrop_mode || 'symetrique';
      if (demande === 'aucune') {
        scState.sansReport = true;
        return { ev: evaluateCore(scState, prdM, [0, 0, 0, 0], l15Active, repOnewayActive, null, null), shifts: [0, 0, 0, 0] };
      }
      var evapRate = demande === 'forte' ? partDisparue(scState, prdM, P.evap_forte || 0.22) : null;
      var pullExo = computeExogenousPulls(scIdx, nCustom, repOnewayActive);
      var edpByCat = computeEdpPairFactors(scIdx, nCustom, repOnewayActive, niveauVelo);
      var exoEv = evaluateCore(scState, prdM, pullExo, l15Active, repOnewayActive, evapRate, edpByCat);
      if (scIdx === 0 && nCustom === 0 && !repOnewayActive && !l15Active) {
        return { ev: exoEv, shifts: pullExo };
      }
      var pushEndo = computeEndogenousPushes(exoEv, refEv, isPeak);
      var anyEndo = (pushEndo[0] > 0.0005 || pushEndo[1] > 0.0005 || pushEndo[2] > 0.0005 || pushEndo[3] > 0.0005);
      if (!anyEndo) {
        return { ev: exoEv, shifts: pullExo };
      }
      var trialShifts = [0, 0, 0, 0];
      for (var c = 0; c < 4; c++) {
        trialShifts[c] = Math.min(P.modal_shift_max, Math.max(0.0, pullExo[c] + pushEndo[c]));
      }
      var trialEv = evaluateCore(scState, prdM, trialShifts, l15Active, repOnewayActive, evapRate, edpByCat);

      if (wMode === 'off') {
        return { ev: trialEv, shifts: trialShifts };
      }

      var needReeval = false;
      var maxCat = (wMode === 'transit') ? 1 : 4;
      for (var cw = 0; cw < maxCat; cw++) {
        if (wMode === 'transit' && l15Active) continue;
        if (pushEndo[cw] <= 0.0005) continue;
        var dRaw = exoEv.times[cw] - refEv.times[cw];
        var dDrop = Math.max(0.0, exoEv.times[cw] - trialEv.times[cw]);
        var alphaC = 1.0;
        if (dRaw <= 0.0 && trialEv.times[cw] < Math.min(refEv.times[cw], exoEv.times[cw])) {
          alphaC = 0.0;
        } else if (dRaw > 0.0 && dDrop > 0.0) {
          alphaC = dRaw / (dRaw + dDrop);
        }
        if (alphaC < 0.92) {
          trialShifts[cw] = Math.min(P.modal_shift_max, Math.max(0.0, pullExo[cw] + alphaC * pushEndo[cw]));
          needReeval = true;
        }
      }
      if (needReeval) {
        trialEv = evaluateCore(scState, prdM, trialShifts, l15Active, repOnewayActive, evapRate, edpByCat);
      }
      return { ev: trialEv, shifts: trialShifts };
    }

    function rulesSignature(rulesList) {
      if (!rulesList || !rulesList.length) return 'none';
      return rulesList
        .map(function (r) { return r.key + ':' + r.action + ':' + (r.direction || '') + ':' + (r.scope || ''); })
        .sort()
        .join('|');
    }

    function bilanRef(prdM, ev, offEv) {
      return {
        ev: ev,
        refS0: ev,
        offEv: offEv,
        shares: getFixedSharesJs(),
        periodMode: prdM,
        localFixed: true,
        modalShiftPct: 0.0,
        l15TransitShiftPct: 0.0,
        l15ExchShiftPct: 0.0,
        l15Active: false,
        repOnewayActive: false,
        repParvisActive: false,
        elapsedMs: 0
      };
    }
    /* v77 : donne au moteur la situation de départ déjà calculée (même réseau, même heure), pour ne pas la recalculer */
    function amorcer(prdM, ev) {
      var k = '0_' + prdM + '_none_l0_r0';
      if (!evalCache[k]) evalCache[k] = bilanRef(prdM, ev, prdM === 'offpeak' ? ev : null);
    }

    function simulate(scIdx, periodMode, liveRulesList, l15Active, repOnewayActive, repParvisActive, wardropMode, niveauVelo, demande) {
      var dem = demande === 'aucune' || demande === 'forte' ? demande : 'moderee';
      /* v58 : niveauVelo = 'prudent' | 'central' | 'optimiste' (défaut : P.niveau_velo) */
      var nivV = normNiveauVelo(niveauVelo);
      var prdM = periodMode || 'peak';
      var isPeak = (prdM !== 'offpeak');
      var wMode = wardropMode || P.wardrop_mode || 'symetrique';
      var effParvis = !!(repOnewayActive && repParvisActive);
      var rSig = rulesSignature(liveRulesList);
      var l15Tag = l15Active ? 'l1' : 'l0';
      var repTag = repOnewayActive ? (effParvis ? 'r2' : 'r1') : 'r0';
      var cacheKey = scIdx + 'p' + planId[scIdx] + '_' + prdM + '_' + rSig + '_' + l15Tag + '_' + repTag + '_' + wMode + '_' + nivV + '_' + dem;
      if (evalCache[cacheKey]) return evalCache[cacheKey];

      var t0Perf = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      var shares = getFixedSharesJs();
      var nCustom = liveRulesList ? liveRulesList.length : 0;

      var s0BaseKey = '0_' + prdM + '_none_l0_r0';
      var refS0Ev;
      if (evalCache[s0BaseKey]) {
        refS0Ev = evalCache[s0BaseKey].ev;
      } else {
        var s0State = buildScenarioState(0, null, false, false, true);
        var edpS0 = computeEdpPairFactors(0, 0, false);
        var s0Core = evaluateCore(s0State, prdM, [0, 0, 0, 0], false, false, undefined, edpS0);
        var s0OffForPk = isPeak && pourPage ? null : isPeak ? evaluateCore(s0State, 'offpeak', [0, 0, 0, 0], false, false, undefined, edpS0) : s0Core;
        evalCache[s0BaseKey] = bilanRef(prdM, s0Core, s0OffForPk);
        refS0Ev = s0Core;
      }

      if (scIdx === 0 && !etatSeul && rSig === 'none' && !l15Active && !repOnewayActive) {
        var tEnd0 = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
        evalCache[s0BaseKey].elapsedMs = Math.round(tEnd0 - t0Perf);
        return evalCache[s0BaseKey];
      }

      var scState = buildScenarioState(scIdx, liveRulesList, repOnewayActive, effParvis);
      var solvedMain = solveEquilibriumWithWardrop(scState, prdM, refS0Ev, scIdx, nCustom, l15Active, repOnewayActive, wMode, nivV, dem);
      var finalEv = solvedMain.ev;
      var shifts = solvedMain.shifts;

      var offEv = finalEv;
      if (isPeak && pourPage) offEv = null;
      else if (isPeak) {
        var s0OffKey = '0_offpeak_none_l0_r0';
        var refOff = evalCache[s0OffKey] ? evalCache[s0OffKey].ev : evaluateCore(buildScenarioState(0, null, false, false, true), 'offpeak', [0, 0, 0, 0], false, false, undefined, computeEdpPairFactors(0, 0, false));
        offEv = solveEquilibriumWithWardrop(scState, 'offpeak', refOff, scIdx, nCustom, l15Active, repOnewayActive, wMode, nivV, dem).ev;
      }

      /* v46 : captations effectives moyennes = cap_max * capture_factor(Delta-t) * aff (publication au manifeste) */
      var l15TrCap = l15Active ? (P.l15_max_capture[0] * catMeanAffEff[0]) : 0.0;
      var repTrCap = repOnewayActive ? (P.rep_corridor_max_capture[0] * (1.0 - Math.exp(-(P.ms_cap_k || 4.0) * Math.max(0.0, P.rep_dt_bus_rel || 0.0))) * catMeanRepAff[0]) : 0.0;
      var l15ExchCap = l15Active ? (0.5 * (P.l15_max_capture[1] * catMeanAffEff[1] + P.l15_max_capture[2] * catMeanAffEff[2])) : 0.0;
      var totTrShift = 1.0 - (1.0 - shifts[0]) * (1.0 - l15TrCap) * (1.0 - repTrCap);

      var tEnd = (typeof performance !== 'undefined' && performance.now) ? performance.now() : Date.now();
      var bundle = {
        ev: finalEv,
        refS0: refS0Ev,
        offEv: offEv,
        shares: shares,
        modalShiftPct: Math.round(totTrShift * 1000) / 10,
        l15TransitShiftPct: Math.round(l15TrCap * 1000) / 10,
        l15ExchShiftPct: Math.round(l15ExchCap * 1000) / 10,
        l15Active: !!l15Active,
        repOnewayActive: !!repOnewayActive,
        repParvisActive: effParvis,
        wardropMode: wMode,
        niveauVelo: nivV, demande: dem,
        periodMode: prdM,
        localFixed: true,
        blockedRules: scState.blockedRules || {},
        elapsedMs: Math.round(tEnd - t0Perf)
      };
      evalCache[cacheKey] = bundle;
      if (pourPage) { recents.push(cacheKey); if (recents.length > 8) delete evalCache[recents.shift()]; }
      return bundle;
    }

    function findNameIndex(streetNameStr) {
      if (!streetNameStr || streetNameStr === '(sans nom)') return -1;
      for (var i = 0; i < names.length; i++) {
        if (names[i] === streetNameStr) return i;
      }
      return -1;
    }

    function getSegmentAxisInfo(catIdx) {
      if (catIdx < 0 || catIdx >= catalogLen) return { bidir: true, dx: 0.0, dy: -1.0, corridorLen: 1 };
      var cGrp = corridorCats[catIdx] || [catIdx];
      return {
        bidir: !!catBidirS0[catIdx],
        dx: catFwdVec[catIdx * 2] || 0.0,
        dy: catFwdVec[catIdx * 2 + 1] || 0.0,
        corridorLen: cGrp.length, grp: cGrp
      };
    }

    /* v70 : évaluation d'un plan de sens uniques sur n'importe quel réseau de départ (choix du plan : optim.js).
       ctx = {regles, rep, parvis, l15} ; les rues modifiées à la main gardent la modification. Brins : e fermé, ~e ouvert. */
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
      var fx = brinsRegles(ctx.regles);
      if (ctx.filtres && ctx.filtres.length) brins = ctx.filtres.concat(brins); /* curseurs : filtres et 20 km/h déjà posés, seuls les sens uniques s'adaptent */
      (ctx.lent || []).forEach(function (e) { st.spd[e] = Math.min(st.spd[e], edgeSpd3[e]); });
      brins.forEach(function (e) { if (fx[e < 0 ? ~e : e]) return; if (e < 0) { st.openEval[~e] = 1; st.openLoc[~e] = 1; } else { st.openEval[e] = 0; st.openLoc[e] = 0; } });
      st.bans = ctx.interdits || null;
      return st;
    }
    function traficPlan(brins, ctx, iters) { return traficBase(etatPlan(brins, ctx), !!ctx.rep, iters, ctx.l15); }
    function evalPlan(brins, ctx, itx) { /* pointe, sans report de dissuasion : sert seulement à comparer deux plans */
      var ev = evaluateCore(ctx.reference ? buildScenarioState(0, null, false, false, true) : etatPlan(brins, ctx), 'peak', [0, 0, 0, 0], !!ctx.l15, !!ctx.rep, undefined, edpPlan(1, !!ctx.rep), itx);
      return { q: ev.vkmTrQuartiers, t: ev.times[3], v: ev.vehCommuneH, tr: ev.usageTransit, tot: ev.usageEdges.map(function (x) { return x * ev.scaleMult; }) }; /* tot : véhicules par heure et par brin */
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
    function poserPlan(sc, brins, interdits) { /* brins = null : retour au plan publié ; interdits = [[brin entrant, brin sortant]] */
      planBans[sc] = interdits && interdits.length ? interdits : null;
      var bit = 1 << sc, off = {}, on = {}, e;
      if (!masques) masques = [edgeOpenMask.slice(), edgeLocMask.slice()];
      if (brins) brins.forEach(function (x) { if (x < 0) on[~x] = 1; else off[x] = 1; });
      for (e = 0; e < M; e++) {
        edgeOpenMask[e] = (edgeOpenMask[e] & ~bit) | (brins ? ((((masques[0][e] & bitBase) && !off[e]) || on[e]) ? bit : 0) : masques[0][e] & bit);
        edgeLocMask[e] = (edgeLocMask[e] & ~bit) | (brins ? ((((masques[1][e] & bitBase) && !off[e]) || on[e]) ? bit : 0) : masques[1][e] & bit);
      }
      planId[sc] = brins || planBans[sc] ? (brins ? brins.join() : 'publie') + '|' + (planBans[sc] || []).join() : ''; /* v77 : le même plan reposé retrouve son résultat */
    }
    /* curseurs : pose un plan partiel. dose = { brins, parts, lent } (dosage.js), null = plan normal */
    function poserDose(sc, dose) {
      planDose[sc] = null;
      poserPlan(sc, dose ? dose.brins : null, null);
      if (!dose) return;
      var l = {}; dose.lent.forEach(function (e) { l[e] = 1; });
      planDose[sc] = { lent: l, parts: dose.parts };
      planId[sc] = 'd' + dose.brins.join() + '|' + dose.lent.length + '|' + dose.parts.join();
    }
    function planPublie() { var m = masques ? masques[0] : edgeOpenMask, o = []; for (var e = 0; e < M; e++) { if ((m[e] & bitBase) && !(m[e] & 2)) o.push(e); else if (!(m[e] & bitBase) && (m[e] & 2)) o.push(~e); } return o; }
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

    /* v93 : où vont les trajets de transit et locaux, sans compter deux fois le même. Tout est par heure.
       « contournent » et « restent » ne concernent que des voitures toujours en circulation ; les trajets retirés sont répartis entre les causes au prorata de leur effet. */
    function decomposer(ev, ref) {
      var A = ref.couples, B = ev.couples, s = ev.scaleMult, z = function () { return { velo: 0, bus: 0, l15: 0, retrait: 0 }; };
      var o = { transit: { avant: 0, apres: 0, contournent: 0, reviennent: 0, retires: z() }, kmQuartier: { avant: 0, apres: 0, contournent: 0, itineraire: 0, retires: 0 }, local: { avant: 0, apres: 0, retires: z() } };
      for (var c = 0; c < 4; c++) for (var i = debCat[c], f = i + (od[CATS[c]] || []).length; i < f; i++) {
        var p = B.p[i] * s; if (!(p > 0)) continue;
        var l = { velo: -Math.log(Math.max(1e-9, B.velo[i])), bus: -Math.log(Math.max(1e-9, B.bus[i])), l15: -Math.log(Math.max(1e-9, B.l15[i])), retrait: -Math.log(Math.max(1e-9, B.retrait[i])) };
        var tot = l.velo + l.bus + l.l15 + l.retrait, reste = Math.exp(-tot), k;
        if (c === 0) {
          var xa = A.x[i], xb = B.x[i], qa = A.q[i] / 1000, qb = B.q[i] / 1000, dx = xb - xa;
          o.transit.avant += p * xa; o.transit.apres += p * reste * xb;
          if (dx < 0) o.transit.contournent += p * reste * -dx; else o.transit.reviennent += p * reste * dx;
          if (tot > 0) for (k in l) o.transit.retires[k] += p * xa * (1 - reste) * l[k] / tot;
          o.kmQuartier.avant += p * qa; o.kmQuartier.apres += p * reste * qb; o.kmQuartier.retires += p * (1 - reste) * qa;
          var qc = dx < 0 && xa > 1e-9 ? qa * -dx / xa : 0;
          o.kmQuartier.contournent += p * reste * qc; o.kmQuartier.itineraire += p * reste * (qa - qc - qb);
        } else { o.local.avant += p; o.local.apres += p * reste; if (tot > 0) for (k in l) o.local.retires[k] += p * (1 - reste) * l[k] / tot; }
      }
      return o;
    }
    return {
      simulate: simulate, decomposer: decomposer, capFond: capFond, etatCoeur: { evaluateCore: evaluateCore, etat: function (sc) { return buildScenarioState(sc, null, false, false, true); }, poussees: computeEndogenousPushes, velo: computeEdpPairFactors }, amorcer: amorcer, brinsRegles: brinsRegles, planPublie: planPublie, traficPlan: traficPlan, evalPlan: evalPlan, poserPlan: poserPlan, poserDose: poserDose, controle: controle, raccourcis: raccourcis, etat: buildScenarioState,
      findNameIndex: findNameIndex,
      getSegmentAxisInfo: getSegmentAxisInfo
    };
  }