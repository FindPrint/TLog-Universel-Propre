# Protocole gelé — réparation 4, rotation + ablation un à un
## 28 déc. 2026, mandat Zackary 10 h 13 EST, privé, rien publié

Écrit et haché (`PROTOCOLE_GELE.sha256`) AVANT toute génération de
données du banc et avant tout résultat. Sondes logicielles jetables
avant gel (graines 1, 2, 3, valeurs jetées, aucun réglage tiré) :
chronométrage `rotation` (~34 s/table n=200), `cascade_nulls`
99×5 nuls (~6,3 s), `ancres_c1_c8` (~1,8 s), `rang_classes_traits`,
`alerte_seuil4_gardee`, comportement qualification constant/court.
Aucun réglage après lecture des résultats : ni graine, ni seuil, ni
critère. Bug mécanique avant génération : correction nommée ; après
génération, toute correction est dite et invalide la comparaison
silencieuse.

Monolithe propre 2.3.0 NON modifié, importé en lecture seulement :
`monolith/TLog_Universel_Propre.py`, SHA-256
`3d541225e7f79b150254e14d0223440c55221939d2e3508c5aaf49300feab5b6`,
vérifié avant/après par les scripts. Règles candidates, votes,
composite prédiction et recombinaisons d'ablation : harnais
seulement. Candidat ≠ régime démontré ; référence 4, T_log
universel, régime et prédiction restent non démontrés quoi qu'il
arrive ici. Aucune conclusion clinique/financière/climatique.

## Contexte gelé (lu avant gel)

- `RAPPORT_TROIS_VERROUS.md` : garde m artefact sur rampe, votes
  d'ancres 0/66, prédiction ECHEC_BASELINE.
- Réparation 1 découplage (`checkpoints/reparations/1_decouplage/
  RAPPORT.md`) : `REPARATION_TIENT`, candidat découplé 20/24,
  FP 0/40, protection pic R ≥ 2,0 remplace la garde comme
  anti-rampe-lisse ; trou garde réparée LB < 0,5 nommé.
- Réparation 3 orientation : `ECHEC_BASELINE`, signe C4 appris =
  hérité, composite anti-orienté entre familles, Brier 0,2002 vs
  persistance 0,1833.
- Réparation 2 votes : EN COURS au gel (pas de `RAPPORT.md` dans
  `checkpoints/reparations/2_votes/` ; protocole gelé, données A/B
  et calibration A présentes, `DEVIATIONS.md` : redémarrage pendant
  ancres B, relance déterministe). Aucun résultat de la réparation 2
  n'est utilisé ici.
- Rotation déjà appliquée avant (recherche rapports, détail au
  rapport final) : familles un vote chantier 3 / dev20, rotation
  unifiée `--rotation` du monolithe propre (brutes + familles +
  mono, FDR BH, anti-bord, qui mène/suit) testée en autotest et
  exemple synthétique seulement, jamais en banc gelé multi-tables
  avec témoins et bord. Ablation un à un systématique
  classes/flux/nuls/gardes : absente des rapports (seule mention
  « ablation S10 » DEV/HELD dans `RAPPORT_V325.md`, autre objet).

## Graines neuves disjointes

Calibration votes/T_log : 900001+. A rotation : 910001+.
B ablation test : 920001+. Prédiction calibration : 930001+,
test : 940001+. Graine nuls/portes : 20261231. Disjointes des
graines connues : verrous 401–443, 110000+/210000+ ; réparation 1
7101–7536, nuls 20261229 ; réparation 2 310000+/410000+/420000+ ;
réparation 3 71000+/83000+, bootstrap 20261229. Vérités de
construction (positions de pas 40/50/65 %, bord 5 %) : jugement
post-hoc dans l'analyse, jamais dans les règles.

## Partie A — rotation flux cible / contrôle / axe

