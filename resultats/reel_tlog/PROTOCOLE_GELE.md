# T_log données réelles publiques multi-échelles — protocole gelé
# 28 décembre 2026, privé, rien publié, gelé AVANT tout résultat réel

## Question
La route `--tlog-conditions` du monolithe propre 2.6.0
(SHA-256 `20a125c37ffb2062e934e25d67558a2501e92833663881d582406ca360116d3c`,
campagne simulée tenue, voir `RAPPORT_CONDITIONS_TLOG.md`) tient-elle
sur des données réelles publiques multi-échelles, quand les
conditions sont déclarées honnêtement : opérateur connu déclaré, ou
calibration apprise sur un jeu A et testée sur un jeu B jamais vu
(SHA distincts), refus si conditions absentes ? Aucun domaine codé
dans le monolithe, aucun 4 figé, procédure agnostique. PDAC exclu de
cette campagne (aucune conclusion clinique en jeu).

Aucun ajustement sur données réelles n'a été calculé avant ce gel.
Seule vérification préalable : disponibilité de l'endpoint public
Open-Meteo (1 point, 5 jours, aucune analyse d'échelle) et lecture
des provenances déjà présentes dans l'atelier.

## Modèle testé (route existante, monolithe inchangé)
ln u = c_condition + s·(R−D)·ln b. Tension par D seulement si tenu.
Seuils route gelés pour le réel (plus larges que le simulé 0,05,
justification a priori : bruit de mesure, corrélations réelles,
constructions agrégées ; aucun seuil déplacé après résultats) :
min_dimensions=3, min_echelles=4, span_ln_b_min=1,0,
tolerance_reference=0,25, tolerance_pente_s=0,15, s_abs_min=0,2,
rmse_ratio_libre_pentes_libres_max=2,0, rmse_ratio_fixe_libre_max=2,0.

## Bras G — vrai axe de dimension d'espace, champ grillé réel
Source : Open-Meteo Historical Weather API
(`https://archive-api.open-meteo.com/v1/archive`), réanalyse ERA5
(ECMWF / Copernicus Climate Change Service) servie par Open-Meteo,
données CC BY 4.0 avec attribution. Nature des lignes : valeurs de
réanalyse (modèle contraint par observations), PAS des mesures
instrumentales directes de station ; nommé comme tel partout.
Documentation : https://open-meteo.com/en/licence et page Historical
Weather API d'Open-Meteo (ERA5 depuis 1940, grille 0,25°).

Grille déclarée : latitudes −55,−45,…,55 (12), longitudes
−180,−165,…,165 (24, pas 15°), soit 288 points. Variables
journalières (conditions) : `temperature_2m_mean` (°C),
`precipitation_sum` (mm), `wind_speed_10m_max` (km/h).
Période A (calibration) : 2000-01-01 à 2009-12-31.
Période B (test, jamais vue par la calibration) : 2010-01-01 à
2019-12-31. Requêtes par rangée de latitude (12 requêtes,
24 points chacune), URL exacte et SHA-256 de chaque réponse brute
consignés dans `donnees/grille_manifest.json` ; réponses brutes non
conservées en entier (volume), grille mensuelle dérivée conservée
et hachée (reproductible par re-téléchargement des URL consignées).

Construction déclarée, identique A et B :
1. Moyennes mensuelles par point et variable (mois calendaires).
2. Anomalies : moins la moyenne du même mois calendaire calculée
   dans la période même (A pour A, B pour B ; aucun emprunt A↔B).
3. Observable u(D,b) = variance population (ddof=0) des moyennes de
   blocs non chevauchants d'anomalies, blocs de côté b cellules :
   D=1 le long des longitudes (dans chaque rangée et mois),
   D=2 latitude×longitude (dans chaque mois),
   D=3 latitude×longitude×temps (mois).
   b ∈ {1,2,3,4,6} (12, 24 et 120 divisibles par chaque b ;
   span ln b = ln 6 ≈ 1,79). b est un nombre de cellules sans
   dimension, pas une longueur physique : anisotropie (15° lon,
   10° lat, 1 mois) nommée comme limite.
4. Conditions (intercept par condition) : variable × moitié de
   période (6 conditions), D ∈ {1,2,3}, donc 6×3×5 = 90 lignes
   par table (A et B séparées, SHA distincts).

Tests G gelés :
- G1 mécanisme déclaré sur B : opérateur = moyenne de bloc ;
  référence déclarée R=0, s=1, dérivation : Var(moyenne de b^D
  valeurs indépendantes de même variance) = σ²·b^(−D), soit
  exposant s(R−D) avec s=1, R=0. Provenance de l'opérateur écrite
  dans le protocole JSON. C'est le mécanisme « sans corrélation » ;
  le champ réel est corrélé, l'échec éventuel est informatif et
  ne sera pas maquillé.
- G2 calibration A→B : R,s appris sur la table A seulement (fonction
  d'ajustement du monolithe, comme la campagne simulée), testés sur
  B par la route, SHA A ≠ SHA B exigé par la route.
- G3 refus : B sans opérateur ni calibration → REFUSE attendu.
- G4 refus même jeu : calibration dont le SHA jeu A = SHA de B →
  REFUSE attendu.
- G5 garde m : table B + colonne `serie` déclarée = 90 premières
  valeurs mensuelles SILSO de l'atelier (série réelle déclarée par
  l'appelant ; appariement aux lignes arbitraire et nommé, la garde
  ne lit que la série) + opérateur G1, n_null_garde_m=5. Critère de
  cohérence seulement : si la garde ne rend pas D_NE_SUIT_PAS_M,
  statut TLOG_NON_DEMONTRE et tension null ; sinon le flot suit
  les garde-fous gelés. Limite nommée d'avance : série courte
  (90 points), garde possiblement non testable.

## Bras M — axe d'ordre de moment p, séries réelles de l'atelier
Axe déclaré D := p, ordre de moment. Ce n'est PAS une dimension
d'espace ; nommé ainsi dans chaque protocole JSON et dans le
rapport. Aucun opérateur connu déclaré pour ces systèmes : lecture
calibrée seulement, domaine nommé par système, jamais universelle.
Observable u(p,b) = moyenne de |x_{t+b} − x_t|^p sur la période,
p ∈ {0,5 ; 1 ; 1,5 ; 2 ; 3}, b ∈ {1,2,3,6,12,24} pas de la série
(span ln b = ln 24 ≈ 3,18). Condition (intercept) = p, donc
5×6 = 30 lignes par table. Aucune désaisonnalisation, aucun
détendançage : construction brute déclarée, artefacts saisonniers
et de tendance nommés comme limites d'interprétation (un tenu
calibré peut refléter une tendance, pas un mécanisme T_log).
Partage A/B : première moitié / seconde moitié temporelle par
nombre de points, incréments entièrement dans la période.

