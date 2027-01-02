/* Prépare D.bruit et compare le calcul à la carte officielle. usage : node controle.js donnees_page.json [fiches]     Lancé deux fois par construire.sh : « fiches » avant v94.py, puis en entier après fiabilite.js (notes des comptages).
   La comparaison prend le trafic d'avant le chantier (trafic_avant_chantier.json), car la carte officielle date de 2022. Elle ne règle rien. */
const fs = require('fs'), path = require('path'), B = require('../bruit.js'), H = __dirname + '/', F = process.argv[2], lit = f => JSON.parse(fs.readFileSync(f, 'utf8'));
const d = lit(F), P = lit(H + '../../calcul/bruit_parametres.json'), R = lit(H + 'rues.json'), T = lit(H + '../trafic_avant_chantier.json'), C = d.cat, ix = {}; C.forEach((c, i) => (ix[c.id] = i));
if (P.niveaux[0].des !== 0 || P.niveaux.some((n, i) => i && n.des <= P.niveaux[i - 1].des)) throw Error('bruit_parametres.json : les niveaux doivent partir de 0 et monter');
for (const [n, l] of [['composition', Object.values(P.composition)], ['periodes', P.periodes.map(p => p.part)]]) if (Math.abs(l.reduce((a, b) => a + b, 0) - 1) > .001) throw Error(`bruit_parametres.json : les parts de « ${n} » doivent faire 1`);
/* fiches de sources : ajoutées avant v94.py, qui vérifie que chaque fiche a son rôle dans influence_roles.csv */
const S = d.sim.sources_registry; for (let i = S.length; i--;) if (S[i].id_source.startsWith('SRC-BR')) S.splice(i, 1);
const fiche = (id, hyp, domaine, source, valeurs, usage, limite) => S.push({ id_source: id, statut: hyp ? 'HYPOTHESE_MODELE' : 'OFFICIEL_OBSERVE', statut_label: hyp ? 'Hypothèse / Modèle' : 'Officiel observé', domaine, source_exacte: source, valeurs_injectees: valeurs, usage_modele: usage, limite_et_verification: limite }), cite = l => l.map(x => `${x.texte} (${x.titre}, ${x.url}).`).join(' '), off = x => /carto.bruitparif/.test(x.titre);
fiche('SRC-BR1', 1, 'Bruit du trafic : méthode et valeurs', cite(P.sources.filter(x => !off(x))), 'Voir calcul/bruit_parametres.json. Façades, bus et adresses de chaque rue : sources/bruit/rues.json.', "Carte et page « Bruit ». N'entre pas dans le calcul du trafic.", "Estimation, pas une mesure. Trains, avions, klaxons, météo et autoroutes lointaines ne sont pas comptés. Vitesses : limites autorisées. Même mélange de véhicules dans toutes les rues, d'après un boulevard parisien.");
fiche('SRC-BR2', 0, 'Bruit du trafic : carte officielle', cite(P.sources.filter(off)), `${Object.values(R.rues).filter(x => x.o != null).length} tronçons, niveau moyen lu sur la carte devant les façades, par tranches de 5 dB.`, "Sert à comparer, dans la fiche d'une rue et la page « Bruit ». Ne règle rien.", "Carte calculée elle aussi, avec le trafic de 2019, avant le chantier de la ligne 15.");
if (process.argv[3] === 'fiches') { fs.writeFileSync(F, JSON.stringify(d)); console.log('bruit : fiches de sources'); process.exit(); }
const no = k => ix[R.ids[k]] ?? -1, rues = {}, bus = {}, perdus = R.ids.filter(x => !(x in ix)).length;
for (const k in R.rues) if (no(k) >= 0) { const x = R.rues[k]; rues[no(k)] = { ...x, g: x.g.map(([j, f]) => [no(j), f / 1e5]).filter(x => x[0] >= 0) }; }
for (const k in R.bus) if (no(k) >= 0) bus[no(k)] = R.bus[k];
if (perdus) console.log('bruit :', perdus, 'tronçons absents du réseau, relancer bruit/geometrie.py');
const v = {}; d.sim.edges.forEach(e => { if (e[13] >= 0) v[e[13]] = Math.max(v[e[13]] || 0, e[5]); });
const manque = B.manque(d.notes.points, C), src = B.source(P), pp = d.notes.part_pointe, moy = i => T.reduce((s, t) => s + (t[i] || 0), 0) / T.length / pp;
const niveaux = k => { const W = {}; for (const i in v) W[i] = src(moy(i) * (C[i].struct ? 1 : k), v[i], bus[i]); return i => B.niveau(rues[i].g, W); }, bas = niveaux(1), haut = niveaux(manque.k);
const med = l => { l = [...l].sort((a, b) => a - b); return l.length % 2 ? l[l.length >> 1] : (l[l.length / 2 - 1] + l[l.length / 2]) / 2; }, r1 = x => Math.round(10 * x) / 10;
const bilan = (f, filtre) => { const l = Object.keys(rues).filter(i => rues[i].f && rues[i].o != null && filtre(C[i])).map(i => f(i) + B.retour(P) - rues[i].o); return { n: l.length, med: r1(med(l)), p5: Math.round(100 * l.filter(x => Math.abs(x) <= 5).length / l.length) }; };
const part = (f, s) => { let a = 0, t = 0; for (const i in rues) { t += rues[i].a; if (f(i) >= s) a += rues[i].a; } return Math.round(1000 * a / t) / 10; };
const controle = { tout: [bilan(bas, () => 1), bilan(haut, () => 1)], axes: [bilan(bas, c => c.struct), bilan(haut, c => c.struct)], petites: [bilan(bas, c => !c.struct), bilan(haut, c => !c.struct)], part: { conseil: [part(bas, P.seuil_conseil), part(haut, P.seuil_conseil)], limite: [part(bas, P.seuil_limite), part(haut, P.seuil_limite)] } };
d.bruit = { P, rues, bus, jour_bus: R.jour_bus, controle };
fs.writeFileSync(F, JSON.stringify(d)); console.log('bruit :', JSON.stringify(controle), 'manque', manque);
