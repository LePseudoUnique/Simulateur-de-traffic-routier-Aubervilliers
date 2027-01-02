/* Résume les essais d'influence des sources (v94) pour la page et pour influence_sources.csv. node influence_bilan.js
   Lit influence/essais.json, influence_essais.json, robustesse/un.json et calcul/influence_roles.csv ; écrit influence/bilan.json et ../influence_sources.csv.
   trafic : somme sur les rues de |trafic de l'essai - trafic publié| x longueur, divisée par le total publié. Moyenne de 5 tirages, avant de comparer.
   repete : part de cet écart qui se répète d'un tirage à l'autre (moyenne des produits scalaires entre tirages différents, divisée par le carré de la moyenne). 1 = toujours les mêmes rues,
     0 = rien que le hasard. « net » à partir de 0,5. Entre groupes de tirages publiés, sans rien changer, on trouve 0,3 au plus (hasardRepete).
   plans : écart d'effet d'un plan, en points, sur les mêmes numéros de tirage ; marge à 95 % (Student, 4 degrés de liberté : 2,776).
     « net » demande plus : 6 plans x 2 résultats sont regardés à la fois, donc coefficient 5,89 (Bonferroni) et au moins 0,1 point.
   niv : 0 pas d'effet net, 1 faible, 2 moyenne, 3 forte. Le plus haut de deux niveaux. Seuils choisis pour la page, à changer ici :
     trafic des rues, si net : moins de 5 % = 1, moins de 10 % = 2, au-delà = 3 ;
     plan le plus touché, si net : moins de 2 points = 1, moins de 10 points = 2, au-delà = 3. */
