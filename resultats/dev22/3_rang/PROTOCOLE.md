# Dev22 chantier 3/4 — rang causal, domaines publics nouveaux
# Protocole gelé AVANT téléchargement complet et avant tout résultat (2026-12-28)

Privé, tests hors monolithe, rien publié. Aucune conclusion clinique
ou financière. Monolithe non modifié par ce chantier ; ses fonctions
pures de rang sont appelées telles quelles (hash enregistré aux
résultats). Contexte : dev15-3, rang du classement transférable
(médiane AUC 0,776 inter-domaines, C4 meilleur trait 0,760) ;
rang_classes, causal même domaine climat/solaire/finance : composite
z C2/C4/C6 médiane AUC 0,765, composite borné C1-C8 médiane 0,649
(critère 0,70 non tenu pour le borné). Question : le rang causal
référence-passé tient-il sur des domaines publics NOUVEAUX, au-delà
de climat/solaire/finance, jamais utilisés pour calibrer quoi que
ce soit ici ?

## Domaines nouveaux (sources officielles, séries mensuelles)
Ordre gelé (indices de graine 0..3). Fin commune 2025-12 (mois
complets seulement ; 2026 exclu, valeurs préliminaires possibles).
Règle commune : un mois sans valeur valide est manquant ; la série
retenue est le plus long tronçon contigu de mois valides (égalité :
le plus tôt). Aucune interpolation, aucune imputation.
1. hydrologie_debit — USGS National Water Information System,
   station 07010000 (Mississippi River at St. Louis, MO), paramètre
   00060 débit (ft3/s), statistique 00003 moyenne journalière,
   1900-01-01 à 2025-12-31.
   https://waterservices.usgs.gov/nwis/dv/?format=json&sites=07010000&startDT=1900-01-01&endDT=2025-12-31&parameterCd=00060&statCd=00003
   Valeur -999999 = manquante (code NWIS). Agrégation : moyenne
   mensuelle des valeurs journalières, mois valide si >= 20 jours.
2. niveau_marin — NOAA Center for Operational Oceanographic
   Products and Services, station 8518750 (The Battery, NY),
   produit monthly_mean, datum MSL, unités métriques (m),
   1900-01 à 2025-12.
   https://api.tidesandcurrents.noaa.gov/api/prod/datagetter?product=monthly_mean&application=dev22&begin_date=19000101&end_date=20251231&datum=MSL&station=8518750&time_zone=gmt&units=metric&format=json
   MSL vide = mois manquant. Aucune agrégation (déjà mensuel).
3. geomagnetique_ap — GFZ Helmholtz Centre for Geosciences,
   Geomagnetic Observatory Niemegk, fichier Kp/ap/Ap quotidien,
   colonne Ap (amplitude planétaire journalière, sans unité),
   1932-01-01 à 2025-12-31, licence CC BY 4.0, citer Matzka et al.
   2021, Space Weather, doi:10.1029/2020SW002641 ; données
   doi:10.5880/Kp.0001.
   https://kp.gfz.de/app/files/Kp_ap_Ap_SN_F107_since_1932.txt
   Ap = -1 = manquant. Agrégation : moyenne mensuelle, mois valide
   si >= 20 jours. Limite nommée avant : activité géomagnétique
   pilotée par le Soleil, domaine de mesure distinct du nombre de
   taches solaires mais physiquement adjacent au solaire.
4. sismique_compte — USGS ComCat via FDSN event service, compte
   mensuel mondial d'événements magnitude >= 5,0, 1973-01 à
   2025-12, requêtes par année civile, format=csv,
   orderby=time-asc, limit=20000 :
   https://earthquake.usgs.gov/fdsnws/event/1/query?starttime=YYYY-01-01&endtime=YYYY+1-01-01&minmagnitude=5.0&format=csv&orderby=time-asc&limit=20000
   Mois compté par l'heure UTC de l'événement ; 0 est une valeur
   valide, aucun mois manquant par construction. Limites nommées
   avant : complétude du catalogue et types de magnitude
   hétérogènes dans le temps, pas de vérité terrain.
Provenance : bruts téléchargés conservés tels quels dans data/,
SHA-256 de chaque brut et de chaque série préparée dans
PROVENANCE.md et resultats.json. Nature des lignes : mesures
instrumentales / comptes de catalogue officiels agrégés en mensuel
par les règles ci-dessus, aucun échantillon hypothétique.

## Fenêtres, prétraitement, événement (identiques dev15-3, gelés)
Séries mensuelles : W/pas/H/période = 240/6/24/12 pour les quatre
domaines (mêmes valeurs que climat/solaire dev15). Positions
p = W, W+pas, ... < n-H. Prétraitement causal fenêtre passée
seulement : détendance linéaire + désaisonnalisation par phase
(moyennes de phase des résidus de tendance, fenêtre seulement) ;
traits sur résidus r normalisés z = (r-moyenne)/écart-type.
Événement futur défini ici avant résultats, identique dev15-3 :
écart-type des résidus futurs > écart-type des résidus de fenêtre,
résidus futurs du modèle tendance+saison ajusté sur la fenêtre
passée seulement et extrapolé causalement sur H. Aucun trait ne
voit le futur ; l'événement ne sert que d'étiquette, par
construction, pas vérité terrain.

