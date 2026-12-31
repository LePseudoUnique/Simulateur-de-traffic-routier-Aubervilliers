/**
 * Relais du simulateur d'Aubervilliers, pour Google Apps Script.
 * Il garde la clé IDFM, lit les bus une seule fois pour tous les visiteurs et compte les demandes.
 * Les visiteurs lisent la dernière lecture : ils ne déclenchent jamais de demande à IDFM.
 * La clé n'est pas ici : elle va dans Paramètres du projet > Propriétés du script, sous le nom CLE_IDFM.
 * @OnlyCurrentDoc
 */

/* ===== Ce qui peut changer ===== */
var LIGNES = {"35": "C01680", "45": "C02244", "139": "C01165", "150": "C01174", "152": "C01176", "170": "C01191", "173": "C01194", "239": "C01238", "249": "C01241", "250": "C01242", "302": "C01273"};
/* IDFM compte à part ses deux services, 1 000 demandes par jour chacun. Ils donnent les mêmes départs pour une ligne. */
var SERVICES = [['', 'requete-ligne'], [':global', 'estimated-timetable']];
/* [de, à, minutes entre deux lectures], heures de Paris, tous les jours. Minutes : multiples de 5.
   Budget : (2 h / 30) + (13 h / 5) + (4 h / 15) = 4 + 156 + 16 = 176 lectures, x 11 lignes = 1 936 demandes par jour, soit 968 par service. */
var PLAGES = [[5, 7, 30], [7, 20, 5], [20, 24, 15]];
var PLAFOND = 980; /* par service. IDFM permet 1 000 demandes par jour. Les compteurs repartent à minuit UTC, comme les leurs. */
var RESERVE = 20; /* arrêt d'un service aussi quand IDFM annonce qu'il en reste moins que ça, même si la clé a servi ailleurs */

/* ===== À lancer une fois à la main, après avoir enregistré la clé ===== */
function installer() {
  if (!cle_()) throw new Error('La clé manque : Paramètres du projet > Propriétés du script > CLE_IDFM');
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'collecter') ScriptApp.deleteTrigger(t);
  });
  ScriptApp.newTrigger('collecter').timeBased().everyMinutes(5).create();
  console.log(lire_(true));
}
/* pour tout arrêter */
function arreter() {
  ScriptApp.getProjectTriggers().forEach(function (t) {
    if (t.getHandlerFunction() === 'collecter') ScriptApp.deleteTrigger(t);
  });
}

