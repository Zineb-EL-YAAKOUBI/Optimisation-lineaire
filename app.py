
import streamlit as st
import matplotlib.pyplot as plt

from solver import resoudre_PL
from graphique import resoudre_graphique, tracer_graphique


# ==========================================
# 1. Configuration de la page
# ==========================================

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


# ==========================================
# 2. Configuration du problème
# ==========================================

st.header("1. Configuration du problème")

sens = st.radio(
    "Sens d'optimisation",
    ["Max", "Min"],
    horizontal=True
)

n = int(st.number_input(
    "Nombre de variables",
    min_value=1,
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

if n == 2:
    st.info("Méthodes disponibles : PuLP et approche graphique.")
else:
    st.info("Méthode disponible : PuLP uniquement.")


# ==========================================
# 3. Saisie du programme linéaire
# ==========================================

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


# ==========================================
# 4. Affichage du modèle mathématique
# ==========================================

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

    # ==========================================
    # 5. Résolution avec PuLP
    # ==========================================

    st.header("4. Résolution avec PuLP")

    resultat_pulp = None

    try:

        resultat_pulp = resoudre_PL(
            sens,
            coeff_objectif,
            contraintes
        )

        statut = resultat_pulp["statut"]

        if statut == "Optimal":

            st.success("Solution optimale trouvée !")

            st.metric(
                "Valeur optimale de Z",
                f"{resultat_pulp['Z']:.2f}"
            )

            st.subheader("Variables de décision")

            colonnes = st.columns(n)

            for j, (nom, valeur) in enumerate(
                resultat_pulp["variables"].items()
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

        st.error(f"Erreur PuLP : {e}")

    # ==========================================
    # 6. Résolution par approche graphique
    # ==========================================

    if n == 2:

        st.header("5. Résolution par approche graphique")

        try:

            resultat_graph = resoudre_graphique(
                sens,
                coeff_objectif,
                contraintes
            )

            statut_graph = resultat_graph["statut"]

            if statut_graph == "Optimal":

                st.success("Solution graphique optimale trouvée !")

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "x1 optimal",
                    f"{resultat_graph['variables']['x1']:.4f}"
                )

                col2.metric(
                    "x2 optimal",
                    f"{resultat_graph['variables']['x2']:.4f}"
                )

                col3.metric(
                    "Z optimal",
                    f"{resultat_graph['Z']:.2f}"
                )

                if resultat_graph["solutions_multiples"]:

                    st.info(
                        "Ce problème possède plusieurs "
                        "solutions optimales."
                    )

            elif statut_graph == "Infeasible":

                st.error("Aucune solution réalisable.")

            elif statut_graph == "Unbounded":

                st.warning("La fonction objectif est non bornée.")

            # ==================================
            # 7. Tableau des sommets
            # ==================================

            st.subheader("Sommets réalisables")

            tableau = []

            for i, sommet in enumerate(
                resultat_graph["sommets"]
            ):

                Z = resultat_graph["valeurs_Z"][i]

                tableau.append({
                    "Sommet": f"S{i+1}",
                    "x1": round(sommet[0], 4),
                    "x2": round(sommet[1], 4),
                    "Z": round(Z, 4)
                })

            if tableau:

                st.dataframe(
                    tableau,
                    hide_index=True
                )

            else:

                st.info("Aucun sommet réalisable.")

            # ==================================
            # 8. Affichage du graphique
            # ==================================

            st.subheader("Représentation graphique")

            fig = tracer_graphique(
                coeff_objectif,
                contraintes,
                resultat_graph
            )

            st.pyplot(fig)

            plt.close(fig)

            # ==================================
            # 9. Comparaison des deux méthodes
            # ==================================

            st.header("6. Comparaison des résultats")

            if resultat_pulp is not None:

                st.table([
                    {
                        "Méthode": "PuLP",
                        "Statut": resultat_pulp["statut"],
                        "Z optimal": resultat_pulp["Z"]
                    },
                    {
                        "Méthode": "Approche graphique",
                        "Statut": resultat_graph["statut"],
                        "Z optimal": resultat_graph["Z"]
                    }
                ])

                meme_statut = (
                    resultat_pulp["statut"]
                    == resultat_graph["statut"]
                )

                if meme_statut and statut_graph == "Optimal":

                    ecart = abs(
                        resultat_pulp["Z"]
                        - resultat_graph["Z"]
                    )

                    st.metric(
                        "Écart entre les deux méthodes",
                        f"{ecart:.6f}"
                    )

                    if ecart < 0.01:

                        st.success(
                            "Les deux méthodes donnent "
                            "la même valeur optimale."
                        )

                    else:

                        st.warning(
                            "Les résultats numériques diffèrent."
                        )

                elif meme_statut:

                    st.success(
                        "Les deux méthodes donnent le même statut."
                    )

                else:

                    st.warning(
                        "Les deux méthodes donnent "
                        "des statuts différents."
                    )

        except Exception as e:

            st.error(f"Erreur graphique : {e}")

    else:

        st.info(
            "L'approche graphique est disponible uniquement "
            "pour les problèmes à deux variables."
        )
