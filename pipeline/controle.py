#!/usr/bin/env python3
"""Contrôle rejouable du projet simulateur d'Aubervilliers.

Usage, depuis la racine du projet (simulateur-aubervilliers/) :
    python3 pipeline/controle.py

Vérifie, sans rien modifier :
- la présence des fichiers référencés par les README et les veilles ;
- la concordance ligne par ligne de pipeline/export/axes.csv et .json ;
- les statuts valides (mesuré / estimé / manquant) ;
- la règle « manquant jamais zéro » (vide en CSV, null en JSON) ;
- source, date et méthode renseignées pour tout axe mesuré ;
- les en-têtes et valeurs des CSV de collecte et d'alertes ;
- la syntaxe des scripts Python du projet.

Code de sortie 0 si tout passe, 1 sinon. Bibliothèque standard uniquement.
"""

import ast
import csv
import json
import sys
from datetime import date
from pathlib import Path

RACINE = Path(__file__).resolve().parent.parent
PIPELINE = RACINE / "pipeline"

# Fichiers du pipeline : requis partout, y compris dans un clone GitHub.
FICHIERS_REQUIS = [
    "pipeline/README.md",
    "pipeline/inventaire-mesure-estime-manquant.md",
    "pipeline/landy-rd20-etat-des-lieux.md",
    "pipeline/tomtom-move-conditions.md",
    "pipeline/controle.py",
    "pipeline/export/README.md",
    "pipeline/export/axes.csv",
    "pipeline/export/axes.json",
    "pipeline/collecte/SOURCES.md",
    "pipeline/collecte/collecte_comptages.py",
    "pipeline/collecte/comptages.csv",
    "pipeline/alertes/README.md",
    "pipeline/alertes/axes-surveilles.csv",
    "pipeline/ma-rue/modele-fiche.md",
    "pipeline/ma-rue/fiche-rue-du-landy.md",
    "pipeline/ma-rue/fiche-avenue-jean-jaures.md",
]

# Fichiers de l'environnement local de Muse, non publiés sur GitHub :
# signalés en info quand ils sont absents, jamais en erreur.
FICHIERS_LOCAUX = [
    "comptages-drieat-2022-2024-aubervilliers.csv",
    "plan-requetes-tomtom-move.md",
    "archive_bus_prim.py",
    "integration-bus-prim-simulateur.zip",
    "paquet-integration-bus/LISEZ-MOI.md",
]

STATUTS_VALIDES = {"mesuré", "estimé", "manquant"}
COLONNES_EXPORT = [
    "axe", "statut", "valeur_veh_jour", "sens", "source",
    "date", "methode", "incertitude", "prochaine_source",
]

erreurs = []
infos = []


def erreur(message):
    erreurs.append(message)


def info(message):
    infos.append(message)


def lire_csv(chemin):
    with chemin.open(newline="", encoding="utf-8-sig") as flux:
        lecteur = csv.DictReader(flux)
        return lecteur.fieldnames or [], list(lecteur)


def controle_fichiers():
    for relatif in FICHIERS_REQUIS:
        if not (RACINE / relatif).is_file():
            erreur(f"Fichier référencé absent : {relatif}")
    absents = [r for r in FICHIERS_LOCAUX if not (RACINE / r).is_file()]
    if absents:
        info(
            "Fichiers locaux non publiés absents (normal hors de "
            f"l'environnement de Muse) : {', '.join(absents)}"
        )
    if not (RACINE / "donnees-bus").is_dir():
        info("donnees-bus/ absent (archivage bus PRIM en pause, attendu).")
    elif not any((RACINE / "donnees-bus").iterdir()):
        info("donnees-bus/ est vide (archivage bus PRIM en pause, attendu).")


