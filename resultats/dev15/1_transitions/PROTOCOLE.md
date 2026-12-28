# Dev15 chantier 1 — transitions connues datées (gelé avant résultats)
Gel : 2026-12-27 21h40 EST approx. (date système 2026-12-28T02:40Z).
Privé, tests hors monolithe, rien publié. Monolithe inchangé
SHA256 b9ac2546cf3e8fe010f58ce548a7addb4353394f6742cb3e7b94ccdf461174c8.
Contexte : dev11-14, alerte prospective non démontrée ; l'événement
y était défini depuis la série elle-même (niveau/résidus futurs),
trivialement persistant en climat. Ici l'événement est une transition
réelle datée par une référence externe, indépendante du score.

## Question
Le score d'alerte dev13/14 (inchangé) précède-t-il des transitions
connues datées, au-delà de son taux d'alerte de base ?

## Données (dev12, inchangées, provenance dev12)
- climat : checkpoints/dev12/data/climat_t_valeur.csv, CO2 Mauna Loa
  mensuel ppm, n=825, 1958-03..2026-11, SHA256 82d6a67c…a4ab1.
  Source NOAA GML https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_mm_mlo.csv
- solaire : checkpoints/dev12/data/solaire.csv, SN mensuel V2.0,
  n=3335, 1749-01..2026-11, SHA256 3e5f4964…faf1.
  Source WDC-SILSO https://www.sidc.be/SILSO/DATA/SN_m_tot_V2.0.csv
- finance : checkpoints/dev12/data/finance_t_valeur.csv, DGS10 hebdo %,
  n=1408, 2000-01-07..2026-12-22, SHA256 f2df92e6…5457.
  Source FRED https://fred.stlouisfed.org/graph/fredgraph.csv?id=DGS10
Nature des lignes : mesures instrumentales/observatoires (climat,
solaire), rendement de marché (finance). Aucune ligne synthétique.

## Transitions de référence (externes, liste gelée ici)
Règle d'inclusion par domaine, appliquée mécaniquement, aucune
sélection après lecture des scores.

### Solaire — minima de cycle (début de cycle), table SILSO
Référence : SIDC/SILSO, « Solar Cycles Min/Max », minima du SN lissé
13 mois V2.0. URL https://www.sidc.be/SILSO/cyclesminmax
(consultée 2026-12-27). Dates (année-mois) cycles 1-25 :
1755-02, 1766-06, 1775-06, 1784-09, 1798-04, 1810-07, 1823-05,
1833-11, 1843-07, 1855-12, 1867-03, 1878-12, 1890-03, 1902-01,
1913-07, 1923-08, 1933-09, 1944-02, 1954-04, 1964-10, 1976-03,
1986-09, 1996-08, 2008-12, 2019-12.
Limite nommée d'avance : datation rétrospective sur série lissée
(±6 mois de lissage) dérivée de la même série ; ce n'est pas une
référence indépendante de la série, seulement indépendante du score.

### Climat — début des épisodes El Niño très forts (ONI)
Référence : NOAA CPC, Oceanic Niño Index ERSSTv6, épisodes
historiques. URL https://www.cpc.ncep.noaa.gov/products/analysis_monitoring/enso/oni/v6/
(consultée 2026-12-27). Règle : épisode dont le pic ONI saisonnier
>= 2,0 °C ; date de transition = premier mois de la première saison
>= 0,5 °C de l'épisode. Application à la table :
1982-04 (pic NDJ 1982 = 2,1), 1997-04 (pic 2,4), 2014-09 (pic
NDJ 2015 = 2,6), 2023-04 (pic 2,0), 2026-04 (pic SON 2026 = 2,7,
épisode en cours à la fin de série, inclus par la règle, nommé).
L'ONI est une série externe (SST Niño 3.4), pas le CO2 analysé.

### Finance — débuts de cycle monétaire Fed (premier mouvement)
Références : table des cycles Fed (premier mouvement effectif)
https://cv.cm/en/market-history/fed-rate-cycles/ et Federal Reserve,
discours Jefferson 2023-03-27 (premier relèvement mars 2022)
https://www.Federalreserve.Gov/newsevents/speech/files/jefferson20230327a.pdf
(consultées 2026-12-27). Règle : premier relèvement ou première
baisse ouvrant un cycle, dans la plage de la série. Dates
(annonce) : 2001-01-03 baisse, 2004-06-30 hausse, 2007-09-18
baisse, 2015-12-16 hausse, 2019-07-31 baisse, 2022-03-16 hausse,
2024-09-18 baisse, 2026-09-16 hausse.
Conversion en index hebdo : index = arrondi((date - 2000-01-07)/7 j) ;
les dates hebdo réelles varient de quelques jours (dernière obs. par
semaine ISO), négligeable devant H=26 sem, nommé comme approximation.

## Alerte (inchangée dev13/14, aucun nouveau réglage)
Positions p = W, W+pas, ... < n-H. W/pas/H/période : climat et
solaire 240/6/24/12 mois ; finance 260/4/26/52 sem.
Fenêtre passée seulement [p-W, p) : détendance linéaire dans la
fenêtre, désaisonnalisation par phase (moyennes par phase dans la
fenêtre). Score = moyenne[lag1, log(tau)/3, log(écart-type)] des
résidus, tau = 1/(1-lag1 borné) — code repris tel quel de dev14.
Seuil = quantile 90 des scores de la première moitié des positions ;
évaluation prospective sur la seconde moitié seulement.
Alerte à p si score >= seuil. L'alerte n'utilise que le passé < p.

## Événement et lead
Position prospective p positive si une transition T vérifie
p < T <= p+H (indices). L'alerte précède donc strictement la date.
Lead d'un vrai positif = T - p (mois ou semaines), T = première
transition dans (p, p+H]. Médiane des leads TP rapportée.
Détection par événement : transition T dans la zone prospective
(p_min_prosp < T <= p_max+H) détectée si >= 1 alerte aux positions
prospectives p avec p < T <= p+H.

## Critères gelés (avant résultats)
Par domaine, tenu seulement si TOUS :
- sensibilité position >= 0,5
- spécificité position >= 0,8
- détection par événement >= 0,5
- médiane lead TP >= 6 mois (climat/solaire) / >= 13 sem (finance)
Verdict global tenu seulement si 3/3 domaines. Sinon NON TENU,
détail par domaine, aucun recyclage après lecture.
Rapportés aussi : TP/FP/FN/TN, n positions prospectives, n transitions
évaluables, prévalence, taux d'alerte, IC Wilson 95 % sens/spec,
Youden J, sensibilité attendue sous indépendance (= taux d'alerte).
Sensibilité/spécificité indéfinie (dénominateur 0) = critère non tenu,
nommé. Positions chevauchantes (pas < H) : comptes corrélés, les IC
sont indicatifs, nommé dans le rapport.
