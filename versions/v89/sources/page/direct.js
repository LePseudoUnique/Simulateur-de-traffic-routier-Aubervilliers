/* ---------- mesures en direct : TomTom et bus IDFM (v89) ----------
   Aucune clé ni donnée TomTom dans ce fichier : la clé est saisie, l'export est ouvert depuis l'ordinateur.
   Tout appel passe par prendre(), qui compte avant d'envoyer. Changer un plafond : QUOTAS. Changer une ligne : LIGNES. Changer les rues de la tournée : TOURNEE. */
const QUOTAS = {
  tuiles: { nom: 'Carte du trafic TomTom (images)', max: 3000, officiel: '200 000 par mois', src: 'https://docs.tomtom.com/pricing' },
  rue: { nom: "Vitesse d'une rue TomTom", max: 200, officiel: '20 000 par mois', src: 'https://docs.tomtom.com/pricing' },
  bus: { nom: 'Bus IDFM, requête par ligne', max: 100, officiel: '1 000 par jour', src: 'https://prim.iledefrance-mobilites.fr/en/notre-offre' },
};
/* codes du référentiel des lignes IDFM, relevés le 29/12/2026 : https://data.iledefrance-mobilites.fr, jeu « referentiel-des-lignes » */
const LIGNES = { 35: 'C01680', 45: 'C02244', 139: 'C01165', 150: 'C01174', 152: 'C01176', 153: 'C01177', 170: 'C01191', 173: 'C01194', 239: 'C01238', 249: 'C01241', 250: 'C01242', 302: 'C01273' };
/* rues où le modèle et TomTom se contredisent le plus (comparaison_tomtom_v1), et l'avenue Jean Jaurès comme témoin */
const TOURNEE = ['Rue André Karman', 'Boulevard Félix Faure', 'Quai Adrien Agnés', 'Rue Charles Tillon', 'Rue Heurtault', 'Rue Henri Barbusse', 'Quai Lucien Lefranc', 'Rue des Cités', 'Rue Lécuyer', 'Rue Édouard Poisson', 'Avenue de la République', 'Avenue Jean Jaurès'];
const DELAI = 60000; /* au moins une minute entre deux demandes identiques */

/* --- compteur : 24 heures glissantes, gardé dans le navigateur (des nombres d'appels par heure, rien d'autre) --- */
const CPT = 'circuler_appels';
let cptMem = {},
  cptDisque = true;
const cptLire = () => {
  let o = cptMem;
  try {
    o = JSON.parse(localStorage.getItem(CPT)) || {};
  } catch (_) {
    cptDisque = false;
  }
  const h0 = Math.floor(Date.now() / 36e5) - 23;
  return { h: Object.fromEntries(Object.entries(o.h || {}).filter(([h]) => +h >= h0)), pause: o.pause || {} };
};
const cptEcrire = o => {
  cptMem = o;
  try {
    localStorage.setItem(CPT, JSON.stringify(o));
  } catch (_) {
    cptDisque = false;
  }
};
const utilise = k => Object.values(cptLire().h).reduce((a, x) => a + (x[k] || 0), 0);
const service = k => (k === 'bus' ? 'idfm' : 'tomtom');
const enPause = k => Math.max(0, (cptLire().pause[service(k)] || 0) - Date.now());
/* réserve un appel. Faux si le plafond est atteint ou si le service a demandé une pause. */
function prendre(k) {
  const o = cptLire(),
    h = Math.floor(Date.now() / 36e5);
  if (enPause(k) || utilise(k) >= QUOTAS[k].max) return false;
  (o.h[h] ||= {})[k] = (o.h[h][k] || 0) + 1;
  cptEcrire(o);
  return true;
}
function pauser(k, min = 60) {
  const o = cptLire();
  o.pause[service(k)] = Date.now() + min * 60000;
  cptEcrire(o);
}
const refus = k =>
  enPause(k)
    ? `${service(k) === 'idfm' ? 'IDFM' : 'TomTom'} a répondu « trop de demandes » : reprise dans ${Math.ceil(enPause(k) / 60000)} min.`
    : `Plafond de sécurité atteint : ${nf(QUOTAS[k].max)} appels en 24 heures.`;
const erreurHttp = (k, code) => {
  if (code === 429) {
    pauser(k);
    return refus(k);
  }
  return code === 401 || code === 403 ? 'Clé refusée par le service (code ' + code + ').' : 'Le service a répondu une erreur (code ' + code + ').';
};

