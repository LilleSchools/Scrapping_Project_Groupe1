"""Récupère le lien de chaque annonce Beneteau de boat24.com.

Utilisation, depuis le dossier du projet :
    python src/les_liens.py 1    Pour afficher une page par catégorie (premier test)
    python src/les_liens.py 5    Pour afficher cinq pages par catégorie
    python src/les_liens.py      Pour afficher toutes les pages
"""
#Bibliothèques fournies avec Python 
import csv
import re
import sys
import time
from datetime import date
from pathlib import Path
#Bibliothèques à installer (voir requirements.txt)
import requests
from bs4 import BeautifulSoup

SITE = "https://www.boat24.com/fr"
CATEGORIES = {
    "voilier": {"chemin": "voiliers", "marque": 190},
    "bateau_moteur": {"chemin": "bateauxamoteur", "marque": 1214},
}
ANNONCES_PAR_PAGE = 20
"""
Temps d'attente (en secondes) avant de lire la page suivante,
pour ne pas surcharger le site.
"""
PAUSE = 3  
#Ficher de résultats
FICHIER = Path("data/brut/les_liens.csv")
ENTETES = {"User-Agent": "Projet etudiant Master MIASHS - Universite de Lille"}


def lire_page(chemin, marque, decalage):
    """Télécharge une page de résultats et renvoie son contenu HTML."""
    parametres = {"man": marque}
    if decalage > 0:
        parametres["page"] = decalage
    # Si le site ne répond pas, réessaie jusqu'à 3 fois
    for essai in range(1, 4):
        try:
            reponse = requests.get(
                f"{SITE}/{chemin}/", params=parametres, headers=ENTETES, timeout=30
            )
            break  # la page est reçue, on sort de la boucle
        except (requests.Timeout, requests.ConnectionError):
            if essai == 3:
                raise  # 3 échecs : on arrête le script
            print(f"  pas de réponse, nouvel essai ({essai + 1}/3)...")
            time.sleep(10)
    reponse.raise_for_status()  # arrête le script si le site refuse l'accès
    return BeautifulSoup(reponse.text, "lxml")


def nombre_annonces(page):
    #Lit le total affiché en haut de la page
    bloc = page.select_one(".listing-bar__stats")
    if bloc is None:
        raise ValueError("Total introuvable : la page du site a peut-être changé.")
    return int(re.sub(r"\D", "", bloc.get_text()))


def extraire_liens(page):
    #Renvoie {id_annonce: url} pour les annonces Beneteau de la page.
    liens = {}
    for balise in page.select('a[href*="/beneteau/"][href*="/detail/"]'):
        numero = re.search(r"/detail/(\d+)", balise["href"])
        if numero:
            liens[numero.group(1)] = balise["href"]
    return liens


def collecter(categorie, infos, pages_max):
    #Parcourt les pages d'une catégorie et renvoie {id_annonce: url}.
    page = lire_page(infos["chemin"], infos["marque"], 0)
    total = nombre_annonces(page)
    decalages = list(range(0, total, ANNONCES_PAR_PAGE))[:pages_max]
    liens = extraire_liens(page)
    print(f"{categorie} : {total} annonces, {len(decalages)} page(s) à lire")
    print(f"  page 1/{len(decalages)} : {len(liens)} liens")
    for numero, decalage in enumerate(decalages[1:], start=2):
        time.sleep(PAUSE)
        page = lire_page(infos["chemin"], infos["marque"], decalage)
        liens.update(extraire_liens(page))
        print(f"  page {numero}/{len(decalages)} : {len(liens)} liens")
    return liens


def main():
    pages_max = int(sys.argv[1]) if len(sys.argv) > 1 else None
    aujourdhui = date.today().isoformat()
    lignes = []
    for categorie, infos in CATEGORIES.items():
        liens = collecter(categorie, infos, pages_max)
        lignes += [[i, url, categorie, aujourdhui] for i, url in liens.items()]
        time.sleep(PAUSE)

    FICHIER.parent.mkdir(parents=True, exist_ok=True)
    with open(FICHIER, "w", newline="", encoding="utf-8") as f:
        sortie = csv.writer(f, delimiter=";")
        sortie.writerow(["id_annonce", "url", "categorie", "date_collecte"])
        sortie.writerows(lignes)
    print(f"{len(lignes)} liens enregistrés dans {FICHIER}")


if __name__ == "__main__":
    main()
