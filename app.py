
import streamlit as st
import matplotlib.pyplot as plt
import numpy as np
import csv
import io

from solver import resoudre_PL
from graphique import resoudre_graphique, tracer_graphique


# ==========================================
# 1. Configuration de la page
# ==========================================

st.set_page_config(
    page_title="LinearOpt",
    page_icon="📊",
    layout="wide"
)

st.title("📊 LinearOpt")

st.markdown(
    "### Solveur de programmation linéaire"
)

st.caption(
    "Recherche opérationnelle | PuLP & Approche graphique"
)

st.divider()


# ==========================================
# 2. Menu lateral
# ==========================================

with st.sidebar:

    st.header("⚙️ Configuration")

    sens = st.radio(
        "Sens d'optimisation",
        ["Max", "Min"],
        format_func=lambda s: (
            "Maximisation" if s == "Max"
            else "Minimisation"
        )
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

    st.divider()

    st.subheader("Méthodes disponibles")

    st.write("✅ Résolution avec PuLP")

    if n == 2:
        st.write("✅ Approche graphique")
    else:
        st.caption(
            "Approche graphique : "
            "réservée aux problèmes à 2 variables."
        )

    st.divider()

    st.caption("Projet de recherche opérationnelle")
    st.caption("LinearOpt — Version 1.0")


# ==========================================
# 3. Formulaire de saisie
# ==========================================

with st.form("formulaire_PL"):

    st.subheader("1. Fonction objectif")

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

    st.subheader("2. Contraintes")

    contraintes = []

    for i in range(m):

        st.markdown(f"**Contrainte C{i+1}**")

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

    st.caption(
        "Les variables sont continues et non négatives."
    )

    submitted = st.form_submit_button(
        "🚀 Résoudre le programme linéaire",
        type="primary"
    )


# ==========================================
# 4. Resolution et sauvegarde des resultats
# ==========================================

if submitted:

    st.session_state.pop("resultats_PL", None)

    try:

        with st.spinner("Résolution en cours..."):

            resultat_pulp = resoudre_PL(
                sens,
                coeff_objectif,
                contraintes
            )

            resultat_graph = None

            if n == 2:

                resultat_graph = resoudre_graphique(
                    sens,
                    coeff_objectif,
                    contraintes
                )

            st.session_state["resultats_PL"] = {
                "sens": sens,
                "n": n,
                "m": m,
                "coefficients": coeff_objectif,
                "contraintes": contraintes,
                "pulp": resultat_pulp,
                "graphique": resultat_graph
            }

    except Exception as e:

        st.error(f"Erreur de résolution : {e}")


# ==========================================
# 5. Fonction d'affichage mathematique
# ==========================================

def expression_latex(coefficients):

    termes = [
        f"{c:g}x_{{{j+1}}}"
        for j, c in enumerate(coefficients)
    ]

    return " + ".join(termes).replace("+ -", "- ")


# ==========================================
# 6. Fonction d'affichage du statut
# ==========================================

def afficher_statut(statut):

    if statut == "Optimal":

        st.success("Solution optimale trouvée !")

    elif statut == "Infeasible":

        st.error(
            "Problème irréalisable : "
            "contraintes incompatibles."
        )

    elif statut == "Unbounded":

        st.warning(
            "La fonction objectif est non bornée."
        )

    else:

        st.warning(f"Statut : {statut}")


# ==========================================
# 7. Tableau de bord des resultats
# ==========================================

if "resultats_PL" in st.session_state:

    donnees = st.session_state["resultats_PL"]

    r_pulp = donnees["pulp"]
    r_graph = donnees["graphique"]

    n_res = donnees["n"]

    st.divider()

    st.header("📈 Résultats de l'optimisation")

    st.caption(
        "Résultats du dernier problème soumis. "
        "Relancez la résolution après toute modification."
    )

    # Indicateurs principaux

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Statut",
        r_pulp["statut"]
    )

    col2.metric(
        "Valeur optimale de Z",
        f"{r_pulp['Z']:.4g}"
        if r_pulp["Z"] is not None
        else "—"
    )

    col3.metric(
        "Nombre de variables",
        n_res
    )

    # Creation des onglets

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Modèle mathématique",
        "🧮 PuLP",
        "📊 Approche graphique",
        "🔍 Comparaison"
    ])


    # ======================================
    # ONGLET 1 : Modele mathematique
    # ======================================

    with tab1:

        st.subheader("Fonction objectif")

        operation = (
            r"\max"
            if donnees["sens"] == "Max"
            else r"\min"
        )

        expression = expression_latex(
            donnees["coefficients"]
        )

        st.latex(
            f"{operation}\\ Z = {expression}"
        )

        st.subheader("Sous les contraintes")

        signes_latex = {
            "<=": r"\leq",
            ">=": r"\geq",
            "=": "="
        }

        for coefficients, signe, b in donnees["contraintes"]:

            expression = expression_latex(coefficients)

            st.latex(
                f"{expression} {signes_latex[signe]} {b:g}"
            )

        variables = ", ".join(
            f"x_{{{j+1}}}"
            for j in range(n_res)
        )

        st.latex(f"{variables} \\geq 0")


    # ======================================
    # ONGLET 2 : PuLP
    # ======================================

    with tab2:

        st.subheader("Résolution avec PuLP — CBC")

        afficher_statut(r_pulp["statut"])

        if r_pulp["statut"] == "Optimal":

            st.metric(
                "Valeur optimale",
                f"{r_pulp['Z']:.4g}"
            )

            tableau_pulp = []

            for nom, valeur in r_pulp["variables"].items():

                tableau_pulp.append({
                    "Variable": nom,
                    "Valeur optimale": (
                        round(valeur, 6)
                        if valeur is not None
                        else None
                    )
                })

            st.dataframe(
                tableau_pulp,
                hide_index=True
            )


    # ======================================
    # ONGLET 3 : Approche graphique
    # ======================================

    with tab3:

        if r_graph is None:

            st.info(
                "L'approche graphique nécessite "
                "exactement deux variables."
            )

        else:

            afficher_statut(r_graph["statut"])

            if r_graph["statut"] == "Optimal":

                c1, c2, c3 = st.columns(3)

                c1.metric(
                    "x1 optimal",
                    f"{r_graph['variables']['x1']:.4g}"
                )

                c2.metric(
                    "x2 optimal",
                    f"{r_graph['variables']['x2']:.4g}"
                )

                c3.metric(
                    "Z optimal",
                    f"{r_graph['Z']:.4g}"
                )

                if r_graph["solutions_multiples"]:

                    st.info(
                        "Ce problème possède une infinité "
                        "de solutions optimales."
                    )

            gauche, droite = st.columns([3, 2])

            with gauche:

                st.subheader("Représentation graphique")

                fig = tracer_graphique(
                    donnees["coefficients"],
                    donnees["contraintes"],
                    r_graph
                )

                st.pyplot(fig)

                plt.close(fig)

                st.caption(
                    "Vert : zone réalisable | "
                    "Noir : sommets | Rouge : optimum"
                )

                st.caption(
                    "La zone est représentée "
                    "dans la fenêtre graphique affichée."
                )

                if any(
                    signe == "="
                    for _, signe, _ in donnees["contraintes"]
                ):

                    st.info(
                        "Avec une contrainte d'égalité, "
                        "la zone réalisable peut être "
                        "un segment ou un point. "
                        "Le coloriage par grille "
                        "peut ne pas apparaître."
                    )

            with droite:

                st.subheader("Analyse des sommets")

                tableau_sommets = []

                for i, sommet in enumerate(r_graph["sommets"]):

                    Z = r_graph["valeurs_Z"][i]

                    optimal = (
                        r_graph["statut"] == "Optimal"
                        and np.isclose(
                            Z, r_graph["Z"],
                            atol=1e-6,
                            rtol=0
                        )
                    )

                    tableau_sommets.append({
                        "Sommet": f"S{i+1}",
                        "x1": round(sommet[0], 4),
                        "x2": round(sommet[1], 4),
                        "Z": round(Z, 4),
                        "Optimal": "⭐" if optimal else ""
                    })

                if tableau_sommets:

                    st.dataframe(
                        tableau_sommets,
                        hide_index=True
                    )

                    st.metric(
                        "Nombre de sommets",
                        len(tableau_sommets)
                    )

                else:

                    st.warning(
                        "Aucun sommet réalisable."
                    )


    # ======================================
    # ONGLET 4 : Comparaison
    # ======================================

    with tab4:

        st.subheader("Comparaison des deux méthodes")

        if r_graph is not None:

            st.table([
                {
                    "Méthode": "PuLP",
                    "Statut": r_pulp["statut"],
                    "Z optimal": r_pulp["Z"]
                },
                {
                    "Méthode": "Approche graphique",
                    "Statut": r_graph["statut"],
                    "Z optimal": r_graph["Z"]
                }
            ])

            meme_statut = (
                r_pulp["statut"] == r_graph["statut"]
            )

            if meme_statut and r_graph["statut"] == "Optimal":

                ecart = abs(
                    r_pulp["Z"] - r_graph["Z"]
                )

                st.metric(
                    "Écart absolu",
                    f"{ecart:.6f}"
                )

                if ecart < 0.01:

                    st.success(
                        "Les deux méthodes donnent "
                        "la même valeur optimale "
                        "à la tolérance près."
                    )

                else:

                    st.warning(
                        "Les résultats numériques diffèrent."
                    )

            elif meme_statut:

                st.success(
                    "Les deux méthodes donnent "
                    "le même statut."
                )

            else:

                st.warning(
                    "Les méthodes donnent "
                    "des statuts différents."
                )

        else:

            st.info(
                "Comparaison disponible uniquement "
                "pour deux variables."
            )


    # ======================================
    # 8. Telechargement des resultats
    # ======================================

    st.divider()

    fichier = io.StringIO()

    writer = csv.writer(fichier)

    writer.writerow([
        "Methode", "Indicateur", "Valeur"
    ])

    methodes = [("PuLP", r_pulp)]

    if r_graph is not None:
        methodes.append(("Graphique", r_graph))

    for nom_methode, resultat in methodes:

        writer.writerow([
            nom_methode,
            "Statut",
            resultat["statut"]
        ])

        writer.writerow([
            nom_methode,
            "Z",
            resultat["Z"]
        ])

        for nom, valeur in resultat["variables"].items():

            writer.writerow([
                nom_methode,
                nom,
                valeur
            ])

    st.download_button(
        label="📥 Télécharger les résultats (CSV)",
        data=fichier.getvalue(),
        file_name="resultats_optimisation.csv",
        mime="text/csv"
    )


# ==========================================
# 9. Pied de page
# ==========================================

st.divider()

st.caption(
    "LinearOpt | Projet de recherche opérationnelle "
    "| Python · PuLP · NumPy · Matplotlib · Streamlit"
)
