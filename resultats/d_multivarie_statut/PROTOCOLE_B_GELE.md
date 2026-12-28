# Protocole gelé — Chantier B : statut de calibration hors échantillon gradué
# 28 décembre 2026, privé, rien publié. Écrit et haché AVANT la campagne B
# et avant toute implémentation du statut. Aucun seuil ci-dessous ne sera
# déplacé après les runs ; un écart éventuel sera nommé, pas corrigé en silence.

## Question

Le statut binaire actuel (tenu / non démontré) ne distingue pas une
calibration précise et stable d'une calibration tenue aux tolérances
déclarées mais imprécise (ex. réel calibration_d : erreur D moyenne
0,217–0,240 sous la barre 0,25, IC95 de R larges). Chantier B ajoute un
champ gradué, sans changer les statuts existants ni les verrous :

`statut_calibration_hors_echantillon` ∈ {
  `CALIBREE_VALIDEE_HORS_ECHANTILLON`,
  `CALIBREE_FRAGILE`,
  `NON_VALIDEE` }

plus un bloc `calibration_hors_echantillon` (métriques, seuils gelés,
raisons par critère, provenance du calcul). Le champ est ajouté à
`--calibration-d` (toujours) et à `--tlog-conditions` quand la source
est une calibration externe jeu A / jeu B ; source mécanisme déclaré =
`NON_VALIDEE` nommé « pas une calibration hors échantillon » (une
référence déclarée n'est pas calibrée). Figures : le statut, s'il est
présent dans le JSON source, est copié dans l'extraction, le sidecar
(micro/méso et macro) et l'étiquette macro ; jamais recalculé.

## Verrous inchangés (non négociables)

- `verdict_regime = None`, `prediction = "NON_DEMONTREE"` partout où
  ils existent déjà ; aucun champ loi / référence 4 créé ni passé à
  True (absents de ces routes : ils restent absents).
- Statuts existants inchangés (`CALIBRATION_D_TENUE_DOMAINE_NOMME`,
  `CALIBRATION_D_NON_DEMONTREE`, `REFUSE_FUITE_OU_DECOUPAGE`,
  `TLOG_EVALUE_CALIBRE_DOMAINE_NOMME`, etc.) ; le gradué est un champ
  supplémentaire, jamais un remplacement.
- Chantier D multivarié : non touché. Aucune nouvelle route, aucun
  nouvel argument CLI (contrats inchangés en arguments).
- Seuils gradués : constantes du code, non surchargeables par le
  protocole de l'appelant (l'appelant déclare domaine, découpage et
  tolérances tenu/non-tenu existantes ; il ne peut pas desserrer le
  gradué). Les seuils sont recopiés dans chaque sortie.

## Métriques hors échantillon (définitions gelées)

Évaluation sur le jeu test B jamais vu pour l'apprentissage
(calibration-d : bloc B ; conditions : jeu B = entrée, calibration
apprise jeu A externe). Modèle évalué : R et s calibrés fixés,
intercepts par condition/trajectoire de B réajustés (nuisance déclarée,
comme l'ajustement fixé existant).

1. `r2_test_ln_u` = 1 − SS_modèle/SS_nul sur ln u de B, SS_nul =
   intercept seul par condition (pente 0), SS_modèle = n_B·RMSE_fixé².
2. `r2_test_D` = R² de D_estimé (inversion par trajectoire B,
   D_estimé = R_cal − pente_trajectoire/s_cal) contre D déclaré.
3. `mae_D` = erreur absolue moyenne d'inversion D sur B.
   Baselines : `mae_D_nul` = prédire la moyenne des D déclarés du
   plan d'apprentissage (calibration-d : D de A ; conditions : D
   déclarés du plan B, design connu, aucune valeur u utilisée) ;
   `mae_D_reference` = prédire D = R_cal.
   Réductions : `reduction_mae_vs_nul` = 1 − mae_D/mae_D_nul,
   `reduction_mae_vs_reference` = 1 − mae_D/mae_D_reference
   (null si baseline nulle).
4. IC95 bootstrap de R : rééchantillonnage par grappes conditions
   (calibration-d : conditions du bloc A, réajustement libre R,s ;
   conditions : conditions du jeu B, réajustement libre R,s — la
   calibration externe ne fournit pas les lignes A, limite nommée).
   n_boot = 200, graine = graine du protocole + 20261228 (déterministe),
   percentile 2,5/97,5 des R identifiables (|s| ≥ s_abs_min du
   protocole, ≥ 3 D distincts). Sortie : intervalle, largeur,
   taux d'identifiabilité des rééchantillons.
5. IC95 bootstrap de mae_D : rééchantillonnage des trajectoires B
   (erreurs |D_estimé − D_déclaré|), n_boot = 200, même graine + 1.
   Sortie : intervalle et largeur.
6. Zéro fuite : aucun refus fuite/découpage, SHA canoniques A ≠ B
   (calibration-d) ou SHA jeu A ≠ SHA jeu B (conditions, déjà exigé),
   aucune ligne (D,b,u) identique A/B (calibration-d, déjà exigé).
   Toute fuite ou refus ⇒ `NON_VALIDEE`, métriques nulles nommées.

## Seuils gelés (tous les critères, pas de moyenne, pas de compensation)