/* ===== Collecte : appelée toutes les 5 minutes, elle lit au plus une fois par intervalle ===== */
function collecter() {
  return lire_(false);
}
function lire_(tout_de_suite) {
  var d = new Date(),
    m = +Utilities.formatDate(d, 'Europe/Paris', 'H') * 60 + +Utilities.formatDate(d, 'Europe/Paris', 'm'),
    g = PLAGES.filter(function (x) { return m >= x[0] * 60 && m < x[1] * 60; })[0];
  if (!g && !tout_de_suite) return 'Hors plage.';
  var creneau = Utilities.formatDate(d, 'Europe/Paris', 'yyyy-MM-dd') + ' ' + (g ? g[0] + '/' + Math.floor((m - g[0] * 60) / g[2]) : 'essai'),
    verrou = LockService.getScriptLock();
  if (!verrou.tryLock(1000)) return 'Une lecture est déjà en cours.';
  try {
    var P = PropertiesService.getScriptProperties(),
      p = P.getProperties(),
      t = Date.now(),
      jour = new Date(t).toISOString().slice(0, 10),
      L = Object.keys(LIGNES);
    if (p.creneau === creneau) return 'Déjà lu.';
    /* le service libre qui a le moins servi aujourd'hui */
    var libres = SERVICES.map(function (s) {
      var q = JSON.parse(p['quota' + s[0]] || '{}');
      return { cle: s[0], nom: s[1], n: q.jour === jour ? q.n : 0, pause: +(p['pause' + s[0]] || 0), pannes: +(p['pannes' + s[0]] || 0) };
    }).filter(function (s) { return s.pause <= t && s.n + L.length <= PLAFOND; }).sort(function (a, b) { return a.n - b.n; });
    if (!libres.length) return 'Plafond du jour atteint, ou pause demandée par IDFM.';
    var s = libres[0], compte = { creneau: creneau };
    /* compté avant l'appel : une panne ne peut pas faire dépasser le plafond */
    compte['quota' + s.cle] = JSON.stringify({ jour: jour, n: s.n + L.length });
    P.setProperties(compte);
    var R;
    try {
      R = UrlFetchApp.fetchAll(L.map(function (n) {
        return { url: 'https://prim.iledefrance-mobilites.fr/marketplace/' + s.nom + '?LineRef=' + encodeURIComponent('STIF:Line::' + LIGNES[n] + ':'), headers: { apikey: cle_(), accept: 'application/json' }, muteHttpExceptions: true };
      }));
    } catch (x) {
      return 'IDFM ne répond pas.'; /* sans le détail de l'appel */
    }
    var ecrire = {}, feuille = [], codes = {}, minuit = Date.parse(jour) + 864e5;
    ecrire['pannes' + s.cle] = '0';
    R.forEach(function (r, i) {
      var c = r.getResponseCode();
      codes[c] = (codes[c] || 0) + 1;
      /* refus d'IDFM : 30 min de pause, puis 1 h, 2 h... jusqu'à minuit UTC au plus */
      if (c === 429 || c === 401 || c === 403) {
        ecrire['pannes' + s.cle] = String(s.pannes + 1);
        ecrire['pause' + s.cle] = String(Math.min(minuit, t + 18e5 * Math.pow(2, s.pannes)));
      }
      var reste = Object.keys(r.getHeaders()).filter(function (k) { return k.toLowerCase() === 'x-ratelimit-remaining-day'; })[0];
      if (reste && +r.getHeaders()[reste] < RESERVE) ecrire['pause' + s.cle] = String(minuit);
      if (c !== 200) return;
      try {
        var o = tempsEntreArrets(JSON.parse(r.getContentText()), PAIRES[L[i]], t, ARRETS[L[i]]);
      } catch (x) {
        return;
      }
      ecrire['ligne:' + L[i]] = JSON.stringify({ t: t, pass: o.pass, p: o.p, d: o.d }); /* v97 : d = départs annoncés à chaque arrêt, pour placer les bus sur la carte */
      feuille.push([new Date(t), L[i], o.pass, o.d]);
    });
    P.setProperties(ecrire);
    CacheService.getScriptCache().remove('bus');
    if (feuille.length) try { garder_(feuille, t); } catch (x) { console.log('Tableur : ' + x.message); }
    return 'Lignes ' + L.join(', ') + '. Réponses : ' + JSON.stringify(codes) + '. Service : ' + s.nom + ', demandes du jour : ' + (s.n + L.length) + '.';
  } finally {
    verrou.releaseLock();
  }
}
function cle_() {
  return (PropertiesService.getScriptProperties().getProperty('CLE_IDFM') || '').trim();
}
/* historique dans le tableur, un onglet par mois */
function garder_(l, t) {
  var d = SpreadsheetApp.getActiveSpreadsheet();
  if (!d) return;
  var nom = 'départs ' + Utilities.formatDate(new Date(t), 'Europe/Paris', 'yyyy-MM'),
    f = d.getSheetByName(nom);
  if (!f) {
    f = d.insertSheet(nom);
    f.appendRow(['Relevé', 'Ligne', 'Départs annoncés', 'Arrêt:secondes avant chaque départ annoncé']);
  }
  f.getRange(f.getLastRow() + 1, 1, l.length, 4).setValues(l);
}

/* ===== Réponse au simulateur ===== */
function doGet() {
  var C = CacheService.getScriptCache(),
    s = C.get('bus');
  if (!s) {
    var p = PropertiesService.getScriptProperties().getProperties(),
      jour = new Date().toISOString().slice(0, 10),
      n = 0,
      l = {};
    SERVICES.forEach(function (s) {
      var q = JSON.parse(p['quota' + s[0]] || '{}');
      if (q.jour === jour) n += q.n;
    });
    Object.keys(LIGNES).forEach(function (n) {
      var o = p['ligne:' + n] && JSON.parse(p['ligne:' + n]);
      if (o && Date.now() - o.t < 36e5) l[n] = o;
    });
    s = JSON.stringify({ format: 1, lignes: l, heures: [7, 24], appels: n, max: PLAFOND * SERVICES.length, tomtom: false });
    C.put('bus', s, 60);
  }
  return ContentService.createTextOutput(s.slice(0, -1) + ',"maintenant":' + Date.now() + '}').setMimeType(ContentService.MimeType.JSON);
}

/* ===== Calcul ===== */
/* Temps entre deux arrêts, lus dans les départs annoncés à chacun.
   Le numéro de course de la RATP ne suit pas un vrai bus : on associe donc chaque départ au premier départ plausible de l'arrêt suivant (même règle que collecteur_bus_v1, entre 4 km/h plus une minute et 50 km/h). */
