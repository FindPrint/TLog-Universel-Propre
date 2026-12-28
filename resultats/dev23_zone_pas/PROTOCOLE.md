# Dev23 — zone d'instabilité + sensibilité au pas (protocole gelé)

Gelé le 2026-12-28, avant tout résultat dev23 (calibration du
plancher incluse, voir §3), avant modification du monolithe propre.
Privé, rien publié. Archive
`monolith/TLog_Private_Next_Monolith.py` (27 445 lignes, SHA-256
`a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`)
intacte, vérifiée avant/après, jamais modifiée. Monolithe propre
avant : `monolith/TLog_Universel_Propre.py`, 16 493 lignes,
version `1.0.0-universel-propre`, SHA-256
`2981f3f92f216e9b297d914213a7b85b230b2bbb2bb42648279f121dfa210e28`.
Aucune réécriture des moteurs (étape 2 séparée) : surcouche
section 39 seulement. Référence 4, T_log, régime, prédiction non
démontrés ; `verdict_regime = None`, `prediction = NON_DEMONTREE`
partout. Aucun réglage après lecture des résultats de validation ;
un échec reste un échec rapporté, la partie fautive est alors
étiquetée non validée dans le rapport et dans `--capabilities`,
ou retirée, en le disant.

## 1. Contexte dev22 (déjà connu, base du chantier)

- Stabilité scan : zones centrales 80 % inter-fenêtres 45,9 pts
  (climat), 59,1 (solaire), 58,1 (finance) contre 15 exigés ;
  point scan non rapportable sans sa zone. Synthétique rupture
  bruitée : zone calibrée tenue sur fenêtres admissibles
  (couverture 20/20, largeur médiane 0,37 pt). Transition lisse :
  zone largeur 0, couverture 0/20, plancher de largeur manquant.
- Branche lisse sensible au pas : même courbe NIST thermocouples
  pas 1 °C route `lisse_pics` estimation 329, pas 10 °C route
  `bruite_scan` estimation 200. Équinoxes JPL retrouvés à
  -1,88 j / +2,24 j (critère 7 j). La route dépend du pas autant
  que de la nature.

## 2. Zone d'instabilité — construction gelée

Routes concernées : `--axe`, `--cascade`, `--mono`, `--rotation`,
`--aiguillage`. Chaque sortie de ces routes porte un champ
`zone_instabilite` ; le point principal existant n'est ni déplacé
ni masqué (équivalence §6), mais `point_rapportable_seul = False`
toujours : le point ne se rapporte jamais sans la zone.

- Fenêtres déclarées, identiques dev22 : tailles relatives
  0,30 / 0,50 / 0,70 / 0,85 / 1,00, départs par pas de 0,10 plus
  départ final 1-taille, soit 22 fenêtres. Tri par contrôle
  croissant. Flux : toutes les colonnes hors contrôle, sauf
  `--mono`/`--cascade` avec `--column` explicite (cette colonne
  seule) ; contrôle absent = index de ligne déclaré comme tel.
- Par fenêtre : moteur aiguillage existant tel quel
  (`pn_aiguillage` d'origine, seuil bruit inchangé
  0,04206727548990689, bande ambiguë [seuil/1,5 ; seuil×1,5]).
  Estimation retenue si route `bruite_scan` ou `lisse_pics`,
  estimation présente, et anti-bord strict : scan = split
  évaluable par `pn_anti_bord_seuil` ; pics = estimation dans
  15–85 % des indices de la fenêtre (règle du moteur). Aucune
  estimation retenue non évaluable.
- Position = % de l'étendue du contrôle de la série complète.
  Zone globale = [q10 ; q90] des positions retenues (zone
  centrale 80 %), médiane, IQR, étendue, histogramme 10 bins,
  dispersion multimodale (règle dev22), routes comptées, taux
  d'abstention, zones par taille.
- Zone locale conditionnelle (secondaire, étiquetée comme telle,
  ne remplace jamais la globale) : mêmes statistiques sur les
  fenêtres où la position de référence de la série complète
  (estimation complète, sinon scan forcé descriptif complet,
  sinon pics familles) est admissible anti-bord dans la fenêtre.
  C'est l'analogue sans vérité de la zone admissible dev22, et
  c'est là que le plancher de largeur agit contre la fausse
  rassurance de la transition lisse.
