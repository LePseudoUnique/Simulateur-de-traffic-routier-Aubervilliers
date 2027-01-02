/* Note de fiabilité de chaque point de comptage (v79). Compare le trafic du modèle au trafic compté avec le GEH.
   node fiabilite.js donnees_page.json moteur.js dossier_calcul dossier_tirages sortie.csv     (complète donnees_page.json : champ « notes »)
   Entrées à modifier à la main : calcul/points_de_comptage.csv (une ligne par point et par sens) et calcul/reglages_note.csv.
   Modèle : traversée de l'avenue de la République rouverte, comme au moment des comptages ; heure de pointe ; moyenne de 5 tirages.
   GEH = racine de 2 (M - C)² / (M + C), M et C en voitures par heure. */
const fs = require('fs'), { Worker, isMainThread, parentPort, workerData: t } = require('worker_threads'), ET = require('./etats.js');
const [, , DON, MOT, CAL, TIR, OUT] = process.argv, NT = 5;
/* CSV à point-virgule, avec guillemets */
const csv = p => {
  const L = [[]]; let c = '', q = false;
  const s = fs.readFileSync(p, 'utf8').replace(/^\uFEFF/, '').replace(/\r/g, '');
  for (let i = 0; i < s.length; i++) {
    const x = s[i];
    if (q) { if (x === '"') { if (s[i + 1] === '"') { c += x; i++; } else q = false; } else c += x; }
    else if (x === '"') q = true;
    else if (x === ';') { L.at(-1).push(c); c = ''; }
    else if (x === '\n') { L.at(-1).push(c); c = ''; L.push([]); }
    else c += x;
  }
  if (c || L.at(-1).length) L.at(-1).push(c);
  const [h, ...r] = L.filter(l => l.length > 1);
  return r.map(l => { if (l.length !== h.length) throw Error(p + ' : ' + l.length + ' colonnes au lieu de ' + h.length + ' : ' + l.join(';')); return Object.fromEntries(h.map((k, i) => [k, l[i].trim()])); });
};
const nb = x => (x === '' || x == null ? null : +String(x).replace(',', '.').replace(/\s/g, ''));
const geh = (m, c) => (m + c ? Math.sqrt((2 * (m - c) ** 2) / (m + c)) : 0);
if (!isMainThread) {
  const d = JSON.parse(fs.readFileSync(DON)), S = d.sim;
  if (t) { const o = JSON.parse(fs.readFileSync(TIR + '/od_' + t + '.json')); S.od = o.od; S.params.transit_equiv_units = +(+o.units).toFixed(4); }
  const M = new Function(fs.readFileSync(MOT, 'utf8') + ';return createTrafficEngine')()(ET.sim(S, S.situations.rouverte, null), d.cat.length);
  const z = M.simulate(1, 'peak', [], false, false, false, S.params.wardrop_mode, 'central').refS0;
  parentPort.postMessage(Array.from(z.usageEdges, x => x * z.scaleMult));
} else (async () => {
  const F = await Promise.all(Array.from({ length: NT }, (_, k) => new Promise((ok, ko) => new Worker(__filename, { argv: process.argv.slice(2), workerData: k }).on('message', ok).on('error', ko))));
  const d = JSON.parse(fs.readFileSync(DON)), E = d.sim.edges, N = d.sim.nodes, X = (la, lo) => [(lo - 2.385) * 73100, (la - 48.91) * 111195];
  const R = Object.fromEntries(csv(CAL + '/reglages_note.csv').map(r => [r.reglage, nb(r.valeur)]));
  for (const k of ['part_pointe', 'part_pointe_basse', 'seuil_bonne', 'seuil_mauvaise', 'part_attendue']) if (!(R[k] > 0)) throw Error('reglages_note.csv : ' + k);
  const P = csv(CAL + '/points_de_comptage.csv').filter(p => p.actif !== '0'), H = csv(CAL + '/ajustement_comptages_57.csv');
  /* le tronçon de la rue, dans le bon sens : moins de 40 m et moins de 50 degrés d'écart. Un nom différent ou un tronçon sans trafic passe après. */
  const brin = p => {
    const [x, y] = X(nb(p.lat), nb(p.lon)); let b = null;
    E.forEach((e, i) => {
      if (e[13] < 0) return;
      const [ax, ay] = X(...N[e[0]]), [bx, by] = X(...N[e[1]]), dx = bx - ax, dy = by - ay, l = dx * dx + dy * dy || 1, u = Math.max(0, Math.min(1, ((x - ax) * dx + (y - ay) * dy) / l)), D = Math.hypot(ax + u * dx - x, ay + u * dy - y);
      const a = Math.abs((((Math.atan2(dx, dy) * 180) / Math.PI - nb(p.cap) + 540) % 360 + 360) % 360 - 180);
      if (D >= 40 || a >= 50) return;
      const c = D + a / 4 + (d.cat[e[13]].nom === p.rue ? 0 : 6) + (F.some(f => f[i] > 0) ? 0 : 15);
      if (!b || c < b[0]) b = [c, i];
    });
    return b && b[1];
  };
  const niv = g => (g < R.seuil_bonne ? 0 : g < R.seuil_mauvaise ? 1 : 2), r1 = x => Math.round(x * 10) / 10, sans = [], L = [];
  for (const p of P) {
    if (!['compte', 'etude'].includes(p.nature)) throw Error('points_de_comptage.csv : nature « ' + p.nature + ' », point ' + p.id);
    const j = nb(p.par_jour), ma = nb(p.matin), so = nb(p.soir), direct = ma != null && so != null;
    const obs = direct ? (ma + so) / 2 : j * R.part_pointe; if (!(obs > 0)) throw Error('points_de_comptage.csv : trafic manquant, point ' + p.id);
    const i = brin(p); if (i == null) { sans.push(p.id + ' ' + p.rue); continue; }
    const q = F.map(f => f[i]), m = q.reduce((a, b) => a + b) / NT, g = geh(m, obs), h = p.controle && H.find(a => a.nom === p.controle);
    if (p.controle && !(h && nb(h.predit_axe_cache))) throw Error('contrôle introuvable : ' + p.controle);
    const pc = h ? nb(h.predit_axe_cache) * R.part_pointe : null;   /* prévision du modèle quand la route est cachée : enregistrée par jour, ramenée à l'heure du modèle */
    const o = { id: p.id, e: i, rue: p.rue, vers: p.vers, c: [nb(p.lat), nb(p.lon)], cat: E[i][13], nat: p.nature, reg: +p.reglage, an: p.annee, src: p.source, dir: direct ? 1 : 0, j, obs: Math.round(obs), mod: Math.round(m), min: Math.round(Math.min(...q)), max: Math.round(Math.max(...q)), geh: r1(g), niv: niv(g) };
    if (!direct) { o.gbas = r1(geh(m, j * R.part_pointe_basse)); o.nivbas = niv(geh(m, j * R.part_pointe_basse)); }
    if (p.nature === 'etude') o.sur = niv(geh(m, obs * 0.8)) === o.niv && niv(geh(m, obs * 1.2)) === o.niv ? 1 : 0;   /* la note tient-elle si la lecture de la carte est fausse de 20 % ? */
    if (pc != null) Object.assign(o, { cache: Math.round(pc), gc: r1(geh(pc, obs)), nivc: niv(geh(pc, obs)) });
    L.push(o);
  }
  if (sans.length) console.log('ATTENTION, points sans rue correspondante, non notés : ' + sans.join(', '));
  if (!L.length) throw Error('aucun point noté');
  d.notes = { ...R, tirages: NT, sans, points: L };
  fs.writeFileSync(DON, JSON.stringify(d));
  const MOTS = ['bonne', 'passable', 'mauvaise'], v = x => (x == null ? '' : String(x).replace('.', ',')), qt = x => (/[;"]/.test(x) ? '"' + String(x).replace(/"/g, '""') + '"' : x);
  const T = [['id', 'rue', 'vers', 'nature', 'utilise_pour_le_reglage', 'annee', 'compte_ou_etude_par_jour', 'conversion', 'compte_ou_etude_par_heure', 'modele_par_heure', 'modele_min_5_tirages', 'modele_max_5_tirages', 'ecart_pct', 'geh', 'note', 'note_tient_si_lecture_fausse_de_20_pct', 'geh_si_part_pointe_basse', 'modele_route_cachee_par_heure', 'geh_route_cachee', 'note_route_cachee', 'source'],
    ...L.map(o => [o.id, o.rue, o.vers, o.nat === 'compte' ? 'comptage réel' : 'étude Systra', o.reg ? 'oui' : 'non', o.an, v(o.j), o.dir ? 'aucune, moyenne matin et soir' : 'jour x ' + v(R.part_pointe), o.obs, o.mod, o.min, o.max, Math.round(100 * (o.mod / o.obs - 1)), v(o.geh), MOTS[o.niv], o.sur == null ? '' : o.sur ? 'oui' : 'non', v(o.gbas), v(o.cache), v(o.gc), o.nivc == null ? '' : MOTS[o.nivc], qt(o.src)])];
  fs.writeFileSync(OUT, '\uFEFF' + T.map(l => l.join(';')).join('\n') + '\n');
  const bil = (t, l, k = 'niv') => console.log(t.padEnd(44), l.length, 'points :', [0, 1, 2].map(n => l.filter(o => o[k] === n).length + ' ' + MOTS[n]).join(', '));
  const re = L.filter(o => o.nat === 'compte'), et = L.filter(o => o.nat === 'etude');
  bil('comptages réels', re); bil('  si la part de pointe était la plus basse', re.filter(o => o.nivbas != null), 'nivbas'); bil('étude, utilisés pour le réglage', et.filter(o => o.reg)); bil('étude, non utilisés', et.filter(o => !o.reg));
  bil('route cachée, comptages réels', re.filter(o => o.nivc != null), 'nivc'); bil('route cachée, étude', et.filter(o => o.nivc != null), 'nivc');
  console.log('étude : note inchangée si la lecture est fausse de 20 % :', et.filter(o => o.sur).length, 'sur', et.length);
})();
