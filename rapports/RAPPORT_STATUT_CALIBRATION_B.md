# Chantier B — statut de calibration hors échantillon gradué
# Rapport, 28 décembre 2026, privé, rien publié
# Protocole gelé avant implémentation et campagne :
# PROTOCOLE_B_GELE.md, SHA-256 359b782b0b8d4202215dd44e4ec7de284
# ff3adaae16bd660d02ed5025f119157

## Verdict d'abord

**Tenu et intégré.** Chaque calibration évaluée hors échantillon
porte maintenant un statut gradué en plus du statut existant :
`CALIBREE_VALIDEE_HORS_ECHANTILLON`, `CALIBREE_FRAGILE` ou
`NON_VALIDEE`, aux seuils gelés du protocole B (R² test ln u et D,
mae_D, réduction MAE contre nul et contre référence, largeurs
IC95 bootstrap de R et de mae_D, taux d'identifiabilité bootstrap,
trajectoires, zéro fuite — tous les critères, aucune moyenne).
Campagne conforme : simulé validé 3/3 (quartique, sextique,
leurre 2,5 — le gradué ne force pas 4), réel fragile 3/3 (ERA5,
solaire, finance), fragile synthétique par dérive tenu, leurre
sans référence non validé, fuites refusées code 2 et NON_VALIDEE,
conditions calibré validé, mécanisme déclaré NON_VALIDEE nommé,
même jeu A=B refusé. Un écart à l'attendu du protocole, nommé :
finance était attendu validée, elle sort fragile sur le seul taux
d'identifiabilité bootstrap (0,87 < 0,90 gelé) ; aucun seuil
déplacé. Verrous inchangés : `verdict_regime = None`,
`prediction = NON_DEMONTREE`, aucun champ loi/référence 4 créé.

En langage simple : avant, « tenu » voulait dire la même chose pour
une calibration précise au millième et pour une calibration réelle
juste sous la barre avec un intervalle large. Maintenant le code
dit en plus si la calibration est validée hors échantillon
(précise, stable, bat nettement le nul), fragile (tenue mais
imprécise ou instable sur au moins un critère nommé), ou non
validée (fuite, refus, non tenue, ou plancher fragile manqué).
Validée ne veut toujours pas dire loi ni référence 4 : stabilité
dans le domaine nommé, aux seuils gelés, rien de plus.

## Livrable

- Monolithe : `monolith/TLog_Universel_Propre.py`, version
  `2.9.0-universel-propre-statut-calibration`, schéma
  `tlog-universel-propre-v9`, 14 925 lignes, SHA-256
  `8b81ee19790f1f13dce0c11519c2e51f4a778591aaa10325a626537add18d406`,
  sceau `28b3129b…` vérifié, `--verify` code 0 `PROPRE_VERIFIE`,
  21 routes canoniques, aucune nouvelle route ni argument.
- Modules touchés : `20_conditions_tlog.py` (995 lignes : seuils
  gelés, bootstrap grappes, inversion trajectoires, statut gradué,
  intégration conditions), `22_calibration_d.py` (721 lignes :
  intégration calibration-d), `19_figures.py` (818 lignes : statut
  copié extraction/sidecars/étiquette macro, schéma figures v2),
  `16_gouvernance.py` (schémas de route conditions/calibration-d/
  figures v2), `17_routes.py` (516 lignes : capabilities),
  `00_entete.py` (version/schéma), `modules_propre/README.md`.
- Régénération depuis `modules_propre/` identique octet par octet
  (`build_propre.py --check` : True). Archive section 37 intacte
  `a17b6068…b02b2f`. Chantier D multivarié non touché.
- `--selftest` : 22/22. Autotests étendus : calibration_d 16/16
  (validée quartique/sextique, fragile par dérive, leurre et
  fuites NON_VALIDEE, verrous), conditions 12/12 (calibré validée,
  mécanisme et même jeu NON_VALIDEE, verrous), figures 10/10
  (statut copié, absent = null).
- Équivalence qualification/ancres contre baseline 2.8.0 capturée
  avant modification : identique hors gouvernance et sceau source
  (`baseline/equivalence.json`), aucun champ nouveau sur ces routes.

## Construction

- Champ `statut_calibration_hors_echantillon` + bloc
  `calibration_hors_echantillon` (seuils gelés recopiés, métriques,
  verdict par critère, critères manqués, raisons, provenance) sur
  `--calibration-d` (tous chemins : refus et garde m inclus,
  NON_VALIDEE) et `--tlog-conditions` (calibration externe
  seulement ; mécanisme déclaré = NON_VALIDEE nommé, correction
  non linéaire = NON_VALIDEE nommé, inversion linéaire non
  applicable). Statuts existants inchangés.
- Seuils constants du code, non surchargeables par le protocole de
  l'appelant. Validée : R² ln u ≥ 0,90, R² D ≥ 0,90, mae_D ≤ 0,10,
  réduction MAE vs nul ≥ 0,50, vs référence ≥ 0,30, largeur IC95
  bootstrap R ≤ 0,50, largeur IC95 bootstrap mae_D ≤ 0,20, taux
  d'identifiabilité ≥ 0,90, trajectoires ≥ 5, zéro fuite, tenu.
  Fragile : planchers 0,50 / 0,50 / 0,30 / 0,20 / 0,10 / 2,00 /
  0,60 / 0,70 / 3, et au moins un critère validée manqué.
  Sinon NON_VALIDEE.