Tables n=160, axe = linspace(0,1,160), colonnes
`axe, tot, tot2, tard, bruit, lisse`, familles déclarées
`[[tot,tot2],[tard],[bruit],[lisse]]` (tot2 = dérivé de tot, un
vote de famille). Appel monolithe `rotation(header, mat, "axe",
seed=20261231+index, n_null=39, n_boot=20, declared_families=…)`,
anti-bord strict par défaut. Chaque colonne contrôle à tour de
rôle dans les rotations brutes (autres flux analysés, contrôle
jamais analysé), rotations de familles un vote, cascades mono,
FDR Benjamini-Hochberg `q_bh_fdr`, qui mène/qui suit par loupe,
aucun consensus forcé ni moyenne entre loupes.

Générateurs (rng = default_rng(graine), tirages dans l'ordre
tot, tard, bruit, lisse) :
- transition (8 tables, graines 910001–910008) : tot = pas à
  axe<0,40 moyenne 0→2, sd 0,3·(1+2·exp(−((axe−0,40)/0,05)²)) ;
  tot2 = tot²/2 ; tard = pas à 0,65 moyenne 0→2 sd 0,3 ;
  bruit ~ N(0,0,3) ; lisse = 1,5/(1+exp(−(axe−0,50)/0,08)) +
  N(0,0,05).
- témoin sans transition (8, 910101–910108) : tot ~ N(0,0,3) ;
  tot2 = tot²/2 ; tard = AR(1) φ=0,9 sd marginal 0,3 ; bruit ;
  lisse comme ci-dessus.
- bord (4, 910201–910204) : tot = pas à 0,05 moyenne 0→2 sd 0,3
  avec pic sd comme transition centré 0,05 ; tot2 ; tard ~ bruit ;
  bruit ; lisse = 1,5/(1+exp(−(axe−0,05)/0,08)) + N(0,0,05).

