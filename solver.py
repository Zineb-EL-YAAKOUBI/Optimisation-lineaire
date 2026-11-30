
import pulp


def resoudre_PL(sens, coeff_objectif, contraintes):

    # 1. Nombre de variables
    n = len(coeff_objectif)

    # 2. Validation des données

    if n == 0:
        raise ValueError("Aucune variable définie")

    if sens not in ["Max", "Min"]:
        raise ValueError("Sens d'optimisation invalide")

    for coefficients, signe, b in contraintes:

        if len(coefficients) != n:
            raise ValueError("Nombre de coefficients incorrect")

        if signe not in ["<=", ">=", "="]:
            raise ValueError("Signe de contrainte invalide")

    # 3. Création du modèle

    if sens == "Max":
        model = pulp.LpProblem(
            "Optimisation",
            pulp.LpMaximize
        )
    else:
        model = pulp.LpProblem(
            "Optimisation",
            pulp.LpMinimize
        )

    # 4. Création des variables

    variables = [
        model.add_variable(
            f"x{i+1}",
            lowBound=0
        )
        for i in range(n)
    ]

    # 5. Fonction objectif

    model += pulp.lpSum(
        coeff_objectif[j] * variables[j]
        for j in range(n)
    )

    # 6. Ajout des contraintes

    for coefficients, signe, b in contraintes:

        expression = pulp.lpSum(
            coefficients[j] * variables[j]
            for j in range(n)
        )

        if signe == "<=":
            model += expression <= b

        elif signe == ">=":
            model += expression >= b

        elif signe == "=":
            model += expression == b

    # 7. Résolution

    stats = model.solve(pulp.COIN_CMD(msg=False))

    # 8. Préparation des résultats

    resultat = {
        "statut": stats.status_str,
        "variables": {},
        "Z": None
    }

    # 9. Récupération de la solution optimale

    if stats.status == pulp.LpSolveStatus.Optimal:

        resultat["variables"] = {
            variable.name: variable.varValue
            for variable in variables
        }

        resultat["Z"] = pulp.value(model.objective)

    return resultat
