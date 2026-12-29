"""Essais sans réseau PRIM et sans clé : python3 tests/test_collecteur.py"""
import collections, contextlib, csv, datetime as dt, gzip, http.server, io, json, os, random, shutil, statistics, sys, tempfile, threading, unittest
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(ICI))
import collecteur_bus as c

CLE = "cle-de-test-secrete"


def iso(t):
    return dt.datetime.fromtimestamp(t, dt.timezone.utc).isoformat(timespec="milliseconds")


class Faux(http.server.BaseHTTPRequestHandler):
    code, corps, vus = 200, {}, []

    def do_GET(self):
        Faux.vus.append((self.path, self.headers.get("apikey")))
        self.send_response(Faux.code)
        if Faux.code == 302:
            self.send_header("Location", "/ailleurs")
        b = gzip.compress(json.dumps(Faux.corps).encode())
        self.send_header("Content-Encoding", "gzip")
        self.send_header("X-RateLimit-Remaining-Day", "999")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def log_message(self, *a):
        pass


class Essais(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        c.DONNEES = self.d
        self.s = http.server.HTTPServer(("127.0.0.1", 0), Faux)
        threading.Thread(target=self.s.serve_forever, daemon=True).start()
        c.BASE = "http://127.0.0.1:%d/marketplace" % self.s.server_port
        Faux.code, Faux.vus = 200, []
        Faux.corps = json.load(open(os.path.join(ICI, "exemple-reponse-150.json")))
        self.sortie = io.StringIO()

    def tearDown(self):
        self.s.shutdown(); self.s.server_close(); shutil.rmtree(self.d)

    def releve(self, x):
        with contextlib.redirect_stdout(self.sortie):
            return x.un_releve()

    def test_vraie_reponse(self):
        for l, n in (("150", 78), ("173", 113)):
            ch = json.load(open(os.path.join(ICI, "exemple-reponse-%s.json" % l)))
            noms = {x["ref"]: x["ligne"] for x in c.lignes()}
            p = list(c.passages(c.courses(ch, noms), "r", noms))
            self.assertEqual((len(p), {q["ligne"] for q in p}), (n, {l}))
            self.assertTrue(all(q["depart_estime"] and q["arret"] and q["nom"] for q in p))

    def test_releve_quota_et_cle(self):
        x = c.Releveur(CLE); x.compteur.plafond = 2
        self.assertLessEqual(self.releve(x), 90)
        self.assertEqual(Faux.vus[0], ("/marketplace/estimated-timetable?LineRef=ALL", CLE))
        self.releve(x); self.assertEqual(self.releve(x), 900)
        y = c.Releveur(CLE); y.compteur.plafond = 2      # redémarrage : le compte continue
        self.assertEqual(self.releve(y), 900); self.assertEqual(len(Faux.vus), 2)
        for f in os.listdir(self.d):
            b = open(os.path.join(self.d, f), "rb").read()
            self.assertNotIn(CLE.encode(), gzip.decompress(b) if f.endswith("gz") else b)
        self.assertNotIn(CLE, self.sortie.getvalue())

    def test_pannes(self):
        x = c.Releveur(CLE); Faux.code = 429; self.assertEqual(self.releve(x), 900)
        Faux.code = 302; self.releve(x)
        self.assertFalse(any("ailleurs" in v[0] for v in Faux.vus))
        Faux.code = 503; self.releve(x); self.releve(x); Faux.code = 200
        self.releve(x); self.assertIn("requete-ligne", Faux.vus[-1][0])
        Faux.corps = {"message": "x"}; self.releve(x); Faux.corps = []; self.releve(x)
        Faux.code = 401
        with self.assertRaises(SystemExit):
            self.releve(x)

    def test_fichier_coupe(self):
        x = c.Releveur(CLE); self.releve(x); self.releve(x)
        f = [os.path.join(self.d, n) for n in os.listdir(self.d) if n.startswith("bus_")][0]
        entier = len(list(c.lire_gz(f)))
        with open(f, "r+b") as g:
            g.truncate(os.path.getsize(f) - 40)
        with contextlib.redirect_stdout(self.sortie):
            self.assertGreaterEqual(len(list(c.lire_gz(f))), entier // 2)

    def test_bout_en_bout(self):
        """17 h simulées, numéros de course façon RATP (compteur par arrêt), bus groupés, bus invisibles."""
        r = random.Random(1); jour = dt.datetime(2027, 1, 5)
        P = [p for p in csv.DictReader(open(os.path.join(c.ICI, "paires_arrets.csv"))) if p["ligne"] == "150" and p["sens"] == "0"]
        A = [P[0]["arret_depart"]] + [p["arret_arrivee"] for p in P]
        self.assertTrue(all(a["arret_arrivee"] == b["arret_depart"] for a, b in zip(P, P[1:])))
        H = {a: [] for a in A}; vrai = {}
        t = jour.timestamp() + 5 * 3600; k = 0
        while t < jour.timestamp() + 22 * 3600:
            k += 1; h = t; dernier = {}
            for i, a in enumerate(A):
                if i:
                    pointe = 1.6 if 7 <= (h - jour.timestamp()) / 3600 < 10 else 1
                    d = float(P[i - 1]["metres"]) / 4.2 * pointe * r.uniform(.8, 1.3)
                    h2 = max(h + d, max(H[a], default=0) + 25); vrai[(A[i - 1], round(h))] = h2 - h; h = h2
                H[a].append(h)
            t += r.choice([90, 420, 600, 720, 840])
        cache = {(a, i) for a in A for i in range(k) if r.random() < .03}   # passages jamais annoncés
        x = c.Releveur(CLE); s = jour.timestamp() + 5.5 * 3600
        while s < jour.timestamp() + 21.5 * 3600:
            G = collections.defaultdict(list)
            for n, a in enumerate(A):
                for i in [i for i, h in enumerate(H[a]) if h > s - 15 and (a, i) not in cache][:2]:
                    err = r.gauss(0, max(4, .06 * (H[a][i] - s)))
                    G[i + 3 * n].append({"StopPointRef": {"value": "STIF:StopPoint:Q:%s:" % a}, "ExpectedDepartureTime": iso(H[a][i] + err), "VehicleAtStop": H[a][i] - s < 10})
            V = [{"LineRef": {"value": "STIF:Line::C01174:"}, "DirectionRef": {"value": "Retour"}, "DatedVehicleJourneyRef": {"value": "C%d" % i}, "EstimatedCalls": {"EstimatedCall": e}} for i, e in G.items()]
            x.ecrire({"Siri": {"ServiceDelivery": {"EstimatedTimetableDelivery": [{"EstimatedJourneyVersionFrame": [{"EstimatedVehicleJourney": V}]}]}}}, s)
            s += 90
        with contextlib.redirect_stdout(self.sortie):
            c.analyser()
        D = list(csv.DictReader(open(os.path.join(self.d, "temps_entre_arrets.csv"))))
        attendu = sum(5.6 * 3600 < h - jour.timestamp() < 21.3 * 3600 for (a, h) in vrai)
        ecarts = []
        for d in D:
            h = dt.datetime.fromisoformat(d["jour"] + "T" + d["heure"]).timestamp()
            a, hv = min((q for q in vrai if q[0] == d["arret_depart"]), key=lambda q: abs(q[1] - h))
            ecarts.append(int(d["secondes"]) - vrai[(a, hv)])
        res = dict(trouves=len(D), attendus=attendu, biais_s=round(statistics.mean(ecarts), 1), ecart_median_s=statistics.median(map(abs, ecarts)), faux_60s=sum(abs(e) > 60 for e in ecarts))
        print("\nsimulation :", res, self.sortie.getvalue().strip())
        self.assertGreater(len(D), .85 * attendu); self.assertLess(abs(res["biais_s"]), 4)
        self.assertLess(res["ecart_median_s"], 15); self.assertLess(res["faux_60s"], .03 * len(D))
        self.assertTrue(all(d["type_jour"] == "semaine" for d in D))


if __name__ == "__main__":
    unittest.main()
