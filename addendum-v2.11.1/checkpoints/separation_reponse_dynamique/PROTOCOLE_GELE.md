# Protocole gelé — séparation réponse observée / dynamique réelle C1–C8
Date : 2026-12-29, avant tout calcul de la campagne. Suite de la carte linéaire/non linéaire/mixte non tenue (dynamique vote réservés 0,351 contre 0,60 ; faux non-linéaire sur linéaire 84,6 % ; carte 0,074 contre 0,45). Privé, rien publié.
Monolithe de départ : 2.11.0, 16 006 lignes, SHA-256 364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138. Intact sauf intégration opt-in descriptive si toutes les portes tenues.

## Question et principe de séparation (porte première)
La confusion à séparer : une réponse observée statique non linéaire fait lire « dynamique non linéaire » sur une dynamique linéaire. Principe déclaré d'avance, avant calcul : une réponse statique strictement monotone est inversible par les rangs — la gaussianisation par rangs (quantiles normaux des rangs empiriques) la retire exactement, aux égalités près, sans connaître sa forme, et conserve la structure ordinale de la dynamique. Une réponse non monotone (pli, valeur absolue, carré) n'est pas inversible par les rangs : aucun verdict de dynamique n'est émis. Une réponse non déclarée n'est pas devinée : abstention.
Ordre gelé : (1) déclaration de la réponse, (2) séparation par gaussianisation si réponse linéaire ou monotone déclarée, abstention sinon, (3) seulement ensuite lecture de la dynamique par familles. Aucune chaîne C1→C8, aucun ordre entre classes, référence 4 non déplacée, T_log absent des traits et des étiquettes.

## Échelle primaire déclarée d'avance : micro
Primaire = micro, série entière n=3200, sans moyennage par blocs. Justification a priori, sans recycler aucun score antérieur : la réponse statique agit point par point ; son inversion par les rangs n'est exacte qu'à la résolution où elle a agi. Moyenner par blocs après une réponse non linéaire mélange réponse et dynamique de façon irréversible (inégalité de Jensen : la moyenne d'une transformée n'est pas la transformée de la moyenne) et détruit l'ordre fin que la gaussianisation doit préserver. Méso (blocs de 4, après gaussianisation seulement, donc moyennage linéaire d'une série déjà séparée) sert uniquement au nul IAAFT ; macro n'est pas calculée et ne peut rien secourir.

## Systèmes (tous neufs)
18 systèmes connus (calibration, 4 graines neuves 20271401+) et 18 systèmes réservés (3 graines neuves 20271501+), familles et paramètres distincts entre connus et réservés et distincts des connus/réservés de la carte précédente. Liste exacte figée dans runner.py avec ce protocole. Vérité par construction simulée.
Dynamique : LINEAIRE / NON_LINEAIRE / MIXTE, 6 systèmes par dynamique dans chaque ensemble.
Réponse déclarée, connus : 3 linéaires (identité) et 3 monotones statiques par dynamique (entraînement du lecteur sur séries gaussianisées seulement).
Réponse, réservés, par dynamique : 2 linéaires, 2 monotones statiques, 1 non monotone déclarée (abstention exigée), 1 non déclarée (réponse réelle monotone ou non monotone cachée au lecteur, abstention exigée). Les séries réservées « scorables » sont donc les 36 à réponse linéaire/monotone déclarée ; les 18 autres testent l'abstention.
n=3200 après burn-in. Standardisation par série déclarée après gaussianisation ; l'échelle absolue n'est pas un trait.

## Champs estimables déclarés
26 champs batterie_champs du monolithe, déclarés estimables d'avance. Exclus d'avance car non estimables en pratique (catégoriel non numérique ou absent dans la grande majorité des lectures antérieures, fait d'estimabilité, pas un score) : SpectralRegime, SpectralDimension, CorrelationD2. Familles, un vote par famille, jamais moyennées en verdict : C2 rugosité 7 (Higuchi, Katz, Petrosian, Sevcik, BoxCounting, DFA_Dim, PermutationEntropy), C3 transition 4 (InformationD1, TwoNN, VisibilityGraph, FisherInfo), C5 complexité 6 (LevinaBickel, PCAIntrinsic95, LocalPCA, GraphDimension, MFA_Dim, LZ76_Witness), C6 chaos 9 (SpectralBeta, SpectralR2, SpectralDimensionBruteInfo, Hurst, HurstRS_Raw, SampleEn, MaxLyapunov, MultifractalDeltaAlpha, SingularityFmax).
C1 confinement et C4 ralentissement : champs directs, lecture séparée, hors vote.
Baselines linéaires simples sur série gaussianisée : lag1, R2 AR(5) causal, écart-type des différences / écart-type, pente de tendance normalisée, asymétrie.
C8 IAAFT : 3 substituts sur la série gaussianisée méso (blocs de 4 après séparation), graine dérivée déclarée ; par champ z robuste, par famille proportion de champs |z|>2, score IAAFT = médiane des 4 proportions de familles (jamais une moyenne de familles ; le verdict principal reste le vote).

## Classifieur gelé
Centroïde le plus proche par famille, standardisation médiane/IQR apprise sur connus gaussianisés seulement, champs manquants imputés par médiane connus et comptés. Vote familles = majorité des 4 familles ; abstention si égalité de votes. Exactitude équilibrée principale : abstention comptée comme erreur. Aucun réglage après lecture des réservés, aucune substitution de système, graine, champ ou seuil. Un système qui diverge ou produit des champs absents est nommé, pas remplacé.

## Portes (toutes requises pour intégration ; porte 1 d'abord)
1. Séparation réponse/dynamique : (a) abstention 100 % sur réponse non déclarée et sur réponse non monotone déclarée ; (b) faux NON_LINEAIRE/MIXTE sur dynamique linéaire à réponse monotone déclarée ≤ 25 % des séries non abstenues de cette cellule.
2. Dynamique réservée scorable, vote familles : exactitude équilibrée (abstention = erreur) ≥ 0,60.
3. Vote familles ≥ baseline linéaire simple + 0,05 (exactitude équilibrée dynamique réservée scorable).
4. Abstention sur séries scorables ≤ 40 %.
5. Invariance à la réponse : exactitude équilibrée dynamique ≥ 0,55 séparément en réponse linéaire et en réponse monotone, écart entre les deux ≤ 0,20.
6. IAAFT : AUC dynamique non linéaire+mixte contre linéaire, séries scorables, ≥ 0,70.
7. Estimabilité : champs manquants ≤ 5 % des lectures des 26 champs déclarés (micro, records lus : connus + réservés scorables).
Si une porte échoue : aucune intégration, monolithe 2.11.0 intact, échecs nommés. Si toutes tiennent : intégration opt-in descriptive seulement (séparation déclarée + abstention), verdict régime null, théorie livrée ensemble.

## Limites déclarées d'avance
Systèmes simulés, vérité par construction ; réponse statique seulement, monotone ou non monotone ; la réponse est déclarée, pas détectée — ce protocole ne prétend pas reconnaître une réponse inconnue, il s'abstient ; gaussianisation par rangs sur n=3200, égalités et discrétisation non testées ; centroïde simple non optimisé ; 3 substituts IAAFT seulement ; MIXTE est une étiquette de construction hétérogène, pas une classe physique unique.
