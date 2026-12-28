# Dev23 — zone d'instabilité + sensibilité au pas (28 déc. 2026)

## Verdict d'abord

**Intégré et validé sur le périmètre gelé : 9/9 critères tenus
(Z1–Z3, P1–P4, E1–E2), aucun réglage après lecture des résultats
de validation, privé, rien publié, archive intacte.**

En langage simple : chaque point de seuil sort maintenant avec sa
zone d'instabilité multi-fenêtres, et le point ne se rapporte
jamais seul. Sur les trois séries réelles dev22, la zone reste
large (45,9 / 59,1 / 58,1 pts, écart 0,0 avec dev22) :
étiquette `ZONE_LARGE_NON_STABLE`, abstention de rapport du
point, on rapporte la zone. Le plancher de largeur calibré
synthétique (5,0 pts) répare la fausse rassurance de la
transition lisse : couverture locale 20/20 en validation là où
dev22 donnait 0/20 sans plancher. Le pas d'échantillonnage se
déclare en qualification, et l'aiguillage rapporte sa lecture
multi-pas : NIST passe de `lisse_pics` 329 °C au pas 1 °C à
`bruite_scan` 200 °C au facteur 10, étiqueté `SENSIBLE_AU_PAS`.

Ce que ça ne dit pas : aucun régime, aucune prédiction, aucune
conclusion climatique/solaire/financière, référence 4 et T_log
toujours non démontrés, `verdict_regime = None` partout.

## Protocole gelé

`checkpoints/dev23_zone_pas/PROTOCOLE.md`, SHA-256
`934169d9f1632794c59b8b8a3056ec48a39b43172f7c741c897a2466f0cca5da`,
gelé avant tout résultat dev23 (calibration incluse) et avant
modification du monolithe. Baseline d'équivalence capturée avant
modification dans `checkpoints/dev23_zone_pas/baseline_avant/`.

## Construction intégrée (section 39, moteurs intacts)

- Zone : routes `--axe --cascade --mono --rotation --aiguillage`,
  champ `zone_instabilite`, `point_rapportable_seul = False`
  toujours. 22 fenêtres déclarées dev22 (tailles
  0,30/0,50/0,70/0,85/1,00, départs pas 0,10), moteur aiguillage
  d'origine par fenêtre, anti-bord strict sur chaque estimation
  retenue (0 retenue non évaluable en validation), zone globale
  centrale 80 % [q10 ; q90] en % du contrôle complet, zones par
  taille, et zone locale conditionnelle secondaire (fenêtres où
  la référence complète est admissible anti-bord, analogue sans
  vérité de la zone admissible dev22, étiquetée, ne remplace
  jamais la globale). Flux : toutes colonnes hors contrôle, sauf
  `--mono`/`--cascade --column` (colonne seule).
- Étiquette gelée sur zone globale rapportée : `NON_ESTIMABLE`
  (< 5 retenues), `ZONE_LARGE_NON_STABLE` (> 15 pts),
  `ZONE_ETROITE_A_RAPPORTER_AVEC_POINT` sinon ;
  `abstention_rapport_point` dans les deux premiers cas. Le
  point principal n'est ni déplacé ni masqué (équivalence), mais
  son rapport seul est interdit par le champ.
- Plancher de largeur : zone rapportée élargie autour de la
  médiane jusqu'à 5,0 pts minimum, bornée [0 ; 100] %, largeur
  brute et rapportée écrites. Calibration avant intégration,
  graines distinctes de la validation
  (`2026122900 + 1000*type + rep`) : plus petit candidat
  {0 ; 1 ; 2 ; 2,5 ; 3 ; 5 ; 7,5 ; 10 ; 15} avec couverture S2
  locale ≥ 18/20 → 5,0 pts (S2 19/20, S1 20/20 ; couvertures S2
  par candidat : 0 pt 1/20, 2,5 pts 9/20, 3 pts 12/20,
  5 pts 19/20, 7,5 pts 20/20). Largeur brute médiane locale :
  S1 0,37 pt, S2 0,0 pt. Provenance dans le code et
  `checkpoints/dev23_zone_pas/calibration_plancher.json`.
