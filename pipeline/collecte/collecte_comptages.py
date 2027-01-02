#!/usr/bin/env python3
"""Collecte automatique des comptages publics couvrant Aubervilliers.

Source accessible sans clé : jeu DRIEAT « Trafic routier moyen journalier
des véhicules légers et poids lourds en Île-de-France (2022-2024) »
(data.gouv.fr, Licence Ouverte 2.0), qui agrège les comptages des
gestionnaires de voirie, dont le Département de la Seine-Saint-Denis
(CD93), la DiRIF et la Ville de Paris. Aucun open data comptages direct
CD93 / Plaine Commune / Ville d'Aubervilliers n'a été retrouvé le
1er janvier 2027 (voir SOURCES.md) : les données CD93 n'arrivent dans ce jeu
que via cette agrégation DRIEAT.

Le script télécharge l'archive shapefile (Atom), lit le DBF en
bibliothèque standard, filtre la boîte englobante d'Aubervilliers et
normalise en CSV : axe, valeur, sens, source, date, méthode.
Chaque passage est journalisé (journal.log) et comparé au passage
précédent : seules les nouveautés/modifications sont signalées.

Usage : python3 collecte_comptages.py [--bbox lon_min,lat_min,lon_max,lat_max]
Sorties (à côté du script) : comptages.csv, journal.log
Aucune clé API, aucune écriture hors de ce dossier.
"""
import argparse
import csv
import hashlib
import io
import json
import struct
import sys
import urllib.request
import zipfile
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATASET_API = ("https://www.data.gouv.fr/api/1/datasets/"
               "trafic-routier-moyen-journalier-des-vehicules-legers-et-"
               "poids-lourds-en-ile-de-france-2022-2024-1/")
ATOM_URL = ("https://atom.geo-ide.developpement-durable.gouv.fr/"
            "atomArchive/GetResource?"
            "id=bbaa9a88-7aac-4ff4-aa76-b73160ac9e71&dataType=dataset")
# Boîte englobante large d'Aubervilliers et de ses axes de cadre
# (périphérique sud, A1 ouest, A86 nord, Jean-Jaurès).
BBOX_DEFAUT = (2.34, 48.895, 2.41, 48.935)

# Correspondance route -> axe de l'inventaire, quand elle est sûre.
AXES = {
    "RN 2": "Avenue Jean-Jaurès (RD932)",
    "A1": "Périphérique sud / A1 / A86 (cadre)",
    "A86": "Périphérique sud / A1 / A86 (cadre)",
}


def journal(message):
    ligne = f"{datetime.now(timezone.utc).isoformat(timespec='seconds')} {message}"
    print(ligne)
    with open(HERE / "journal.log", "a", encoding="utf-8") as f:
        f.write(ligne + "\n")


