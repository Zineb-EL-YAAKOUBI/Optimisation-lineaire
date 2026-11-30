
import streamlit as st

# 1. Configuration de la page

st.set_page_config(
    page_title="Optimisation linéaire",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Optimisation linéaire")

st.write(
    "Résolution des programmes linéaires "
    "avec PuLP et par approche graphique."
)

# 2. Configuration du problème

st.header("1. Configuration du problème")

sens = st.radio(
    "Sens d'optimisation",
    ["Max", "Min"],
    horizontal=True
)

n = st.number_input(
    "Nombre de variables",
    min_value=1,
    max_value=20,
    value=2,
    step=1
)

m = st.number_input(
    "Nombre de contraintes",
    min_value=1,
    max_value=30,
    value=2,
    step=1
)

# 3. Saisie de la fonction objectif

st.header("2. Fonction objectif")

coeff_objectif = []

for i in range(n):

    coefficient = st.number_input(
        f"Coefficient de x{i+1}",
        value=0.0,
        key=f"objectif_{i}"
    )

    coeff_objectif.append(coefficient)

# 4. Affichage des données récupérées

if st.button("Valider les données"):

    st.success("Données récupérées avec succès !")

    st.write("Sens d'optimisation :", sens)

    st.write("Nombre de variables :", n)

    st.write("Nombre de contraintes :", m)

    st.write("Coefficients :", coeff_objectif)
