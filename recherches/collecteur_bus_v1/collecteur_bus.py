#!/usr/bin/env python3
"""Collecteur des passages de bus à Aubervilliers (API PRIM, Île-de-France Mobilités).

  python3 collecteur_bus.py cle        enregistre la clé dans le Trousseau du Mac
  python3 collecteur_bus.py verifier   teste l'accès (2 requêtes) et dit ce que l'API renvoie
  python3 collecteur_bus.py collecter  collecte en continu (passer par collecter.sh)
  python3 collecteur_bus.py analyser   calcule les temps entre arrêts

La clé n'est jamais écrite dans un fichier ni affichée. Aucune dépendance à installer.
"""
import collections
import csv
import datetime as dt
import fcntl
import glob
import gzip
import io
import json
import os
import socket
import ssl
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
DONNEES = os.path.join(ICI, "donnees")
BASE = "https://prim.iledefrance-mobilites.fr/marketplace"
SERVICE = "prim-idfm"
CHAMPS = ["releve", "ligne", "course", "sens", "destination", "arret", "maj",
          "arrivee_prevue", "arrivee_estimee", "depart_prevu", "depart_estime",
          "a_quai", "statut"]


# ---------- réglages et clé ----------

def reglages():
    with open(os.path.join(ICI, "reglages.json"), encoding="utf-8") as f:
        return json.load(f)


def lignes():
    with open(os.path.join(ICI, "lignes.csv"), encoding="utf-8-sig") as f:
        return [dict(r, ref="STIF:Line::%s:" % r["code_idfm"]) for r in csv.DictReader(f)]


def lire_cle():
    cle = os.environ.get("IDFM_PRIM_API_KEY", "").strip()
    if not cle and sys.platform == "darwin":
        r = subprocess.run(["security", "find-generic-password", "-a", "prim", "-s", SERVICE, "-w"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, universal_newlines=True)
        cle = r.stdout.strip()
    if not cle:
        sys.exit("Aucune clé trouvée. Lance d'abord : python3 collecteur_bus.py cle")
    return cle


def enregistrer_cle():
    if sys.platform != "darwin":
        sys.exit("Hors Mac, utilise la variable d'environnement IDFM_PRIM_API_KEY.")
    print("Colle ta clé PRIM puis Entrée, deux fois. Rien ne s'affiche, c'est normal.")
    r = subprocess.run(["security", "add-generic-password", "-U", "-a", "prim", "-s", SERVICE, "-w"])
    if r.returncode:
        sys.exit("La clé n'a pas été enregistrée.")
    lire_cle()
    print("Clé enregistrée dans le Trousseau du Mac.")


# ---------- appel de l'API ----------

class SansRedirection(urllib.request.HTTPRedirectHandler):
    """Une redirection enverrait la clé à un autre serveur : on la refuse."""

    def redirect_request(self, *a, **k):
        return None


def contexte_tls():
    c = ssl.create_default_context()
    if not c.cert_store_stats().get("x509_ca") and os.path.exists("/etc/ssl/cert.pem"):
        c.load_verify_locations("/etc/ssl/cert.pem")  # Python de python.org sur Mac
    return c


def appeler(cle, api, ref):
    """Renvoie (réponse JSON, octets téléchargés, en-têtes de quota)."""
    url = "%s/%s?%s" % (BASE, api, urllib.parse.urlencode({"LineRef": ref}))
    q = urllib.request.Request(url, headers={"apikey": cle, "Accept": "application/json",
                                             "Accept-Encoding": "gzip", "User-Agent": "collecteur-bus/1"})
    ouvreur = urllib.request.build_opener(SansRedirection, urllib.request.HTTPSHandler(context=contexte_tls()))
    with ouvreur.open(q, timeout=60) as r:
        brut = r.read()
        quota = {k: v for k, v in r.headers.items() if "ratelimit" in k.lower()}
        n = len(brut)
        if r.headers.get("Content-Encoding") == "gzip":
            brut = gzip.decompress(brut)
    return json.loads(brut.decode("utf-8")), n, quota


class Compteur:
    """Compte les requêtes du jour, par API, même après un redémarrage."""

    def __init__(self, plafond):
        self.plafond = plafond
        self.chemin = os.path.join(DONNEES, "compteur.json")
        try:
            with open(self.chemin) as f:
                self.d = json.load(f)
        except (OSError, ValueError):
            self.d = {}

    def prendre(self, api):
        jour = dt.date.today().isoformat()
        if self.d.get("jour") != jour:
            self.d = {"jour": jour, "n": {}}
        if self.d["n"].get(api, 0) >= self.plafond:
            return False
        self.d["n"][api] = self.d["n"].get(api, 0) + 1
        with open(self.chemin + ".tmp", "w") as f:
            json.dump(self.d, f)
        os.replace(self.chemin + ".tmp", self.chemin)
        return True


# ---------- lecture de la réponse ----------

def liste(x):
    return x if isinstance(x, list) else [] if x is None else [x]


def valeur(x):
    if isinstance(x, list):
        x = x[0] if x else ""
    if isinstance(x, dict):
        x = x.get("value", "")
    return "" if x is None else x


def heure(s):
    """Heure ISO vers secondes ; None si absente ou illisible."""
    try:
        return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).timestamp()
    except (ValueError, AttributeError):
        return None