- Plancher de largeur : zone rapportée = zone centrale 80 %
  élargie symétriquement autour de la médiane jusqu'à largeur
  minimale `PLANCHER` (§3), bornée [0 ; 100] % ; largeur brute
  et largeur rapportée toutes deux écrites.
- Étiquette gelée, sur la zone globale rapportée :
  `NON_ESTIMABLE` si < 5 estimations retenues ;
  `ZONE_LARGE_NON_STABLE` si largeur rapportée > 15 pts ;
  sinon `ZONE_ETROITE_A_RAPPORTER_AVEC_POINT`.
  `abstention_rapport_point = True` si `NON_ESTIMABLE` ou
  `ZONE_LARGE_NON_STABLE` : on rapporte la zone, pas le point.

## 3. Plancher calibré synthétique — avant validation

Calibration sur graines distinctes de la validation, avant
intégration de la constante : S2 transition lisse (sigmoïde
centre 500, échelle 40, bruit 0,005, n = 1000, contrôle 0..999,
vérité position 50,05 %) et S1 rupture bruitée (marche à 500,
bruit 0,5), 20 répétitions chacune, graines
`2026122900 + 1000*type + rep` (type 0 = S1, 1 = S2).
Zone locale conditionnelle calculée par la construction §2.
`PLANCHER` = plus petite valeur de
{0 ; 1 ; 2 ; 2,5 ; 3 ; 5 ; 7,5 ; 10 ; 15} pts telle que la zone
locale rapportée S2 couvre la vérité ≥ 18/20 ; si aucune,
`PLANCHER = 15` et échec de calibration rapporté. La constante,
sa provenance et les couvertures de calibration sont écrites
dans le monolithe et le rapport. Aucun changement après
validation.

## 4. Pas d'échantillonnage — construction gelée

- Arguments nouveaux, contrats exhaustifs mis à jour, aucune
  abréviation : `--pas-valeur` (float > 0), `--pas-unite`,
  `--pas-provenance` sur `--qualification`, `--axe`, `--cascade`,
  `--mono`, `--rotation`, `--aiguillage` ; plus
  `--sous-echantillonnages` (défaut `1,2,5,10`) sur
  `--aiguillage`.
- Champ `pas_echantillonnage` dans `--qualification` et dans les
  sorties des routes ci-dessus : déclaré ou non, valeur, unité,
  provenance, pas observé du contrôle (médiane/min/max des
  écarts triés, régularité max/min ≤ 1,5), cohérence.
  - Non déclaré : dégradation nommée `PAS_NON_DECLARE`,
    avertissement non bloquant, `qualifie` inchangé
    (équivalence des anciens appels).
  - Déclaré avec unité + provenance et ratio déclaré/observé
    médian dans [0,5 ; 2] : `DECLARE_COHERENT`.
  - Déclaré mais ratio hors [0,5 ; 2] : dégradation nommée
    `PAS_INCOHERENT_AVEC_CONTROLE`, non bloquant, dit.
  - `--pas-valeur` sans unité ou sans provenance, ou ≤ 0 :
    refus nommé, rc 2, aucune mesure.
- Aiguillage multi-pas : lecture `lecture_multi_pas` par
  sous-échantillonnages déclarés (facteurs entiers ≥ 1, une ligne
  sur k à partir de la première, contrôle et flux ensemble) :
  par facteur n, pas effectif = facteur × pas observé médian,
  route, estimation, position %, ou `NON_QUALIFIE_SUPPORT` si
  n < 30 (jamais compté comme stable). Stabilité :
  `SENSIBLE_AU_PAS` si une route qualifiée diffère de la route
  au facteur 1 ; `STABLE_AU_PAS` si toutes les routes qualifiées
  sont identiques et au moins un facteur > 1 est qualifié ;
  sinon `INDETERMINE`. Étiquette explicite si sensible, écart
  maximal d'estimation en points de % rapporté. La route
  principale au pas déclaré/complet n'est pas changée.

## 5. Validation — critères chiffrés gelés

