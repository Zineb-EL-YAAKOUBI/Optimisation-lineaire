
import numpy as np
import matplotlib.pyplot as plt
from itertools import combinations


# ==========================================
# 1. Vérifier si un point est réalisable
# ==========================================

def est_realisable(point, contraintes, tol=1e-6):

    x1, x2 = point

    if x1 < -tol or x2 < -tol:
        return False

    for coefficients, signe, d in contraintes:

        a, b = coefficients
        expression = a*x1 + b*x2

        if signe == "<=" and expression > d + tol:
            return False

        elif signe == ">=" and expression < d - tol:
            return False

        elif signe == "=" and abs(expression - d) > tol:
            return False

    return True


# ==========================================
# 2. Calculer les sommets réalisables
# ==========================================

def calculer_sommets(contraintes, tol=1e-6):

    droites = []

    for coefficients, signe, d in contraintes:

        a, b = coefficients

        if a != 0 or b != 0:
            droites.append((a, b, d))

    # Ajouter les axes
    droites.append((1, 0, 0))
    droites.append((0, 1, 0))

    sommets = []

    for droite1, droite2 in combinations(droites, 2):

        a1, b1, d1 = droite1
        a2, b2, d2 = droite2

        A = np.array([
            [a1, b1],
            [a2, b2]
        ], dtype=float)

        B = np.array([d1, d2], dtype=float)

        try:
            point = np.linalg.solve(A, B)

        except np.linalg.LinAlgError:
            continue

        if est_realisable(point, contraintes, tol):

            existe = any(
                np.allclose(point, s, atol=tol, rtol=0)
                for s in sommets
            )

            if not existe:
                sommets.append(point)

    return sommets


# ==========================================
# 3. Résolution par approche graphique
# ==========================================

def resoudre_graphique(sens, coeff_objectif, contraintes):

    tol = 1e-6

    if len(coeff_objectif) != 2:
        raise ValueError(
            "L'approche graphique exige deux variables"
        )

    if sens not in ["Max", "Min"]:
        raise ValueError("Sens d'optimisation invalide")

    for coefficients, signe, d in contraintes:

        if len(coefficients) != 2:
            raise ValueError("Nombre de coefficients incorrect")

        if signe not in ["<=", ">=", "="]:
            raise ValueError("Signe invalide")

    resultat = {
        "statut": None,
        "sommets": [],
        "valeurs_Z": [],
        "variables": {},
        "Z": None,
        "solutions_multiples": False
    }

    # Calcul des sommets

    sommets = calculer_sommets(contraintes)

    resultat["sommets"] = [
        s.tolist() for s in sommets
    ]

    if len(sommets) == 0:

        resultat["statut"] = "Infeasible"
        return resultat

    # Calcul de Z pour chaque sommet

    valeurs_Z = [
        float(np.dot(coeff_objectif, sommet))
        for sommet in sommets
    ]

    resultat["valeurs_Z"] = valeurs_Z

    # Vérification des directions non bornées

    contraintes_directions = [
        (coefficients, signe, 0)
        for coefficients, signe, d in contraintes
    ]

    contraintes_directions.append(
        ([1, 1], "=", 1)
    )

    directions = calculer_sommets(
        contraintes_directions
    )

    gains = [
        float(np.dot(coeff_objectif, direction))
        for direction in directions
    ]

    if sens == "Max":

        if any(gain > tol for gain in gains):
            resultat["statut"] = "Unbounded"
            return resultat

        indice = np.argmax(valeurs_Z)

    else:

        if any(gain < -tol for gain in gains):
            resultat["statut"] = "Unbounded"
            return resultat

        indice = np.argmin(valeurs_Z)

    # Solution optimale

    sommet_optimal = sommets[indice]
    Z_optimal = valeurs_Z[indice]

    # Détection des solutions multiples

    nb_optimaux = sum(
        abs(Z - Z_optimal) <= tol
        for Z in valeurs_Z
    )

    direction_gain_nul = any(
        abs(gain) <= tol for gain in gains
    )

    resultat["statut"] = "Optimal"

    resultat["variables"] = {
        "x1": float(sommet_optimal[0]),
        "x2": float(sommet_optimal[1])
    }

    resultat["Z"] = Z_optimal

    resultat["solutions_multiples"] = (
        nb_optimaux > 1 or direction_gain_nul
    )

    return resultat