def courses(charge, refs):
    for bloc in liste(charge["Siri"]["ServiceDelivery"].get("EstimatedTimetableDelivery")):
        for cadre in liste(bloc.get("EstimatedJourneyVersionFrame")):
            for c in liste(cadre.get("EstimatedVehicleJourney")):
                if valeur(c.get("LineRef")) in refs:
                    yield c


def passages(cs, releve, noms):
    for c in cs:
        ref = valeur(c.get("LineRef"))
        course = valeur(c.get("DatedVehicleJourneyRef")) or valeur(
            (c.get("FramedVehicleJourneyRef") or {}).get("DatedVehicleJourneyRef"))
        for a in liste((c.get("EstimatedCalls") or {}).get("EstimatedCall")):
            yield {
                "releve": releve, "ligne": noms[ref], "course": course,
                "sens": valeur(c.get("DirectionRef")), "destination": valeur(c.get("DestinationRef")),
                "arret": valeur(a.get("StopPointRef")), "maj": c.get("RecordedAtTime", ""),
                "arrivee_prevue": a.get("AimedArrivalTime", ""),
                "arrivee_estimee": a.get("ExpectedArrivalTime", ""),
                "depart_prevu": a.get("AimedDepartureTime", ""),
                "depart_estime": a.get("ExpectedDepartureTime", ""),
                "a_quai": int(bool(a.get("VehicleAtStop"))), "statut": a.get("DepartureStatus", ""),
                "nom": valeur(a.get("StopPointName")),
            }


# ---------- collecte ----------

def ajouter(chemin, champs, rangs):
    """Ajoute un bloc gzip complet : une coupure n'abîme pas les relevés précédents."""
    t = io.StringIO()
    w = csv.DictWriter(t, fieldnames=champs, extrasaction="ignore")
    if not os.path.exists(chemin) or not os.path.getsize(chemin):
        w.writeheader()
    w.writerows(rangs)
    with open(chemin, "ab") as f:
        f.write(gzip.compress(t.getvalue().encode("utf-8")))


