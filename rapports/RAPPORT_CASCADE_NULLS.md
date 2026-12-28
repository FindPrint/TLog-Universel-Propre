# Cascade nulls, balayage des décalages et portes opt-in — 28 déc. 2026

## Verdict d'abord

**Le décalage cascade est corrigé et le défaut fonctionne sans
déclaration IID : `--cascade` accepte `--nulls`
(blanc, permutation, fbm_h05 alias fbm, iaaft, blocs, residus),
`--exchangeability undeclared|iid` et `--block-len`, avec défaut
sûr documenté `iaaft,blanc,fbm_h05` sans permutation pour un axe
ordonné. La permutation brute n'entre que explicitement avec
`--exchangeability iid` ; blocs circulaires et résidus de
tendance lisse fonctionnent sans IID. Les rangs C7/C8 du seuil
central et du score maxsep contre les flux nulls sont calculés,
anti-bord strict masquant, provenance complète. Monolithe propre
2.3.0, 11 116 lignes, régénération byte-identique, archive
intacte, privé, rien publié.**

En langage simple : avant, lancer la cascade par défaut refusait
toujours, parce que le contrat annonçait un nul permutation sans
donner le moyen de le retirer ni de déclarer l'échangeabilité
dans la route. Maintenant le défaut est sûr, le choix des nuls
est explicite, et chaque seuil central sort avec son rang contre
chaque nul — jamais moyenné, jamais un verdict. Le balayage des
autres routes a trouvé et corrigé le même type de décalage sur
axe/cassure sans lien, l'aide cassée et un vocabulaire de
calibration appliqué à la mauvaise route. La porte opt-in
`--evaluate-gates` (protocole préenregistré, calibration externe)
a abstenu sur Ising et TFIM aux critères gelés, prédiction
`NON_DEMONTREE` faute d'événements, T_log non démontré sur Ising
(garde m) et évalué saturation sur TFIM au domaine nommé.
Référence 4, T_log universel, régime et prédiction restent non
démontrés ; les routes prudentes gardent `verdict_regime = None`.

## Monolithe, sceau, archive

| | Avant | Après |
|---|---|---|
| Version | `2.1.0-universel-propre-fuites-candidates` | `2.3.0-universel-propre-cascade-nulls-portes` |
| Lignes | 9 817 | 11 116 |
| SHA-256 | `d3480bc6f8bc2a15c98d807a7e509eabc51d0e832e2c33014cc3653ee1102239` | `3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6` |
| Sceau | `a19ccbeb…` | `54d72800b55bb3b0a180ac6592121703d161111ae2ae5cd40ce2f33da0f587d9` (recalculé par `build_propre.py`) |
| Schéma cascade | `tlog-clean-cascade-v2` | `tlog-clean-cascade-v3` |
| Archive | `a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466aa4e6e5b02b2f` | inchangée, vérifiée avant chaque écriture |

Source : `modules_propre/` (nouveau `18_portes.py`, assemblé avant
`17_routes.py`), `build_propre.py --check` :
régénération identique. L'externe
`~/workspace/user/files/Tlog_Universel_Complet_Propre_V2__2__1_x8zr.py`
(18 050 lignes, SHA-256
`b9cbe4090e8cca1ab5f78fb56bb6329be31c1a0583675077e37e10be3a30f713`)
n'a servi qu'en comparaison : son contrat `--private-v62` avait
le même décalage (nuls C7/C8 avec permutation, ni `--nulls` ni
`--exchangeability` natifs) ; rien n'en a été copié.

## Ce qui est implémenté

### Cascade nulls (`04_nulls.py`, `09_cascade_mono.py`)

- `--nulls` liste séparée par virgules, alias `fbm` → `fbm_h05`
  (aussi `permutation_blocs`/`permutation_residus`/`résidus`),
  doublons dédupliqués en gardant l'ordre déclaré (ordre RNG des
  ancres), inconnu refusé nommément, chaîne vide = aucun nul.
  Défaut sûr : `iaaft,blanc,fbm_h05`, sans permutation, parce
  qu'un axe ordonné n'est pas échangeable par défaut.