def telecharger(url):
    req = urllib.request.Request(
        url, headers={"User-Agent": "pipeline-aubervilliers/1.0 (collecte comptages publics)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read()


def lire_dbf(donnees):
    """Lit un DBF dBase III en bibliothèque standard -> liste de dicts."""
    nrec, = struct.unpack("<I", donnees[4:8])
    hlen, = struct.unpack("<H", donnees[8:10])
    rlen, = struct.unpack("<H", donnees[10:12])
    champs, off = [], 32
    while donnees[off] != 0x0D:
        nom = donnees[off:off + 11].split(b"\0")[0].decode("ascii", "ignore")
        champs.append((nom, donnees[off + 16]))
        off += 32
    lignes = []
    for i in range(nrec):
        rec = donnees[hlen + i * rlen: hlen + (i + 1) * rlen]
        pos, ligne = 1, {}
        for nom, longueur in champs:
            ligne[nom] = rec[pos:pos + longueur].decode("utf-8", "ignore").strip()
            pos += longueur
        lignes.append(ligne)
    return lignes


def nombre(valeur):
    try:
        return round(float(valeur))
    except (TypeError, ValueError):
        return ""  # champs masqués « **** » dans la source : jamais zéro


def date_iso(valeur):
    v = (valeur or "").strip()
    return f"{v[:4]}-{v[4:6]}-{v[6:8]}" if len(v) == 8 and v.isdigit() else v


def normaliser(lignes, bbox):
    lon_min, lat_min, lon_max, lat_max = bbox
    sortie = []
    for r in lignes:
        try:
            x, y = float(r["x"]), float(r["y"])
        except (TypeError, ValueError):
            continue
        if not (lon_min <= x <= lon_max and lat_min <= y <= lat_max):
            continue
        route = r.get("route_ou_r", "").strip()
        adresse = r.get("adresse", "").strip()
        proprietaire = r.get("proprietai", "").strip()
        axe = AXES.get(route)
        if axe is None and proprietaire == "VDP_BP":
            axe = "Périphérique sud / A1 / A86 (cadre)"
        if axe is None:
            axe = " ".join(p for p in [route, adresse, r.get("commune", "")] if p).strip()
        sens = r.get("sens_lettr", "").strip() or r.get("direction", "").strip() \
            or r.get("sens", "").strip()
        campagne = r.get("campagne", "").strip()
        methode = ("Capteurs permanents" if campagne.startswith("Perm")
                   else "Comptage temporaire directionnel")
        sortie.append({
            "axe": axe,
            "valeur_tmjo_veh_jour_ouvre": nombre(r.get("tmjo")),
            "valeur_tmj_veh_jour": nombre(r.get("tmj")),
            "sens": sens,
            "source": (f"DRIEAT, Trafic routier moyen journalier en "
                       f"Île-de-France 2022-2024 (data.gouv.fr, Licence "
                       f"Ouverte 2.0), gestionnaire {proprietaire}, "
                       f"poste {r.get('id_unique', '')}"),
            "date_debut": date_iso(r.get("date_debut")),
            "date_fin": date_iso(r.get("date_fin")),
            "methode": methode,
            "commune": r.get("commune", "").strip(),
            "route": route,
            "adresse": adresse,
            "id_unique": r.get("id_unique", "").strip(),
        })
    sortie.sort(key=lambda d: (d["axe"], d["id_unique"]))
    return sortie


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bbox", default=",".join(str(v) for v in BBOX_DEFAUT),
                        help="lon_min,lat_min,lon_max,lat_max")
    args = parser.parse_args()
    bbox = tuple(float(v) for v in args.bbox.split(","))
    assert len(bbox) == 4

    # 1. Métadonnées data.gouv : licence et date de mise à jour du jeu.
    try:
        meta = json.loads(telecharger(DATASET_API))
        journal(f"Jeu DRIEAT : licence={meta.get('license')} "
                f"dernière modification={meta.get('last_modified')}")
    except Exception as e:
        journal(f"ERREUR métadonnées data.gouv : {e}")
        return 1

    # 2. Téléchargement de l'archive shapefile (sans clé).
    try:
        archive = telecharger(ATOM_URL)
    except Exception as e:
        journal(f"ERREUR téléchargement Atom : {e}")
        return 1
    empreinte = hashlib.sha256(archive).hexdigest()[:16]
    journal(f"Archive téléchargée : {len(archive)} octets, sha256[:16]={empreinte}")

    # 3. Lecture DBF + filtrage Aubervilliers + normalisation.
    with zipfile.ZipFile(io.BytesIO(archive)) as z:
        noms = [n for n in z.namelist() if n.endswith(".dbf")]
        if not noms:
            journal("ERREUR : aucun .dbf dans l'archive")
            return 1
        lignes = lire_dbf(z.read(noms[0]))
    journal(f"Points de comptage dans le jeu complet : {len(lignes)}")
    sortie = normaliser(lignes, bbox)
    journal(f"Points retenus dans la boîte Aubervilliers {bbox} : {len(sortie)}")

    # 4. Écriture CSV + comparaison au passage précédent.
    chemin = HERE / "comptages.csv"
    ancien = chemin.read_text(encoding="utf-8") if chemin.exists() else None
    tampon = io.StringIO()
    champs = list(sortie[0].keys()) if sortie else []
    w = csv.DictWriter(tampon, fieldnames=champs, lineterminator="\n")
    w.writeheader()
    w.writerows(sortie)
    nouveau = tampon.getvalue()
    chemin.write_text(nouveau, encoding="utf-8")
    if ancien is None:
        journal("Premier passage : comptages.csv créé, pas de comparaison.")
    elif ancien == nouveau:
        journal("Aucun changement depuis le passage précédent.")
    else:
        ids_anciens = {l.split(",")[-1].strip() for l in ancien.splitlines()[1:]}
        ids_nouveaux = {d["id_unique"] for d in sortie}
        journal(f"CHANGEMENT : {len(ids_nouveaux - ids_anciens)} nouveau(x) poste(s), "
                f"{len(ids_anciens - ids_nouveaux)} poste(s) disparu(s) ; "
                "détail à vérifier avant de intégrer à l'inventaire.")
    par_gestionnaire = {}
    for d in sortie:
        g = d["source"].split("gestionnaire ")[-1].split(",")[0]
        par_gestionnaire[g] = par_gestionnaire.get(g, 0) + 1
    journal(f"Répartition par gestionnaire : {par_gestionnaire}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
