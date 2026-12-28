# Scraping et analyse d'annonces de bateaux – Groupe 1

Projet du cours de Séminaire professionnel, Master MIASHS, Université de Lille, 2026-2027.

## Objectif

Récupérer des annonces de bateaux à vendre, nettoyer les données et construire un dashboard qui aide à comprendre les prix du marché.

**Site étudié :** [boat24.com](https://www.boat24.com/fr/), uniquement la marque Beneteau (choix validé par Mme Moussa).

## Équipe

- Fleury NIYOKWIZERA (administration du dépôt)
- Liesse Nelly IRADUKUNDA
- Venuste NIREMA
- Vania Charlie IGIRUKWISHAKA
- Madi Ahamada LIHADJI
- Ahmed Ali ZAOUDJATI
- Mohamed ASSIDJADI

## Structure du projet

| Dossier ou fichier | Contenu |
|---|---|
| `src/` | scripts de scraping et de nettoyage |
| `data/brut/` | CSV extrait du site, jamais modifié à la main |
| `data/propre/` | CSV nettoyé, utilisé pour l'analyse |
| `dashboard/` | dashboard et captures d'écran |
| `requirements.txt` | bibliothèques Python nécessaires |

## Installation

```bash
git clone https://github.com/LilleSchools/Scrapping_Project_Groupe1.git
cd Scrapping_Project_Groupe1
git switch Dev
python -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

## Méthode de travail

| Branche | Rôle |
|---|---|
| `main` | version finale, celle qui est évaluée |
| `Dev` | travail de l'équipe réuni et testé |
| `feature/nom-de-la-tache` | une branche par tâche |

1. Partir de `Dev` à jour : `git switch Dev` puis `git pull`.
2. Créer sa branche : `git switch -c feature/nom-de-la-tache`.
3. Faire des commits courts et réguliers, avec un message clair.
4. Envoyer sa branche : `git push -u origin feature/nom-de-la-tache`.
5. Ouvrir une Pull Request vers `Dev` et demander une relecture.

Les tâches sont suivies sur le tableau Trello du groupe.

## Règles de collecte

- Respecter le fichier `robots.txt` et les conditions d'utilisation du site.
- Attendre 2 à 3 secondes entre deux pages.
- Ne collecter aucune donnée personnelle : ni nom, ni téléphone, ni adresse e-mail des vendeurs.
- Conserver la date de collecte et le lien de chaque annonce.