def controle_export():
    chemin_csv = PIPELINE / "export" / "axes.csv"
    chemin_json = PIPELINE / "export" / "axes.json"
    if not (chemin_csv.is_file() and chemin_json.is_file()):
        return
    entetes, lignes_csv = lire_csv(chemin_csv)
    if entetes != COLONNES_EXPORT:
        erreur(f"export/axes.csv : en-têtes inattendus {entetes}")
    try:
        lignes_json = json.loads(chemin_json.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        erreur(f"export/axes.json : JSON invalide ({exc})")
        return
    if not isinstance(lignes_json, list):
        erreur("export/axes.json : la racine doit être une liste")
        return
    if len(lignes_csv) != len(lignes_json):
        erreur(
            f"Export : {len(lignes_csv)} lignes CSV contre "
            f"{len(lignes_json)} lignes JSON"
        )
        return

    erreurs_avant = len(erreurs)
    axes_vus = set()
    compteurs = {statut: 0 for statut in STATUTS_VALIDES}
    for numero, (ligne_csv, ligne_json) in enumerate(
        zip(lignes_csv, lignes_json), start=2
    ):
        axe = (ligne_csv.get("axe") or "").strip()
        if not axe:
            erreur(f"Export ligne {numero} : axe vide")
            continue
        if axe in axes_vus:
            erreur(f"Export : axe en double « {axe} »")
        axes_vus.add(axe)

        statut = (ligne_csv.get("statut") or "").strip()
        if statut not in STATUTS_VALIDES:
            erreur(f"Export « {axe} » : statut invalide « {statut} »")
        else:
            compteurs[statut] += 1

        valeur_csv = (ligne_csv.get("valeur_veh_jour") or "").strip()
        valeur_json = ligne_json.get("valeur_veh_jour")
        if valeur_csv == "":
            if valeur_json is not None:
                erreur(f"Export « {axe} » : valeur vide en CSV, {valeur_json!r} en JSON")
        else:
            try:
                nombre = float(valeur_csv)
            except ValueError:
                erreur(f"Export « {axe} » : valeur non numérique « {valeur_csv} »")
                nombre = None
            if nombre is not None:
                if nombre == 0:
                    erreur(f"Export « {axe} » : valeur zéro interdite (manquant = vide/null)")
                if valeur_json != nombre and valeur_json != int(nombre):
                    erreur(
                        f"Export « {axe} » : valeur CSV {valeur_csv} "
                        f"contre JSON {valeur_json!r}"
                    )
        if statut == "manquant" and (valeur_csv != "" or valeur_json is not None):
            erreur(f"Export « {axe} » : statut manquant avec une valeur")
        if statut == "mesuré":
            for champ in ("source", "date", "methode"):
                if not (ligne_csv.get(champ) or "").strip():
                    erreur(f"Export « {axe} » : mesuré sans {champ}")

        for champ in COLONNES_EXPORT:
            if champ == "valeur_veh_jour":
                continue
            if (ligne_csv.get(champ) or "") != (ligne_json.get(champ) or ""):
                erreur(
                    f"Export « {axe} », champ {champ} : CSV "
                    f"« {ligne_csv.get(champ)} » contre JSON "
                    f"« {ligne_json.get(champ)} »"
                )
    concordance = (
        "CSV et JSON concordent"
        if len(erreurs) == erreurs_avant
        else "divergences signalées ci-dessous"
    )
    info(
        f"Export : {len(lignes_csv)} axes "
        f"({compteurs['mesuré']} mesurés, {compteurs['estimé']} estimé(s), "
        f"{compteurs['manquant']} manquants), {concordance}."
    )


def controle_collecte():
    chemin = PIPELINE / "collecte" / "comptages.csv"
    if not chemin.is_file():
        return
    entetes, lignes = lire_csv(chemin)
    attendues = {
        "axe", "valeur_tmjo_veh_jour_ouvre", "valeur_tmj_veh_jour",
        "sens", "source", "date_debut", "date_fin", "methode",
    }
    if not attendues.issubset(set(entetes)):
        erreur(f"collecte/comptages.csv : colonnes manquantes {attendues - set(entetes)}")
    for numero, ligne in enumerate(lignes, start=2):
        for champ in ("valeur_tmjo_veh_jour_ouvre", "valeur_tmj_veh_jour"):
            valeur = (ligne.get(champ) or "").strip()
            if valeur == "":
                continue
            try:
                if float(valeur) <= 0:
                    erreur(f"Collecte ligne {numero} : {champ} = {valeur} (zéro interdit)")
            except ValueError:
                erreur(f"Collecte ligne {numero} : {champ} non numérique « {valeur} »")
        if (ligne.get("valeur_tmjo_veh_jour_ouvre") or "").strip():
            for champ in ("source", "date_debut", "methode"):
                if not (ligne.get(champ) or "").strip():
                    erreur(f"Collecte ligne {numero} : valeur sans {champ}")
    info(f"Collecte : {len(lignes)} postes normalisés.")


def controle_alertes():
    chemin = PIPELINE / "alertes" / "axes-surveilles.csv"
    if not chemin.is_file():
        return
    entetes, lignes = lire_csv(chemin)
    attendues = {
        "axe", "etat_connu", "etat_date", "echeance",
        "sources_a_reverifier", "critere_alerte", "qualification_transit",
    }
    if not attendues.issubset(set(entetes)):
        erreur(f"alertes/axes-surveilles.csv : colonnes manquantes {attendues - set(entetes)}")
    for numero, ligne in enumerate(lignes, start=2):
        for champ in ("axe", "etat_connu", "sources_a_reverifier", "critere_alerte"):
            if not (ligne.get(champ) or "").strip():
                erreur(f"Alertes ligne {numero} : {champ} vide")
        etat_date = (ligne.get("etat_date") or "").strip()
        try:
            date.fromisoformat(etat_date)
        except ValueError:
            erreur(f"Alertes ligne {numero} : etat_date invalide « {etat_date} »")
    info(f"Alertes : {len(lignes)} axes surveillés avec état daté.")


def controle_scripts():
    scripts = sorted(RACINE.rglob("*.py"))
    for script in scripts:
        if "__pycache__" in script.parts:
            continue
        try:
            ast.parse(script.read_text(encoding="utf-8"), filename=str(script))
        except SyntaxError as exc:
            erreur(f"Syntaxe Python : {script.relative_to(RACINE)} ({exc})")
    info(f"Scripts Python : {len(scripts)} fichiers, syntaxe vérifiée.")


def main():
    controle_fichiers()
    controle_export()
    controle_collecte()
    controle_alertes()
    controle_scripts()

    for message in infos:
        print(f"  {message}")
    if erreurs:
        print(f"\nÉCHEC : {len(erreurs)} problème(s)")
        for message in erreurs:
            print(f"  - {message}")
        return 1
    print("\nOK : tous les contrôles passent.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