- `--exchangeability undeclared|iid` natif cascade ;
  permutation seulement explicite + `iid`, refus nommé sinon,
  dans le moteur, la gouvernance et la qualification.
- `--block-len` longueur déclarée des blocs circulaires ;
  défaut `max(5, round(n^(1/3)))` borné à n//2, même construction
  que la cassure v2 (départ circulaire, blocs permutés, ordre
  local intra-bloc et corrélation croisée gardés, lignes
  conjointes).
- `residus` : tendance lisse spline naturelle df4 par famille
  sur l'axe normalisé + résidus permutés conjointement ; la
  tendance douce est gardée, pas le seuil.
- Génération des flux nulls sur l'axe trié : blanc/fbm
  indépendants par famille (corrélation croisée cassée, nommé),
  IAAFT phases conjointes (marginales exactes, spectres gardés),
  permutation/blocs/résidus lignes conjointes.
- Champ nouveau `cascade_nulls` : seuil central réel, par nul
  classe C7 (blanc/fbm_h05/blocs/residus/permutation) ou C8
  (iaaft seul), rang du score maxsep (percentile, z gardé,
  qualification, p empirique sup, résolution 1/(n_null+1)),
  rang du seuil % contre les seuils nulls évaluables anti-bord,
  nombre de seuils nulls au bord, provenance complète
  (sélection, défaut, échangeabilité déclarée non vérifiée,
  graines — graine flux dérivée `seed+7919` pour ne pas déplacer
  les flux RNG historiques — familles, longueur de bloc et sa
  provenance, règle anti-bord). Jamais moyenné entre nuls ni
  entre classes.
- Anti-bord strict : seuil central réel au bord →
  `BORD_NON_EVALUABLE`, seuil, score et rangs masqués ;
  `--descriptive-bord` les montre étiquetés `DESCRIPTIF_BORD`.
- La sélection gouverne ancres et garde m : ancres C7 = sélection
  sans iaaft, C8 = iaaft si présent ; garde m calcule seulement
  blanc/iaaft présents, dans l'ordre historique — une sélection
  sans l'un des deux laisse l'alerte `REFUSEE_SANS_C7`, nommée,
  jamais complétée en silence. Sélection historique explicite
  `blanc,permutation,fbm_h05,iaaft` + iid : ancres, garde et
  zones identiques à la baseline (voir équivalence).

### Portes opt-in (`18_portes.py`, route `--evaluate-gates`)