# ==========================================
# 4. Visualisation graphique
# ==========================================

def tracer_graphique(coeff_objectif, contraintes, resultat):

    sommets = resultat["sommets"]

    # Limites automatiques des axes

    valeurs_x = [1]
    valeurs_y = [1]

    for x, y in sommets:
        valeurs_x.append(x)
        valeurs_y.append(y)

    for coefficients, signe, d in contraintes:

        a, b = coefficients

        if a != 0 and d/a > 0:
            valeurs_x.append(d/a)

        if b != 0 and d/b > 0:
            valeurs_y.append(d/b)

    xmax = max(valeurs_x) * 1.2
    ymax = max(valeurs_y) * 1.2

    # Création de la grille

    x1 = np.linspace(0, xmax, 500)
    x2 = np.linspace(0, ymax, 500)

    X1, X2 = np.meshgrid(x1, x2)

    zone = np.ones(X1.shape, dtype=bool)

    # Détermination de la zone réalisable

    for coefficients, signe, d in contraintes:

        a, b = coefficients
        expression = a*X1 + b*X2

        if signe == "<=":
            zone = zone & (expression <= d)

        elif signe == ">=":
            zone = zone & (expression >= d)

        elif signe == "=":
            zone = zone & np.isclose(
                expression, d, atol=1e-6, rtol=0
            )

    # Création de la figure

    fig, ax = plt.subplots(figsize=(10, 7))

    ax.contourf(
        X1, X2, zone.astype(int),
        levels=[0.5, 1.5],
        colors=["lightgreen"],
        alpha=0.5
    )

    # Tracer les contraintes

    for i, (coefficients, signe, d) in enumerate(contraintes):

        a, b = coefficients

        if b != 0:

            y = (d - a*x1) / b

            ax.plot(
                x1, y,
                color=f"C{i % 10}",
                label=f"{a:g}x1 + {b:g}x2 {signe} {d:g}"
            )

        elif a != 0:

            ax.axvline(
                x=d/a,
                color=f"C{i % 10}",
                label=f"{a:g}x1 {signe} {d:g}"
            )

    # Afficher les sommets

    for x, y in sommets:

        ax.scatter(
            x, y,
            color="black",
            s=40,
            zorder=4
        )

        ax.annotate(
            f"({x:.2f}, {y:.2f})",
            (x, y),
            xytext=(5, 8),
            textcoords="offset points"
        )

    # Afficher la solution optimale

    if resultat["statut"] == "Optimal":

        x_opt = resultat["variables"]["x1"]
        y_opt = resultat["variables"]["x2"]
        Z_opt = resultat["Z"]

        ax.scatter(
            x_opt, y_opt,
            color="red",
            s=120,
            zorder=5,
            label="Solution optimale"
        )

        c1, c2 = coeff_objectif

        if c2 != 0:

            y_obj = (Z_opt - c1*x1) / c2

            ax.plot(
                x1, y_obj,
                color="red",
                linestyle="--",
                label=f"Z optimal = {Z_opt:.2f}"
            )

        elif c1 != 0:

            ax.axvline(
                x=Z_opt/c1,
                color="red",
                linestyle="--",
                label=f"Z optimal = {Z_opt:.2f}"
            )

    # Configuration du graphique

    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)

    ax.set_xlabel("x1")
    ax.set_ylabel("x2")

    ax.set_title(
        f"Approche graphique - {resultat['statut']}"
    )

    ax.grid(True, alpha=0.3)

    handles, labels = ax.get_legend_handles_labels()

    if handles:
        ax.legend()

    fig.tight_layout()

    return fig