## Traits : un représentant gelé par classe C1-C8 (sur z, dev15-3)
- C1 confinement : log(sd(seconde moitié)/sd(première moitié)).
- C2 saturation-rugosité : Higuchi kmax=10.
- C3 criticité-transition : TwoNN d, plongement m=3, tau=1.
- C4 criticité-ralentissement : autocorrélation lag-1.
- C5 dynamique-complexité : Levina-Bickel MLE d, m=3, k=10,
  médiane des d_i locaux.
- C6 chaos : entropie d'échantillon m=2, r=0,2, Chebyshev,
  auto-appariements exclus, forme lissée -log((A+0,5)/(B+0,5)).
- C7 nul simple : z du lag-1 contre 20 permutations de z.
- C8 nul spectral IAAFT : z de l'entropie d'échantillon contre 10
  surrogats IAAFT de z (50 itérations), définition de travail
  restreinte C5/C6, séparation non démontrée.
Graines : RNG par fenêtre, seed = 20261228 + indice_domaine*100000
+ indice_position, permutations tirées avant IAAFT. Déterministe,
double exécution comparée bit à bit sur resultats.json (champ
monolithe_sha256 exclu de la comparaison si un chantier concurrent
modifie le monolithe entre les deux runs, écart nommé).

## Rang causal roulant (identique rang_classes, façon 2)
Par domaine séparément, aucun transfert entre domaines ici.
Test = seconde moitié des positions. Signes orientés par classe :
AUC univariée sur la première moitié seulement (>= 0,5 ou non
définie : garde ; < 0,5 : inverse). Référence de la position de
test i : toutes les positions strictement précédentes (première
moitié + positions de test précédentes), référence passée
expansive, aucun point courant ou futur. Scores par position :
- par classe C1-C8 : percentile midrank brut 0-100 contre la
  référence (pn_rang_par_classe du monolithe, appelé tel quel),
  orienté par le signe de calibration (100 - rang si inverse) ;
- composite principal : composite z C2/C4/C6 existant
  (pn_rang_score_traits, sens gelés C2 +, C4 -, C6 +,
  standardisation par la référence seulement, rang percentile du
  composite courant parmi les composites de référence) — c'est le
  composite à médiane causale 0,765 sur climat/solaire/finance ;
- composite secondaire : moyenne des percentiles orientés C1-C8
  (borné 0-100, pas un percentile calibré, limite rang_classes).
Métriques par domaine et par score : AUC événement (Mann-Whitney,
égalités 0,5), rang médian, couverture fraction rang <= 80 et
<= 90 contre nominal 80/90, n test, événements, prévalence.
Domaine non évaluable si le test a une seule classe d'événement
ou < 10 positions : nommé, exclu des médianes, compté.

## Critères écrits AVANT résultats
Principal : rang causal tenu sur domaines nouveaux si au moins 3
domaines évaluables ET médiane des AUC du composite principal z
C2/C4/C6 sur les domaines évaluables >= 0,70. Si < 3 domaines
évaluables : verdict NON CONCLUANT (non tenu). Sinon si médiane
< 0,70 : NON TENU.
Secondaire descriptif, sans verdict séparé ni sélection après
lecture : médiane AUC du composite borné C1-C8, médiane AUC par
classe C1-C8, AUC par domaine pour chaque score. C4 est nommé
avant comme trait attendu le plus fort (meilleur transféré dev15) ;
son AUC est rapportée, aucune classe gagnante n'est choisie comme
verdict après lecture.
Aucun recyclage : ni domaine, ni station, ni agrégation, ni
fenêtre, ni trait, ni événement, ni signe, ni critère ne change
après lecture des résultats.

## Limites nommées avant résultats
Fenêtres chevauchantes : positions dépendantes, AUC descriptifs,
aucune p-value ni IC revendiqué. Un représentant par classe : un
échec juge ce représentant, pas toute la classe. Événement rare
possible (prévalence dev15 : 6-11 %) : AUC fragiles si peu
d'événements en test, rapportés tels quels. Séries à tendance,
saison, cycles, ruptures de mesure possibles (station, catalogue,
datum) : le rang lit aussi ces structures malgré détendance et
désaisonnalisation causales. C7 collinéaire au lag-1 ; C8
définition non démontrée. Une réussite ne démontre ni régime, ni
référence 4, ni T_log, ni prédiction ; aucune conclusion
hydrologique, océanographique, géophysique, clinique ou
financière.
