/**
 * Relais du simulateur d'Aubervilliers, pour Google Apps Script.
 * Il garde la clé IDFM, lit les bus une seule fois pour tous les visiteurs et compte les demandes.
 * Les visiteurs lisent la dernière lecture : ils ne déclenchent jamais de demande à IDFM.
 * La clé n'est pas ici : elle va dans Paramètres du projet > Propriétés du script, sous le nom CLE_IDFM.
 * @OnlyCurrentDoc
 */

/* ===== Ce qui peut changer ===== */
var LIGNES = __LIGNES__;
/* [de, à, minutes entre deux lectures], heures de Paris, tous les jours. Minutes : multiples de 5.
   Budget : (2 h / 30) + (3 h / 10) + (6 h / 15) + (4 h / 10) + (4 h / 15) = 4 + 18 + 24 + 24 + 16 = 86 lectures, x 11 lignes = 946 demandes par jour. */
var PLAGES = [[5, 7, 30], [7, 10, 10], [10, 16, 15], [16, 20, 10], [20, 24, 15]];
var PLAFOND = 980; /* IDFM permet 1 000 demandes par jour. Le compteur repart à minuit UTC, comme le leur. */
var RESERVE = 20; /* arrêt aussi quand IDFM annonce qu'il en reste moins que ça, même si la clé a servi ailleurs */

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
      q = JSON.parse(p.quota || '{}'),
      pannes = +(p.pannes || 0);
    if (+(p.pause || 0) > t) return 'Pause demandée par IDFM.';
    if (p.creneau === creneau) return 'Déjà lu.';
    if (q.jour !== jour) q = { jour: jour, n: 0 };
    var L = Object.keys(LIGNES);
    if (q.n + L.length > PLAFOND) return 'Plafond du jour atteint.';
    /* compté avant l'appel : une panne ne peut pas faire dépasser le plafond */
    q.n += L.length;
    P.setProperties({ quota: JSON.stringify(q), creneau: creneau });
    var R;
    try {
      R = UrlFetchApp.fetchAll(L.map(function (n) {
        return { url: 'https://prim.iledefrance-mobilites.fr/marketplace/requete-ligne?LineRef=' + encodeURIComponent('STIF:Line::' + LIGNES[n] + ':'), headers: { apikey: cle_(), accept: 'application/json' }, muteHttpExceptions: true };
      }));
    } catch (x) {
      return 'IDFM ne répond pas.'; /* sans le détail de l'appel */
    }
    var ecrire = { pannes: '0' }, feuille = [], codes = {}, minuit = Date.parse(jour) + 864e5;
    R.forEach(function (r, i) {
      var c = r.getResponseCode();
      codes[c] = (codes[c] || 0) + 1;
      /* refus d'IDFM : 30 min de pause, puis 1 h, 2 h... jusqu'à minuit UTC au plus */
      if (c === 429 || c === 401 || c === 403) {
        ecrire.pannes = String(pannes + 1);
        ecrire.pause = String(Math.min(minuit, t + 18e5 * Math.pow(2, pannes)));
      }
      var reste = Object.keys(r.getHeaders()).filter(function (k) { return k.toLowerCase() === 'x-ratelimit-remaining-day'; })[0];
      if (reste && +r.getHeaders()[reste] < RESERVE) ecrire.pause = String(minuit);
      if (c !== 200) return;
      try {
        var o = tempsEntreArrets(JSON.parse(r.getContentText()), PAIRES[L[i]], t);
      } catch (x) {
        return;
      }
      ecrire['ligne:' + L[i]] = JSON.stringify({ t: t, pass: o.pass, p: o.p });
      feuille.push([new Date(t), L[i], o.pass, Object.keys(o.p).map(function (k) { return k + ':' + o.p[k].join('x'); }).join(' ')]);
    });
    P.setProperties(ecrire);
    CacheService.getScriptCache().remove('bus');
    if (feuille.length) try { garder_(feuille, t); } catch (x) { console.log('Tableur : ' + x.message); }
    return 'Lignes ' + L.join(', ') + '. Réponses : ' + JSON.stringify(codes) + '. Demandes du jour : ' + q.n + '.';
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
  var nom = 'bus ' + Utilities.formatDate(new Date(t), 'Europe/Paris', 'yyyy-MM'),
    f = d.getSheetByName(nom);
  if (!f) {
    f = d.insertSheet(nom);
    f.appendRow(['Relevé', 'Ligne', 'Départs annoncés', 'Temps entre arrêts, départ-arrivée:secondes x nombre de bus']);
  }
  f.getRange(f.getLastRow() + 1, 1, l.length, 4).setValues(l);
}

/* ===== Réponse au simulateur ===== */
function doGet() {
  var C = CacheService.getScriptCache(),
    s = C.get('bus');
  if (!s) {
    var p = PropertiesService.getScriptProperties().getProperties(),
      q = JSON.parse(p.quota || '{}'),
      l = {};
    Object.keys(LIGNES).forEach(function (n) {
      var o = p['ligne:' + n] && JSON.parse(p['ligne:' + n]);
      if (o && Date.now() - o.t < 36e5) l[n] = o;
    });
    s = JSON.stringify({ format: 1, lignes: l, heures: [7, 24], appels: q.jour === new Date().toISOString().slice(0, 10) ? q.n : 0, max: PLAFOND, tomtom: false });
    C.put('bus', s, 60);
  }
  return ContentService.createTextOutput(s.slice(0, -1) + ',"maintenant":' + Date.now() + '}').setMimeType(ContentService.MimeType.JSON);
}

/* ===== Calcul ===== */
__TEMPS__
/* paires d'arrêts consécutifs : [arrêt, arrêt suivant, mètres] */
var PAIRES = __PAIRES__;