Données dev22 reprises, provenance reprise (hashes revérifiés) :
climat/solaire/finance `checkpoints/dev12/data/` (NOAA GML CO2
Mauna Loa mensuel n = 825 ; WDC-SILSO taches solaires mensuel
n = 3335 ; FRED DGS10 hebdomadaire n = 1408), NIST
thermocouples + équinoxe mars `checkpoints/dev22/1_lisse/data/`
(NIST ITS-90 tables, n = 451 pas 1 °C ; NASA/JPL Horizons
déclinaison/élévations journalier n = 181, vérité USNO
2025-03-20 09:01 UT). Synthétique validation : S1/S2 comme §3,
20 répétitions, graines `2026123000 + 1000*type + rep`,
distinctes calibration et dev22.

- Z1. Zone présente sur 5/5 routes seuils (exemple propre
  `checkpoints/monolithe_propre/exemple.csv`, contrôle déclaré
  du checkpoint d'équivalence), `point_rapportable_seul = False`
  partout, 0 estimation retenue non évaluable anti-bord.
- Z2. Réel dev22 via `--aiguillage` : largeurs globales
  rapportées à ±1,0 pt des zones dev22 (45,9 / 59,1 / 58,1),
  étiquette `ZONE_LARGE_NON_STABLE` et
  `abstention_rapport_point = True` 3/3.
- Z3. Synthétique validation S1 et S2, par répétition via la
  construction intégrée : (a) aucune fausse rassurance globale :
  0/40 répétitions avec zone globale étroite (≤ 15 pts) ne
  couvrant pas la vérité ; (b) couverture zone globale rapportée
  ≥ 36/40 ; (c) zone locale rapportée avec plancher : couverture
  ≥ 16/20 par type et largeur médiane ≤ 15 pts par type.
- P1. Qualification : sans pas → `PAS_NON_DECLARE`, qualifié
  inchangé ; pas cohérent déclaré → `DECLARE_COHERENT` ; pas
  incohérent (×100) → `PAS_INCOHERENT_AVEC_CONTROLE` ; pas sans
  unité/provenance → refus rc 2.
- P2. NIST pas 1 °C déclaré : route principale `lisse_pics`,
  estimation 329 ± 2 ; multi-pas facteur 10 route `bruite_scan`,
  estimation 200 ± 5, étiquette `SENSIBLE_AU_PAS`, écart
  d'estimation > 20 pts de %.
- P3. Équinoxe mars pas 1 j déclaré : estimation principale à
  ≤ 7 j de la vérité USNO ; facteurs non qualifiés étiquetés
  support et non comptés stables ; étiquette de stabilité
  cohérente avec les routes rapportées (recalcul).
- P4. Synthétique S1/S2 validation : étiquette multi-pas
  cohérente avec les routes rapportées 40/40 (recalcul
  indépendant dans le script de validation).
- E1. Équivalence : routes ancres/mono/aiguillage/axe/cascade/
  rang sur `exemple.csv` comparées aux sorties du monolithe
  propre avant (`checkpoints/monolithe_propre/diff_*_new.json`,
  rang rc 2 des deux côtés) hors champs nouveaux
  (`zone_instabilite`, `lecture_multi_pas`, `pas_echantillonnage`,
  `version*`, `monolithe_sha256`, `contrat_route_effectif`,
  `schema_id`, temps de grille `temps_s`) : clés anciennes
  identiques. `--verify` rc 0, `--selftest` vert, anciennes
  routes (`--private-next`, `--f3`, `--blackbox`, `--loupe`,
  `--multiaxis`, `--s55-axis`, `--mode`) refusées rc 2.
- E2. Version bump, sceau propre recalculé et vérifié, archive
  SHA inchangée avant/après.

Décision d'intégration : critères Z/P/E tenus → intégré comme
validé sur ce périmètre nommé. Critère non tenu → partie fautive
étiquetée non validée (rapport + `--capabilities`) ou retirée,
sans réglage après coup. Dans tous les cas : analyse seulement,
aucun régime, aucune prédiction, aucune conclusion de domaine.

## 6. Sorties

`checkpoints/dev23_zone_pas/` : `PROTOCOLE.md` + `.sha256`
(gelés avant résultats), `calibration_plancher.py` +
`calibration_plancher.json`, `validation_dev23.py` +
`resultats_validation.json`, journaux, `MANIFEST_SHA256.txt`.
Rapport : `RAPPORT_ZONE_PAS.md` à la racine du chantier, verdict
d'abord, chiffres, limites, chemins, SHA avant/après, lignes.
Privé, rien publié.