- Opt-in seulement, protocole JSON préenregistré requis
  (`preenregistre: true`, domaine nommé par l'appelant, haché),
  calibration externe optionnelle (provenance et domaine de
  validité requis, hachée) ou plages dans le protocole.
- Verdict candidat `saturation`/`transition`/`surge` ou
  `abstention` : nuls sans IID (permutation brute interdite dans
  cette route), correction Holm ou BH des p du score, accord
  multi-ancres C1-C6 par vote sans moyenne (chevauchement =
  abstention d'ancre), stabilité m (d ne suit pas m),
  stabilité échelles (seuil aux pas 1/2/5), stabilité blocs
  rapportée (longueurs ×0,5/×1/×2). Tout rejet est nommé.
- Prédiction : défaut `NON_DEMONTREE` ; si activée au protocole,
  walk-forward causal contre persistance, AR1 et tendance,
  métriques rappel, taux de faux positifs, Brier, avance
  médiane, IC95 bootstrap par blocs de la différence de Brier ;
  `EVALUEE_SUPERIEURE_HORS_ECHANTILLON` seulement si les trois
  baselines sont battues au critère gelé, sinon
  `ECHEC_BASELINE`, domaine nommé dans la sortie.
- T_log : `(d - d_ref) * ln(n)`, d par classe C2/C3/C5/C6,
  jamais moyenné ; `d_ref` par classe de la calibration externe
  ou du protocole, jamais 4 figé — `d_ref = 4` seulement sous
  hypothèse nommée testée, sinon refus nommé. Tailles variées
  (préfixes du protocole), pente d contre ln(n) par classe,
  IC95 jackknife des tailles, signe saturation/transition/
  divergence, garde artefact m obligatoire. Défaut
  `TLOG_NON_DEMONTRE`, sinon `TLOG_EVALUE_DOMAINE_NOMME`.
- Agnostique universel : aucun nom de domaine dans le moteur
  (les clés de poids par domaine dormantes ont été retirées),
  aucune route spécifique, constantes calibrées avec provenance
  et domaine de validité (`calibrations_provenance` inchangé),
  théorie C1-C8 verbatim intacte. Les noms de flux dérivés
  connus regroupés en familles (m/abs_m/m2/m4, mz2/m4/binder,
  energy/e2) restent des noms de colonnes génériques de
  regroupement, déclarables autrement par `--families-json`.

## Inventaire des décalages, toutes routes

Balayage AST contrat contre parseurs natifs
(`checkpoints/cascade_nulls/audit_contrats.py`, avant/après) :
défauts, types, flags et requis concordent sur les 16 routes,
hors arguments zone/pas (`--pas-*`, `--sous-echantillonnages`,
retirés par l'enveloppe zone) et gouvernance
(`--order`/`--exchangeability` acceptés partout, natifs
ancres/qualification et échangeabilité cascade). Décalages
trouvés et corrigés :

1. **Cascade par défaut refusée** (rc 2 baseline) : contrat
   nuls C7/C8 avec permutation, `--n-null` défaut 5, ni
   `--nulls` ni `--exchangeability` natifs, remède citant un
   `--nulls` inexistant. Corrigé ci-dessus ; défaut rc 0.
2. **Axe/cassure `--no-lien` refusés sans IID** : le gate
   cherchait la sous-chaîne « permut », donc les nuls structurés
   (résidus spline, blocs circulaires, IAAFT) exigeaient IID à
   tort. Gate restreint aux permutations brutes nommées
   (`permutation`, `permutation_lien`, rotations) dans
   gouvernance et qualification ; mesures `--no-lien` sans IID
   identiques à avec IID (équivalence).
3. **Cassure : permutation simple des résidus de l'étape 1
   absente du contrat** des nuls effectifs. Ajoutée
   (`permutation_simple_residus`, structurée, sans IID).
4. **`--help` cassé** sur les routes à requis (« argument requis
   absent » au lieu de l'aide). Corrigé, inconnus/dupliqués
   refusent toujours.
5. **`--calibration` portes refusé** par le vocabulaire hybride
   (platt/isotonique/aucune) appliqué à toutes les routes.
   Restreint à `--hybride`.
6. **Remède de refus générique** citant `--nulls` sur des routes
   qui ne l'ont pas : remède par route maintenant.
7. **`--seed` négatif** refusé par le moteur obscurément :
   borne de contrat `--seed ≥ 0`, `--block-len ≥ 1`.
8. **Poids par domaine dormants** avec noms de domaines :
   retirés, instrument agnostique.
9. **Ordre** : `--order unordered` produisait déjà la dégradation
   nommée sur toutes les routes ; libellé élargi aux seuils le
   long de l'axe. `--order` cascade accepté, enregistré, retiré
   avant le moteur (pas natif), comme les autres routes seuils.

Conservés, nommés, pas des décalages : ancres/mono `--n-null > 0`
inclut la permutation historique et exige IID (défaut 0, aucun
refus par défaut ; pas de `--nulls` sur ces routes, remède
`--n-null 0`) ; rang `--n-null-rang` défaut 10 et rotation
`--n-null` défaut 39 permutent les lignes et refusent sans IID
par construction ; axe/cassure avec lien permutent l'appariement
et exigent IID ; qualification `--n-null` est une déclaration de
contrat sans génération ; aiguillage/protocole aucun nul ;
hybride bootstrap/validation croisée listés avec n = 0.
Autotest anti-décalage `gouvernance_anti_decalage` dans
`--selftest` : AST des parseurs contre contrats, scénarios de
nuls par route, transmission gouvernance, refus exacts, aide,
calibration portes, capabilities complètes — un décalage futur
fait échouer le selftest.

## Équivalence et autotests

- `--selftest` : **18/18** (cascade 16/16 dont défaut sans
  permutation, rangs C7/C8, refus permutation sans IID,
  blocs/résidus/fbm sans IID, masquage bord ; portes 9/9 ;
  gouvernance anti-décalage 10/10).
- Équivalence baseline 2.1.0 (`checkpoints/cascade_nulls/equivalence.py`) :
  cascade `--n-null 0` et cascade sélection historique + iid :
  **0 écart** hors champs nouveaux/nommés (version, schéma,
  SHA, contrat effectif, `cascade_nulls`, `c7_nuls_calcules`,
  poids domaine retirés, temps volatils) ; axe/cassure
  `--no-lien` sans IID = avec IID, 0 écart de mesure.
- Tests CLI : défaut rc 0 (rangs iaaft/blanc/fbm_h05),
  permutation sans IID rc 2 nommé, permutation + iid rc 0,
  blocs/residus/fbm `--block-len 9` rc 0 longueur déclarée
  rapportée, nul inconnu rc 2 nommé.

## Runs gelés cascade nulls IAAFT

Protocole écrit avant les runs
(`checkpoints/cascade_nulls/PROTOCOLE_GELE.md`, SHA-256
`dfb64486d66d25661b221a8ce0cbf0cfee899592c5ba6fcea7553292ff2831f2`),
aucun réglage après. Données existantes du retest du 27 déc.
(provenance complète au protocole) : bin200 n = 200 contrôle
`temperature`, rampe complète n = 20 000, TFIM 4×4 n = 121
contrôle `h` ; `--nulls iaaft`, graine 20261228, n-null 39
(bin200/TFIM, p résolution 1/40) et 19 (rampe, 1/20),
anti-bord strict, pas non déclaré (`PAS_NON_DECLARE` nommé).
Lecture descriptive, aucun critère succès/échec, seuil jamais
sans sa zone.

| Run | Seuil central | Zone globale rapportée | Score maxsep | Rang IAAFT du score | Rang IAAFT du seuil % |
|---|---|---|---|---|---|
| Ising bin200 | 2,335 à 41,5 % | [35,5 ; 65,0] % soit [2,212 ; 2,798], largeur 29,4 pts, abstention fenêtres 0,364 | 6,129 | percentile 1,0, p sup 0,025, `hors_nul`, médiane nuls 2,339 | percentile 0,397, `dans_le_nul`, médiane nuls 47,5 % |
| Ising rampe 20 000 | 2,326 à 41,3 % | [36,6 ; 61,0] % soit [2,233 ; 2,719], largeur 24,3 pts | 5,699 | percentile 1,0, p sup 0,05, `hors_nul`, médiane nuls 2,386 | percentile 0,316, `dans_le_nul`, médiane nuls 51,8 % |
| TFIM 4×4 | 2,80 à 46,3 % | [30,5 ; 69,5] % soit [1,83 ; 4,17], largeur 39,0 pts | 3,481 | percentile 0,974, p sup 0,05, `dans_le_nul` (1 nul sur 39 au-dessus), médiane nuls 2,265, 3 seuils nulls au bord | percentile 0,458, `dans_le_nul`, médiane nuls 47,9 % |

Ce que ça dit et ne dit pas : sur bin200 et la rampe, le score
de séparation dépasse les 39/19 tirages IAAFT des flux à axe
fixé — le lien flux-axe n'est pas expliqué par le seul spectre
et les marginales des flux. La position du seuil, elle, est
dans la distribution des positions nulles : le rang du score
ne localise pas un régime. Sur TFIM, le score est au bord du
nul IAAFT sans en sortir au critère du rang. Zones globales
larges partout : le point central seul ne se rapporte pas.
Garde m : `AUCUNE_ALERTE` sur les trois runs cascade
(sélection iaaft seule, `c7_nuls_calcules = [iaaft]`).

## Runs gelés portes et T_log

Protocole et calibration gelés avant les runs
(`checkpoints/portes/PROTOCOLE_GELE_PORTES.md`, hashes dans
`PROTOCOLES.sha256`), critères ci-dessus, aucun réglage après.
Flux principaux `m` (Ising bin200) et `mz2` (TFIM 4×4, aucun
fichier TFIM 1D distinct trouvé, nommé comme tel).

- **Ising bin200 : `abstention`, prédiction `NON_DEMONTREE`,
  `TLOG_NON_DEMONTRE`.** Votes saturation 3/3 (accord 1,0),
  stabilité échelles dispersion 1,5 pts, mais p Holm ajustées
  0,075 > 0,05 (p brutes 0,025 partout : avec 39 tirages et
  3 nuls, le plancher Holm est 3/40 = 0,075, la porte était
  impossible à ce n — limite du protocole gelé, nommée, pas
  réglée après coup ; il faudrait n-null ≥ 59) et stabilité m
  rejetée (d suit m, artefact suspect, malgré une alerte
  gardée par un estimateur). Prédiction : 27 origines,
  1 événement, insuffisant ; Brier candidat 0,068 contre
  persistance 0,049, AR1 0,340, tendance 0,204, rappel 0,
  faux positifs 0,038, avance aucune. T_log bloqué par la
  garde artefact m, `d_ref` externe rapporté.
- **TFIM 4×4 : `abstention`, prédiction `NON_DEMONTREE`,
  `TLOG_EVALUE_DOMAINE_NOMME` signe meneur saturation.**
  Votes saturation 4/4, stabilité échelles 0,38 pts, garde m
  passée, mais p Holm 0,075 > 0,05 même plancher. Prédiction :
  12 origines, 0 événement ; Brier candidat 0,001 contre
  persistance 0,021, AR1 0,270, tendance 0,183, rappel non
  évaluable, faux positifs 0. T_log par classe, n = 121,
  ln n = 4,796 : C2 d 1,0, d_ref 1,5, T_log -2,398 saturation,
  pente d/ln n -0,0004 IC95 [-0,0008 ; 0,0001] ; C3 d 0,694,
  d_ref 2,5, T_log -8,660 saturation, pente -0,513 IC95
  [-1,272 ; 0,246] ; C5 d 1,0, d_ref 2,5, T_log -7,194
  saturation, pente 0,107 IC95 [-0,312 ; 0,526] ; C6 d 0,947,
  d_ref 1,0, T_log -0,253 transition, pente -0,030 IC95
  [-0,091 ; 0,031]. Accord des signes 0,75, domaine nommé
  `tfim4x4_diagonalisation_exacte`. Évalué au protocole gelé
  ne veut pas dire démontré universel : d_ref de travail non
  calibré population, tailles = préfixes d'une même série.

## Limites nommées

- Rang contre nul = lecture descriptive à axe fixé, sélection
  multiple des seuils non corrigée hors portes ; un score hors
  nul ne démontre ni régime, ni référence 4, ni T_log, ni
  prédiction. Séparation C7/C8 toujours non démontrée.
- Porte Holm impossible à n-null 39 pour 3 nuls et alpha 0,05
  (plancher 0,075) : les abstentions portes sont en partie un
  artefact de résolution du protocole gelé.
- Calibration portes/T_log de travail, non calibrée population,
  domaine de validité écrit dans les fichiers ; votes saturation
  sur des séries dont les ancres lisent l'ordre de l'axe, pas un
  temps.
- Équivalence prouvée sur les cas listés, pas toutes les
  données ; ancres/mono/rang/rotation gardent leur gate
  permutation historique nommé.
- Ce qui manque : générateurs exacts des fichiers Ising/TFIM
  non rejoués, pas d'échantillonnage déclaré aux runs cascade,
  aucun TFIM 1D distinct dans les données existantes.

## Fichiers

- Rapport : ce fichier. Checkpoints cascade :
  `checkpoints/cascade_nulls/` (protocole gelé, baseline avant,
  audit contrats avant/après, équivalence, tests CLI, runs,
  résumé, verify/capabilities/selftest, manifeste SHA-256).
- Portes : `checkpoints/portes/` (protocole gelé, protocoles et
  calibrations JSON hachés, sorties Ising/TFIM).
- Code : `modules_propre/04_nulls.py`, `07_qualification.py`,
  `08_classes_ancres.py`, `09_cascade_mono.py`,
  `16_gouvernance.py`, `17_routes.py`, `18_portes.py`,
  `00_entete.py`, `build_propre.py`, `README.md` ;
  livrable `monolith/TLog_Universel_Propre.py`.
- Privé, rien publié, archive intacte.