/* --- clés : dans l'onglet seulement --- */
const ses = {
  lire: k => {
    try {
      return sessionStorage.getItem(k) || '';
    } catch (_) {
      return '';
    }
  },
  ecrire: (k, v) => {
    try {
      v ? sessionStorage.setItem(k, v) : sessionStorage.removeItem(k);
    } catch (_) {}
  },
};
const CLE = { tomtom: ses.lire('circuler_tomtom'), idfm: ses.lire('circuler_idfm') };
const DI = { couche: null, msg: '', rue: null, bus: new Map(), tour: null, busy: false, dernier: new Map() };
const tropTot = id => Date.now() - (DI.dernier.get(id) || 0) < DELAI;
const attendre = ms => new Promise(r => setTimeout(r, ms));

/* --- carte du trafic : chaque image est comptée avant d'être demandée --- */
map.createPane('direct').style.cssText += 'z-index:420;pointer-events:none';
const Tuiles = L.TileLayer.extend({
  createTile(c, fini) {
    if (prendre('tuiles')) return L.TileLayer.prototype.createTile.call(this, c, fini);
    if (DI.msg !== refus('tuiles')) {
      DI.msg = refus('tuiles');
      setTimeout(legend);
    }
    const e = document.createElement('img');
    e.alt = '';
    setTimeout(() => fini(null, e));
    return e;
  },
});
const urlTuile = (z, x, y) => `https://api.tomtom.com/traffic/map/4/tile/flow/relative0/${z}/${x}/${y}.png?key=${encodeURIComponent(CLE.tomtom)}&tileSize=256`;
function carteDirecte(refaire) {
  const veut = on('direct') && !!CLE.tomtom;
  if (DI.couche && (!veut || refaire)) {
    map.removeLayer(DI.couche);
    DI.couche = null;
  }
  if (!veut || DI.couche) return;
  DI.msg = '';
  DI.maj = Date.now();
  let teste = false;
  DI.couche = new Tuiles(urlTuile('{z}', '{x}', '{y}'), {
    pane: 'direct',
    opacity: 0.85,
    bounds: box,
    minZoom: 12,
    minNativeZoom: 12,
    maxNativeZoom: 15,
    maxZoom: 20,
    updateWhenIdle: true,
    updateWhenZooming: false,
    keepBuffer: 0,
    attribution: '© TomTom',
  });
  /* une image en échec ne dit pas pourquoi : une seule demande de contrôle lit le code, puis la couche s'arrête */
  DI.couche.on('tileerror', async e => {
    if (teste) return;
    teste = true;
    if (DI.couche) map.removeLayer(DI.couche);
    if (prendre('tuiles'))
      try {
        const r = await fetch(urlTuile(e.coords.z, e.coords.x, e.coords.y), { cache: 'no-store' });
        DI.msg = r.ok ? 'Une image a manqué. Rafraîchissez dans une minute.' : erreurHttp('tuiles', r.status);
      } catch (_) {
        DI.msg = 'Service TomTom injoignable depuis ce réseau.';
      }
    legend();
  });
  DI.couche.addTo(map);
}
const legDirect = () =>
  `<h2>Trafic en direct, TomTom</h2>${
    !CLE.tomtom
      ? '<p style="display:block">Il faut une clé TomTom.</p>'
      : DI.msg
        ? `<p style="display:block">${esc(DI.msg)}</p>`
        : `<p style="display:block">Vert : fluide. Orange et rouge : ralenti par rapport à une rue vide. Image de ${new Date(DI.maj || Date.now()).toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' })}, elle ne se met pas à jour seule.</p>`
  }<p style="display:block">${nf(utilise('tuiles'))} images sur ${nf(QUOTAS.tuiles.max)} en 24 heures.</p><button class="txt" data-dir="cfg">Clés et quotas</button>${CLE.tomtom ? ' <button class="txt" data-dir="maj">Rafraîchir</button>' : ''}`;

/* --- vitesse d'une rue --- */
const milieu = c => c.coords[c.coords.length >> 1] || [c.lat, c.lon];
const capVers = p => {
  const a = p[0],
    b = p.at(-1),
    d = (Math.atan2((b.longitude - a.longitude) * 0.66, b.latitude - a.latitude) * 180) / Math.PI;
  return ['nord', 'nord-est', 'est', 'sud-est', 'sud', 'sud-ouest', 'ouest', 'nord-ouest'][Math.round(((d + 360) % 360) / 45) % 8];
};
async function vitesse(i) {
  if (!CLE.tomtom) return { err: 'Il faut une clé TomTom : Données et méthode, « En direct ».' };
  if (!prendre('rue')) return { err: refus('rue') };
  const m = milieu(C[i]);
  try {
    const r = await fetch(`https://api.tomtom.com/traffic/services/4/flowSegmentData/relative0/16/json?key=${encodeURIComponent(CLE.tomtom)}&point=${m[0].toFixed(5)},${m[1].toFixed(5)}&unit=KMPH`, { cache: 'no-store' });
    if (!r.ok) return { err: erreurHttp('rue', r.status) };
    const f = (await r.json()).flowSegmentData;
    if (!f || !(f.currentSpeed >= 0)) return { err: 'Pas de mesure pour cette rue.' };
    const p = f.coordinates?.coordinate || [];
    return { i, t: new Date(), v: f.currentSpeed, libre: f.freeFlowSpeed, r: f.freeFlowTravelTime > 0 ? f.currentTravelTime / f.freeFlowTravelTime : null, conf: f.confidence, ferme: !!f.roadClosure, vers: p.length > 1 ? capVers(p) : '' };
  } catch (_) {
    return { err: 'Service TomTom injoignable depuis ce réseau.' };
  }
}
/* les conditions de TomTom interdisent de garder les résultats (11.4) : la mesure disparaît à la fermeture de la fiche ou de la fenêtre */
async function mesurerRue(i) {
  if (DI.busy) return;
  if (tropTot('r' + i)) return toast('Attendez une minute entre deux mesures de la même rue.', false);
  DI.busy = true;
  DI.dernier.set('r' + i, Date.now());
  DI.rue = { i, ...(await vitesse(i)) };
  DI.busy = false;
  if (S.sel === i) card();
}
/* pour chaque nom, le tronçon le plus long de la commune */
const lg = c => c.coords.reduce((a, p, k) => (k ? a + map.distance(p, c.coords[k - 1]) : 0), 0);
const rueTournee = n => C.map((c, i) => [c.nom === n && c._t ? lg(c) : 0, i]).sort((a, b) => b[0] - a[0]).filter(x => x[0])[0]?.[1];
async function tournee() {
  if (DI.busy) return;
  if (tropTot('tour')) return toast('Attendez une minute entre deux tournées.', false);
  DI.busy = true;
  DI.dernier.set('tour', Date.now());
  DI.tour = [];
  for (const n of TOURNEE) {
    const i = rueTournee(n);
    if (i == null) continue;
    const x = await vitesse(i);
    DI.tour?.push({ n, i, ...x });
    if (tab === 'dir' && $('dlg').open) pane();
    if (x.err) break;
    await attendre(250); /* TomTom : 10 demandes par seconde au plus */
  }
  DI.busy = false;
  if (tab === 'dir' && $('dlg').open) pane();
}

