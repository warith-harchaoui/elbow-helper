# elbow-helper

[🇫🇷](https://github.com/warith-harchaoui/elbow-helper/blob/main/LISEZMOI.md)&nbsp;&nbsp;|&nbsp;&nbsp;[🇬🇧](https://github.com/warith-harchaoui/elbow-helper/blob/main/README.md)

**Détection de coude robuste au bruit : un coude assorti de son incertitude ou une abstention franche.**

Laissez une [⭐️](https://github.com/warith-harchaoui/elbow-helper) sur GitHub si mon aide le mérite.

![Logo Elbow Helper](https://raw.githubusercontent.com/warith-harchaoui/elbow-helper/main/assets/logo.png)

Face à la question « où se trouve le coude ? », un algorithme classique répond toujours quelque chose, même sur une droite ou sur du bruit pur. `elbow-helper` enveloppe un repéreur de coude réécrit de zéro dans une procédure de décision prudente, qui pose une question plus exigeante :

> Le coude repéré est-il net : assez marqué, unique, stable d'un rééchantillonnage à l'autre et trop prononcé pour n'être qu'un effet du hasard ? Sinon, le paquet le dit clairement plutôt que de deviner.

La priorité, dès la conception, a été de limiter les faux coudes, quitte à s'abstenir plus souvent qu'un outil moins prudent.

## État

Publié sur [PyPI](https://pypi.org/project/elbow-helper/), des versions numérotées selon le versionnage sémantique, étiquetées dans git (voir `git tag` ; 0.6.0 à l'heure où ces lignes sont écrites), 106 tests (96 % de couverture) qui couvrent le pipeline de bout en bout ainsi que la CLI, l'API HTTP et la surface MCP. La CI est verte à chaque commit : les 83 tests rapides sur Python 3.12, tandis que les 23 marqués `slow` passent dans le hook pre-push puis dans un balayage hebdomadaire de toute la suite sur 3.10 à 3.13. Version encore 0.x : les seuils calibrés dans `RobustKneeConfig` sont un point de départ validé, pas une constante universelle, voir Configuration et Limites plus bas.

## Documentation

[🌐 Application web](https://deraison.ai/elbow-helper) — le pipeline dans votre navigateur : aucune installation, rien n'est envoyé

[💻 Documentation](https://deraison.ai/ai-helpers/docs/elbow-helper-doc/)

[🗺️ Paysage](https://github.com/warith-harchaoui/elbow-helper/blob/main/PAYSAGE.md)

[📋 Exemples](https://github.com/warith-harchaoui/elbow-helper/blob/main/EXEMPLES.md)

## Pourquoi ce paquet existe

Sur une courbe à rendements décroissants, le coude marque l'endroit où chaque unité supplémentaire investie rapporte de moins en moins : des groupes en plus pour un k-means, des itérations en plus pour un optimiseur, du budget en plus sur un canal publicitaire.

Les outils de détection existants savent très bien proposer un point ; ce qui leur manque, c'est une notion de confiance. Sur une courbe bruitée, une estimation ponctuelle isolée s'avère trop facile à surinterpréter.

`elbow-helper` transforme ce point en une décision appuyée sur des preuves, puis refuse de trancher quand ces preuves sont trop minces.

## Dépendances

Le paquet entier ne dépend que de `numpy`, de [`os-helper`](https://github.com/warith-harchaoui/os-helper) et de `click` (pour la ligne de commande), y compris pour la figure de diagnostic. Le repérage du coude est codé de zéro, en NumPy pur : aucune dépendance à `scipy`, `scikit-learn`, `statsmodels` ni `joblib`. `elbow_helper.plotting` dessine du SVG à la main (voir Diagnostics plus bas) au lieu de passer par matplotlib, donc rien à installer en plus pour tracer une figure. La section Remerciements, en bas de page, détaille l'implémentation dont s'inspire l'algorithme.

## Comment ça marche

![Comment elbow-helper fonctionne : une courbe en entrée, un coude avec son incertitude en sortie — ou un refus franc](https://raw.githubusercontent.com/warith-harchaoui/elbow-helper/main/assets/diagrams/comment-ca-marche.png)

## Installation

```bash
pip install elbow-helper    # tout : numpy + os-helper + click, diagnostics compris
```

Dans un environnement neuf, le premier appel prend 15 à 20 s, presque tout pour importer NumPy à froid ; le calcul lui-même dure moins de 4 s.

Depuis un clone :

```bash
pip install -e .            # la même chose, modifiable
pip install -e ".[dev]"     # + pytest
```

Vous préférez conda ? `conda env create -f environment.yaml && conda activate elbow-helper` installe Python et pip, puis `requirements.txt`, la même liste de dépendances que déclare `pyproject.toml`.

## Prise en main rapide

Voir [`EXEMPLES.md`](https://github.com/warith-harchaoui/elbow-helper/blob/main/EXEMPLES.md) pour d'autres recettes : le coude de k-means, une abstention explicite, une courbe de saturation exponentielle, la figure de diagnostic, le repéreur autonome et le réglage de la configuration.

```python
import numpy as np
from elbow_helper import robust_knee, RobustKneeConfig

x = np.linspace(0, 1, 80)
y = np.where(x <= 0.3, 3*x, 0.9 + 0.2*(x - 0.3))
y = y / y.max() + np.random.default_rng(0).normal(0, 0.02, x.size)

result = robust_knee(x, y, config=RobustKneeConfig(random_seed=0))

if result.is_clear:
    print(result.knee_x, result.ci90, result.detection_rate, result.null_p_value)
else:
    print("no clear knee:", result.reason)
```

`curve` et `direction` sont facultatifs : si on les laisse vides, ils sont déduits des données (voir plus bas), mais rien n'empêche de les fixer soi-même, par exemple `robust_knee(x, y, curve="concave", direction="increasing", ...)`. `y` peut aussi être omis : un simple `robust_knee(y)` prend alors `0, 1, ..., n-1` comme axe `x` implicite.

Pour le coude classique d'un k-means ou d'un scree plot, une courbe convexe et décroissante :

```python
import numpy as np
from elbow_helper import RobustKneeConfig, robust_elbow

# inertie d'un k-means pour k = 1..24 : forte pente jusqu'à k = 6, plate ensuite (20 points au moins)
k_values = np.arange(1, 25)
inertia = np.where(k_values <= 6, 1000 - 150 * (k_values - 1), 250 - 5 * (k_values - 6))

result = robust_elbow(k_values, inertia, config=RobustKneeConfig(random_seed=0))  # convex/decreasing
print(result.knee_x)
# 6.0
```

## Forme et sens : la déduction automatique

Laisser `curve` ou `direction` vide revient à les déduire des données une fois nettoyées puis normalisées.

- `direction` vient du signe de la tendance entre `x` puis `y`.
- `curve` dépend de la position de la courbe (légèrement lissée) par rapport à la corde reliant son premier point au dernier : au-dessus, elle est concave ; en dessous, convexe. C'est la définition mathématique du terme, puis elle s'applique aussi bien à une courbe croissante qu'à une décroissante.

Les quatre combinaisons concave/convexe × croissant/décroissant sont ainsi couvertes sans jamais demander à l'appelant de nommer la forme à l'avance. Fixer `curve` ou `direction` explicitement l'emporte toujours sur la valeur déduite.

## Le contrat : une union étiquetée

`robust_knee` renvoie toujours l'un de deux types, tous deux sous-classes de `KneeResult` et qu'on distingue par `.is_clear` :

- `ClearKnee` : `knee_x`, `knee_x_norm`, `knee_index`, `ci90` (un intervalle bootstrap à 90 %, en unités des données, qui contient toujours `knee_x`), `detection_rate`, `smoothing_window`, `sensitivity`, `prominence`, `slope_contrast`, `bic_improvement`, `null_p_value`, plus l'ensemble des `diagnostics`.
- `NoClearKnee` : un code `reason` lisible par une machine, un `detail` en langage clair qui énonce la valeur mesurée et le seuil qu'elle devait franchir, plus les `diagnostics`.

L'abstention doit être traitée explicitement : il n'existe aucun repli silencieux vers une estimation approximative.

## Comment la décision se prend : le pipeline

1. **Prétraitement.** Les données sont nettoyées, triées, dédoublonnées, puis normalisées de façon robuste sur le carré unité. Leur forme globale est ensuite examinée par une corrélation de Spearman (une mesure, fondée sur les rangs, du caractère monotone de la courbe) et par une vérification de monotonie pondérée par l'amplitude.

   La corrélation de Spearman est mesurée sur des valeurs **à plateaux
   fusionnés** — ce détail compte plus qu'il n'y paraît. Une courbe
   saturante est surtout faite de sa queue plate ; or sous une corrélation de
   rangs, une queue plate forme un gros bloc de rangs ex æquo — donc plus le
   coude est franc, plus son Spearman brut est mauvais, puis le filtre finit
   anticorrélé avec ce qu'il filtre. Réduire chaque plateau à un représentant
   supprime cet artefact.

   Un plateau est détecté **à une tolérance lue sur le bruit de la courbe
   elle-même**, non par égalité exacte : des mesures réelles ne sont jamais
   identiques au bit près, si bien qu'un test exact ferait s'évaporer la
   protection dès la moindre présence de bruit. La tolérance est plafonnée à
   2 % de l'étendue totale : elle ne peut donc jamais devenir assez grande
   pour fusionner une vraie tendance puis relâcher le filtre qu'elle alimente.
2. **Recherche en espace d'échelles.** Le repéreur balaie une grille de fenêtres de lissage gaussien et de sensibilités et retient chaque candidat proposé.
3. **Filtres de base.** Les coudes en bordure, ceux de faible proéminence et ceux dont le rapport proéminence sur bruit est trop bas sont écartés.
4. **Regroupement par persistance.** Seuls survivent les coudes qui réapparaissent à un emplacement stable sur plusieurs échelles de lissage consécutives et sur la plupart des sensibilités testées. Le pipeline s'abstient si deux coudes paraissent également plausibles (`MULTIPLE_PLAUSIBLE_KNEES`).
5. **Confirmation par un modèle.** Deux exigences indépendantes, qu'un candidat doit franchir toutes les deux :
   - un **changement de pente robuste**, mesuré par un estimateur de Theil-Sen — une régression qui reste fiable même en présence de valeurs aberrantes ;
   - un **ajustement en ligne brisée continue** qui doit surpasser une simple droite deux fois : en validation croisée par blocs (on retire des tronçons entiers puis contigus de la courbe plutôt que des points isolés, pour qu'un tronçon retiré ne se déduise pas de ses voisins immédiats puis lisses, comme le ferait un simple point isolé) puis selon le critère d'information bayésien (BIC), un score qui récompense la qualité de l'ajustement tout en pénalisant les paramètres superflus.
6. **Bootstrap.** Toute la recherche est rejouée sur un bootstrap des résidus supposés i.i.d. (indépendants et identiquement distribués). Le coude doit être redétecté dans au moins 90 % des tirages, avec un intervalle resserré et unimodal.
7. **Test nul « sans coude ».** Un test de Monte-Carlo confronte le résultat à un modèle nul en ligne droite reprenant l'échelle de bruit du modèle accepté. Le coude observé doit rester significatif au seuil p ≤ 0,01.

Seul un candidat qui franchit chacune de ces étapes devient un `ClearKnee`.

## Codes d'abstention

`INSUFFICIENT_DATA`, `INVALID_INPUT`, `ZERO_RANGE`, `INCOMPATIBLE_GLOBAL_SHAPE`,
`NO_KNEE_CANDIDATES`, `ALL_CANDIDATES_WEAK`, `NO_PERSISTENT_CLUSTER`,
`MULTIPLE_PLAUSIBLE_KNEES`, `BOUNDARY_KNEE`, `WEAK_SLOPE_CHANGE`,
`TOO_FEW_SIDE_POINTS`, `SEGMENTED_MODEL_NOT_BETTER`, `BOOTSTRAP_UNSTABLE`,
`BOOTSTRAP_MULTIMODAL`, `NULL_NOT_REJECTED`, `INTERNAL_NUMERICAL_FAILURE`.

`TOO_FEW_SIDE_POINTS` ne signale pas la même chose que `WEAK_SLOPE_CHANGE`.
Avec le second, la pente a été mesurée des deux côtés du candidat et n'a
presque pas changé. Avec le premier, un côté compte moins de trois points, ou
trois points qui plient entre eux : la pente de ce côté n'a pas été mesurée.
Les spectres d'éboulis de dimension 1 ou 2 reçoivent ce code, car leur coude se
trouve à un ou deux points du bord gauche, hors de portée d'un test de
contraste de pente. Quand trois points alignés précèdent le candidat, le
détecteur lit la pente sur ces trois points. Un spectre de dimension 3 obtient
alors son coude en x = 4, pourvu que les filtres de bord laissent passer un
candidat aussi proche
(`RobustKneeConfig(min_side_points=2, boundary_min_samples=2,
boundary_margin=0.0)`).

Un code nomme la porte qui s'est fermée. Il ne dit pas si la courbe est
désespérée ou simplement trop peu mesurée. Comme ces deux situations appellent
des réponses opposées, chaque abstention porte aussi un `detail` : la valeur
mesurée, le seuil qu'elle devait franchir et les positions exprimées dans vos
propres unités en x plutôt que dans les unités normalisées où travaille la
porte.

`detail` est de la prose : elle suit donc `config.language`, soit `"fr"` soit
`"en"` (la valeur par défaut). Seule la formulation change. Le code de raison,
chaque seuil et chaque mesure restent identiques d'une langue à l'autre, si
bien que changer de langue ne change jamais le verdict.

```python
>>> result = robust_elbow(x, y, config=RobustKneeConfig(language="fr"))
>>> result.reason
'SEGMENTED_MODEL_NOT_BETTER'
>>> result.detail
"une ligne brisée n'ajuste pas mieux qu'une droite ici : le BIC ne gagne que
 6.824 au lieu des 10 exigés ; l'erreur hors échantillon augmente même de
 126.0 % lorsqu'on ajoute le pli"
```

La même phrase est recopiée dans `diagnostics["detail"]`, si bien que la ligne
de commande, l'API HTTP et le serveur MCP la transmettent sans travail
supplémentaire.

## Courbes qui s'étendent sur plusieurs ordres de grandeur : passer au logarithme

Le détecteur travaille sur la courbe normalisée sur le carré unité. Un `y` qui
chute de plusieurs décades voit donc tout ce qui suit ses premiers points
écrasé dans le dernier pour cent de ce carré. Le coin de la forme normalisée
n'est alors plus le coin que vous lisez sur le graphique. Le détecteur
rapportera fidèlement le premier.

L'inertie des k-moyennes est le cas courant : sur huit amas bien séparés, elle tombe d'environ 80000 à environ 500 avant même que la queue ne commence.

- Appliqué à la courbe brute, `robust_elbow` renvoie k = 6 ou 7 — exactement là où la construction de Kneedle place elle aussi le coude.
- Appliqué à `log(inertie)`, il renvoie exactement 8, le vrai nombre d'amas, sur chacune des graines testées.

Tracer une telle courbe sur un axe logarithmique revient déjà à regarder la forme transformée : autant confier la même au détecteur.

```python
result = robust_elbow(k_values, np.log(inertie))
```

## Configuration

Chaque seuil vit dans `RobustKneeConfig`, une dataclass figée (*frozen*) ; pour en changer un, on appelle `config.with_(...)`. Tous les seuils positionnels s'expriment en unités d'intervalle x normalisé. Les valeurs par défaut correspondent à un premier prototype fonctionnel : des nombres de réplicats volontairement modestes, pour qu'une exécution se termine en quelques secondes.

```python
RobustKneeConfig(bootstrap_replicates=100, null_replicates=200)
# qualité validation :
config.with_(bootstrap_replicates=500, null_replicates=1000)
```

`min_samples` vaut 20 par défaut. Ce plancher est délibéré plutôt qu'arbitraire : les portes de persistance puis de bootstrap ont besoin d'un espace d'échelles pour travailler, puis en dessous d'une vingtaine de points elles mesurent du bruit.

Une courbe d'erreur de reconstruction à seize points reste une chose légitime sur laquelle chercher un coude, aussi ce plancher n'est-il pas un mur : passez `config.with_(min_samples=8)` puis le pipeline s'exécute.

Lisez alors le résultat comme une indication plutôt que comme une confirmation. Les portes s'appliquent toujours ; elles disposent simplement de moins de matière, puis l'abstention `INSUFFICIENT_DATA` dit tout cela dans son `detail`.

Une précision sur ces seuils : ce sont des valeurs par défaut calibrées et prudentes, pas des constantes universelles. `cluster_tolerance` et `max_neighbor_shift` dépassent légèrement les 0,05 du plan de référence, pour absorber la gigue de discrétisation d'un ou deux échantillons propre au repéreur, aux tailles d'échantillon modestes (n de l'ordre de 60 à 100). N'hésitez pas à les recalibrer sur votre propre famille de courbes et de bruit.

## Diagnostics

```python
from elbow_helper.plotting import plot_diagnostics
plot_diagnostics(x, y, curve="concave", direction="increasing", out="diag.svg", language="fr")
```

![Figure de diagnostic : une courbe qui monte puis s'aplatit, avec le coude repéré et sa bande de confiance à 90 % en surbrillance, à côté d'une légende compacte avec la probabilité de détection, la p-value du modèle nul, le contraste de pente, une probabilité a posteriori dérivée du BIC et un score de qualité d'ajustement normalisé contre un pire cas.](https://raw.githubusercontent.com/warith-harchaoui/elbow-helper/main/assets/diagnostics.svg)

Le SVG est écrit à la main : sans matplotlib, sans rien à installer en plus — le diagnostic fait partie du cœur du paquet, ce n'est pas une option.

La courbe et son coude repéré voisinent avec une légende compacte, qui porte cinq nombres étayant l'estimation :

- la **probabilité de détection** ;
- la **p-value du modèle nul** ;
- le **contraste de pente** ;
- une **probabilité a posteriori dérivée du BIC** — les chances, sous l'approximation du facteur de Bayes de Kass puis Raftery, que le modèle à coude soit le bon ;
- un **score de qualité d'ajustement**, normalisé contre un pire cas délibérément pessimiste plutôt que contre la moyenne d'échantillon, trop facile à battre.

`doc/ELBOW-en.tex` démontre les deux derniers.

Quand les preuves sont trop faibles, la figure bascule dans un état d'abstention honnête plutôt que d'afficher un résultat trompeur : une courbe grisée en pointillés avec la raison, jamais un marqueur qui laisserait croire à plus de confiance que les données n'en autorisent.

## Limites

- Le lisseur actuel suppose un espacement régulier ou presque de `x`.
- La déduction automatique de `curve` et `direction` suppose une tendance réelle et sans ambiguïté. Sur des données trop faibles ou trop bruitées pour trancher avec confiance, le pipeline s'abstient avec `INCOMPATIBLE_GLOBAL_SHAPE` plutôt que de deviner, la même barrière qui filtre déjà les arguments `curve`/`direction` fournis explicitement.
- La détection reste discrétisée aux emplacements des échantillons. À `n` modeste, le coude repéré peut se situer à quelques échantillons de la vraie valeur (erreur médiane proche de 5 % de l'intervalle x, voire en dessous, sur la famille synthétique testée).
- Le modèle nul en ligne droite et le bootstrap des résidus i.i.d. conviennent à un bruit à peu près homoscédastique (de variance constante) et non corrélé. Les variantes en bootstrap sauvage (*wild*) ou par blocs mobiles restent à construire.
- Aucune méthode à données finies n'est infaillible. Les objectifs ci-dessus valent pour la famille de simulation documentée, pas pour n'importe quelle courbe.

## Repéreur autonome

Le repéreur réécrit de zéro s'utilise aussi seul, sans passer par le pipeline complet :

```python
from elbow_helper import KneeLocator
kl = KneeLocator(x, y, S=1.0, curve="concave", direction="increasing", online=True)
kl.knee, kl.all_knees
```

## Plusieurs coudes : `robust_knees`

`robust_knee` répond à « y a-t-il un coude ? ». Une courbe avec plusieurs vrais
changements de régime — trois paliers de prix sur une courbe de demande, par
exemple — appelle une autre question : combien de ruptures cette courbe
comporte-t-elle réellement puis où se trouvent-elles ? C'est à cela que répond
`robust_knees` (au pluriel), en quatre temps.

1. **Balayer tous les découpages.** Une programmation dynamique parcourt tous
   les nombres de segments possibles, de sorte qu'aucun candidat n'est sauté.
2. **Noter chaque candidat.** Un BIC modifié évalue la qualité d'ajustement
   tout en pénalisant chaque rupture supplémentaire : en ajouter une doit se
   justifier.
3. **Confirmer le gagnant.** Un test de permutation mélange les données des
   milliers de fois puis vérifie que l'ajustement réel se démarque de presque
   tous ces mélanges — dont aucun ne comporte de vraie rupture.
4. **Payer le prix de la recherche.** Tester plus de nombres de ruptures
   revient à lancer plus de ces tests, puis chaque test supplémentaire augmente
   le risque qu'un résultat paraisse significatif par pur hasard. Une
   correction de Bonferroni compense en durcissant le seuil que chaque test
   individuel doit franchir, à peu près en proportion du nombre de tests, ce
   qui maîtrise le taux de faux positifs global à mesure que l'espace de
   recherche grandit.

```python
import numpy as np
from elbow_helper import RobustKneesConfig, robust_knees

rng = np.random.default_rng(3)
x = np.linspace(0, 1, 100)
y = np.piecewise(
    x,
    [x < 0.3, (x >= 0.3) & (x < 0.65), x >= 0.65],
    [lambda t: 3 * t, lambda t: 0.9 + 0.2 * (t - 0.3), lambda t: 0.97 + 2.2 * (t - 0.65)],
) + rng.normal(0, 0.02, x.size)

result = robust_knees(x, y, config=RobustKneesConfig(random_seed=0, fwer_permutations=200))
print(result)
```

```text
Knees(k=2, x=[0.2929, 0.6465])
```

Les deux ruptures repérées tombent près des vrais changements de régime de la courbe, à 0,3 puis 0,65.

Contrairement à `robust_knee`, un résultat vide ici n'est **pas** une abstention. C'est la conclusion assurée du pipeline que la courbe n'a pas de vraie rupture, après avoir survécu aux mêmes filtres de recherche puis de faux positifs qu'un résultat non vide aurait dû franchir. Seul un échec du prétraitement — entrée invalide, trop peu de données, intervalle nul — renvoie `InvalidKnees` plutôt que `Knees`.

Voir `research/multiknee/RESULTS.md` puis `doc/ELBOW-en.tex` (sections 5 à 20) pour la validation derrière ce choix.

## Mathématiques

`doc/ELBOW-en.tex` démontre, depuis les premiers principes, chaque formule que ce paquet met en œuvre : la normalisation du pipeline à coude unique, le filtre de Spearman, la recherche de coude par courbe de différence, le regroupement par persistance, la pente de Theil-Sen, le BIC, la validation croisée par blocs, le bootstrap puis le test nul, jusqu'à la recherche multi-coudes derrière `robust_knees` (voir aussi `research/multiknee/RESULTS.md`).

- **L'intuition d'abord.** Un exemple travaillé précède chaque formule, pour des lecteurs allant de la fin du lycée jusqu'à un doctorat en mathématiques appliquées.
- **Le socle de vraisemblance est à côté.** Pourquoi `L := exp(E[log p])` plutôt qu'un produit brut, puis comment cette même construction se lit sur un modèle de classification, est isolé dans une note compagne, `doc/LIKELIHOOD-en.tex` — ce socle ne dépend en rien de l'ajustement de courbes.
- **Les références** se trouvent dans `doc/references.bib`, avec quelques renvois vers mes [livres IA préférés](https://deraison.ai/ai-books) là où une technique méritait un traitement plus long.
- **Du LaTeX natif, pas du Markdown**, vu le public visé. Compilez avec `latexmk -pdf ELBOW-en.tex` (ou `LIKELIHOOD-en.tex`) depuis `doc/`. Les copies déjà compilées se lisent aussi telles quelles : `doc/ELBOW-en.pdf` puis `doc/LIKELIHOOD-en.pdf`.

Ces deux notes mathématiques sont uniquement en anglais. Le reste des documents du projet (ce fichier, `EXEMPLES.md`, `PAYSAGE.md`) garde sa version française.

## Paysage

[🗺️ Paysage](https://github.com/warith-harchaoui/elbow-helper/blob/main/PAYSAGE.md) ([🇬🇧 LANDSCAPE.md](https://github.com/warith-harchaoui/elbow-helper/blob/main/LANDSCAPE.md)) : comment `elbow-helper` se positionne face à `kneed`, `ruptures`, `kneebow`, au `KElbowVisualizer` de Yellowbrick, au paquet R `segmented`, à l'estimation à l'œil et au réflexe de demander à un LLM, noté sur 11 critères et placé sur une carte construite par analyse en composantes principales (ACP), une méthode qui trouve les quelques directions selon lesquelles les outils diffèrent le plus et ramène les 11 critères sur ces deux axes.

## CLI / API / MCP

Au-delà de la bibliothèque Python, `elbow-helper` ouvre deux autres portes sur le même pipeline : une CLI click et une API HTTP avec un serveur MCP monté dessus. Les trois restent de simples adaptateurs autour du même cœur partagé (`elbow_helper._core_cli`), donc aucune ne peut dériver de ce que renvoie la bibliothèque elle-même.

```bash
pip install elbow-helper                 # bibliothèque + CLI click
pip install "elbow-helper[api]"          # + la surface HTTP FastAPI
pip install "elbow-helper[mcp]"          # + le serveur MCP (inclut [api])
```

```bash
# CLI
elbow-helper knee --y-values 0,0.17,0.34,0.51,0.67,0.84,1.01,1.01,1.02,1.02,1.02,1.02,1.02,1.03,1.03,1.03,1.03,1.03,1.04,1.04,1.04,1.04,1.04,1.05,1.05   # 25 points: min_samples is 20
elbow-helper knee --y-values 1,2,3 --strict   # abstention : JSON affiché, code de sortie 3 (0 sans --strict)

# API HTTP
uvicorn elbow_helper.api:app --reload
curl -X POST localhost:8000/knee -H 'Content-Type: application/json' -d '{"x": [0, 0.17, 0.34, 0.51, 0.67, 0.84, 1.01, 1.01, 1.02, 1.02, 1.02, 1.02, 1.02, 1.03, 1.03, 1.03, 1.03, 1.03, 1.04, 1.04, 1.04, 1.04, 1.04, 1.05, 1.05]}'

# MCP (fastapi-mcp monté sur la même app, sur /mcp)
uvicorn elbow_helper.mcp_server:app --port 8021
```

Chaque surface expose les quatre mêmes opérations, `knee`, `elbow`, `diagnostics` et `locator`, qui correspondent une à une à `robust_knee`, `robust_elbow`, `plot_diagnostics` et au `KneeLocator` autonome. Les données entrent en valeurs inline séparées par des virgules, en fichier `.npy` ou en colonne CSV (CLI) ou en corps JSON (listes `x`/`y`, `k`/`inertia` pour `/elbow`, HTTP). Les surcharges de `RobustKneeConfig` passent en `--config-json '{"bootstrap_replicates": 500}'` (CLI) ou en objet `config_overrides` (HTTP). L'opération `diagnostics` renvoie le SVG lui-même, pas un objet JSON qui l'enveloppe.

### En tant que skill d'agent

`skills/elbow-helper/` empaquette elbow-helper comme **skill Claude** *et* skill
**OpenCode**, pour qu'un agent puisse s'en saisir à votre place. Voir
[`skills/README.md`](https://github.com/warith-harchaoui/elbow-helper/blob/main/skills/README.md) pour l'installer (liens
symboliques vers `~/.claude/skills/` et `~/.opencode/skills/`) et
[`TRIGGERS.md`](https://github.com/warith-harchaoui/elbow-helper/blob/main/TRIGGERS.md) pour le catalogue exhaustif des
déclencheurs — `scripts/check_triggers.py` maintient la description du skill
alignée dessus ; la suite de tests échoue si une capacité cesse d'être
nommée.

## Auteur

[Warith HARCHAOUI](https://linkedin.com/in/warith-harchaoui)

## Remerciements

L'implémentation Kneedle réécrite de zéro dans `elbow_helper/locator.py` suit l'algorithme décrit par Satopää, Albrecht, Irwin et Raghavan (ICDCSW 2011). Sa logique de parcours, sa table d'orientation et son seuil de sensibilité reprennent de près les choix de [`kneed`](https://github.com/arvkevi/kneed), l'implémentation de Kevin Arvai, publiée sous licence BSD à 3 clauses :

> Copyright (c) 2017, Kevin Arvai
> Tous droits réservés.
>
> La redistribution et l'utilisation sous forme source ou binaire, avec ou sans modification, sont autorisées sous réserve des conditions suivantes : (1) les redistributions du code source doivent conserver l'avis de droit d'auteur ci-dessus, cette liste de conditions et la clause de non-responsabilité qui suit ; (2) les redistributions sous forme binaire doivent reproduire l'avis de droit d'auteur ci-dessus, cette liste de conditions et la clause de non-responsabilité qui suit, dans la documentation ou les autres éléments fournis avec la distribution.

`elbow-helper` n'a aucune dépendance d'exécution à `kneed` : l'algorithme est réécrit en NumPy pur, les appels à scipy étant remplacés comme documenté dans `locator.py`.

## Licence

BSD-3-Clause.
