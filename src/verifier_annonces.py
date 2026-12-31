"""Vérifie le fichier des annonces collectées par details.py."""
from pathlib import Path
import pandas as pd

df = pd.read_csv("data/brut/annonces_brut.csv", sep=";")
liens = pd.read_csv("data/brut/les_liens.csv", sep=";")

print("Annonces collectées :", len(df), "sur", len(liens))
print("Colonnes :", len(df.columns))
print("Doublons :", df["id_annonce"].duplicated().sum())
print("Annonces sans prix :", df["prix"].isna().sum())
print("Devises :", df["devise"].value_counts().to_dict())

fichier_erreurs = Path("data/brut/erreurs.csv")
if fichier_erreurs.exists():
    erreurs = pd.read_csv(fichier_erreurs, sep=";")
    restantes = set(erreurs["id_annonce"]) - set(df["id_annonce"])
    print("Annonces en erreur :", len(restantes))
else:
    print("Annonces en erreur : 0")

print("\n5 annonces à comparer avec le site :")
for _, ligne in df.sample(5).iterrows():
    print(ligne["modele"], "|", ligne["annee"], "|", ligne["prix"],
          ligne["devise"], "|", ligne["pays"])
    print(" ", ligne["url"])