`CALIBREE_VALIDEE_HORS_ECHANTILLON` si et seulement si : zéro fuite,
statut existant tenu (echecs vide), et TOUS :
- r2_test_ln_u ≥ 0,90
- r2_test_D ≥ 0,90
- mae_D ≤ 0,10
- reduction_mae_vs_nul ≥ 0,50
- reduction_mae_vs_reference ≥ 0,30
- largeur IC95 bootstrap R ≤ 0,50
- largeur IC95 bootstrap mae_D ≤ 0,20
- taux d'identifiabilité bootstrap R ≥ 0,90
- trajectoires B évaluables ≥ 5

`CALIBREE_FRAGILE` si et seulement si : zéro fuite, statut existant
tenu, tous les planchers fragiles ci-dessous, et au moins un critère
validée manqué :
- r2_test_ln_u ≥ 0,50
- r2_test_D ≥ 0,50
- mae_D ≤ 0,30
- reduction_mae_vs_nul ≥ 0,20
- reduction_mae_vs_reference ≥ 0,10
- largeur IC95 bootstrap R ≤ 2,00
- largeur IC95 bootstrap mae_D ≤ 0,60
- taux d'identifiabilité bootstrap R ≥ 0,70
- trajectoires B évaluables ≥ 3

`NON_VALIDEE` sinon : fuite/refus, statut existant non tenu, métrique
indisponible (R non identifiable, aucune trajectoire, bootstrap
insuffisant < 20 R identifiables), ou plancher fragile manqué.
Chaque critère sort avec valeur, seuil validée, seuil fragile et
verdict par critère ; la raison du statut nomme les critères manqués.

Justification des ordres de grandeur (avant runs B) : mae_D 0,10/0,30
en unités D déclarées sépare l'erreur simulée connue (~0,004) et
finance (~0,063) de l'erreur réelle imprécise connue (0,217–0,240) ;
largeur R 0,50/2,00 sépare les IC simulés connus (~0,02–0,07) des IC
réels connus (jackknife 0,18–1,17) sans exclure le réel d'emblée ;
R² 0,90/0,50 et réductions MAE 0,50/0,20 sont des barres usuelles
« explique l'essentiel / bat nettement le nul » contre « signal
présent mais faible ». Ce sont des conventions de lecture gelées,
pas des constantes physiques ; elles sont nommées comme telles.

## Campagne de validation (après implémentation, seuils ci-dessus)

Données existantes `checkpoints/calibration_d/` (provenance là-bas :
simulé = échantillons hypothétiques graines dans campagne.py ; réel =
tables dérivées reel_tlog, ERA5/Open-Meteo CC BY 4.0, SILSO, FRED) :

- B1 validé attendu : S1 quartique, S2 sextique, S3 leurre 2,5
  (le gradué ne force pas 4), R3 finance en réel.
- B2 fragile attendu : R1 ERA5, R2 solaire (tenus mais imprécis) ;
  plus un cas synthétique fragile construit pour la campagne
  (dérive R A→B déclarée, tolérances protocole élargies nommées) si
  le réel ne donne pas de fragile — construction et graine écrites
  dans le script de campagne, avant son run.
- B3 non validé attendu : S4 leurre sans référence.
- B4 fuite refusée : S5b lignes dupliquées (et S5a recouvrement) ⇒
  statut existant REFUSE code 2 et gradué NON_VALIDEE.
- B5 conditions T_log : calibration externe jeu A/B tenue
  (données checkpoints/conditions_tlog/) ⇒ gradué calculé ;
  mécanisme déclaré ⇒ NON_VALIDEE nommé ; même jeu A=B ⇒ refus
  existant + NON_VALIDEE.
- B6 figures : macro sur JSON calibration-d ⇒ statut dans sidecar
  et étiquette ; JSON sans statut ⇒ champ null nommé, inchangé.
- B7 verrous : verdict_regime None, prediction NON_DEMONTREE dans
  toutes les sorties B ; aucun champ loi/reference4 créé.
- B8 équivalence : qualification/ancres avant/après identiques hors
  gouvernance, sceau et champs nouveaux ; régénération
  modules_propre identique octet par octet ; --verify PROPRE_VERIFIE ;
  --selftest complet (autotests calibration_d et conditions étendus
  aux trois statuts + fuite + verrous).

Version : bump mineur cohérent 2.9.0, schéma monolithe v9, schémas de
route calibration-d et conditions v2, figures v2 (sidecar). Archive
section 37 intacte, SHA vérifié. Rien publié.

## Limites nommées d'avance

- Intercepts B réajustés : le R² teste la structure de pente
  s(R−D), pas la prédiction absolue de u sur conditions nouvelles.
- Bootstrap par grappes avec peu de conditions (réel : 5–6) est
  grossier ; la largeur est un signal de précision, pas un IC exact.
- mae_D absolu suppose l'unité D comparable entre domaines ; pour un
  axe de moment p, « 0,10 » est en unités p, nommé en sortie.
- Distinct (SHA) ne prouve pas indépendance : inchangé.
- Validée ≠ loi, ≠ référence 4, ≠ régime, ≠ prédiction supérieure :
  stabilité hors échantillon dans le domaine nommé, aux seuils gelés.