/* --- bus : passages annoncés. PRIM ne donne pas toujours l'horaire prévu ; sans lui, aucun retard n'est affiché. --- */
function lireSiri(j) {
  const o = { t: new Date(), pass: 0, arrets: new Set(), ecarts: [] };
  for (const d of j?.Siri?.ServiceDelivery?.EstimatedTimetableDelivery || [])
    for (const f of d.EstimatedJourneyVersionFrame || [])
      for (const v of f.EstimatedVehicleJourney || []) {
        const cs = Array.isArray(v.EstimatedCalls) ? v.EstimatedCalls : v.EstimatedCalls?.EstimatedCall || [];
        for (const c of cs) {
          const e = Date.parse(c.ExpectedDepartureTime || c.ExpectedArrivalTime || ''),
            a = Date.parse((c.ExpectedDepartureTime ? c.AimedDepartureTime : c.AimedArrivalTime) || '');
          if (!(e >= o.t - 60000 && e < +o.t + 36e5)) continue;
          o.pass++;
          if (c.StopPointRef?.value) o.arrets.add(c.StopPointRef.value);
          if (a) o.ecarts.push((e - a) / 1000);
        }
      }
  o.arrets = o.arrets.size;
  o.ecarts.sort((x, y) => x - y);
  o.retard = o.ecarts.length ? o.ecarts[o.ecarts.length >> 1] : null;
  return o;
}
async function releverBus(l) {
  if (DI.busy) return;
  l = l.filter(n => LIGNES[n] && !tropTot('b' + n));
  if (!l.length) return toast('Ces lignes viennent d’être relevées : attendez une minute.', false);
  DI.busy = true;
  for (const n of l) {
    let x;
    if (!CLE.idfm) x = { err: 'Il faut une clé IDFM (PRIM).' };
    else if (!prendre('bus')) x = { err: refus('bus') };
    else {
      DI.dernier.set('b' + n, Date.now());
      try {
        const r = await fetch(`https://prim.iledefrance-mobilites.fr/marketplace/requete-ligne?LineRef=${encodeURIComponent('STIF:Line::' + LIGNES[n] + ':')}`, { headers: { Accept: 'application/json', apikey: CLE.idfm }, cache: 'no-store' });
        x = r.ok ? lireSiri(await r.json()) : { err: erreurHttp('bus', r.status) };
      } catch (_) {
        x = { err: 'Service IDFM injoignable depuis ce réseau.' };
      }
    }
    DI.bus.set(n, x);
    if (x.err) break;
    await attendre(400);
  }
  DI.busy = false;
  if (S.sel != null) card();
  if (tab === 'dir' && $('dlg').open) pane();
}
const heureDe = t => t.toLocaleTimeString('fr-FR', { hour: '2-digit', minute: '2-digit' });
const busTxt = x =>
  x.err
    ? esc(x.err)
    : !x.pass
      ? `aucun passage annoncé dans l'heure (${heureDe(x.t)})`
      : `${nf(x.pass)} passages annoncés dans l'heure, à ${nf(x.arrets)} arrêts (${heureDe(x.t)}). ${x.retard == null ? "Retard : pas de mesure, IDFM n'a pas donné l'horaire prévu." : `Retard médian : ${sg(x.retard / 60, 1)} min, sur ${nf(x.ecarts.length)} passages.`}`;