- Pas : `--pas-valeur/--pas-unite/--pas-provenance` sur
  `--qualification` et les 5 routes seuils, contrats exhaustifs
  mis à jour (schémas v2), aucune abréviation. Champ
  `pas_echantillonnage` (déclaré, pas observé médian/min/max du
  contrôle, régularité, ratio). Non déclaré → dégradation nommée
  `PAS_NON_DECLARE` non bloquante, `qualifie` inchangé ;
  cohérent (ratio [0,5 ; 2]) → `DECLARE_COHERENT` ; incohérent →
  `PAS_INCOHERENT_AVEC_CONTROLE` ; pas incomplet/sans
  unité-provenance/≤ 0 → refus rc 2, aucune mesure.
- Multi-pas aiguillage : `--sous-echantillonnages` défaut
  `1,2,5,10`, lecture par facteur (n, pas effectif, route,
  estimation, position %) ; n < 30 → `NON_QUALIFIE_SUPPORT`,
  jamais compté stable. `SENSIBLE_AU_PAS` si une route qualifiée
  diffère du facteur 1, `STABLE_AU_PAS` si toutes identiques
  avec au moins un facteur > 1 qualifié, sinon `INDETERMINE` ;
  écart maximal d'estimation en pts rapporté. Route principale
  inchangée.

## Chiffres de validation (critères gelés)

Validation `checkpoints/dev23_zone_pas/validation_dev23.py`,
résultats `resultats_validation.json`, durée 102,3 s.

- Z1 tenu : zone présente 5/5 routes seuils sur `exemple.csv`,
  point jamais seul, 0 retenue non évaluable. Largeurs globales
  exemple : axe/cascade/rotation/aiguillage 25,42 pts (tous flux),
  mono 45,15 pts (colonne `tot` seule) → `ZONE_LARGE_NON_STABLE`
  5/5 sur cet exemple synthétique.
