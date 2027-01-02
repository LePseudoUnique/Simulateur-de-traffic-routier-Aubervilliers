/* Vérification avec la carte 2024 du Département (trafic moyen journalier annuel, deux sens réunis). Ne sert PAS au réglage.
   node verification.js donnees_page.json moteur.js dossier_calcul dossier_tirages sortie.csv     (complète donnees_page.json : champ « verif »)
   Entrées à modifier à la main : calcul/verification_departement.csv (une ligne par sens ; les lignes d'un même id sont additionnées).
   Modèle : traversée de la République rouverte, heure de pointe, moyenne de 5 tirages ; comme les notes de fiabilité. */
const fs = require('fs'), { Worker, isMainThread, parentPort, workerData: t } = require('worker_threads'), ET = require('./etats.js');
const [, , DON, MOT, CAL, TIR, OUT] = process.argv, NT = 5;
const csv = p => { const [h, ...r] = fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, '').replace(/\r/g, '').split('\n').filter(Boolean).map(l => l.split(';'));
  return r.map(l => { if (l.length !== h.length) throw Error(p + ' : colonnes : ' + l.join(';')); return Object.fromEntries(h.map((k, i) => [k, l[i].trim()])); }); };
if (!isMainThread) {
  const d = JSON.parse(fs.readFileSync(DON)), S = d.sim;
  if (t) { const o = JSON.parse(fs.readFileSync(TIR + '/od_' + t + '.json')); S.od = o.od; S.params.transit_equiv_units = +(+o.units).toFixed(4); }
  const M = new Function(fs.readFileSync(MOT, 'utf8') + ';return createTrafficEngine')()(ET.sim(S, S.situations.rouverte, null), d.cat.length);
  const z = M.simulate(1, 'peak', [], false, false, false, S.params.wardrop_mode, 'central').refS0;
  parentPort.postMessage(Array.from(z.usageEdges, x => x * z.scaleMult));
} else (async () => {
  const F = await Promise.all(Array.from({ length: NT }, (_, k) => new Promise((ok, ko) => new Worker(__filename, { argv: process.argv.slice(2), workerData: k }).on('message', ok).on('error', ko))));
  const d = JSON.parse(fs.readFileSync(DON)), E = d.sim.edges, N = d.sim.nodes, X = (la, lo) => [(lo - 2.385) * 73100, (la - 48.91) * 111195];
  const part = +((/^part_pointe;([^;]+)/m.exec(fs.readFileSync(CAL + '/reglages_note.csv', 'utf8')) || [])[1] || '').replace(',', '.');
  if (!(part > 0)) throw Error('reglages_note.csv : part_pointe');
  /* même choix de tronçon que fiabilite.js, mais le nom de la rue doit correspondre */
  const brin = p => { const [x, y] = X(+p.lat, +p.lon); let b = null;
    E.forEach((e, i) => { if (e[13] < 0 || d.cat[e[13]].nom !== p.rue) return;
      const [ax, ay] = X(...N[e[0]]), [bx, by] = X(...N[e[1]]), dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy || 1, u = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l)), D = Math.hypot(ax + u * dx - x, ay + u * dy - y);
      const a = Math.abs((((Math.atan2(dx, dy) * 180) / Math.PI - +p.cap + 540) % 360 + 360) % 360 - 180);
      if (D >= 80 || a >= 50) return; const c = D + a / 4 + (F.some(f => f[i] > 0) ? 0 : 15); if (!b || c < b[0]) b = [c, i, D]; });
    return b; };
  const G = new Map();
  for (const p of csv(CAL + '/verification_departement.csv').filter(p => p.actif !== '0')) { if (!G.has(p.id)) G.set(p.id, []); G.get(p.id).push(p); }
  const L = [...G].map(([id, ps]) => { const vus = new Map(), sans = [];
    for (const p of ps) { const b = brin(p); if (b) vus.set(b[1], Math.round(b[2])); else sans.push(p.rue + ' cap ' + p.cap); }
    const p = ps[0], q = F.map(f => [...vus.keys()].reduce((a, i) => a + f[i], 0)), mod = Math.round(q.reduce((a, b) => a + b) / NT), obs = Math.round(+p.par_jour * part);
    console.log(id, p.lieu.slice(0, 60).padEnd(60), 'carte/h', obs, 'modèle/h', mod, 'sens trouvés', vus.size, 'dist m', [...vus.values()].join(','), sans.length ? 'sans : ' + sans.join(' | ') : '');
    return { id, lieu: p.lieu, j: +p.par_jour, pl: p.poids_lourds === '' ? null : +p.poids_lourds, an: +p.annee, rem: p.remarque, obs, mod, sens: vus.size, e: [...vus.keys()] }; });
  d.verif = { tirages: NT, part_pointe: part, points: L };
  fs.writeFileSync(DON, JSON.stringify(d));
  const T = [['id', 'lieu', 'carte_veh_par_jour', 'poids_lourds', 'annee', 'carte_par_heure', 'modele_par_heure', 'ecart_pct', 'sens_du_modele', 'remarque'], ...L.map(o => [o.id, o.lieu, o.j, o.pl ?? '', o.an, o.obs, o.mod, Math.round(100 * (o.mod / o.obs - 1)), o.sens, o.rem])];
  fs.writeFileSync(OUT, '\uFEFF' + T.map(l => l.join(';')).join('\n') + '\n');
})();