const busDeRue = c => [...new Set((c.bus_lines || []).map(String))].filter(n => LIGNES[n]);

/* --- export TomTom ouvert depuis l'ordinateur : jamais dans la page, jamais envoyé --- */
let TT = null;
const TTC = [
  [0, 2.2, 'moins de 1,5 fois'],
  [1.5, 3.4, 'de 1,5 à 2 fois'],
  [2, 4.6, 'de 2 à 3 fois'],
  [3, 6, '3 fois ou plus'],
];
function ouvrirExport(txt) {
  const j = JSON.parse(txt);
  if (j.format !== 'circuler-tomtom-1' || !j.rues) throw new Error("ce n'est pas un export préparé pour le simulateur");
  if (j.effacer_avant && new Date().toISOString().slice(0, 10) > j.effacer_avant) throw new Error(`ce fichier devait être effacé avant le ${j.effacer_avant}`);
  const r = new Map(Object.entries(j.rues).filter(([id]) => idx[id] != null).map(([id, x]) => [idx[id], x]));
  if (!r.size) throw new Error('aucune rue commune avec cette version');
  TT = { ...j, r };
  if (!COUL.some(c => c[0] === 'terrain')) COUL.splice(3, 0, ['terrain', 'Ralentissement mesuré (TomTom)', `${j.periode}, ${j.plage}.`]);
}
const ttDe = i => {
  const x = TT?.r.get(i);
  if (!x) return null;
  const c = TT.captation[x.frc];
  return { ...x, r: x.p85 / x.harm, est: c && c.map(k => x.ech * 1000 * k * D.notes.part_pointe) };
};
const rond = x => nf(x >= 100 ? Math.round(x / 10) * 10 : Math.round(x));
function drawTerrain() {
  if (TT)
    [...TT.r.keys()]
      .map(i => [ttDe(i).r, i])
      .sort((a, b) => a[0] - b[0])
      .forEach(([r, i]) => {
        const b = TTC.findLast(x => r >= x[0]);
        line(C[i].coords, { color: col(BC[TTC.indexOf(b)][1]), weight: b[1], opacity: 0.9 }, dat);
      });
}
const legTerrain = () =>
  `<h2>Ralentissement mesuré, TomTom</h2>${TTC.map((b, k) => `<div class="k">${sw(BC[k][1], b[1])} ${b[2]}</div>`).join('')}<p style="display:block">Vitesse fluide divisée par vitesse moyenne. ${esc(TT.periode)}, ${esc(TT.plage)}. ${TT.jour_entier ? "Moyenne jour et nuit, feux compris : à ne pas comparer aux bouchons de l'heure de pointe." : ''}</p>`;

