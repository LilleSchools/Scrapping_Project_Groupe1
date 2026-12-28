"""Vérifie la qualité des liens récupérés par les_liens.py.

Utilisation, depuis le dossier du projet :
    python src/verifier_les_liens.py
"""
import pandas as pd
# Charge le fichier des liens
df = pd.read_csv("data/brut/les_liens.csv", sep=";")
# Nombre de liens par catégorie
print(df["categorie"].value_counts())
#Verifions s'il y a la presence de doublons
print("Doublons :", df["url"].duplicated().sum())
# Nombre de liens qui ne contiennent pas /beneteau/
print("Liens non Beneteau :", (~df["url"].str.contains("/beneteau/")).sum())
# Affiche 5 liens au hasard, à ouvrir dans le navigateur pour vérifier
print(df.sample(5)["url"].tolist())