function tempsEntreArrets(j, paires, t, arrets) {
  const S = new Map();
  let pass = 0;
  for (const d of j?.Siri?.ServiceDelivery?.EstimatedTimetableDelivery || [])
    for (const f of d.EstimatedJourneyVersionFrame || [])
      for (const v of f.EstimatedVehicleJourney || [])
        for (const c of [].concat(v.EstimatedCalls?.EstimatedCall || v.EstimatedCalls || [])) {
          const h = Date.parse(c.ExpectedDepartureTime || c.ExpectedArrivalTime || ''),
            q = c.StopPointRef?.value?.split(':')[3];
          if (!q || !(h >= t - 60000 && h <= t + 36e5)) continue;
          pass++;
          S.has(q) ? S.get(q).push(h) : S.set(q, [h]);
        }
  for (const l of S.values()) l.sort((a, b) => a - b);
  const p = {};
  for (const [x, y, m] of paires || []) {
    const lo = (m / 50) * 3600,
      hi = (m / 4) * 3600 + 60000,
      o = [],
      Y = S.get(y) || [];
    let k = 0;
    for (const a of S.get(x) || []) {
      while (k < Y.length && Y[k] < a + lo) k++;
      if (k < Y.length && Y[k] <= a + hi) o.push(Y[k++] - a);
    }
    if (o.length) p[x + '-' + y] = [Math.round(o.reduce((a, b) => a + b) / o.length / 1000), o.length];
  }
  /* départs annoncés aux arrêts suivis, en secondes après la lecture : de quoi retrouver plus tard le dernier temps prévu avant chaque passage */
  const u = new Set((arrets || []).concat(...(paires || []).map(q => [q[0], q[1]]))),
    d = [...S].filter(([q]) => u.has(q)).map(([q, l]) => q + ':' + l.map(h => Math.round((h - t) / 1000)).join(',')).join(' ');
  return { pass, p, d };
}

