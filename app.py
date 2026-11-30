
import streamlit as st
from solver import resoudre_PL

# ==================================
# 1. Configuration de la page
# ==================================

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

# ==================================
# 2. Configuration du problème
# ==================================

st.header("1. Configuration du problème")

sens = st.radio(
    "Sens d'optimisation",
    ["Max", "Min"],
    horizontal=True
)

n = int(st.number_input(
    "Nombre de variables",
    min_value=2,
    max_value=6,
    value=2,
    step=1
))

m = int(st.number_input(
    "Nombre de contraintes",
    min_value=1,
    max_value=15,
    value=2,
    step=1
))

# ==================================
# 3. Saisie du problème
# ==================================

with st.form("formulaire_PL"):

    # Fonction objectif

    st.header("2. Fonction objectif")

    coeff_objectif = []

    colonnes = st.columns(n)

    for j in range(n):

        with colonnes[j]:

            c = st.number_input(
                f"Coefficient x{j+1}",
                value=0.0,
                key=f"c_{j}"
            )

            coeff_objectif.append(c)

    # Contraintes

    st.header("3. Contraintes")

    contraintes = []

    for i in range(m):

        st.write(f"Contrainte C{i+1}")

        colonnes = st.columns(n + 2)

        coefficients = []

        # Coefficients des variables

        for j in range(n):

            with colonnes[j]:

                a = st.number_input(
                    f"x{j+1}",
                    value=0.0,
                    key=f"a_{i}_{j}"
                )

                coefficients.append(a)

        # Signe de la contrainte

        with colonnes[n]:

            signe = st.selectbox(
                "Signe",
                ["<=", ">=", "="],
                key=f"signe_{i}"
            )

        # Second membre

        with colonnes[n+1]:

            b = st.number_input(
                "Second membre",
                value=0.0,
                key=f"b_{i}"
            )

        contraintes.append(
            (coefficients, signe, b)
        )

    # Bouton de validation

   submitted = st.form_submit_button(
    "Résoudre le programme linéaire"
)

# ==================================
# 4. Affichage des données
# ==================================

if submitted:

    st.success("Programme linéaire saisi avec succès !")

    # Afficher la fonction objectif

    termes = [
        f"{coeff_objectif[j]}x{j+1}"
        for j in range(n)
    ]

    expression = " + ".join(termes)

    st.subheader("Fonction objectif")

    st.latex(
        f"\\{'max' if sens == 'Max' else 'min'}\\ Z = {expression}"
    )

    # Afficher les contraintes

    st.subheader("Contraintes")

    for i, (coefficients, signe, b) in enumerate(contraintes):

        termes = [
            f"{coefficients[j]}x{j+1}"
            for j in range(n)
        ]

        expression = " + ".join(termes)

        st.latex(
            f"{expression} {signe} {b}"
        )

    # Afficher la non-négativité

    variables = ", ".join(
        [f"x{j+1}" for j in range(n)]
    )

    st.latex(f"{variables} \\geq 0")

    # Afficher les données récupérées

    st.subheader("Données récupérées")

    st.write("Coefficients :", coeff_objectif)

    st.write("Contraintes :", contraintes)
    
    # ==================================
    # 5. Résolution avec PuLP
    # ==================================

    st.header("4. Résolution avec PuLP")

    try:

        resultat = resoudre_PL(
            sens,
            coeff_objectif,
            contraintes
        )

        statut = resultat["statut"]

        # Cas 1 : Solution optimale

        if statut == "Optimal":

            st.success("Solution optimale trouvée !")

            st.metric(
                "Valeur optimale de Z",
                f"{resultat['Z']:.2f}"
            )

            st.subheader("Variables de décision")

            colonnes = st.columns(n)

            for j, (nom, valeur) in enumerate(
                resultat["variables"].items()
            ):

                with colonnes[j]:

                    st.metric(
                        nom,
                        f"{valeur:.4f}" if valeur is not None
                        else "Non déterminée"
                    )

        # Cas 2 : Problème irréalisable

        elif statut == "Infeasible":

            st.error(
                "Problème irréalisable : "
                "les contraintes sont incompatibles."
            )

        # Cas 3 : Objectif non borné

        elif statut == "Unbounded":

            st.warning(
                "La fonction objectif est non bornée."
            )

        # Autres situations

        else:

            st.warning(f"Statut : {statut}")

    except Exception as e:

        st.error(f"Erreur de résolution : {e}")