class Releveur:
    def __init__(self, cle):
        self.cle, self.r, self.l = cle, reglages(), lignes()
        self.noms = {x["ref"]: x["ligne"] for x in self.l}
        self.prio = [x["ref"] for x in self.l if x["prioritaire"] == "oui"] or list(self.noms)
        self.compteur = Compteur(self.r["plafond_requetes_par_jour"])
        self.echecs = self.tour = 0
        self.repli_jusqua = 0
        self.arrets = set()

    def choix(self):
        repli = self.r["mode"] == "ligne" or (self.r["mode"] == "auto" and time.time() < self.repli_jusqua)
        if not repli:
            return "estimated-timetable", "ALL", self.r["intervalle_globale_s"]
        self.tour += 1
        return "requete-ligne", self.prio[self.tour % len(self.prio)], self.r["intervalle_ligne_s"]

    def ecrire(self, charge, t):
        releve = dt.datetime.fromtimestamp(t, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        jour = dt.datetime.fromtimestamp(t).strftime("%Y-%m-%d")
        tout = list(passages(courses(charge, self.noms), releve, self.noms))
        garde = []
        for p in tout:
            h = heure(p["depart_estime"]) or heure(p["arrivee_estimee"])
            if h is None or h <= t + 60 * self.r["horizon_min"]:
                garde.append(p)
        ajouter(os.path.join(DONNEES, "bus_%s.csv.gz" % jour), CHAMPS, garde)
        neufs = {(p["ligne"], p["sens"], p["arret"], p["nom"]) for p in tout} - self.arrets
        if neufs:
            self.arrets |= neufs
            with open(os.path.join(DONNEES, "arrets_vus.csv"), "w", newline="", encoding="utf-8") as f:
                csv.writer(f).writerows([("ligne", "sens", "arret", "nom")] + sorted(self.arrets))
        return len(tout), len(garde), len({p["ligne"] for p in tout})

    def un_releve(self):
        """Fait un relevé ; renvoie les secondes à attendre avant le suivant."""
        api, ref, pause = self.choix()
        if not self.compteur.prendre(api):
            journal("plafond du jour atteint pour %s, reprise demain" % api)
            return 900
        t = time.time()
        try:
            charge, octets, _ = appeler(self.cle, api, ref)
            n, g, nl = self.ecrire(charge, t)
            self.echecs = 0
            journal("%s : %d passages, %d gardés, %d lignes, %.1f Mo" % (api, n, g, nl, octets / 1e6))
        except urllib.error.HTTPError as e:
            journal("ERREUR %s : HTTP %d" % (api, e.code))
            if e.code == 429:
                return 900
            if e.code == 401:
                sys.exit("PRIM refuse la clé. Refais : python3 collecteur_bus.py cle")
            self.echec(api)
        except (OSError, socket.timeout, ValueError, KeyError, AttributeError, TypeError, EOFError) as e:
            journal("ERREUR %s : %s %s" % (api, type(e).__name__, e))
            if not isinstance(e, urllib.error.URLError):
                self.echec(api)
        return max(5, pause - (time.time() - t))

    def echec(self, api):
        self.echecs += 1
        if api == "estimated-timetable" and self.echecs >= 3 and self.r["mode"] == "auto":
            self.repli_jusqua, self.echecs = time.time() + 3600, 0
            journal("requête globale en échec : repli d'une heure sur les lignes prioritaires")


def journal(texte):
    m = "%s %s" % (dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"), texte)
    print(m, flush=True)
    with open(os.path.join(DONNEES, "journal.txt"), "a", encoding="utf-8") as f:
        f.write(m + "\n")


def collecter():
    os.makedirs(DONNEES, exist_ok=True)
    verrou = open(os.path.join(DONNEES, "verrou"), "w")
    try:
        fcntl.flock(verrou, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        sys.exit("Une collecte tourne déjà sur ce Mac.")
    x = Releveur(lire_cle())
    r = x.r
    journal("collecte démarrée, de %s à %s. Ctrl-C pour arrêter." % (r["debut"], r["fin"]))
    dernier = time.time()
    try:
        while True:
            if time.time() - dernier > 600:
                journal("trou de %d min (Mac en veille ou réseau coupé ?)" % ((time.time() - dernier) / 60))
            if r["debut"] <= dt.datetime.now().strftime("%H:%M") < r["fin"]:
                attente = x.un_releve()
            else:
                attente = 30
            dernier = time.time() + (attente if attente > 600 else 0)
            time.sleep(attente)
    except KeyboardInterrupt:
        journal("collecte arrêtée")


# ---------- vérification ----------

def verifier():
    os.makedirs(DONNEES, exist_ok=True)
    cle, r = lire_cle(), reglages()
    noms = {x["ref"]: x["ligne"] for x in lignes()}
    compteur = Compteur(r["plafond_requetes_par_jour"])
    for api, ref in (("estimated-timetable", "ALL"), ("requete-ligne", next(iter(noms)))):
        print("\n== %s ==" % api)
        if not compteur.prendre(api):
            print("plafond du jour déjà atteint")
            continue
        t = time.time()
        try:
            charge, octets, quota = appeler(cle, api, ref)
        except urllib.error.HTTPError as e:
            print("refusé : HTTP %d (401 : clé, 403 : API non autorisée pour ce compte, 429 : quota)" % e.code)
            continue
        except (OSError, ValueError) as e:
            print("échec : %s %s" % (type(e).__name__, e))
            continue
        print("réponse en %.0f s, %.1f Mo téléchargés" % (time.time() - t, octets / 1e6))
        if api == "estimated-timetable":
            h = [int(a) * 60 + int(b) for a, b in (r[k].split(":") for k in ("debut", "fin"))]
            n = (h[1] - h[0]) * 60 // r["intervalle_globale_s"]
            print("soit environ %d requêtes et %.1f Go par jour avec les réglages actuels" % (n, n * octets / 1e9))
        print("quota annoncé :", quota or "non indiqué par l'API")
        cs = list(courses(charge, noms))
        ps = list(passages(cs, "", noms))
        par = collections.Counter(p["ligne"] for p in ps)
        print("passages par ligne :", dict(par) or "aucun")
        if api == "estimated-timetable":
            print("lignes sans aucun passage :", [n for n in noms.values() if n not in par] or "aucune")
        for c in CHAMPS[7:11]:
            print("  %-16s rempli %d fois sur %d" % (c, sum(bool(p[c]) for p in ps), len(ps)))
        nom = "echantillon_%s_%s.json.gz" % (api, dt.datetime.now().strftime("%Y%m%d_%H%M"))
        with gzip.open(os.path.join(DONNEES, nom), "wt", encoding="utf-8") as f:
            json.dump(cs, f, ensure_ascii=False)
        print("échantillon gardé : donnees/" + nom)


# ---------- analyse ----------

SAUT, FRAICHEUR, DOUBLON = 240, 180, 30


def lire_gz(chemin):
    """Lit un fichier du jour ; garde ce qui est lisible si la fin est abîmée."""
    b = io.StringIO()
    try:
        with gzip.open(chemin, "rt", encoding="utf-8", newline="") as f:
            for l in f:
                b.write(l)
    except (EOFError, OSError):
        print("fin de fichier abîmée, le reste est gardé :", os.path.basename(chemin))
    b.seek(0)
    return csv.DictReader(b)


def reconstituer(rangs):
    """Une heure de passage par bus et par arrêt.

    Le numéro de course de la RATP est un compteur propre à chaque arrêt, pas un bus :
    il ne sert qu'à suivre un même passage d'un relevé à l'autre, au même arrêt."""
    suivi, bilan = collections.defaultdict(list), collections.Counter()
    for r in rangs:
        h = heure(r["depart_estime"]) or heure(r["arrivee_estimee"])
        t = heure(r["releve"])
        if h is None or t is None:
            continue
        if r["statut"].lower() in ("cancelled", "missed"):
            bilan["supprimes"] += 1
            continue
        s = suivi[(r["ligne"], r["sens"], r["arret"], r["course"])]
        # même numéro, heure qui bondit alors que le bus allait passer : c'est un autre bus
        nouveau = s and h - s[-1]["h"] > SAUT and s[-1]["h"] - s[-1]["vu"] <= FRAICHEUR
        bilan["numeros_reutilises"] += bool(nouveau)
        if not s or nouveau:
            s.append({"h": h, "vu": t, "debut": t, "quai": 0})
        p = s[-1]
        p["h"], p["vu"], p["quai"] = h, t, p["quai"] or int(r["a_quai"] or 0)
    par = collections.defaultdict(list)
    for (l, _, a, _), s in suivi.items():
        for p in s:
            if p["h"] - p["vu"] > FRAICHEUR:
                bilan["perdus_de_vue"] += 1
            else:
                par[(l, a)].append(p)
    for k, v in par.items():
        v.sort(key=lambda p: p["h"])
        g = []
        for p in v:
            q = g[-1] if g else None
            if q and p["h"] - q["h"] < DOUBLON and (p["debut"] > q["vu"] or q["debut"] > p["vu"]):
                bilan["doublons"] += 1
                if p["vu"] > q["vu"]:
                    g[-1] = p
            else:
                g.append(p)
        par[k] = g
        bilan["passages"] += len(g)
    return par, bilan


def apparier(X, Y, m):
    """Associe les départs de deux arrêts qui se suivent, dans l'ordre et sans dépassement."""
    bas, haut = m / (50 / 3.6), m / (4 / 3.6) + 60
    seuls = []
    for x in X:
        c = [y - x for y in Y if bas <= y - x <= haut]
        if len(c) == 1:
            seuls.append(c[0])
    typ = statistics.median(seuls) if len(seuls) >= 5 else m / (12 / 3.6)
    S, n, k = 300, len(X), len(Y)
    C = [[S * j for j in range(k + 1)]] + [[S * (i + 1)] + [0] * k for i in range(n)]
    P = [[0] * (k + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        for j in range(1, k + 1):
            d = Y[j - 1] - X[i - 1]
            o = [(C[i - 1][j] + S, 1), (C[i][j - 1] + S, 2)]
            if bas <= d <= haut:
                o.append((C[i - 1][j - 1] + abs(d - typ), 3))
            C[i][j], P[i][j] = min(o)
    i, j, res = n, k, []
    while i and j:
        if P[i][j] == 3:
            i, j = i - 1, j - 1
            res.append((X[i], Y[j] - X[i]))
        elif P[i][j] == 1:
            i -= 1
        else:
            j -= 1
    return res[::-1]


def type_jour(j, vacances):
    if any(a <= j.isoformat() <= b for a, b in vacances):
        return "vacances"
    return ("samedi", "dimanche")[j.weekday() - 5] if j.weekday() >= 5 else "semaine"


def analyser():
    fichiers = sorted(glob.glob(os.path.join(DONNEES, "bus_*.csv.gz")))
    if not fichiers:
        sys.exit("Aucune donnée collectée.")
    with open(os.path.join(ICI, "paires_arrets.csv"), encoding="utf-8-sig") as f:
        paires = list(csv.DictReader(f))
    vac, detail, total = reglages()["vacances"], [], collections.Counter()
    for fic in fichiers:
        jour = dt.date.fromisoformat(os.path.basename(fic)[4:14])
        par, bilan = reconstituer(lire_gz(fic))
        n = 0
        for p in paires:
            cx, cy = [(p["ligne"], "STIF:StopPoint:Q:%s:" % p[k]) for k in ("arret_depart", "arret_arrivee")]
            X, Y = [[q["h"] for q in par.get(c, [])] for c in (cx, cy)]
            for x, d in apparier(X, Y, float(p["metres"])) if X and Y else []:
                n += 1
                detail.append([jour.isoformat(), type_jour(jour, vac), p["ligne"], p["sens"], p["arret_depart"],
                               p["arret_arrivee"], p["metres"],
                               dt.datetime.fromtimestamp(x).strftime("%H:%M:%S"), round(d)])
        total.update(bilan)
        print(jour, dict(bilan), "temps entre arrêts :", n)
    with open(os.path.join(DONNEES, "temps_entre_arrets.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["jour", "type_jour", "ligne", "sens", "arret_depart", "arret_arrivee", "metres", "heure", "secondes"])
        w.writerows(detail)
    G = collections.defaultdict(list)
    for d in detail:
        G[(d[1],) + tuple(d[2:7]) + (int(d[7][:2]),)].append(d[8])
    with open(os.path.join(DONNEES, "synthese_par_heure.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["type_jour", "ligne", "sens", "arret_depart", "arret_arrivee", "metres", "heure",
                    "nombre", "mediane_s", "quart_rapide_s", "quart_lent_s", "km_h"])
        for k, v in sorted(G.items()):
            q = statistics.quantiles(v, n=4) if len(v) > 1 else [v[0]] * 3
            med = statistics.median(v)
            w.writerow(list(k) + [len(v), round(med), round(q[0]), round(q[2]), round(float(k[5]) / med * 3.6, 1)])
    print("Écrit : donnees/temps_entre_arrets.csv (%d) et donnees/synthese_par_heure.csv (%d)" % (len(detail), len(G)))


def main():
    actions = {"cle": enregistrer_cle, "verifier": verifier, "collecter": collecter, "analyser": analyser}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        sys.exit(__doc__)
    actions[sys.argv[1]]()


if __name__ == "__main__":
    main()
