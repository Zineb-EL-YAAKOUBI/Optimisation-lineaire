
# 📊 LinearOpt — Solveur de programmation linéaire

## 1. Présentation du projet

LinearOpt est une application web développée dans
le cadre du module de recherche opérationnelle.

Elle permet de résoudre des programmes linéaires
en utilisant deux méthodes indépendantes :

- La résolution numérique avec PuLP et le solveur CBC.
- La résolution par approche graphique.

## 2. Fonctionnalités

- Maximisation et minimisation.
- Saisie dynamique de la fonction objectif.
- Saisie dynamique des contraintes.
- Gestion des signes <=, >= et =.
- Résolution avec PuLP.
- Représentation graphique des contraintes.
- Détermination de la zone réalisable.
- Calcul automatique des sommets.
- Identification de la solution optimale.
- Détection des solutions optimales multiples.
- Détection des problèmes irréalisables.
- Détection des objectifs non bornés.
- Comparaison automatique des deux méthodes.
- Exportation des résultats au format CSV.

## 3. Technologies utilisées

| Technologie | Rôle |
|---|---|
| Python | Langage de programmation |
| PuLP | Modélisation des programmes linéaires |
| CBC | Solveur d'optimisation |
| NumPy | Calcul numérique et matriciel |
| Matplotlib | Visualisation graphique |
| Streamlit | Interface utilisateur |
| GitHub | Gestion du code source |
| Streamlit Cloud | Hébergement de l'application |

## 4. Architecture du projet

    Optimisation-lineaire/
    ├── app.py
    ├── solver.py
    ├── graphique.py
    ├── requirements.txt
    └── README.md

- app.py : interface utilisateur et affichage.
- solver.py : moteur de résolution avec PuLP.
- graphique.py : résolution et visualisation graphique.
- requirements.txt : dépendances du projet.
- README.md : documentation du projet.

## 5. Principe de l'approche graphique

1. Déterminer les droites des contraintes.
2. Calculer les intersections.
3. Identifier les sommets réalisables.
4. Évaluer la fonction objectif en chaque sommet.
5. Vérifier les directions non bornées.
6. Identifier la solution optimale.
7. Représenter graphiquement les résultats.

## 6. Exemple de résolution

Max Z = 40x1 + 30x2

Sous les contraintes :

- 2x1 + x2 <= 100
- x1 + x2 <= 80
- x1, x2 >= 0

Résultat :

- x1 = 20
- x2 = 60
- Z maximal = 2600

Les deux méthodes donnent la même valeur optimale.

## 7. Limites de l'application

- Variables continues et non négatives.
- Interface limitée à 6 variables et 15 contraintes.
- Approche graphique limitée à deux variables.
- Coloriage approximatif des zones réalisables.
- Représentation des zones non bornées limitée
  à la fenêtre graphique.
- Les contraintes d'égalité peuvent produire
  un segment non colorié.

## 8. Conclusion

LinearOpt constitue un outil pédagogique interactif
permettant de comprendre, résoudre et visualiser
les problèmes de programmation linéaire.

L'application est déployée sur Streamlit Cloud.

---
Projet académique — Recherche opérationnelle