/* paires d'arrêts consécutifs : [arrêt, arrêt suivant, mètres] */
var PAIRES = {
  "35": [["24488","35139",428.0],["35139","22344",265.0],["22344","22842",264.0],["22842","483909",212.0],["483909","40834",336.0],["40834","36330",632.0],["36330","40025",539.0],["40025","483908",347.0],["483908","22843",207.0],["22843","8454",379.0],["8454","22837",371.0],["22837","22838",130.0]],
  "45": [["24488","482335",228.0],["482335","464017",262.0],["464017","36989",639.0],["36989","24467",629.0],["478857","36990",314.0],["36990","464010",637.0],["464010","420577",391.0],["420577","22838",295.0]],
  "139": [["24462","35158",367.0],["35158","35157",411.0],["35157","483908",324.0],["483908","36989",201.0],["36989","24467",630.0],["24467","40780",428.0],["40780","24617",204.0],["24617","24497",312.0],["24497","24469",276.0],["24469","22856",256.0],["22856","22857",185.0],["22857","36559",373.0],["36559","26958",699.0],["26962","40781",667.0],["40781","40786",384.0],["40786","40784",193.0],["40784","40783",240.0],["40783","24494",288.0],["24494","24618",250.0],["24618","473785",432.0],["473785","22842",268.0],["22842","483909",212.0],["483909","24468",371.0],["24468","24470",369.0],["24470","24463",371.0]],
  "150": [["27150","22508",422.0],["22508","39590",261.0],["39590","7963",234.0],["7963","36992",278.0],["36992","40837",742.0],["40837","36566",638.0],["36566","28138",519.0],["41720","36564",504.0],["36564","22353",561.0],["22353","493468",734.0],["493468","39591",261.0],["39591","37301",373.0],["37301","36991",188.0],["36991","36691",224.0]],
  "152": [["27150","9384",366.0],["9384","7974",332.0],["7974","7975",375.0],["7975","36697",350.0],["36697","477201",365.0],["477201","26663",329.0],["26663","36897",216.0],["36897","36572",268.0],["36573","30168",504.0],["30168","30169",199.0],["30169","22511",244.0],["22511","26661",451.0],["26661","26659",300.0],["26659","26660",364.0],["26660","9383",293.0],["9383","36691",230.0]],
  "170": [["40789","28292",491.0],["28292","26496",390.0],["26496","26497",325.0],["26497","493467",190.0],["493467","493468",937.0],["493468","39591",261.0],["39591","37301",373.0],["37301","36993",205.0],["36993","36705",385.0],["8102","22521",245.0],["22521","22508",162.0],["22508","39590",261.0],["39590","7963",234.0],["7963","36992",278.0],["36992","40837",742.0],["40837","26493",376.0],["26493","26495",367.0],["26495","26494",361.0],["26494","26506",520.0]],
  "173": [["22517","9552",350.0],["9552","22516",544.0],["22516","493256",519.0],["493256","36564",359.0],["36564","493254",419.0],["493254","26493",134.0],["26493","9551",515.0],["9551","27422",811.0],["27422","36559",360.0],["36559","26958",699.0],["39753","30168",356.0],["30168","30169",199.0],["30169","22517",245.0],["26962","40781",667.0],["40781","9550",345.0],["9550","36580",491.0],["36580","493255",414.0],["493255","36566",399.0],["36566","27423",396.0],["27423","30177",497.0],["30177","30178",556.0],["30178","30179",217.0],["30179","26663",364.0],["26663","36897",216.0],["36897","39753",244.0]],
  "239": [["24488","482335",228.0],["482335","24491",437.0],["24491","24492",188.0],["24492","24493",184.0],["24493","24464",144.0],["24464","24497",214.0],["24497","24469",276.0],["24469","22856",256.0],["22856","22857",185.0],["22857","36559",373.0],["36559","26960",653.0],["26960","26979",307.0],["26979","25649",439.0],["12949","37665",520.0],["37665","26962",218.0],["26962","40781",667.0],["40781","40786",384.0],["40786","40784",193.0],["40784","40783",240.0],["40783","24494",288.0],["24499","24490",248.0],["24490","420577",383.0]],
  "249": [["8102","22521",245.0],["22521","29299",114.0],["29299","29293",298.0],["29293","29295",319.0],["29295","37304",265.0],["37304","29294",364.0],["29294","37306",253.0],["37306","28295",253.0],["28295","37302",258.0],["37302","29288",686.0],["28296","8258",602.0],["8258","37305",307.0],["37305","37303",283.0],["37303","29297",208.0],["29297","29298",427.0],["29298","29296",415.0],["29296","37301",480.0],["37301","36993",205.0],["36993","36705",385.0]],
  "250": [["22517","9552",349.0],["9552","28295",554.0],["28295","490806",833.0],["28296","490808",433.0],["490808","30177",1011.0],["30177","30178",556.0],["30178","30179",217.0],["30179","22511",113.0]],
  "302": [["22933","18208",480.0],["18208","26960",610.0],["26960","25211",895.0],["25211","25212",387.0],["26588","25210",196.0],["25210","25209",400.0],["25209","26959",868.0],["26959","18209",585.0],["18209","24699",596.0]]
};
/* arrêts dans la ville et juste autour, écrits par sources/bus/horaires_bus.py */
var ARRETS = {
  "35": ["22344","22837","22838","22842","22843","23485","24488","35139","36330","40025","40834","420551","420552","483908","483909","491014","8454"],
  "45": ["22838","24467","24488","24597","24604","36989","36990","420551","420552","420577","464010","464017","478857","482335"],
  "139": ["22842","22856","22857","24462","24463","24467","24468","24469","24470","24494","24497","24617","24618","25262","25263","26958","26962","35157","35158","36559","36898","36899","36989","40780","40781","40783","40784","40786","473785","483908","483909"],
  "150": ["22353","22508","25262","27150","28138","36564","36566","36567","36568","36691","36991","36992","37301","39590","39591","40837","41720","485329","493468","497138","7963","7965"],
  "152": ["19132","19178","19235","19572","22511","25262","25264","26659","26660","26661","26663","27150","30168","30169","36572","36573","36691","36697","36897","477201","490842","7974","7975","9383","9384"],
  "170": ["22508","22521","22567","26493","26494","26495","26496","26497","26504","26505","26506","28292","29317","35169","35170","36705","36706","36707","36992","36993","37301","37454","39590","39591","40065","40789","40837","493467","493468","7963","8102","8103"],
  "173": ["22516","22517","26493","26663","26958","26962","27422","27423","30168","30169","30177","30178","30179","36559","36564","36566","36580","36897","36898","36899","39753","40781","493254","493255","493256","494988","494989","9550","9551","9552"],
  "239": ["12949","22856","22857","24464","24469","24488","24490","24491","24492","24493","24494","24496","24497","24499","25649","26960","26962","26979","26980","26981","36559","37665","40781","40783","40784","40786","420551","420552","420577","420578","427757","482335","7983"],
  "249": ["22521","23028","28278","28295","28296","29288","29293","29294","29295","29296","29297","29298","29299","29301","29302","29303","29305","29307","29308","29310","36705","36706","36707","36993","37301","37302","37303","37304","37305","37306","37454","413017","419292","419295","494358","494359","7972","8102","8258"],
  "250": ["22511","22517","28295","28296","29288","30177","30178","30179","36567","36568","485329","490806","490808","7965","9552"],
  "302": ["18209","22705","24699","25209","25210","26588","26959","36567","36591","36592"]
};
