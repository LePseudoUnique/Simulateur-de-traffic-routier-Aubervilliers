/* Trafic minute par minute pour toute la ville. Même méthode et mêmes réglages que simulation_dynamique/essai_v2 (« link transmission model »,
   Newell 1993 ; Yperman 2007 ; pas de 1 s ; feux rouge/vert ; tourne-à-gauche ; remontée des files).
   Différences avec l'essai v2 : mémoire limitée (anneaux), demande qui change d'heure en heure (parts des modes hpm, hps, offpeak), débit propre à chaque feu. */
(function (g) {
  function simuler(Z, opt) {
    opt = Object.assign({ debut: 6, fin: 22, tranche: 300, facteur: 1, graine: 0, creneau: 5, onde: 5.5, mpv: Z.m_par_voiture, mix: null, mode: 'peak', pas: 900, decal: 1, satf: 1 }, opt);
    var A = Z.aretes, M = A.length, pos = {}, T = Math.round((opt.fin - opt.debut) * 3600), i, j, t;
    A.forEach(function (a, k) { pos[a.i] = k; });
    var IT = Z.itineraires.map(function (r) { return { c: r.ch.map(function (x) { return pos[x]; }), q: r.q }; });
    function demande(h) { var m = opt.mix ? opt.mix(h) : null, e = new Float64Array(M), s = new Float64Array(M), to = A.map(function () { return {}; });
      IT.forEach(function (r) { var q = 0; if (m) for (var x in m) q += m[x] * (r.q[x] || 0); else q = r.q[opt.mode] || 0; q *= opt.facteur; if (!(q > 0)) return; e[r.c[0]] += q; s[r.c[r.c.length - 1]] += q; for (var k = 0; k + 1 < r.c.length; k++) to[r.c[k]][r.c[k + 1]] = (to[r.c[k]][r.c[k + 1]] || 0) + q; });
      return { e: e, s: s, to: to }; }
    /* structure : union de tous les virages utilisés */
    var U = A.map(function () { return {}; }), fini = new Uint8Array(M); IT.forEach(function (r) { fini[r.c[r.c.length - 1]] = 1; for (var k = 0; k + 1 < r.c.length; k++) U[r.c[k]][r.c[k + 1]] = 1; });
    function cap(a) { var u = Z.xy[a.uo], v = Z.xy[a.vo]; return Math.atan2(v[1] - u[1], v[0] - u[0]); }
    function ang(a, b) { var d = cap(b) - cap(a); while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d; }
    var feu = new Array(M).fill(null), oppose = new Array(M).fill(null), rr = 987654321 ^ (opt.decal * 7919); function al() { rr ^= rr << 13; rr >>>= 0; rr ^= rr >>> 17; rr ^= rr << 5; rr >>>= 0; return rr / 4294967296; }
    for (var n in Z.feux) { var f = Z.feux[n], t0 = f.decalage != null ? f.decalage : opt.decal ? Math.floor(al() * f.cycle) : 0; f.phases.forEach(function (p) {
      p.approches.forEach(function (x) { if (!(x in pos)) return; feu[pos[x]] = { C: f.cycle, a: t0 + 1 + (p.degagement || 0), b: t0 + 1 + p.vert, gene: (f.gene || opt.creneau), place: (f.place && f.place[x]) || 0 };
        oppose[pos[x]] = p.approches.filter(function (y) { return y !== x && y in pos && Math.abs(ang(A[pos[x]], A[pos[y]])) > 2; }).map(function (y) { return pos[y]; }); });
      t0 += p.vert + Z.perte; }); }
    if (opt.opposeTous) for (n in Z.feux) Z.feux[n].phases.forEach(function (p) { p.approches.forEach(function (x) { if (x in pos) oppose[pos[x]] = p.approches.filter(function (y) { return y !== x && y in pos; }).map(function (y) { return pos[y]; }); }); });
    var G = [], gr = A.map(function () { return []; });
    A.forEach(function (a, k) { var ds = Object.keys(U[k]).map(Number), lots = [ds.concat(fini[k] ? [-1] : [])];
      if (a.voies === 2) { var l = ds.filter(function (d) { var x = ang(a, A[d]); return x > 0.6 && x < 2.9; }); if (l.length && l.length < lots[0].length) lots = [l, lots[0].filter(function (d) { return l.indexOf(d) < 0; })]; }
      lots.forEach(function (lot) { if (!lot.length) return; gr[k].push(G.length); G.push({ k: k, d: lot, f: lot.map(function () { return 0; }), part: 0, n: 0, v: lots.length > 1 ? 1 : a.voies, pg: 0, pd: 0, ga: lot.map(function (d) { if (d < 0) return 0; var x = ang(a, A[d]); return x > 0.6 && x < 2.9 ? 1 : x < -0.6 && x > -2.9 ? -1 : 0; }) }); }); });
    var entree = new Float64Array(M);
    function regler(h) { var D = demande(h); entree = D.e; for (var k = 0; k < M; k++) { var tot = D.s[k]; for (var x in D.to[k]) tot += D.to[k][x]; if (!(tot > 0)) continue;
      gr[k].forEach(function (gi) { var o = G[gi], v = o.d.map(function (d) { return d < 0 ? D.s[k] : D.to[k][d] || 0; }), s = v.reduce(function (a, b) { return a + b; }, 0); o.part = s / tot; if (s > 0) { o.f = v.map(function (y) { return y / s; }); o.pg = 0; o.pd = 0; o.f.forEach(function (y, z) { if (o.ga[z] > 0) o.pg += y; else if (o.ga[z] < 0) o.pd += y; }); } }); } }
    var pN = {}; A.forEach(function (a, k) { (pN[a.v] = pN[a.v] || []).push(k); }); var NN = Object.keys(pN).map(function (x) { return pN[x]; });
    var kj = 1 / opt.mpv, L = A.map(function (a) { return Math.max(a.long, 2 * opt.mpv); }), vl = A.map(function (a) { return a.kmh / 3.6; }), s1 = A.map(function (a) { return (a.sat ? Math.min(a.sat / a.voies, 1700) : Z.sat) * opt.satf / 3600; });
    var tl = A.map(function (a, k) { return Math.max(1, Math.round(L[k] / vl[k])); }), tw = A.map(function (a, k) { return Math.max(1, Math.round(L[k] / opt.onde)); });
    var LG = 256; while (LG < Math.max.apply(null, tl.concat(tw)) + 20) LG *= 2; var mk = LG - 1;
    var Ne = new Float64Array(M * LG), Ns = new Float64Array(M * LG), Nf = new Float64Array(M * LG), Ng = new Float64Array(G.length * LG), cE = new Float64Array(M), cS = new Float64Array(M), cF = new Float64Array(M), cG = new Float64Array(G.length);
    var dehors = new Float64Array(M), ema = new Float64Array(M), S = new Float64Array(G.length), R = new Float64Array(M), dem = new Float64Array(M), qg = new Float64Array(G.length), inM = new Float64Array(M), fc = new Float64Array(M), ns = new Float64Array(M);
    var nt = Math.round(T / opt.tranche), P5 = 10, sE = A.map(function () { return new Float64Array(Math.floor(T / P5) + 1); }), sS = A.map(function () { return new Float64Array(Math.floor(T / P5) + 1); });
    var res = { debut: opt.debut, tranche: opt.tranche, rues: {} }, RR = A.map(function (a) { return res.rues[a.i] = { file: new Float64Array(nt), occ: new Float64Array(nt), sorties: new Float64Array(nt), entrees: new Float64Array(nt), dehors: new Float64Array(nt), duree: [] }; });
    var x32 = (opt.graine * 7919 + 17) >>> 0; function alea() { x32 ^= x32 << 13; x32 >>>= 0; x32 ^= x32 >>> 17; x32 ^= x32 << 5; x32 >>>= 0; return x32 / 4294967296; }
    var recu = 0, parti = 0;
    for (t = 0; t < T; t++) {
      if (t % opt.pas === 0) regler(opt.debut + (t + opt.pas / 2) / 3600); var c0 = t & mk;
      if (t % P5 === 0) for (i = 0; i < M; i++) { sE[i][t / P5] = cE[i]; sS[i][t / P5] = cS[i]; }
      for (i = 0; i < M; i++) { R[i] = Math.max(0, Math.min(A[i].voies * s1[i], (t >= tw[i] ? Ns[i * LG + ((t - tw[i]) & mk)] : 0) + kj * L[i] * A[i].voies - cE[i])); inM[i] = 0; ns[i] = 0; }
      for (i = 0; i < G.length; i++) { var o = G[i], k = o.k, s = s1[k] * o.v, F = feu[k];
        if (F) { var c = (t - F.a + F.C * 99) % F.C; if (c >= F.b - F.a) { s = 0; o.bloc = 0; }
          else if (o.pg > 0) { s /= 1 + 0.05 * o.pg; var op = oppose[k];
            if (op.length) { var nf = 0, tc = F.gene; for (j = 0; j < op.length; j++) nf += cF[op[j]] - (t >= tc ? Nf[op[j] * LG + ((t - tc) & mk)] : 0);
              if (opt.graine) { if (o.bloc) { if (nf < 0.3) o.bloc = 0; else if (o.bloc > F.place) s = 0; } }
              else { var qo = nf * 3600 / tc, cL = qo > 1 ? qo * Math.exp(-qo * tc / 3600) / (1 - Math.exp(-qo * 2.5 / 3600)) : 1440; s = 1 / (1 / s + o.pg * 3600 * (1 / Math.max(60, cL) - 1 / 1440)); } } } }
        else if (o.pg > 0) s /= 1 + 0.05 * o.pg;
        s /= 1 + 0.18 * o.pd; S[i] = Math.max(0, Math.min(s, (t >= tl[k] ? Ng[i * LG + ((t - tl[k]) & mk)] : 0) - o.n)); }
      for (var ni = 0; ni < NN.length; ni++) { var I = NN[ni], a, b, z, d;
        for (a = 0; a < I.length; a++) if (!feu[I[a]]) { var qc = 0; for (b = 0; b < I.length; b++) if (A[I[b]].rang > A[I[a]].rang) qc += ema[I[b]];
          if (qc > 0) { var ci = qc * Math.exp(-qc * 6.5 / 3600) / (1 - Math.exp(-qc * 3.5 / 3600)) / 3600; for (b = 0; b < gr[I[a]].length; b++) S[gr[I[a]][b]] = Math.min(S[gr[I[a]][b]], ci); } }
        var gs = []; for (a = 0; a < I.length; a++) for (b = 0; b < gr[I[a]].length; b++) { var x0 = gr[I[a]][b]; qg[x0] = S[x0]; if (S[x0] > 0) gs.push(x0); }
        if (!gs.length) continue;
        for (var it = 0; it < 3; it++) {
          for (a = 0; a < gs.length; a++) { o = G[gs[a]]; for (z = 0; z < o.d.length; z++) { d = o.d[z]; if (d >= 0) dem[d] = 0; } }
          for (a = 0; a < gs.length; a++) { o = G[gs[a]]; for (z = 0; z < o.d.length; z++) { d = o.d[z]; if (d >= 0) dem[d] += qg[gs[a]] * o.f[z]; } }
          var ok = true;
          for (a = 0; a < gs.length; a++) { o = G[gs[a]]; var m = 1; for (z = 0; z < o.d.length; z++) { d = o.d[z]; if (d >= 0 && o.f[z] > 0 && dem[d] > R[d] + 1e-12) m = Math.min(m, R[d] / dem[d]); } if (m < 1) { qg[gs[a]] *= m; ok = false; } }
          if (ok) break; }
        for (a = 0; a < gs.length; a++) { var o2 = G[gs[a]], q = qg[gs[a]]; if (opt.graine && o2.pg > 0 && Math.floor(o2.n + q) > Math.floor(o2.n)) o2.bloc = (o2.bloc || 0) + (alea() < o2.pg ? 1 : 0); o2.n += q; fc[o2.k] += q * (1 - o2.pg); ns[o2.k] += q; for (z = 0; z < o2.d.length; z++) if (o2.d[z] >= 0) inM[o2.d[z]] += q * o2.f[z]; else parti += q * o2.f[z]; } }
      var c1 = (t + 1) & mk, tr = Math.floor(t / opt.tranche);
      for (i = 0; i < M; i++) { var lam = entree[i] / 3600, r = RR[i], ev = opt.graine ? (alea() < lam ? 1 : 0) : lam, libre = Math.max(0, R[i] - inM[i]), att = dehors[i] + ev, e = Math.min(att, libre); dehors[i] = att - e; recu += ev;
        var fi = Math.max(0, (t >= tl[i] ? Ne[i * LG + ((t - tl[i]) & mk)] : 0) - cS[i]) * opt.mpv / A[i].voies; r.file[tr] += Math.min(fi, L[i]) / opt.tranche; r.occ[tr] += (cE[i] - cS[i]) / opt.tranche; r.sorties[tr] += ns[i] * 3600 / opt.tranche; r.entrees[tr] += (inM[i] + e) * 3600 / opt.tranche;
        var ent = inM[i] + e; cE[i] += ent; cS[i] += ns[i]; cF[i] += fc[i]; fc[i] = 0; ema[i] += (ns[i] * 3600 - ema[i]) / 90;
        for (j = 0; j < gr[i].length; j++) { cG[gr[i][j]] += ent * G[gr[i][j]].part; Ng[gr[i][j] * LG + c1] = cG[gr[i][j]]; }
        Ne[i * LG + c1] = cE[i]; Ns[i * LG + c1] = cS[i]; Nf[i * LG + c1] = cF[i]; if ((t + 1) % opt.tranche === 0) r.dehors[tr] = dehors[i]; }
    }
    /* durée moyenne des voitures entrées dans la tranche, lue sur les courbes cumulées (pas de 10 s) */
    for (i = 0; i < M; i++) { var tx = 0, K = sE[i].length, np = opt.tranche / P5; for (b = 0; b < nt; b++) { var sd = 0, w = 0; for (t = b * np; t < (b + 1) * np && t + 1 < K; t++) { var x = sE[i][t], dw = sE[i][t + 1] - x; if (dw < 1e-6) continue; x += dw / 2; if (tx < t) tx = t; while (tx + 1 < K && sS[i][tx + 1] < x - 1e-4) tx++; if (tx + 1 >= K) break; var y0 = sS[i][tx], y1 = sS[i][tx + 1], fr = y1 > y0 ? Math.max(0, Math.min(1, (x - y0) / (y1 - y0))) : 0; sd += dw * Math.max(tl[i], (tx + fr - t - .5) * P5); w += dw; } RR[i].duree.push(w ? sd / w : null); } }
    res.bilan = { recu: recu, parti: parti, dedans: cE.reduce(function (s, x, i) { return s + x - cS[i]; }, 0), dehors: dehors.reduce(function (a, b) { return a + b; }, 0) };
    return res;
  }
  g.MoteurVille = { simuler: simuler }; if (typeof module !== 'undefined') module.exports = g.MoteurVille;
})(typeof window !== 'undefined' ? window : globalThis);
