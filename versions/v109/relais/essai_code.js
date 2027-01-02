/* node essai_code.js : fait tourner Code.gs avec de faux services Google. Aucun appel réel, sauf avec REEL=1 et CLE_IDFM dans l'environnement (un seul passage). */
const fs = require('fs'), vm = require('vm'), { execFileSync } = require('child_process');
let ko = 0; const ok = (t, v, d = '') => { if (!v) ko++; console.log(v ? 'ok ' : 'KO ', t, d); };
const src = fs.readFileSync(__dirname + '/Code.gs', 'utf8');
function monde({ cle = 'x', code = () => 200, corps = '{}', tetes = () => ({}) } = {}) {
  let T = Date.UTC(2026, 11, 29, 5, 0), props = cle ? { CLE_IDFM: cle } : {}, cache = {}, onglets = {}, decl = [], appels = [];
  class D extends Date { constructor(...a) { super(...(a.length ? a : [T])); } static now() { return T; } }
  const G = { console: { log() {} }, Date: D, JSON, Math, Object, String, Map, Array, encodeURIComponent, isNaN,
    Utilities: { formatDate: (d, z, f) => { const o = Object.fromEntries(new Intl.DateTimeFormat('en-CA', { timeZone: z, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', weekday: 'short' }).formatToParts(d).map(p => [p.type, p.value])), v = { H: String(+o.hour), m: String(+o.minute), 'HH:mm': o.hour + ':' + o.minute, 'yyyy-MM': o.year + '-' + o.month, 'yyyy-MM-dd': o.year + '-' + o.month + '-' + o.day, u: String(['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].indexOf(o.weekday.slice(0, 3)) + 1) }[f]; if (!v) throw Error('format ' + f); return v; } },
    LockService: { getScriptLock: () => ({ tryLock: () => true, releaseLock() {} }) },
    PropertiesService: { getScriptProperties: () => ({ getProperties: () => ({ ...props }), getProperty: k => props[k] ?? null, setProperties: o => { for (const [k, v] of Object.entries(o)) { if (Buffer.byteLength(v) > 9216) throw Error('propriété trop longue ' + k); props[k] = v; } } }) },
    CacheService: { getScriptCache: () => ({ get: k => (cache[k] && cache[k][1] > T ? cache[k][0] : null), put: (k, v, s) => (cache[k] = [v, T + s * 1000]), remove: k => delete cache[k] }) },
    ScriptApp: { getProjectTriggers: () => [...decl], deleteTrigger: t => decl.splice(decl.indexOf(t), 1), newTrigger: f => ({ timeBased: () => ({ everyMinutes: n => ({ create: () => decl.push({ n, getHandlerFunction: () => f }) }) }) }) },
    SpreadsheetApp: { getActiveSpreadsheet: () => ({ getSheetByName: n => onglets[n] || null, insertSheet: n => (onglets[n] = { l: [], appendRow(r) { this.l.push(r); }, getLastRow() { return this.l.length; }, getRange(r, c, n, w) { return { setValues: v => { if (v.length !== n || v.some(x => x.length !== w)) throw Error('taille'); this.l.push(...v); } }; } }) }) },
    ContentService: { MimeType: { JSON: 'json' }, createTextOutput: s => ({ s, setMimeType() { return this; } }) },
    UrlFetchApp: { fetchAll: q => q.map(r => { appels.push([T, r]); let c = code(r, appels.length), b = typeof corps === 'function' ? corps(r) : corps; return { getResponseCode: () => c, getContentText: () => b, getHeaders: () => tetes(appels.length) }; }) } };
  vm.createContext(G); vm.runInContext(src, G);
  return { G, props, onglets, decl, appels, avance: m => (T += m * 60000), regle: t => (T = t), lire: () => JSON.parse(G.doGet().s) };
}
if (process.env.REEL) {
  const m = monde({ cle: process.env.CLE_IDFM, corps: r => execFileSync('curl', ['-s', '-m', '20', '-H', 'apikey: ' + r.headers.apikey, r.url], { maxBuffer: 1e8 }).toString() });
  m.regle(Date.now()); m.G.lire_(true); m.props.creneau = ''; m.G.lire_(true); console.log('     tableur : ' + Math.round(m.onglets[Object.keys(m.onglets)[0]].l.slice(1).reduce((a, x) => a + x[3].length, 0) / 22) + ' caractères par ligne ; ' + m.onglets[Object.keys(m.onglets)[0]].l[4][3].slice(0, 60)); const o = m.lire();
  ok('données réelles', Object.values(o.lignes).length === 11 && Object.values(o.lignes).every(l => Object.keys(l.p).length > 3), JSON.stringify(Object.fromEntries(Object.entries(o.lignes).map(([k, l]) => [k, [l.pass, Object.keys(l.p).length]]))));
  fs.writeFileSync('/tmp/gas_reel.json', JSON.stringify(o));
  ok('aucune clé dans la réponse', !JSON.stringify(o).includes(process.env.CLE_IDFM));
} else {
  let m = monde();
  m.G.installer(); m.G.installer();
  ok('un seul déclencheur, 5 min', m.decl.length === 1 && m.decl[0].n === 5);
  const jour = (d, o, pas = 5) => { m = monde(o); m.regle(Date.parse(d + 'T00:00:00+01:00') + 90000); for (let k = 0; k < 1440 / pas; k++) { m.G.collecter(); m.lire(); m.avance(pas); } return m.appels.length; };
  for (const d of ['2027-01-05', '2027-01-10', '2027-07-14']) ok(d + ' : 1 936 demandes, 968 par service', jour(d) === 1936 && ['requete-ligne', 'estimated-timetable'].every(s => m.appels.filter(a => a[1].url.includes('/' + s + '?')).length === 968), m.appels.length);
  ok('déclencheur emballé, chaque minute : toujours 1 936', jour('2027-01-05', {}, 1) === 1936);
  ok('tableur : une ligne par bus et par lecture', m.onglets['départs 2027-01'].l.length === 1937);
  m = monde(); m.regle(Date.UTC(2027, 0, 5, 9)); for (let k = 0; k < 400; k++) { m.G.lire_(true); m.props.creneau = ''; } ok('forcé en boucle : arrêt avant 980 par service', m.appels.length === 1958, m.appels.length);
  m.regle(Date.UTC(2027, 0, 6, 9)); m.G.collecter(); ok('reprise le lendemain', m.appels.length === 1969);
  const c = jour('2027-01-05', { tetes: n => ({ 'X-RateLimit-Remaining-Day': String(500 - n) }) }); ok('clé utilisée ailleurs : arrêt quand IDFM dit qu’il en reste peu', c >= 480 && c < 511, c);
  const r = jour('2027-01-05', { code: () => 429 }); ok('refus d’IDFM : de plus en plus espacé', r <= 180, r);
  jour('2027-01-05', { corps: '<html>' }); ok('réponse illisible : rien de gardé', !Object.keys(m.lire().lignes).length);
  /* v97 : les départs annoncés à chaque arrêt vont jusqu'à la page, sans dépasser la taille d'une propriété Google (9 Ko, vérifiée par setProperties) */
  { const A = JSON.parse(fs.readFileSync(__dirname + '/arrets.json')); jour('2027-01-05', { corps: r => { const n = Object.keys(A).find(k => r.url.includes(JSON.parse(fs.readFileSync(__dirname + '/lignes.json'))[k])); return JSON.stringify({ Siri: { ServiceDelivery: { EstimatedTimetableDelivery: [{ EstimatedJourneyVersionFrame: [{ EstimatedVehicleJourney: A[n].map(a => ({ EstimatedCalls: { EstimatedCall: Array.from({ length: 15 }, (_, i) => ({ StopPointRef: { value: 'STIF:StopPoint:Q:' + a + ':' }, ExpectedDepartureTime: new Date(m.G.Date.now() + i * 230000).toISOString() })) } })) }] }] } } }); } }, 60);
    m.regle(Date.UTC(2027, 0, 6, 9)); m.G.collecter(); const o = m.lire(), T = JSON.stringify(o).length; ok('départs de chaque arrêt dans la réponse, sous 100 Ko', Object.entries(o.lignes).length === 11 && Object.entries(o.lignes).every(([k, l]) => l.d.split(' ').length === A[k].length) && T < 1e5, T); }
  jour('2027-01-05', { corps: '<html>' });
  const n = m.appels.length; for (let k = 0; k < 500; k++) m.lire(); ok('500 visiteurs : aucune demande de plus', m.appels.length === n);
  m = monde({ cle: '' }); let e = ''; try { m.G.installer(); } catch (x) { e = x.message; } ok('clé absente : message clair', e.includes('CLE_IDFM'));
}
console.log(ko ? ko + ' problème(s)' : 'tout est bon'); process.exit(ko ? 1 : 0);