const fs = require('fs'), H = __dirname + '/', L = f => JSON.parse(fs.readFileSync(H + f)), CAS = ['1', '4', '5', '2', '3', 'r'];
const R = L('influence/essais.json').r, X = L('influence_essais.json').essais, U = L('robustesse/un.json').r, d = L('donnees_page.json'), P = d.notes.points, n = d.cat.length;
const moy = a => a.reduce((x, y) => x + y, 0) / a.length, sd = a => { const m = moy(a); return Math.sqrt(a.reduce((s, x) => s + (x - m) ** 2, 0) / (a.length - 1)); }, med = a => { a = [...a].sort((x, y) => x - y); return (a[(a.length - 1) >> 1] + a[a.length >> 1]) / 2; }, r1 = x => Math.round(x * 10) / 10, r2 = x => Math.round(x * 100) / 100;
const E = d.sim.edges, N = d.sim.nodes, len = {}; E.forEach(e => { if (e[13] >= 0 && e[11] & 8) len[e[13]] = e[4] / 1000; });
const V = Object.keys(len).map(Number).filter(i => !E.some(e => e[13] === i && e[11] & 2)); /* rues de la ville, hors A86, comme robustesse.js */
const de = (id, l = [0, 1, 2, 3, 4]) => l.map(t => { const x = R.find(r => r.id === id && r.t === t); if (!x) throw Error(`essai incomplet : ${id}, tirage ${t}`); return x; });
const seg = l => V.map(i => moy(l.map(x => x.seg[i])) * len[i]), ecart = (a, b) => (100 * a.reduce((s, x, i) => s + Math.abs(x - b[i]), 0)) / b.reduce((s, x) => s + x, 0), som = a => a.reduce((x, y) => x + y, 0);
const pub = de('publie'), S0 = seg(pub), G = [[0, 1, 2, 3, 4], [5, 6, 7, 8, 9], [10, 11, 12, 13, 14]].map(g => seg(de('publie', g)));
/* part de l'écart qui se répète d'un tirage à l'autre */
const repete = (A, B) => { const D = A.map((x, t) => V.map(i => (x.seg[i] - B[t].seg[i]) * len[i])), dot = (a, b) => a.reduce((s, x, i) => s + x * b[i], 0), M = V.map((_, i) => moy(D.map(x => x[i]))), k = []; D.forEach((x, i) => D.slice(0, i).forEach(y => k.push(dot(x, y)))); const m = dot(M, M); return m ? Math.round((100 * moy(k)) / m) / 100 : 0; };
const pubs = [0, 5, 10].map(a => de('publie', [0, 1, 2, 3, 4].map(t => a + t)));
const o = { hasardRepete: Math.max(repete(pubs[1], pubs[0]), repete(pubs[2], pubs[0]), repete(pubs[2], pubs[1])), hasard: r1(Math.max(ecart(G[1], G[0]), ecart(G[2], G[0]), ecart(G[2], G[1]))), cas: CAS };
/* écart médian aux points de comptage, sur la moyenne des 5 tirages */
const cpt = (l, f) => Math.round(med(P.map((p, i) => [p, moy(l.map(x => x.pts[i]))]).filter(([p]) => f(p)).map(([p, m]) => 100 * Math.abs(m / p.obs - 1))));
const reel = p => p.nat === 'compte', etude = p => p.nat === 'etude' && p.reg;
o.pub = { reel: cpt(pub, reel), etude: cpt(pub, etude), c: Object.fromEntries(CAS.map(c => [c, { q: r2(moy(pub.map(x => x.c[c].q))), int: r2(moy(pub.map(x => x.c[c].int))) }])) };
/* contrôle : les essais relus dans robustesse/un.json partent du même calcul */
const u = (id, t) => U.find(x => x.id === id && x.t === t).c;
for (let t = 0; t < 5; t++) for (const c of CAS) if (Math.abs(u('base', t)[c].q - pub[t].c[c].q) > 0.002) throw Error('robustesse/un.json ne correspond plus au calcul publié : relancer robustesse.sh');
o.essais = X.map(j => {
  const l = j.memeTrafic ? pub : de(j.id), s = seg(l), z = { id: j.id, ...(j.g ? { g: j.g } : {}), ...(j.memeTrafic ? { plan: 1 } : {}), src: j.src, type: j.type, nom: j.nom, detail: j.detail || '', tr: r1(ecart(s, S0)), repete: repete(l, pub), vol: r1(100 * (som(s) / som(S0) - 1)), reel: cpt(l, reel), etude: cpt(l, etude), c: {} };
  for (const c of CAS) z.c[c] = Object.fromEntries(['q', 'int'].map(q => { const a = l.map((x, t) => (j.un ? u(j.un, t) : x.c)[c][q]), k = a.map((x, t) => x - pub[t].c[c][q]), m = moy(k), e = (2.776 * sd(k)) / Math.sqrt(5); return [q, [r2(moy(a)), r2(m), r2(e), Math.abs(m) > (e * 5.89) / 2.776 && Math.abs(m) >= 0.1 ? 1 : 0]]; }));
  z.net = z.repete >= 0.5 && z.tr >= 0.1 ? 1 : 0;
  z.pl = CAS.flatMap(c => ['q', 'int'].map(m => [c, m, Math.abs(z.c[c][m][1]), z.c[c][m][3]])).filter(x => x[3]).sort((a, b) => b[2] - a[2]).map(x => x.slice(0, 2))[0] || null; /* plan le plus touché */
  const p = z.pl ? Math.abs(z.c[z.pl[0]][z.pl[1]][1]) : 0;
  z.niv = Math.max(!z.net ? 0 : z.tr < 5 ? 1 : z.tr < 10 ? 2 : 3, !p ? 0 : p < 2 ? 1 : p < 10 ? 2 : 3);
  return z;
});
const csv = fs.readFileSync(H + '../calcul/influence_roles.csv', 'utf8').replace(/^\uFEFF/, '').trim().split('\n').slice(1).map(x => { const i = x.indexOf(';'), k = x.indexOf(';', i + 1); return [x.slice(0, i), { role: x.slice(i + 1, k), texte: x.slice(k + 1).trim() }]; });
o.roles = Object.fromEntries(csv);
const reg = d.sim.sources_registry.map(x => x.id_source), avec = new Set(X.flatMap(j => j.src));
for (const id of reg) { const r = o.roles[id]; if (!r) throw Error('source sans rôle dans calcul/influence_roles.csv : ' + id); if (!['mesure', 'base', 'plans', 'option', 'repere', 'aucune'].includes(r.role)) throw Error('rôle inconnu : ' + id); if ((r.role === 'mesure') !== avec.has(id)) throw Error('rôle « mesure » et essais ne correspondent pas : ' + id); }
for (const id of [...avec, ...Object.keys(o.roles)]) if (!reg.includes(id)) throw Error('source inconnue : ' + id);
fs.writeFileSync(H + 'influence/bilan.json', JSON.stringify(o));
const v = x => String(x).replace('.', ','), q = x => '"' + String(x).replace(/"/g, '""') + '"', NOM = { 1: '12_rues', 4: '15_filtres', 5: '15_filtres_20kmh', 2: '35_filtres', 3: '35_filtres_20kmh', r: 'projet_republique' };
fs.writeFileSync(H + '../influence_sources.csv', '\uFEFF' + [['essai', 'sources', 'type', 'influence', 'trafic_deplace_pct', 'part_repetee', 'hasard_pct', 'voitures_km_pct', 'ecart_median_comptages_reels_pct', 'ecart_median_points_systra_pct', ...CAS.flatMap(c => ['transit', 'duree'].flatMap(m => [`${m}_${NOM[c]}_pct`, `${m}_${NOM[c]}_ecart_points`, `${m}_${NOM[c]}_marge_points`]))], ...o.essais.map(z => [q(z.nom), q(z.src.join(', ')), z.type, ['pas d\'effet net', 'faible', 'moyenne', 'forte'][z.niv], v(z.tr), v(z.repete), v(o.hasard), v(z.vol), z.reel, z.etude, ...CAS.flatMap(c => ['q', 'int'].flatMap(k => z.c[c][k].slice(0, 3).map(v)))])].map(x => x.join(';')).join('\n') + '\n');
console.log('hasard', o.hasard, 'publié', JSON.stringify(o.pub)); o.essais.slice().sort((a, b) => b.tr - a.tr).forEach(z => console.log(z.niv, z.nom.padEnd(66), 'trafic', String(z.tr).padStart(5), 'vol', String(z.vol).padStart(6), 'rep', z.repete, 'cpt', z.reel, z.etude, z.pl ? z.pl.join('/') + ' ' + z.c[z.pl[0]][z.pl[1]][1] : ''));
