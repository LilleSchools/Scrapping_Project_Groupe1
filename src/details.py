"""Extrait les 22 colonnes de chaque annonce Beneteau de boat24.com.

Utilisation, depuis le dossier du projet :
    python src/details.py 5     5 nouvelles annonces (premier test)
    python src/details.py 20    20 nouvelles annonces
    python src/details.py       toutes les annonces restantes

Les annonces déjà enregistrées sont sautées : on peut arrêter le script
avec Ctrl + C, puis le relancer sans rien perdre.
"""
import csv
import random
import re
import sys
import time
from datetime import date
from pathlib import Path

import requests
from bs4 import BeautifulSoup

LIENS = Path("data/brut/les_liens.csv")
SORTIE = Path("data/brut/annonces_brut.csv")
ERREURS = Path("data/brut/erreurs.csv")
PAUSE = 3  # secondes entre deux annonces
ENTETES = {"User-Agent": "Projet etudiant Master MIASHS - Universite de Lille"}

COLONNES = [
    "id_annonce", "url", "categorie", "type_bateau", "gamme", "modele",
    "annee", "prix", "devise", "longueur_m", "largeur_m", "type_offre",
    "etat", "nb_cabines", "nb_couchettes", "moteur", "puissance_ch",
    "heures_moteur", "carburant", "pays", "region", "date_collecte",
]
GAMMES = [
    "Oceanis", "First", "Sense", "Cyclades", "Figaro", "Evasion", "Idylle",
    "Antares", "Flyer", "Swift Trawler", "Gran Turismo", "Monte Carlo",
    "Barracuda", "Ombrine", "Grand Trawler", "Platu",
]


def nombre(texte):
    """Garde le premier nombre : '1 800 h' devient 1800, '9,66 m' devient 9.66."""
    trouve = re.search(r"\d[\d\s.']*(?:,\d+)?", texte or "")
    if not trouve:
        return ""
    return re.sub(r"[\s.']", "", trouve.group()).replace(",", ".")


def texte_de(balise):
    """Renvoie le texte d'une balise, ou '' si elle n'existe pas."""
    return " ".join(balise.get_text(" ").split()) if balise else ""


def lire_fiche(page):
    """Lit le tableau de l'annonce : {'Moteur': 'Yanmar', ...}."""
    fiche = {}
    for bloc in page.select("main .list__info"):
        cle = texte_de(bloc.select_one(".list__key"))
        valeur = texte_de(bloc.select_one(".list__value"))
        if cle:
            fiche[cle] = valeur
    return fiche


def lire_lieu(page):
    """Lit l'emplacement du bateau : 'France » Occitanie » Port Leucate'."""
    for titre in page.select("main h2"):
        if texte_de(titre).startswith("Emplacement"):
            parties = texte_de(titre.find_next_sibling()).split("»")
            parties = [p.strip() for p in parties]
            region = parties[1] if len(parties) > 1 else ""
            return parties[0], "" if region.lower() == "upon request" else region
    return "", ""


def lire_prix(page):
    """Sépare le prix et la devise. Vide si le prix est sur demande."""
    texte = texte_de(page.select_one("main .price--large, .contact-box__price"))
    prix = nombre(texte)
    if not prix:
        return "", ""
    if "€" in texte:
        return prix, "EUR"
    devise = re.search(r"[A-Z]{3}", texte)
    return prix, devise.group() if devise else ""


def lire_puissance(texte):
    """'2 x 110 ch / 82 kW' devient 220, la puissance totale."""
    trouve = re.search(r"(?:(\d+)\s*x\s*)?(\d[\d\s.']*)\s*ch", texte or "")
    if not trouve:
        return ""
    return int(trouve.group(1) or 1) * int(nombre(trouve.group(2)))