/* --- fiche d'une rue --- */
function directCarte(i) {
  if (DI.rue && DI.rue.i !== i) DI.rue = null;
  const c = C[i],
    x = DI.rue,
    t = ttDe(i),
    l = busDeRue(c),
    f = l.filter(n => DI.bus.has(n));
  if (!CLE.tomtom && !CLE.idfm && !t) return '';
  return `<div class="dirb"><h3>Mesures en direct</h3>${
    x
      ? x.err
        ? `<p>${esc(x.err)}</p>`
        : `<p><b>${nf(x.v)} km/h</b> à ${heureDe(x.t)}${x.vers ? `, vers le ${x.vers}`.replace('le est', "l'est").replace('le ouest', "l'ouest") : ''}. Rue vide : ${nf(x.libre)} km/h.${x.ferme ? ' <b>Signalée fermée.</b>' : ''}${x.conf < 0.7 ? ' Mesure peu sûre.' : ''} © TomTom</p>`
      : ''
  }${f.map(n => `<p><b>Bus ${n}</b> : ${busTxt(DI.bus.get(n))}</p>`).join('')}${
    t
      ? `<p><b>${esc(TT.periode)}</b> : ${nf(t.harm)} km/h en moyenne, ${nf(t.p85)} quand c'est fluide.${t.est ? ` Ordre de grandeur en pointe : <b>${rond(t.est[0])} à ${rond(t.est[2])} voitures par heure</b>${t.sens > 1 ? ', deux sens réunis' : ''}. Ce n'est pas un comptage, et c'est sans doute trop haut près de Paris.${t.frc >= 5 ? ' Aucun comptage ne règle ce type de rue.' : ''}` : ''} © TomTom</p>`
      : ''
  }<div class="pick">${CLE.tomtom ? '<button data-dir="rue">Vitesse maintenant</button>' : ''}${CLE.idfm && l.length ? `<button data-dir="bus">Bus ${l.join(', ')}</button>` : ''}</div></div>`;
}

/* --- onglet « En direct » --- */
const dirPane = () =>
  `<h2>Mesures en direct</h2><p>Elles servent à contrôler le modèle à l'œil. <b>Elles ne changent aucun résultat du simulateur.</b></p>
<h2>Vos clés</h2><p>Elles restent dans cet onglet du navigateur et disparaissent à sa fermeture. Elles ne sont pas dans le fichier. Ne les saisissez pas sur l'ordinateur d'un autre.</p>
<div class="dirc"><label>Clé TomTom<input id="d_tt" type="password" autocomplete="off" value="${esc(CLE.tomtom)}"></label><label>Clé IDFM (PRIM)<input id="d_id" type="password" autocomplete="off" value="${esc(CLE.idfm)}"></label></div>
<div class="pick"><button data-dir="cles">Enregistrer</button><button data-dir="oubli">Oublier les clés</button></div>
<h2>Appels des dernières 24 heures</h2>${tb(
    th('Service', 'Utilisés', 'Plafond de la page', 'Quota gratuit officiel'),
    Object.entries(QUOTAS).map(([k, q]) => tr(q.nom, nf(utilise(k)), nf(q.max), `<a href="${q.src}" target="_blank" rel="noopener">${q.officiel}</a>`)),
  )}<p class="meta">Tous les appels sont comptés, images de la carte et échecs compris. ${cptDisque ? 'Le compteur reste dans ce navigateur, même après fermeture.' : '<b>Ce navigateur refuse de garder le compteur : il repart de zéro à chaque ouverture.</b>'} Il ne voit pas vos autres appareils. Le collecteur de bus du Mac s'arrête à 900 : avec les 100 de la page, le total reste à 1 000.</p>
