# Dev12 — épreuve externe agnostique (2026-12-27)

## Verdict
**Descriptif tenu 3/3 domaines. Prospectif non tenu comme preuve
générale : climat tenu sous lecture seuils respectifs, solaire et
finance non tenus. Aucune prédiction, aucun régime, référence 4 et
T_log toujours non démontrés. Privé, rien publié, monolithe intact.**

Protocole `PROTOCOLE_DEV12_EXTERNE.md` SHA256
`4182bc6e7fb36ee4972efc4ef536394405b4a48c3a7f8ba7f94565252e39be50` ;
amendement gelé avant téléchargement/résultats SHA256
`5b6f92c0cdc51866d5382fa592744055a7b950eb3e791f2f88c84106391ef13c`.
Monolithe SHA256 avant/après
`b9ac2546cf3e8fe010f58ce548a7addb4353394f6742cb3e7b94ccdf461174c8`.
Seed 20261227, qualification ordered_time, ancres C1-C8 n-null=5,
v62 contrôle=t n-boot=200 n-null=5, split temporel 70/30.
Aucun réglage après lecture.

## 1 Climat — NOAA GML Mauna Loa CO2 mensuel
Source officielle https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv
récupérée 2026-12-27, usage libre avec crédit NOAA GML/INSTAAR,
brut SHA256 `6b9fb4b2…a52a6` (complet au rapport climat).
n=825, 1958,2027–2026,8750, 315,71→429,18 ppm.
Qualification true. Tension C1–C6 : −0,550 / 1,242 / 1,099 /
4,944 / 1,034 / 0,452 ; C7/C8 null.
Seuil train 1985,125 (55,98 %, d=3,579), test 2017,042
(52,02 %, d=3,442), écart −3,96 pp, sauts +34,36 et +25,11 ppm :
prospectif tenu sous lecture seuils respectifs. Lecture littérale
seuil train sur test non évaluable (seuil antérieur au test).
Confondant : tendance+saisonnalité, segmentation de tendance,
pas cassure démontrée.

## 2 Solaire — WDC-SILSO sunspot mensuel V2.0
Source officielle https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv
récupérée 2026-12-27, CC BY-NC, brut SHA256
`89f7a2e6044d4b5f50d1d5fad1a0987d971b3bef5861b8244586319d5bfc1e79`.
n=3 335, 1749,042–2026,873.
Qualification true. Tension C1–C6 : −0,0036 / 1,0290 / 1,7977 /
2,9332 / 5,3784 / 0,8701 ; C7/C8 null.
Seuil train pct 22,66, test pct 72,53, écart 49,86 pp > 15 :
**prospectif NON TENU**, malgré direction négative partout.

## 3 Finance — FRED DGS10 hebdomadaire
Source officielle FRED, Federal Reserve Bank of St. Louis,
https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10
récupérée 2026-12-27 ; écart de voie nommé : endpoint officiel
avec cosd=1962-01-01 après timeouts du GET sans paramètre,
brut SHA256 `d9484ed2…` (complet au rapport finance).
n=1 408 semaines 2000–2026.
Qualification true. Tension C1–C6 : −0,213 / 1,098 / 1,792 /
4,898 / 3,335 / 0,869 ; C7/C8 null.
Seuil train pct 47,01, test pct 41,84, écart −5,16 pp, mais
sauts −2,102 pp contre +2,539 pp, signes opposés :
**prospectif NON TENU**. Aucune recommandation financière.

## Échecs et limites nommés
- Ambiguïté gelée : seuil train en temps précède tout le test,
  lecture littérale avant/après vide ; verdicts sur percentile
  et sauts respectifs, sans réglage après coup.
- V62 `--control t` : ancres/garde internes lisent x=t, à ne pas
  lire comme ancres du flux ; ancres valides = route C1-C8 séparée.
- Avertissement qualification `integrite_source` non bloquant 3/3.
- Séries à tendance/cycles : seuils = segmentation descriptive,
  pas transitions physiques démontrées.
- C7/C8 rangs calculés, verdict_regime=null partout.

## Fichiers
`checkpoints/dev12/` : amendement, data/ bruts+préparés+provenances,
resultats/ rapports par domaine, synthèses et JSON complets,
MANIFEST_SHA256.txt.