def extraire(html, lien):
    """Transforme la page d'une annonce en une ligne de 22 colonnes."""
    page = BeautifulSoup(html, "lxml")
    fiche = lire_fiche(page)
    if not fiche:
        raise ValueError("fiche introuvable")
    modele = fiche.get("Modèle", "")
    dimensions = fiche.get("Longueur x Largeur", "").split(" x ")
    prix, devise = lire_prix(page)
    pays, region = lire_lieu(page)
    return {
        "id_annonce": lien["id_annonce"],
        "url": lien["url"],
        "categorie": lien["categorie"],
        "type_bateau": texte_de(page.select_one(".heading__title-header")),
        "gamme": next((g for g in GAMMES if g.lower() in modele.lower()), ""),
        "modele": modele,
        "annee": nombre(fiche.get("Année de fabrication")),
        "prix": prix,
        "devise": devise,
        "longueur_m": nombre(dimensions[0]),
        "largeur_m": nombre(dimensions[1]) if len(dimensions) > 1 else "",
        "type_offre": fiche.get("Type d'offre", ""),
        "etat": fiche.get("État", ""),
        "nb_cabines": nombre(fiche.get("Nombre de cabines")),
        "nb_couchettes": nombre(fiche.get("Nombre de couchettes")),
        "moteur": fiche.get("Moteur", ""),
        "puissance_ch": lire_puissance(fiche.get("Puissance du moteur")),
        "heures_moteur": nombre(fiche.get("Heures Moteur")),
        "carburant": re.sub(r"^[\d\s.,']+l\s*", "", fiche.get("Carburant", "")),
        "pays": pays,
        "region": region,
        "date_collecte": date.today().isoformat(),
    }


def telecharger(url):
    """Demande une page au site, avec 3 essais si la connexion échoue."""
    for essai in range(1, 4):
        try:
            return requests.get(url, headers=ENTETES, timeout=30)
        except (requests.Timeout, requests.ConnectionError):
            if essai == 3:
                raise
            print(f"  pas de réponse, nouvel essai ({essai + 1}/3)...")
            time.sleep(10)


def ajouter(fichier, colonnes, ligne):
    """Ajoute une ligne au CSV, et crée l'en-tête la première fois."""
    nouveau = not fichier.exists()
    with open(fichier, "a", newline="", encoding="utf-8") as f:
        sortie = csv.DictWriter(f, fieldnames=colonnes, delimiter=";")
        if nouveau:
            sortie.writeheader()
        sortie.writerow(ligne)


def lire_csv(fichier):
    if not fichier.exists():
        return []
    with open(fichier, encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter=";"))


def main():
    maximum = int(sys.argv[1]) if len(sys.argv) > 1 else None
    deja_faites = {ligne["id_annonce"] for ligne in lire_csv(SORTIE)}
    liens = lire_csv(LIENS)
    # Ordre mélangé mais toujours identique : voiliers et moteurs dès le test
    random.Random(1).shuffle(liens)
    a_faire = [l for l in liens if l["id_annonce"] not in deja_faites][:maximum]
    print(f"{len(deja_faites)} annonces déjà faites, {len(a_faire)} à lire")

    for numero, lien in enumerate(a_faire, start=1):
        try:
            reponse = telecharger(lien["url"])
            if reponse.status_code in (403, 429):
                print("Le site refuse l'accès : arrêt du script.")
                break
            reponse.raise_for_status()
            ligne = extraire(reponse.text, lien)
            ajouter(SORTIE, COLONNES, ligne)
            print(f"{numero}/{len(a_faire)} : {ligne['modele']}, "
                  f"{ligne['prix']} {ligne['devise']}")
        except (requests.RequestException, ValueError) as erreur:
            print(f"{numero}/{len(a_faire)} : erreur, annonce notée")
            ajouter(ERREURS, ["id_annonce", "url", "erreur"],
                    {"id_annonce": lien["id_annonce"], "url": lien["url"],
                     "erreur": str(erreur)})
        time.sleep(PAUSE)
    print(f"Terminé. Résultats dans {SORTIE}")


if __name__ == "__main__":
    main()