- Z2 tenu : réel dev22 via `--aiguillage`, provenance reprise
  (climat NOAA GML CO2 Mauna Loa mensuel n = 825, SHA
  `82d6a67c…` ; solaire WDC-SILSO mensuel n = 3335, SHA
  `3e5f4964…` ; finance FRED DGS10 hebdomadaire n = 1408, SHA
  `f2df92e6…`, fichiers `checkpoints/dev12/data/`) : largeurs
  45,87 / 59,11 / 58,12 pts, écart 0,0 pt avec dev22,
  `ZONE_LARGE_NON_STABLE` + abstention rapport point 3/3.
  Routes complètes inchangées : climat `ambigu` (pas
  d'estimation), solaire `bruite_scan` 1793,538, finance
  `bruite_scan` 141,0 collée à la garde. Pas non déclaré sur ces
  appels → `PAS_NON_DECLARE` dit ; stabilité multi-pas :
  climat `SENSIBLE_AU_PAS`, solaire/finance `STABLE_AU_PAS`
  (facteurs 1/2/5/10, descriptif).
- Z3 tenu : synthétique validation graines distinctes
  (`2026123000 + 1000*type + rep`, S1 rupture bruitée, S2
  transition lisse, n = 1000, vérité 50,05 %) : fausse
  rassurance globale 0/40, couverture globale 40/40, couverture
  locale avec plancher 20/20 par type (≥ 16 exigé), largeur
  locale médiane 5,0 pts par type (≤ 15 exigé). Largeur globale
  médiane : S1 36,25 pts (`ZONE_LARGE_NON_STABLE` 20/20 : les
  fenêtres ne contenant pas la rupture votent ailleurs, la zone
  globale le dit), S2 7,99 pts (étroite 20/20 et couvrante).
- P1 tenu : sans pas `PAS_NON_DECLARE` qualifié inchangé ;
  cohérent `DECLARE_COHERENT` ; ×100
  `PAS_INCOHERENT_AVEC_CONTROLE` ; pas incomplet refus rc 2.
- P2 tenu : NIST thermocouples (NIST ITS-90, n = 451, SHA
  `49ce9faf…`) pas 1 °C déclaré `DECLARE_COHERENT`, route
  `lisse_pics`, estimation 329 ; facteur 10 (pas 10 °C, n = 46)
  `bruite_scan`, estimation 200, `SENSIBLE_AU_PAS`, écart max
  29,33 pts. Zone globale NIST 46,13 pts, large.
- P3 tenu : équinoxe mars JPL (n = 181, SHA `d92960a3…`) pas
  1 j déclaré, estimation 76, biais -1,88 j vs vérité USNO
  (≤ 7 j) ; facteur 2 `ambigu`, facteur 5 `bruite_scan` 85,
  facteur 10 `NON_QUALIFIE_SUPPORT` (n = 19) non compté stable ;
  étiquette `SENSIBLE_AU_PAS` cohérente au recalcul. La route
  lisse journalière ne survit pas au sous-échantillonnage, dit.
- P4 tenu : étiquettes multi-pas synthétiques cohérentes au
  recalcul indépendant 40/40 (S1/S2 `STABLE_AU_PAS` 20/20 chacun
  aux facteurs 1/2/5/10).
- E1 tenu : équivalence clés anciennes identiques 7/7
  (ancres/mono/aiguillage/axe/cascade/rang/rotation vs baseline
  avant, hors champs nouveaux zone/pas/version/sha/contrat/
  schéma/temps de grille) ; `--verify` rc 0 `PROPRE_VERIFIE` ;
  `--selftest` vert 15/15 (dont nouveau `zone_pas`) ; anciennes
  routes `--private-next --f3 --blackbox --loupe --multiaxis
  --s55-axis --mode` refusées rc 2.
- E2 tenu : version `1.0.0-universel-propre` →
  `1.1.0-universel-propre-zone-pas`, schéma
  `tlog-universel-propre-v2`, sceau propre recalculé
  `d942b4771f515f8e8c236973e1bf4a653a23c0c760a86e1d6c21428366777cce`
  et vérifié ; archive inchangée avant/après.

## Fichiers, SHA, lignes

- Monolithe propre : `monolith/TLog_Universel_Propre.py`
  avant 16 493 lignes, SHA-256
  `2981f3f92f216e9b297d914213a7b85b230b2bbb2bb42648279f121dfa210e28` ;
  après 17 174 lignes (+681, section 39), SHA-256
  `b84e016960974a8b84c59c9ce9657bbadacaa0f08f6c28665ce19c27d4c7fa11`.
- Archive : `monolith/TLog_Private_Next_Monolith.py`, 27 445
  lignes, SHA-256
  `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f`
  avant et après, intacte.
- Chantier : `checkpoints/dev23_zone_pas/` — `PROTOCOLE.md` +
  `.sha256`, `calibration_plancher.py/.json` + log,
  `section39_zone_pas.py` (source de la section intégrée),
  `validation_dev23.py`, `resultats_validation.json` + log,
  `baseline_avant/` (sorties avant modification),
  `MANIFEST_SHA256.txt`.
- Rapport : ce fichier, `RAPPORT_ZONE_PAS.md`.

## Limites nommées

- La zone globale mélange deux choses : instabilité de
  l'estimation et fenêtres ne contenant pas l'événement (S1
  synthétique : largeur médiane 36,25 pts malgré un point exact).
  C'est conservateur et honnête — le point ne se rapporte pas —
  mais ce n'est pas un intervalle de confiance calibré au sens
  statistique ; la zone locale conditionnelle, elle, est
  conditionnée par la référence complète et peut être
  faussement étroite hors des deux synthétiques testés, d'où le
  plancher et son étiquette secondaire.
- Plancher 5,0 pts calibré sur deux synthétiques seulement
  (rupture bruitée, sigmoïde lisse, n = 1000, vérité centrale).
  Pas de calibration au bord, pas d'autre échelle de transition,
  pas de bruit corrélé testé ici.
- Multi-pas : sous-échantillonnage 1 ligne sur k depuis la
  première, facteurs 1/2/5/10 par défaut ; pas d'agrégation
  (moyenne de bloc), pas de décalage de phase testé. La
  sensibilité au pas est rapportée, pas corrigée : la route au
  pas déclaré reste celle du moteur d'origine.
- Pas non déclaré reste non bloquant (équivalence des anciens
  appels) : la dégradation est nommée, pas un refus. Un appelant
  qui ignore le champ peut encore lire un point sans pas, mais
  plus sans zone.
- Coût : 22 fenêtres + multi-pas par sortie seuil ; validation
  complète 102 s, solaire n = 3335 inclus. Routes déjà lourdes
  (rotation, axe) paient la zone en plus.
- Étape 2 (réécriture des moteurs) non touchée, comme demandé.
