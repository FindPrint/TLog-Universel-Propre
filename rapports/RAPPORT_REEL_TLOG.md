# T_log sur données réelles publiques multi-échelles — rapport
# 28 décembre 2026, privé, rien publié, protocole gelé avant résultats

## Verdict d'abord

**Calibré dans le domaine nommé : tenu 4 fois sur 5. Mécanisme
déclaré sans corrélation : rejeté sur le champ réel. Référence 4 :
absente partout — les R réels mesurés sont voisins de 0 ou
négatifs.** La procédure `--tlog-conditions` fonctionne sur des
données réelles publiques : calibration apprise sur un jeu A et
testée sur un jeu B jamais vu tenue pour le champ grillé ERA5
(D=1/2/3 vrai axe d'espace) et pour 3 séries réelles sur 4
(solaire, climat, finance ; hydrologie non démontrée), refus
corrects 6/6 sans conditions, transferts entre domaines rejetés
2/2, garde m bloquante sur série réelle déclarée. Cela démontre
une stabilité de calibration à construction et domaine constants,
aux tolérances gelées larges du réel (R ±0,25, s ±0,15). Cela ne
démontre ni T_log comme loi, ni une référence 4, ni un régime, ni
une prédiction.

En langage simple : on a demandé à l'instrument, sur de vraies
données, « voici les échelles et l'axe, voici soit le mécanisme
annoncé, soit une calibration apprise sur une autre période :
est-ce que ça tient sur des données jamais vues ? » Réponse :
le mécanisme trop simple (champ sans corrélation) ne tient pas,
la calibration du même système tient le plus souvent, celle d'un
autre système ne tient pas, et sans conditions l'instrument
refuse. Aucun 4 n'est sorti des données réelles.

## Protocole et livrables

- Protocole gelé avant tout ajustement réel :
  `checkpoints/reel_tlog/PROTOCOLE_GELE.md`, SHA-256
  `9a0d1605f7bc17499eb311e6cc10cc335c2e8035ead0e297958a73bc5acb01a5`.
  Seule vérification préalable : endpoint Open-Meteo joignable
  (1 point, 5 jours, aucune analyse).
- Script reproductible : `checkpoints/reel_tlog/campagne_reel.py`
  (réutilise la grille mensuelle dérivée ; `--telecharger` pour
  re-télécharger les 12 requêtes consignées).
- Données, provenances copiées, protocoles JSON, calibrations,
  sorties route par test, `resultats.json`, `MANIFEST_SHA256.txt`
  (62 fichiers, vérifié `sha256sum -c` tout OK) dans
  `checkpoints/reel_tlog/`. Provenance complète nommée :
  `checkpoints/reel_tlog/donnees/PROVENANCE.md`.
- Monolithe non modifié par ce chantier. Écart nommé : protocole
  gelé sous 2.6.0 (`20a125c3…`), exécution sous 2.7.0-survie
  (`dd024074…`) après régénération par un chantier parallèle
  pendant le téléchargement ; module `20_conditions_tlog.py`
  inchangé (mtime antérieure, SHA `40ac7808…`), sorties toutes en
  2.7.0, et ré-exécution complète à résultats identiques.
- Seuils gelés du réel : tolérance R 0,25, tolérance s 0,15,
  s_abs_min 0,2, ratios RMSE ≤ 2,0, D distinctes ≥ 3, b ≥ 4,
  span ln b ≥ 1. Plus larges que le simulé (0,05), justifiés avant
  résultats, aucun déplacé après.

## Bras G — vrai axe de dimension d'espace (champ grillé ERA5)

Réanalyse ERA5 (ECMWF/Copernicus) via Open-Meteo, CC BY 4.0,
288 points, 3 variables (température, précipitations, vent),
anomalies mensuelles, u(D,b) = variance des moyennes de blocs,
D=1 longitude, D=2 latitude×longitude, D=3 +temps,
b ∈ {1,2,3,4,6} cellules, 90 lignes par période.
A = 2000–2009 (calibration), B = 2010–2019 (test jamais vu).
Nature : réanalyse, pas mesure de station directe.

| Test | Statut | R̂ libre B | ŝ libre B | RMSE | ratio pentes | ratio fixe/libre |
|---|---|---|---|---|---|---|
| G1 mécanisme bloc iid déclaré R=0, s=1 | NON_DEMONTRE | 0,0738 | 0,7148 | 0,186 | 1,10 | 2,72 |
| G2 calibré A→B (appris A : R=0,2075, s=0,8201) | EVALUE_CALIBRE tenu | 0,0738 | 0,7148 | 0,186 | 1,10 | 1,18 |
| G3 sans opérateur ni calibration | REFUSE, rc 2, tension null | — | — | — | — | — |
| G4 calibration même SHA A=B | REFUSE, rc 2 | — | — | — | — | — |
| G5 série réelle déclarée (90 valeurs SILSO) + G1 | NON_DEMONTRE, garde m `REFUSEE_C7_DANS_NUL` | — | — | — | — | — |

Lecture : la variance des blocs décroît avec b dans les trois
dimensions, mais plus lentement que b^(−D) : ŝ=0,71 au lieu de 1,
parce que le champ réel est corrélé spatialement et temporellement.
Le mécanisme « sans corrélation » est donc rejeté aux critères
gelés (s hors tolérance, RMSE fixée 2,72× le libre), alors que
R̂=0,074 reste proche de 0. La calibration 2000–2009 prédit la
lecture 2010–2019 aux tolérances gelées (ΔR=0,134, Δs=0,105).
IC95 jackknife de R̂ large : [−0,38 ; 0,53] — tenu ne veut pas
dire précis. Tension calibrée rapportée par la route : D=1 →
1,17, D=2 → 2,63, D=3 → 4,10 (signe « divergence » au sens de la
convention s(D−R)·span, alors que la variance observée décroît
avec b pour tout D : signe conditionnel à la construction, pas
une croissance observée).

## Bras M — axe d'ordre de moment p (pas une dimension d'espace)

u(p,b) = moyenne de |x_{t+b}−x_t|^p, p ∈ {0,5;1;1,5;2;3},
b ∈ {1,2,3,6,12,24} pas, moitiés temporelles A→B, aucune
désaisonnalisation ni détendançage. Aucun opérateur déclaré :
lecture calibrée seulement, domaine nommé par système.

| Système (source) | Appris A (R, s) | Libre B (R̂, ŝ) | RMSE B | ratio fixe | Statut |
|---|---|---|---|---|---|
| Solaire SILSO, mensuel, n=3335 | (−0,263, −0,246) | (−0,189, −0,288) | 0,154 | 1,10 | calibré tenu |
| Climat CO2 NOAA Mauna Loa, mensuel, n=825 | (−0,202, −0,107) | (−0,210, −0,248) | 0,550 | 1,14 | calibré tenu, réserves ci-dessous |
| Finance DGS10 FRED, hebdomadaire, n=1408 | (−0,020, −0,479) | (−0,015, −0,499) | 0,032 | 1,53 | calibré tenu |
| Hydrologie USGS Mississippi, mensuel, n=1512 | (−0,340, −0,045) | (null, −0,120) | 0,311 | 1,07 | NON_DEMONTRE : \|ŝ\| sous le plancher 0,2, référence non identifiable |

Refus sans conditions : REFUSE rc 2 pour les quatre systèmes.
Transferts croisés (contrôles descriptifs) : calibration solaire
appliquée à finance B NON_DEMONTRE (ratio fixe 13,73), finance
appliquée à solaire B NON_DEMONTRE (ratio 2,37) — la calibration
ne voyage pas entre domaines, comme exigé par la lecture honnête.

Lecture : ŝ négatif parce que l'exposant d'échelle ζ(p)=ŝ(R̂−p)
croît avec l'ordre p. Finance : ŝ≈−0,50, R̂≈0, soit ζ(p)≈p/2,
proche d'incréments browniens, IC95 de R̂ serré [−0,086;0,057].
Solaire : ζ(p)≈0,29p+0,05. Climat : tenu aux critères gelés mais
avec deux réserves nommées — RMSE absolue grande (0,55 en ln u,
saisonnalité et tendance non corrigées) et pente apprise sur A
sous le plancher d'identifiabilité (|s_A|=0,107 < 0,2), acceptée
par la route qui ne contrôle le plancher que sur le jeu B.
Hydrologie : exposant quasi indépendant de p (saisonnalité du
débit dominante), référence non identifiable, rejet correct.

## Faiblesse démontrée, non corrigée après coup

La route accepte une calibration dont |s| appris est sous
s_abs_min (climat A : 0,107 ; hydrologie A : 0,045). Le plancher
d'identifiabilité devrait aussi s'appliquer à la calibration
fournie. Non corrigé dans cette campagne (changer le monolithe
après résultats déplacerait les verdicts) ; proposition pour un
chantier ultérieur, avec protocole gelé propre.

## Limites nommées

- Tolérances réelles larges (R ±0,25, s ±0,15) : « tenu » est une
  stabilité grossière, pas une loi précise. IC95 de R̂ larges sauf
  finance.
- Bras G : réanalyse et non stations, b en cellules anisotropes
  (15°/10°/1 mois), pas de pondération cos(latitude) ni masque
  terre/océan, 3 variables poolées avec intercept seulement,
  réseau d'observation assimilé changeant entre périodes.
- Bras M : p n'est pas une dimension d'espace ; saisonnalité et
  tendance brutes peuvent fabriquer ou détruire l'exposant
  (climat, hydrologie) ; pas hebdomadaire finance contre mensuel
  ailleurs ; moitiés temporelles d'une même série, pas des
  systèmes indépendants.
- Garde m G5 : série déclarée courte (90 points, appariement
  arbitraire nommé) ; elle bloque, mais ce n'est pas un test de
  d par reconstruction sur longue série. Hors série déclarée,
  garde m nommée non applicable, observable de flot déclaré.
- SHA distincts A/B prouvent la séparation des fichiers, pas
  l'indépendance des périodes (même système, construction même).
- Aucune donnée PDAC, aucun Ising/TFIM simulé comme preuve réelle.

## Ce que ça veut dire, ce que ça ne veut pas dire

Veut dire : sous conditions déclarées, la forme s(R−D) décrit la
décroissance multi-échelles de la variance de blocs d'un champ
réel en D=1/2/3 de façon stable d'une décennie à l'autre, et
l'exposant de moment de trois séries réelles de façon stable
d'une moitié à l'autre, aux tolérances gelées ; hors domaine ou
sans conditions, l'instrument rejette ou refuse au lieu
d'inventer une référence. Ne veut pas dire : R=4 (R̂ réels :
0,07 ; −0,19 ; −0,21 ; −0,01 ; non identifiable), T_log loi
universelle, régime, prédiction, ni mécanisme physique identifié
pour les bras calibrés. La prochaine preuve qui compterait :
mécanisme déclaré non trivial tenu sur données réelles (pas
seulement calibration stable), tolérances resserrées gelées
d'avance, et garde sur |s| de calibration.
