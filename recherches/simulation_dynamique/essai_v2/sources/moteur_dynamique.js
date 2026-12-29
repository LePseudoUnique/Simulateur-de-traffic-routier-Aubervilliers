/* Moteur de trafic dans le temps : files qui se forment, remontent de rue en rue et se vident.
   Méthode : « link transmission model » (Newell 1993 ; Yperman 2007), pas de 1 s, feux rouge/vert explicites.
   Chaque rue retient deux courbes cumulées (voitures entrées, voitures sorties). Une voiture ne sort que si elle a eu
   le temps d'arriver au bout, si le feu est vert et si la rue suivante a de la place.
   Aucune dépendance : le même fichier peut tourner dans la page du simulateur. */
(function (g) {
  function simuler(Z, cas, opt) {
    opt = Object.assign({ debut: 15.5, fin: 20, tranche: 300, sat: Z.sat, facteur: 1, feux: Z.feux, profil: null, graine: 0, creneau: 5, degagement: 1, onde: 5.5, mpv: Z.m_par_voiture }, opt);
    var A = Z.aretes, M = A.length, pos = {}, T = Math.round((opt.fin - opt.debut) * 3600), i, j, t;
    A.forEach(function (a, k) { pos[a.i] = k; });
    var prof = opt.profil || function () { return 1; };
    /* parts de tourne et entrées, déduites des itinéraires */
    var tour = A.map(function () { return {}; }), entree = new Float64Array(M), sortie = new Float64Array(M);
    Z.itineraires.forEach(function (r) {
      var q = r.q[cas]; if (!(q > 0)) return; var c = r.ch.map(function (x) { return pos[x]; });
      entree[c[0]] += q; sortie[c[c.length - 1]] += q;
      for (var k = 0; k + 1 < c.length; k++) tour[c[k]][c[k + 1]] = (tour[c[k]][c[k + 1]] || 0) + q;
    });
    var q0 = A.map(function (a, k) { var s = sortie[k]; for (var x in tour[k]) s += tour[k][x]; return s; });
    /* angle de tourne, pour les tourne-à-gauche qui cèdent le passage */
    function cap(a, fin) { var u = Z.xy[a.uo], v = Z.xy[a.vo]; return Math.atan2(v[1] - u[1], v[0] - u[0]); }
    function gauche(a, b) { var d = cap(b) - cap(a); while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d > 0.6 && d < 2.9; }
    function droite(a, b) { var d = cap(b) - cap(a); while (d > Math.PI) d -= 2 * Math.PI; while (d < -Math.PI) d += 2 * Math.PI; return d < -0.6 && d > -2.9; }
    /* feux : pour chaque rue, instants de vert dans le cycle */
    var feu = new Array(M).fill(null), oppose = new Array(M).fill(null);
    for (var n in opt.feux) { var f = opt.feux[n], t0 = f.decalage || 0; f.phases.forEach(function (p) {
      p.approches.forEach(function (x) { if (!(x in pos)) return; feu[pos[x]] = { C: f.cycle, a: t0 + 1 + (opt.degagement ? p.degagement || 0 : 0), b: t0 + 1 + p.vert }; oppose[pos[x]] = p.approches.filter(function (y) { return y !== x && y in pos; }).map(function (y) { return pos[y]; }); });
      t0 += p.vert + Z.perte; }); }
    /* groupes de voies : une file unique par rue, sauf rue à 2 voies où le tourne-à-gauche a la sienne */
    var G = [], gr = A.map(function () { return []; });
    A.forEach(function (a, k) {
      var ds = Object.keys(tour[k]).map(Number), lots = [ds.concat(sortie[k] > 0 ? [-1] : [])];
      if (a.voies === 2) { var l = ds.filter(function (d) { return gauche(a, A[d]); }); if (l.length) lots = [l, lots[0].filter(function (d) { return l.indexOf(d) < 0; })]; }
      lots.forEach(function (lot) {
        var s = lot.reduce(function (z, d) { return z + (d < 0 ? sortie[k] : tour[k][d]); }, 0); if (!(s > 0)) return;
        var h = { k: k, part: s / q0[k], d: lot, f: lot.map(function (d) { return (d < 0 ? sortie[k] : tour[k][d]) / s; }), n: 0, v: lots.length > 1 ? 1 : a.voies };
        h.pg = 0; h.pd = 0; lot.forEach(function (d, z) { if (d >= 0) { if (gauche(a, A[d])) h.pg += h.f[z]; else if (droite(a, A[d])) h.pd += h.f[z]; } });
        gr[k].push(G.length); G.push(h);
      });
    });
    var parNoeud = {}; A.forEach(function (a, k) { (parNoeud[a.v] = parNoeud[a.v] || []).push(k); });
    var NN = Object.keys(parNoeud).map(function (x) { return parNoeud[x]; });
    var s1 = opt.sat / 3600, kj = 1 / opt.mpv, vl = A.map(function (a) { return a.kmh / 3.6; });
    var L = A.map(function (a) { return Math.max(a.long, 2 * opt.mpv); });
    var tl = A.map(function (a, k) { return Math.max(1, Math.round(L[k] / vl[k])); });
    var tw = A.map(function (a, k) { return Math.max(1, Math.round(L[k] / opt.onde)); });   /* temps pour que la place libérée en tête de file remonte la rue */
    var Ne = A.map(function () { return new Float32Array(T + 1); }), Ns = A.map(function () { return new Float32Array(T + 1); });
    var dehors = new Float64Array(M), Dh = A.map(function () { return new Float32Array(T + 1); }), ema = new Float64Array(M);
    var S = new Float64Array(G.length), R = new Float64Array(M), dem = new Float64Array(M), qg = new Float64Array(G.length), inM = new Float64Array(M);
    var Nf = A.map(function () { return new Float32Array(T + 1); }), fc = new Float64Array(M);   /* voitures sorties sans tourner à gauche */
    /* durée pendant laquelle une voiture d'en face gêne celle qui tourne à gauche ; plus longue dans un grand carrefour */
    var gene = A.map(function (a, k) { var f = feu[k] && opt.feux[a.v]; return Math.round((f && f.gene) || opt.creneau); });
    /* voitures qui peuvent attendre au milieu du carrefour sans bloquer celles de derrière */
    var place = A.map(function (a, k) { var f = feu[k] && opt.feux[a.v]; return (f && f.place && f.place[a.i]) || 0; });
    /* arrivées une par une, au hasard autour du débit moyen (loi de Poisson) si une graine est donnée */
    var x32 = (opt.graine * 7919 + 17) >>> 0; function alea() { x32 ^= x32 << 13; x32 >>>= 0; x32 ^= x32 >>> 17; x32 ^= x32 << 5; x32 >>>= 0; return x32 / 4294967296; }
    for (t = 0; t < T; t++) {
      var h = opt.debut + t / 3600, p = prof(h) * opt.facteur;
      for (i = 0; i < M; i++) { R[i] = Math.max(0, Math.min(A[i].voies * s1, (t >= tw[i] ? Ns[i][t - tw[i]] : 0) + kj * L[i] * A[i].voies - Ne[i][t])); inM[i] = 0; }
      for (i = 0; i < G.length; i++) {
        var o = G[i], k = o.k, s = s1 * o.v;
        if (feu[k]) { var c = (t - feu[k].a + feu[k].C * 9) % feu[k].C; if (c >= feu[k].b - feu[k].a) { s = 0; o.bloc = 0; }
          else if (o.pg > 0) {   /* tourne-à-gauche : la voiture avance dans le carrefour, y attend que le flux d'en face s'arrête, et bloque celles de derrière */
            s /= 1 + 0.05 * o.pg;
            if (oppose[k].length) { var nf = 0, tc = gene[k]; oppose[k].forEach(function (y) { nf += Nf[y][t] - Nf[y][Math.max(0, t - tc)]; });
              if (opt.graine) { if (o.bloc) { if (nf < 0.3) o.bloc = 0; else if (o.bloc > place[k]) s = 0; } }
              else { var qo = nf * 3600 / tc, cL = qo > 1 ? qo * Math.exp(-qo * tc / 3600) / (1 - Math.exp(-qo * 2.5 / 3600)) : 1440; s = 1 / (1 / s + o.pg * 3600 * (1 / Math.max(60, cL) - 1 / 1440)); } } } }
        else if (o.pg > 0) s /= 1 + 0.05 * o.pg;
        s /= 1 + 0.18 * o.pd;                      /* HCM : tourne-à-droite, 15 % de débit en moins */
        o.s = s; S[i] = Math.max(0, Math.min(s, (t >= tl[k] ? Ne[k][t - tl[k]] : 0) * o.part - o.n));
      }
      for (var ni = 0; ni < NN.length; ni++) {
        var I = NN[ni], a, b, z;
        if (!feu[I[0]]) for (a = 0; a < I.length; a++) {     /* sans feu : la petite rue s'insère dans les trous (formule des créneaux du HCM) */
          var qc = 0; for (b = 0; b < I.length; b++) if (A[I[b]].rang > A[I[a]].rang) qc += ema[I[b]];
          if (qc > 0) { var ci = qc * Math.exp(-qc * 6.5 / 3600) / (1 - Math.exp(-qc * 3.5 / 3600)) / 3600; gr[I[a]].forEach(function (x) { S[x] = Math.min(S[x], ci); }); }
        }
        var gs = []; for (a = 0; a < I.length; a++) for (b = 0; b < gr[I[a]].length; b++) { var x0 = gr[I[a]][b]; qg[x0] = S[x0]; if (S[x0] > 0) gs.push(x0); }
        for (var it = 0; it < 3; it++) {
          for (a = 0; a < gs.length; a++) for (z = 0; z < G[gs[a]].d.length; z++) { var d = G[gs[a]].d[z]; if (d >= 0) dem[d] = 0; }
          for (a = 0; a < gs.length; a++) for (z = 0; z < G[gs[a]].d.length; z++) { d = G[gs[a]].d[z]; if (d >= 0) dem[d] += qg[gs[a]] * G[gs[a]].f[z]; }
          var ok = true;
          for (a = 0; a < gs.length; a++) { var m = 1; for (z = 0; z < G[gs[a]].d.length; z++) { d = G[gs[a]].d[z]; if (d >= 0 && dem[d] > R[d] + 1e-12) m = Math.min(m, R[d] / dem[d]); } if (m < 1) { qg[gs[a]] *= m; ok = false; } }
          if (ok) break;
        }
        for (a = 0; a < gs.length; a++) { var o2 = G[gs[a]], q = qg[gs[a]]; if (opt.graine && o2.pg > 0 && Math.floor(o2.n + q) > Math.floor(o2.n)) o2.bloc = (o2.bloc || 0) + (alea() < o2.pg ? 1 : 0); o2.n += q; fc[o2.k] += q * (1 - o2.pg); Ns[o2.k][t + 1] += q; for (z = 0; z < o2.d.length; z++) if (o2.d[z] >= 0) inM[o2.d[z]] += q * o2.f[z]; }
      }
      for (i = 0; i < M; i++) {
        var libre = Math.max(0, R[i] - inM[i]), lam = entree[i] * p / 3600, att = dehors[i] + (opt.graine ? (alea() < lam ? 1 : 0) : lam), e = Math.min(att, libre); dehors[i] = att - e;
        Ne[i][t + 1] = Ne[i][t] + inM[i] + e; Nf[i][t + 1] = Nf[i][t] + fc[i]; fc[i] = 0; ema[i] += (Ns[i][t + 1] * 3600 - ema[i]) / 90; Ns[i][t + 1] += Ns[i][t]; Dh[i][t + 1] = dehors[i];
      }
    }
    /* résultats par tranche */
    var nt = Math.round(T / opt.tranche), res = { debut: opt.debut, tranche: opt.tranche, rues: {} };
    A.forEach(function (a, k) {
      var r = { file: [], filemax: [], sorties: [], duree: [], rouges: [], dehors: [], occ: [] }, tx = 0;
      for (var b = 0; b < nt; b++) {
        var s = 0, mx = 0, oc = 0; for (t = b * opt.tranche; t < (b + 1) * opt.tranche; t++) { var f = Math.max(0, (t >= tl[k] ? Ne[k][t - tl[k]] : 0) - Ns[k][t]) * opt.mpv / a.voies; f = Math.min(f, L[k]); s += f; if (f > mx) mx = f; oc += Ne[k][t] - Ns[k][t]; }
        r.file.push(+(s / opt.tranche).toFixed(1)); r.filemax.push(+mx.toFixed(1)); r.occ.push(+(oc / opt.tranche).toFixed(2));
        var t1 = b * opt.tranche, t2 = t1 + opt.tranche; r.sorties.push(+((Ns[k][t2] - Ns[k][t1]) * 3600 / opt.tranche).toFixed(1)); r.dehors.push(+Dh[k][t2].toFixed(1));
        /* durée moyenne des voitures ENTRÉES dans la tranche, lue sur les courbes cumulées */
        var sd = 0, sr = 0, w = 0; for (t = t1; t < t2; t += 5) { var x = Ne[k][t]; if (Ne[k][Math.min(T, t + 5)] - x < 1e-6) continue; if (tx < t + tl[k]) tx = t + tl[k]; while (tx < T && Ns[k][tx] < x - 1e-4) tx++; if (tx >= T) { break; } var dw = Ne[k][Math.min(T, t + 5)] - x; sd += dw * (tx - t); w += dw;
          if (feu[k]) { var C = feu[k].C, r0 = feu[k].b; sr += dw * (Math.floor((tx - r0 + C * 9) / C) - Math.floor((t + tl[k] - r0 + C * 9) / C) + (((t + tl[k] - feu[k].a + C * 9) % C) >= feu[k].b - feu[k].a ? 1 : 0)); } }
        r.duree.push(w ? +(sd / w).toFixed(1) : null); r.rouges.push(w ? +(sr / w).toFixed(2) : null);
      }
      res.rues[a.i] = r;
    });
    return res;
  }
  /* moyenne de n passages avec des arrivées au hasard */
  function moyenne(Z, cas, opt, n) {
    var R = [], out; for (var g = 1; g <= n; g++) R.push(simuler(Z, cas, Object.assign({}, opt, { graine: g }))); out = R[0];
    Object.keys(out.rues).forEach(function (i) { ['file', 'filemax', 'sorties', 'dehors', 'occ', 'duree', 'rouges'].forEach(function (c) {
      out.rues[i][c] = out.rues[i][c].map(function (_, b) { var v = R.map(function (r) { return r.rues[i][c][b]; }).filter(function (x) { return x !== null; }); return v.length ? +(v.reduce(function (a, y) { return a + y; }, 0) / v.length).toFixed(2) : null; }); }); });
    out.passages = R.map(function (r) { return r.rues; }); return out;
  }
  /* forme horaire : creux -> pointe de 17 h 15 à 18 h 15 -> creux. Le niveau du creux vient de l'étude Systra, les horaires sont supposés. */
  function profil(creux, pic) { pic = pic || [16.5, 17.25, 18.25, 19.25]; return function (h) { return h <= pic[0] || h >= pic[3] ? creux : h < pic[1] ? creux + (1 - creux) * (h - pic[0]) / (pic[1] - pic[0]) : h <= pic[2] ? 1 : 1 - (1 - creux) * (h - pic[2]) / (pic[3] - pic[2]); }; }
  g.MoteurDynamique = { simuler: simuler, moyenne: moyenne, profil: profil };
  if (typeof module !== 'undefined') module.exports = g.MoteurDynamique;
})(typeof window !== 'undefined' ? window : globalThis);