- Métriques sur B jamais vu, R/s calibrés fixés, intercepts par
  condition de B réajustés (nuisance déclarée) : le R² teste la
  structure de pente s(R−D), pas la prédiction absolue de u.
  Baselines MAE : nul = moyenne des D du plan d'apprentissage
  (conditions : plan B déclaré, design connu), référence = R_cal.
  Bootstrap R par grappes conditions (calibration-d : bloc A ;
  conditions : jeu B, lignes A non fournies, limite nommée),
  n_boot = 200, graine protocole + 20261228, déterministe.
  Bootstrap mae_D par trajectoires B.
- Figures : statut du JSON source copié tel quel dans
  l'extraction, les sidecars micro/méso et macro et l'étiquette
  macro ; absent ou inconnu = null nommé ; jamais recalculé.
  Les routes figures micro/méso existantes sont inchangées hors
  ce champ nouveau du sidecar.

## Campagne gelée — résultats

Reproduction : `python3 checkpoints/d_multivarie_statut/campagne_B.py`
(données existantes calibration_d/conditions_tlog, provenance
là-bas ; fragile synthétique construit dans le script, graine
202612282, dérive R +0,15 et bruit B sigma 0,20, tolérance
protocole 0,25 nommée).

| Cas | Statut existant | Gradué | mae_D | R² ln u | R² D | larg. IC95 R | Manques validée |
|---|---|---|---|---|---|---|---|
| S1 quartique | TENUE | VALIDEE | 0,0037 | 1,000 | 1,000 | 0,009 | — |
| S2 sextique | TENUE | VALIDEE | 0,0033 | 1,000 | 1,000 | 0,005 | — |
| S3 leurre 2,5 | TENUE | VALIDEE | 0,0053 | 1,000 | 1,000 | 0,018 | — |
| S4 sans référence | NON_DEMONTREE | NON_VALIDEE | — | — | — | — | non tenue |
| S5a recouvrement | REFUSE rc2 | NON_VALIDEE | — | — | — | — | fuite |
| S5b lignes dupliquées | REFUSE rc2 | NON_VALIDEE | — | — | — | — | fuite |
| R1 ERA5 | TENUE | FRAGILE | 0,2169 | 0,961 | 0,889 | 0,270 | R² D, mae_D |
| R2 solaire | TENUE | FRAGILE | 0,2396 | 0,928 | 0,896 | 0,374 | R² D, mae_D, larg. mae, taux 0,87 |
| R3 finance | TENUE | FRAGILE | 0,0630 | 0,997 | 0,993 | 0,064 | taux 0,87 seul |
| Fragile dérive synth. | TENUE | FRAGILE | 0,1512 | 0,958 | 0,969 | 0,006 | mae_D |
| C7 conditions calibré | EVALUE_CALIBRE | VALIDEE | 0,0132 | 0,999 | 1,000 | 0,016 | — |
| C1 mécanisme | TENUES_MECANISME | NON_VALIDEE | — | — | — | — | pas calibré |
| C7c même jeu A=B | REFUSE rc2 | NON_VALIDEE | — | — | — | — | fuite |
| B6 figures macro | — | sidecar VALIDEE/FRAGILE/null | — | — | — | — | — |

- Réductions MAE : simulé 0,994–0,997 contre nul et référence ;
  ERA5 0,675/0,879, solaire 0,667/0,871, finance 0,913/0,961 —
  le réel bat le nul, c'est la précision (mae_D, R² D, bootstrap)
  qui le met en fragile, exactement le cas visé.
- Écart nommé : finance attendue validée au protocole, fragile
  par le seul taux d'identifiabilité bootstrap 0,87 (5 conditions
  A, rééchantillons à moins de 3 D distincts comptés non
  identifiables). Solaire même taux 0,87. Aucun seuil déplacé ;
  le taux mesure aussi la petitesse du plan, limite ci-dessous.
- Verrous vérifiés sur toutes les sorties B : verdict_regime
  None, prediction NON_DEMONTREE, aucun champ loi/reference4.
- Figures macro : sidecar sources
  [VALIDEE, FRAGILE, null (ancres sans statut)], étiquette macro
  avec statut, verdict agrégé toujours None.

## Limites nommées

- Seuils = conventions de lecture gelées avant campagne, pas des
  constantes physiques ; mae_D absolu suppose l'unité D comparable
  (axe de moment p pour solaire/finance : 0,10 en unités p).
- Bootstrap par grappes avec 5–6 conditions est grossier ; le taux
  d'identifiabilité pénalise les petits plans même précis
  (finance). Largeur = signal de précision, pas IC exact.
- Intercepts B réajustés : pas de prédiction absolue de u sur
  conditions nouvelles. Distinct (SHA) ne prouve pas
  indépendance, inchangé. Correction non linéaire conditions :
  gradué NON_VALIDEE nommé (inversion linéaire inapplicable).
- Générateurs simulés dans la famille du modèle : validée simulée
  en partie algébrique ; la discrimination est dans le réel
  fragile, le leurre, la dérive et les fuites.
- Validée/fragile ≠ loi, ≠ référence 4, ≠ régime, ≠ prédiction
  supérieure. Référence 4 universelle, T_log comme loi, régime et
  prédiction : toujours non démontrés.

## Provenance

Protocole gelé et haché avant implémentation, script, données du
cas fragile, sorties, résultats, baseline d'équivalence,
selftest/verify finaux, manifeste B : `checkpoints/
d_multivarie_statut/` (MANIFEST_B_SHA256.txt ; les fichiers du
chantier A voisin dans le même dossier ne sont pas inclus).
Données réutilisées : `checkpoints/calibration_d/` et
`checkpoints/conditions_tlog/` (provenance complète là-bas ;
réel = tables dérivées reel_tlog, ERA5/Open-Meteo CC BY 4.0,
SILSO, FRED). Rien publié.