<h2>Carte du trafic</h2><div class="pick"><button data-dir="carte" aria-pressed="${on('direct')}">${on('direct') ? 'Masquer' : 'Afficher'} le trafic en direct</button></div>
<h2>Tournée de contrôle</h2><p>${TOURNEE.length} rues, ${TOURNEE.length} appels. Ce sont surtout celles où le modèle et TomTom se contredisent. À lancer un jour d'école, vers 8 h 30 ou 18 h.</p><div class="pick"><button data-dir="tour">Mesurer ces rues maintenant</button></div>${
    DI.tour?.length
      ? tb(
          th('Rue', 'Vitesse', 'Rue vide', 'Ralentissement', 'Modèle, situation affichée'),
          DI.tour.map(x => {
            const b = B && bt(x.i);
            return x.err ? tr(esc(x.n), esc(x.err), '', '', '') : tr(`${esc(x.n)}${x.vers ? `<br><small>sens mesuré : vers ${x.vers}</small>` : ''}`, nf(x.v) + ' km/h', nf(x.libre) + ' km/h', x.ferme ? 'fermée' : x.r ? '× ' + nf(x.r, 1) : '', b ? '× ' + nf(b.r, 1) : '');
          }),
        ) + "<p class=\"meta\">© TomTom. TomTom choisit un seul sens de circulation. Ces mesures s'effacent quand vous fermez la fenêtre : ses conditions interdisent de les garder.</p>"
      : ''
  }
<h2>Bus</h2><div class="pick"><button data-dir="busT">Relever ${Object.keys(LIGNES).length} lignes</button></div>${DI.bus.size ? tb(th('Ligne', 'Relevé'), [...DI.bus].map(([n, x]) => tr('Bus ' + n, busTxt(x)))) + '<p class="meta">Source : Île-de-France Mobilités, PRIM.</p>' : ''}
<h2>Export TomTom</h2><p>${TT ? `Ouvert : ${esc(TT.periode)}, ${nf(TT.r.size)} tronçons. À effacer avant le ${esc(TT.effacer_avant)}.` : "Ouvrez le fichier préparé, gardé sur votre ordinateur. Il est lu ici, sans être envoyé ni ajouté à la page."}</p><div class="pick"><label class="fich">Ouvrir un fichier<input type="file" id="d_exp" accept=".json"></label>${TT ? '<button data-dir="terrain">Voir sur la carte</button>' : ''}</div>`;

function dirAct(a) {
  if (a === 'cfg') return show('dir');
  if (a === 'maj') return tropTot('maj') ? toast('Attendez une minute entre deux rafraîchissements.', false) : (DI.dernier.set('maj', Date.now()), carteDirecte(true), legend());
  if (a === 'rue') return mesurerRue(S.sel);
  if (a === 'bus') return releverBus(busDeRue(C[S.sel]));
  if (a === 'busT') return releverBus(Object.keys(LIGNES));
  if (a === 'tour') return tournee();
  if (a === 'cles' || a === 'oubli') {
    CLE.tomtom = a === 'oubli' ? '' : $('d_tt').value.trim();
    CLE.idfm = a === 'oubli' ? '' : $('d_id').value.trim();
    ses.ecrire('circuler_tomtom', CLE.tomtom);
    ses.ecrire('circuler_idfm', CLE.idfm);
    if (a === 'oubli') Object.assign(DI, { rue: null, tour: null });
    carteDirecte(true);
    legend();
    pane();
    if (S.sel != null) card();
    return toast(a === 'oubli' ? 'Clés oubliées.' : 'Clés gardées dans cet onglet.', false);
  }
  if (a === 'carte') {
    if (!CLE.tomtom) return toast('Enregistrez d’abord la clé TomTom.', false);
    S.sur.direct = !S.sur.direct;
    $('dlg').close();
    lens();
    draw();
  }
  if (a === 'terrain') {
    $('dlg').close();
    couleur('terrain');
  }
}
document.addEventListener('click', e => {
  const b = e.target.closest?.('[data-dir]');
  if (b) dirAct(b.dataset.dir);
});
$('pane').addEventListener('change', async e => {
  if (e.target.id !== 'd_exp' || !e.target.files[0]) return;
  try {
    ouvrirExport(await e.target.files[0].text());
    toast('Export ouvert.', false);
  } catch (x) {
    toast('Fichier refusé : ' + (x instanceof SyntaxError ? 'il est illisible' : x.message) + '.', false);
  }
  pane();
});
$('dlg').addEventListener('close', () => (DI.tour = null));
