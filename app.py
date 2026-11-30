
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
# 3. Saisie du programme linéaire
# ==================================

with st.form("formulaire_PL"):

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

    st.header("3. Contraintes")

    contraintes = []

    for i in range(m):

        st.write(f"Contrainte C{i+1}")

        colonnes = st.columns(n + 2)

        coefficients = []

        for j in range(n):

            with colonnes[j]:

                a = st.number_input(
                    f"x{j+1}",
                    value=0.0,
                    key=f"a_{i}_{j}"
                )

                coefficients.append(a)

        with colonnes[n]:

            signe = st.selectbox(
                "Signe",
                ["<=", ">=", "="],
                key=f"signe_{i}"
            )

        with colonnes[n+1]:

            b = st.number_input(
                "Second membre",
                value=0.0,
                key=f"b_{i}"
            )

        contraintes.append(
            (coefficients, signe, b)
        )

    submitted = st.form_submit_button(
        "Résoudre le programme linéaire"
    )

# ==================================
# 4. Affichage du modèle mathématique
# ==================================

if submitted:

    st.subheader("Programme linéaire saisi")

    termes = [
        f"{coeff_objectif[j]:g}x_{{{j+1}}}"
        for j in range(n)
    ]

    expression = " + ".join(termes)
    expression = expression.replace("+ -", "- ")

    operation = r"\max" if sens == "Max" else r"\min"

    st.latex(f"{operation}\\ Z = {expression}")

    signes_latex = {
        "<=": r"\leq",
        ">=": r"\geq",
        "=": "="
    }

    for coefficients, signe, b in contraintes:

        termes = [
            f"{coefficients[j]:g}x_{{{j+1}}}"
            for j in range(n)
        ]

        expression = " + ".join(termes)
        expression = expression.replace("+ -", "- ")

        st.latex(
            f"{expression} {signes_latex[signe]} {b:g}"
        )

    variables = ", ".join(
        [f"x_{{{j+1}}}" for j in range(n)]
    )

    st.latex(f"{variables} \\geq 0")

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
                        f"{valeur:.4f}"
                        if valeur is not None
                        else "Non déterminée"
                    )

        elif statut == "Infeasible":

            st.error(
                "Problème irréalisable : "
                "les contraintes sont incompatibles."
            )

        elif statut == "Unbounded":

            st.warning(
                "La fonction objectif est non bornée."
            )

        else:

            st.warning(f"Statut : {statut}")

    except Exception as e:

        st.error(f"Erreur de résolution : {e}")
