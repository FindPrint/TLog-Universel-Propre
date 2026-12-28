# Rapport final privé — niveau supérieur + S70 (2026-12-27)
Privé, rien publié, aucun dépôt. Monolithe principal intact, SHA-256
f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464
vérifié début et fin. Copie privée modifiée, un seul fichier monolithe
20896 lignes, SHA 79c2bbc80138d42b5b4c41dc4b3ab910e32a7f04cc6a714742e1164efbf4e662,
section 20 ajoutée : route --private-next, trois verdicts séparés,
familles de flux. Protocoles gelés avant runs :
PROTOCOLE_GELE_PRIVE.md, PROTOCOLE_S70_PRIVE.md (§6 criticité,
§7 saturation+divergence+criticité ajoutés par Zackary en cours de lot,
avant lecture des résultats S70).

## En simple
Le pipeline répondait à trois questions avec un seul mot. Maintenant la
copie répond séparément : y a-t-il un lien, y a-t-il une cassure, y a-t-il
un régime. Le regroupement des flux dérivés en familles corrige un vrai
défaut. Deux portes ont échoué proprement et nomment les corrections :
la pente de référence trop rigide, et le seuil du scan biaisé. Le signal
PDAC se réplique dans une cohorte externe sur trois. Et saturation,
divergence et criticité coexistent bien toutes les trois, mesuré sur
Ising à Tc et le branchement critique, mais aucun des 29 champs ne lit
les trois séparément : seule la famille C3 est concordante.

## Chantier 1+3 — trois verdicts, cassure vs pente, familles
- PDAC TCGA : LIEN oui p=0,005 seuil PROLIF -0,873 ; CASSURE non
  deltaBIC=-76,8 p=0,84 ; RÉGIME non établi. Nul externe : non et non.
- Ising bin200 : LIEN oui seuil 2,360 p=0,005 ; CASSURE oui pente à
  2,105 deltaBIC=653 p=0,005, seuil de cassure avant Tc.
- Quantique 4x4 : LIEN oui h=2,675 p=0,005 ; CASSURE oui pente à 2,35
  deltaBIC=530 p=0,005, à lire avec la calibration ci-dessous.
- Stationnaire : LIEN non p=0,214 ; CASSURE non ; rotations de familles
  3/3 NON, contre 6/6 SOLIDE en rotations de flux dérivés au retest.
  Porte chantier 3 tenue. Familles : Ising 5 flux -> 2, quantique 7 -> 5.

## Calibration synthétique, 34 cellules, 200 répétitions
- None et sigmoid k=2,5 : fausses cassures 0 % sauf sigmoid5 n=2000 4 %.
- Sigmoid k=10 : 3 % n=121, 10 % n=178/200, 100 % n=2000. Porte 5 %
  ÉCHOUÉE : pente de référence spline df4 trop rigide à grande taille.
- Bruit AR(1) rho=0,5 : fausses cassures 18-41 %. Porte ÉCHOUÉE :
  permutation des résidus ne respecte pas la corrélation.
- Marche 1 sigma : 100 % partout, porte puissance tenue ; 0,5 sigma
  26-100 % selon n. Charnière pure : 0 %, spline absorbe la pente.
Correction nommée dev2 : pente de référence de souplesse calibrée selon
n, nuls par blocs/IAAFT pour corrélation, décision sur les deux.

## Chantier 2 — calibration Ising, porte FAIL
28/28 rampes SOLIDE p=0,00498. Biais rapide +0,014..+0,044, lent
-0,056..-0,003, extrapolation vitesse zéro 2,223 IC [2,204;2,243],
Tc=2,269 hors IC, biais -0,046 > porte 0,02. Binder équilibre
2,263-2,268 IC contenant Tc : générateur correct, biais de définition
du seuil du scan. TFIM 1D seuil 1,025 aux L12/14/16, hc=1, width90 0,33.
Correction nommée dev2 : seuil centre de plateau / pic de
susceptibilité jugés contre Binder sur les mêmes rampes.

## Chantier 4 — PDAC confirmation seuil gelé, partielle
Percentile 11,236 %, directions gelées TCGA, 20000 permutations.
GSE71729 n=145 effet +0,306 p=0,005 9/12 ; GSE62452 n=69 +0,242
p=0,068 9/12 ; ICGC n=70 +0,027 p=0,42 4/12. Référence TCGA +0,682.
Aucune conclusion clinique.

## S70 — rotation, saturation+divergence+criticité, 29 champs
Atlas 120 séries, 40 systèmes, 3 graines, batterie 29 champs n=2000.
Lyapunov : Lorenz 0,856, Rössler 0,079, Hénon 0,415, logistique 0,693.
Kuramoto R 0,119 -> 0,408 à Kc -> 0,939. Criticité Ising tau
2,3 -> 36,8 à Tc -> 11,7 ; branchement tau 153 à m=1.
Matrice 2x2x2 : cellule des trois ensemble réelle au sens divergence
des corrélations, même échelle : Ising à Tc, branchement critique,
Kuramoto à Kc faiblement. Aucun système avec Lyapunov>0 en plus.
Chaos confiné = saturation+divergence Lyapunov sans criticité.
29 champs confiné vs divergence : meilleurs PCAIntrinsic95 AUC 0,970,
CorrelationD2 0,958, VisibilityGraph 0,904 ; faibles SampleEn 0,504,
Hurst 0,467 ; SpectralDimension non évaluable 114/120. Familles :
C3 seule concordante AUC médiane 0,813 ; C1 0,585, C2 0,422, C4 0,467
partagées. Aucun champ ne suit la rotation. Criticité : BoxCounting
sépare critique vs chaos 0,983 mais pas critique vs fuite 0,352 ;
PCAIntrinsic95 inverse. Distance au critique : meilleur Spearman
-0,614, aucun champ cohérent sur les quatre familles. Les champs
lisent le ralentissement critique tantôt saturation, tantôt divergence.
Sync 2 Lorenz non atteinte, négatif gardé. Réserves Chua/Duffing/
Mackey-Glass non lancées, phase C.

## Verdict et suite proposée
Meilleure version démontrée sur : séparation des verdicts, familles de
flux. Pas encore démontrée sur : cassure calibrée, seuil précis,
lecture des trois propriétés par les champs, référence 4.
Suite dev2, dans la copie seulement : pente calibrée + nuls corrélés,
seuil centre de plateau vs Binder, sorties saturation/divergence/
criticité séparées fondées sur C3 et les champs nommés, puis S70
phase C sur réserves et test référence 4 dédié. Nouveau dépôt
seulement si dev2 passe ses portes et sur le mot de Zackary.
