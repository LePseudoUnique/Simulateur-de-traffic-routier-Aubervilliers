/* Premier résultat affiché, calculé une fois à la construction de la page (v77). La page s'ouvre alors sans attendre le calcul.
   Même moteur, même demande et mêmes données que la page. node depart.js donnees_page.json moteur.js   (complète le fichier de données) */
const fs = require('fs'), ET = require('./etats.js'), [, , DON, MOT] = process.argv, d = JSON.parse(fs.readFileSync(DON)), P = d.sim.params;
const v = d.variantes.liste.find(x => x.id === d.variantes.defaut);
/* mêmes champs, dans le même ordre, que demande() dans page/calcul.js. tests/ouverture.js vérifie que la page s'en sert. */
const demande = { sit: 'aujourdhui', sc: 1, eq: false, prd: 'peak', l15: false, rep: false, par: false, wm: P.wardrop_mode || 'symetrique', niv: d.sim.niveaux_velo ? d.sim.niveaux_velo.actif : null, rules: [], plan: v.brins, bans: v.interdits };
const M = new Function(fs.readFileSync(MOT, 'utf8') + ';return createTrafficEngine')()(ET.sim(d.sim, d.sim.situations[demande.sit], null), d.cat.length, { page: true });
M.poserPlan(1, demande.plan, demande.bans);
const b = M.simulate(demande.sc, demande.prd, [], false, false, false, demande.wm, demande.niv);
b.dec = M.decomposer(b.ev, b.refS0); /* v93 */
const leger = ({ catEdges, usageTransit, segPerte, ...r }) => r;
const ecrire = x => ArrayBuffer.isView(x) ? { t: x instanceof Int32Array ? 'i' : 'f', d: Buffer.from(x.buffer, x.byteOffset, x.byteLength).toString('base64') } : x && typeof x === 'object' && !Array.isArray(x) ? Object.fromEntries(Object.entries(x).map(([k, y]) => [k, ecrire(y)])) : x;
d.depart = { demande, b: ecrire({ ...b, ev: leger(b.ev), refS0: leger(b.refS0), elapsedMs: 0 }) };
fs.writeFileSync(DON, JSON.stringify(d));
console.log('premier résultat : trajet en ville', b.ev.times[3].toFixed(1), 's, transit de quartier', b.ev.vkmTrQuartiers.toFixed(1), 'km');