Critères A gelés (détection = q_bh_fdr ≤ 0,05 sur l'axe cible) :
- A1 détection brutes transition ≥ 6/8.
- A2 ordre mono tot avant tard ≥ 6/8 (absent/non évaluable = échec).
- A3 FP témoin axe brutes ≤ 1/8 (taux tout-contrôle rapporté).
- A4 bord : seuil axe brutes masqué (seuil_pct None) ≥ 3/4.
- A5 familles : n_familles=4 < 5 flux sur 20/20 ; détection
  familles transition ≥ détection brutes − 1 ; médiane
  |seuil_pct − 40| familles ≤ médiane brutes + 5 pts (évaluables
  seulement, absents comptés et nommés).
- A6 contrat : contrôle jamais analysé et q_bh_fdr présent sur
  20/20 tables, verdict_regime None, prédiction NON_DEMONTREE.
Discordances brutes/familles/mono comptées, jamais moyennées.

## Partie B — ablation un à un, mêmes données appariées

### Tables B (test, n=160 sauf court n=25)
Colonnes `axe, principal, secondaire, temoin, lisse`, familles
singletons déclarées. rng tirages dans l'ordre principal,
secondaire, temoin, lisse. lisse = 1,0/(1+exp(−(axe−0,50)/0,08))
+ N(0,0,05) sauf mention ; temoin ~ N(0,0,3).
- transition (8, 920001–920008) : principal pas 0,50 moyenne 0→2,
  sd 0,3·(1+2,5·exp(−((axe−0,50)/0,06)²)) ; secondaire pas 0,65
  moyenne 0→1,2 sd 0,3.
- lisse sans pic (6, 920101–920106) : principal =
  2,0/(1+exp(−(axe−0,50)/0,05)) + N(0,0,05) ; secondaire =
  1,2/(1+exp(−(axe−0,65)/0,05)) + N(0,0,05).
- autre témoin (4, 920201–920204) : principal blanc N(0,0,5)
  (2 premières) ou AR(1) φ=0,9 sd marginal 0,5 (2 dernières) ;
  secondaire ~ N(0,0,3).
- bord (3, 920301–920303) : principal pas 0,05 moyenne 0→2, pic
  sd centré 0,05 comme transition ; secondaire ~ N(0,0,3) ;
  lisse amplitude 0,5.
- court non qualifié (3, 920401–920403) : construction transition
  à n=25 (axe linspace(0,1,25)).

Calibration (avant test, graines 900001–900006 transition,
900101–900106 lisse, mêmes formules) : bandes de vote par classe
C1–C8 = [q10, q90] des `rang_classes_traits(principal, seed=
20261231, n_null=5)` calibration transition ; d_ref T_log =
médiane des tensions `ancres_c1_c8(principal, n_null=0)`
calibration transition pour C2, C3, C5, C6 (calibration externe
nommée, jamais 4 figé). Aucune donnée test dans la calibration.

### Système de base (harnais, gelé)
Par table et par configuration de flux (base + chaque flux retiré
seul, recalcul complet apparié) :
- qualification monolithe sur la première colonne flux restante
  dans l'ordre déclaré [principal, secondaire, temoin, lisse] ;
- cascade : `cascade_nulls(axe, Y_familles, n_null=99,
  seed=20261231, nulls=(iaaft, blocs, residus, blanc, fbm))`,
  anti-bord strict ; p Holm sur les 5 nuls, rejet si max ≤ 0,05 ;
- protection pic réparation 1 (SG 15/3, lissage 21, R ≥ 2,0,
  argmax variance à ≤ 15 % n du seuil) sur le premier flux
  restant ;
- stabilité échelles : dispersion seuils `_cascade_scan` pas
  1/2/5 sur Y ≤ 20 pts ;
- garde m : `alerte_seuil4_gardee(premier flux, n_null=5,
  seed=20261231, nulls=(blanc, iaaft))` + statut réparé
  réparation 1 via `garde_m_declaration` ; découplée : ne bloque
  pas le candidat primaire, bloque T_log si artefact ;
- votes classes : traits C1–C8 du premier flux, vote si dans la
  bande calibration transition ; candidat_votes (secondaire) =
  candidat primaire ET ≥ 3 votes/8.
Candidat primaire = qualification ET cascade évaluable anti-bord
ET Holm 5 nuls ET protection ET stabilité. C'est le candidat
découplé réparation 1 étendu multi-flux (Y familles) et 5 nuls ;
les classes C1–C8 n'y entrent pas : effet classe sur le primaire
= zéro structurel mesuré, pas simulé.

### Prédiction (endpoint séparé, mêmes constructions étendues)
Séries n=800, flux principal seul : transition = moyenne
2,0/(1+exp(−(t−0,60)/0,03)), t=linspace(0,1,800), + AR(1) φ=0,9
sd marginal 0,3 ; témoin = AR(1) φ=0,9 sd 0,3 (moitié) ou sinus
période 100 amplitude 1 + N(0,0,3) (moitié). Calibration 8+8
(930001–930008, 930101–930108), test 10+10 (940001–940010,
940101–940110). Walk-forward causal W=200, H=75, origines
200,250,…,675 ; événement |moyenne future 75 − moyenne récente
75| > 0,75·sd(fenêtre), définition réparation 3. Traits fenêtre
`rang_classes_traits(seed=20261231, n_null=5)`. Composite =
moyenne des z orientés disponibles (≥ 4 classes, sinon
prévalence calibration), orientations gelées C1+, C2+, C3+, C4−,
C5+, C6+, C7+, C8+ (C2+/C4−/C6+ héritées, autres + convention
arbitraire nommée), standardisation calibration seulement.
Platt calibration seulement (pente ≥ 0, L2 λ=1 sur la pente,
comme réparation 3), seuil alarme = rappel calibration maximal
sous taux faux positifs calibration ≤ 0,10, sinon 0,99.
Endpoints test : Brier, rappel, taux faux positifs. Aucune
baseline nouvelle : comparaison ablation appariée seulement,
verdict prédiction inchangé (non démontrée).

### T_log (endpoint, sous-ensemble gelé)
Tables transition 920001–920004 et lisse 920101–920104,
configurations base + flux retirés. Formule monolithe
`_portes_tlog` recombinée dans le harnais à partir des tensions
ancres aux fractions de tailles (0,3 ; 0,5 ; 0,7 ; 0,85 ; 1,0) du
premier flux restant, d_ref calibration ci-dessus, epsilon 0,5,
accord signes min 0,6, ≥ 3 classes C2/C3/C5/C6 ; équivalence à
`_portes_tlog` vérifiée sur 1 table calibration avant test.
Signe par classe : saturation si T_log < −0,5, divergence si
> 0,5, transition sinon. Statut TLOG_EVALUE_DOMAINE_NOMME
seulement si accord ≥ 0,6 et garde non artefact ; sinon
TLOG_NON_DEMONTRE. Domaine nommé : synthétique construction
transition/lisse. C1, C4, C7, C8 hors T_log monolithe : effet
zéro structurel nommé.

### Ablations (une à la fois, appariées, jamais cumulées)
- Classes C1–C8 retirées seules : vote retiré du candidat_votes ;
  z retiré du composite prédiction (Platt/seuil recalibrés
  calibration, même règle) ; classe retirée de l'accord T_log
  (C2/C3/C5/C6 seulement, autres zéro structurel). Candidat
  primaire inchangé par construction, vérifié.
- Flux principal/secondaire/temoin/lisse retirés seuls : recalcul
  complet candidat (qualification, cascade, protection, stabilité,
  garde, votes, T_log sous-ensemble). Prédiction : principal
  retiré = probabilité constante prévalence calibration ; autres
  flux hors prédiction, zéro structurel nommé.
- Nuls iaaft/blocs/residus/blanc/fbm retirés seuls : Holm sur les
  4 restants (recombinaison exacte des p de base). Prédiction :
  iaaft retiré = C8 manquant ; autres nuls hors prédiction, zéro
  structurel. T_log/garde : blanc ou iaaft retiré = garde
  recalculée `alerte_seuil4_gardee` avec le nul restant seul
  (base seulement) ; blocs/residus/fbm hors garde, zéro structurel.
- Gardes retirées seules : garde m (candidat primaire inchangé
  attendu, T_log débloqué malgré artefact ; contrefactuel couplage
  ancien rapporté séparément : candidat bloqué si artefact
  ancienne garde) ; anti-bord (recalcul `descriptive_bord=True`
  seulement là où la base est masquée bord, sinon identique par
  construction) ; protection pic (condition R retirée) ; stabilité
  (dispersion retirée) ; qualification (porte sautée, le reste
  inchangé). Prédiction/T_log : gardes sans chemin = zéro
  structurel nommé, sauf garde m → T_log et qualification →
  candidat.

### Hypothèses B gelées
- H1 protection retirée : FP lisse augmente ≥ 2/6 vs base.
- H2 anti-bord retirée : candidats bord ≥ 2/3.
- H3 garde m retirée : candidat primaire inchangé 24/24 ; T_log
  évalué augmente ≥ 1/8 (sous-ensemble) ; contrefactuel couplage
  ancien : sensibilité transition baisse ≥ 2/8 vs découplé.
- H4 stabilité retirée : nombre total de candidats ne baisse pas
  (monotonie recombinaison), changements comptés.
- H5 qualification retirée : candidats court restent 0/3
  (redondance avec le minimum scan n ≥ 30, mesurée).
- H6 chaque nul retiré : candidats totaux monotones non
  décroissants vs base (Holm sur sous-ensemble), portance de
  chaque nul comptée sans seuil imposé.
- H7 flux principal retiré : sensibilité transition baisse ≥ 2/8 ;
  flux temoin retiré : |changement candidats| ≤ 2/24.
- H8 classe retirée : candidat primaire inchangé 24/24 pour
  C1–C8 ; changements candidat_votes, Brier/rappel et accord
  T_log rapportés par classe, zéros structurels nommés.

Verdict B : hypothèses tenues x/8, lecture par composante
(portante / redondante / sans chemin), aucun verdict de régime,
prédiction ou T_log universel. Multiplicité : ablations
descriptives appariées, aucune sélection de variante après test,
aucun IC de significativité revendiqué sur 24 tables ; comptes
exacts et différences appariées seulement.

## Provenance et fichiers
100 % synthétique maison, formules et graines ci-dessus, aucune
donnée externe. `checkpoints/reparations/4_rotation_ablation/` :
PROTOCOLE_GELE.md + .sha256, scripts/, data/ (CSV tables A/B/
calibration/prédiction), results/ (JSON par table et synthèses),
RAPPORT.md, MANIFEST_SHA256.txt. Parallélisme Pool(2) déterministe
par table (graines par table, ordre de sortie trié). Privé, rien
publié.