Systèmes M gelés (données déjà dans l'atelier, provenance complète
copiée dans `donnees/`, SHA revérifiés avant usage) :
- M1 solaire : WDC-SILSO Royal Observatory of Belgium, nombre de
  taches mensuel moyen V2.0, `SN_m_tot_V2.0.csv` via
  https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv (dev12).
- M2 climat : NOAA Global Monitoring Laboratory, CO2 mensuel moyen
  Mauna Loa (ppm), https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv
  (dev12 ; Scripps 1958–1974 et Maunakea 2022–2023 selon en-tête).
- M3 finance : FRED (Federal Reserve Bank of St. Louis), DGS10
  rendement Treasury 10 ans (%), hebdomadaire dérivé dev12 depuis
  https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10.
  Aucune recommandation financière.
- M4 hydrologie : USGS NWIS, débit journalier Mississippi River at
  St. Louis (site 07010000, paramètre 00060), agrégé mensuel dev22.

Tests M gelés, par système : calibration A→B (critère principal du
bras) ; refus sans opérateur ni calibration sur B (REFUSE attendu).
Contrôles de transfert croisé, descriptifs, pas critères de succès :
calibration solaire A appliquée à finance B, et finance A appliquée
à solaire B (même construction p,b ; pas mensuel contre hebdomadaire
nommé).

## Critères et règle de verdict (gelés)
- Tenu mécanisme : statut TLOG_CONDITIONS_TENUES_MECANISME.
- Tenu calibré : statut TLOG_EVALUE_CALIBRE_DOMAINE_NOMME.
- Refus correct : REFUSE_CONDITIONS_ABSENTES, code retour 2,
  tension null.
- Aucune moyenne entre bras, systèmes ou classes. Verdict par test,
  chiffres libres (R̂, ŝ, RMSE, ratios, échecs) rapportés dans tous
  les cas. « Démontré » seulement dans le domaine nommé du test
  tenu ; référence 4 universelle, T_log loi générale, régime et
  prédiction restent non démontrés sauf preuve contraire explicite,
  qu'aucun test ici ne peut fournir seul.
- Monolithe inchangé sauf bug démontré et nommé ; SHA avant/après
  consignés. Privé, rien publié.

## Provenance à produire
`donnees/PROVENANCE.md` : pour chaque système source complète
(ouvrage/auteur/date/dépôt/URL), nature des lignes, production de
chaque valeur dérivée, SHA-256 des fichiers, ce qui manque.
Résultats : `resultats.json` + sorties route par test dans
`sorties/`. Script reproductible : `campagne_reel.py`.
Manifeste : `MANIFEST_SHA256.txt`.
