# Protocole gelé — portes systèmes et tailles, 28 déc. 2026 (09 h 02 EST, go Zackary)
Écrit et haché AVANT génération du jeu B. Aucun réglage après lecture B.
Privé, rien publié. Monolithe propre 2.3.0 `--evaluate-gates` opt-in seulement.

## Calibration A / test B jamais vu
- A (calibration seulement) : Ising L8/L10 graines 101/102, TFIM L6/L8,
  Kuramoto N50 graine 103, branchement 104, logistique 105, témoins 106-109.
  Tensions dans `tensions_A.json`, règle `scripts/calibration_A.py`,
  calibration `calibration_externe_A.json` (SHA au manifeste).
  Votes C2/C3/C4/C6 seulement (C1/C5 écartées, dispersion A extrême :
  C1 -1,40 à 15,49 ; C5 1,00 à 6,34 sur les transitions A).
  Bandes disjointes : transition = étendue A élargie 10 % + 0,02,
  saturation dessous, surge dessus. d_ref T_log = médianes A par classe.
- B (test, graines/tailles jamais vues en calibration) : Ising L12/16/24/32
  graines 201-204 ; TFIM 1D exact L10/12/14 ; Kuramoto N80/120 graines
  205/206 ; branchement graines 207/208 ; logistique graine 209 ;
  témoins négatifs blanc/AR1/sinus/Ising stationnaire T=3,50 L16
  graines 210-213. Vérités externes : Tc Ising 2,269185, hc TFIM 1,
  Kuramoto Kc ~1,6 (fréquences N(0,1)), branchement m=1, logistique
  accumulation 3,5699 / chaos 3,57+. Vérités post-hoc seulement,
  jamais dans le pipeline.

## Puissance Holm calculée avant
3 nuls sans IID (iaaft, blocs, residus), alpha 0,05, correction Holm.
Plancher p ajustée = 3/(n_null+1). n_null=39 (run précédent) : 0,075 > 0,05,
porte impossible par construction. Choix gelé n_null=99 : résolution
p brute 0,01, plancher Holm 0,03 <= 0,05 ; rejet possible si les trois
p brutes sont au plancher (p ajustées 0,03) ; en général il faut
p_min <= 0,0167, p_médiane <= 0,025, p_max <= 0,05. Puissance non
garantie : elle dépend de l'écart réel score/nuls, inconnu avant B.

## Critères gelés (identiques par système, protocole JSON par système)
Graine portes 20261228, n_null 99, alpha 0,05, Holm, nuls iaaft,blocs,residus.
Candidat saturation/transition/surge seulement si : seuil évaluable
anti-bord, p Holm toutes <= 0,05, accord ancres >= 0,6 et >= 3 votes
(sans moyenne), stabilité m (d ne suit pas m), dispersion échelles
pas 1/2/5 <= 20 pts. Sinon abstention motivée. Attente descriptive :
transition sur les balayages B, abstention sur les témoins négatifs ;
aucun critère de succès global inventé après coup, comptes rapportés tels quels.
Prédiction active : horizon 5, delta 0,5 sd, fenêtre 20, min_train 60,
pas origines 2, seuil alarme 0,5, coefs pente 2,0 / variance 0,5,
événements min 5, rappel min 0,5, faux positifs max 0,2, IC blocs 5/200.
EVALUEE_SUPERIEURE_HORS_ECHANTILLON seulement si Brier < persistance,
AR1 et tendance avec IC95 différence entièrement sous 0 ; sinon
ECHEC_BASELINE ou NON_DEMONTREE si événements insuffisants.
T_log actif : fractions tailles 0,3/0,5/0,7/0,85/1,0, accord signes
>= 0,6, d par classe C2/C3/C5/C6 jamais moyenné, d_ref calibration A,
garde artefact m obligatoire. Flux principal déclaré par système :
Ising m, TFIM mz2, Kuramoto R, branchement logpop_mean,
logistique x_mean, témoins x (m stationnaire).
