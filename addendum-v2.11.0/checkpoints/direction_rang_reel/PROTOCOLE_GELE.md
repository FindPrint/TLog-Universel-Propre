# Protocole gelé — direction rang faible, bruit, réel, transfert
Date gel: 2026-12-29 avant tout calcul de ce lot. Graines neuves 202702xx.
Instrument: monolithe 2.11.0 direction_rang importé, bande neutre 0.15 inchangée,
familles d_erank/d_pr séparées jamais moyennées, descriptif seulement.

## A Faible/bruit synthétique (vérité signe connue)
p=6, n=600, fenêtres=6. Facteur commun, chargement linéaire faible:
confinement a/2 -> a, divergence a -> a/2, a in {0.2,0.4,0.7},
bruit observation sigma in {1,2}, 24 graines/cellule, 288 séries.
Porte A par famille: étiquette correcte poolée >=80%, chaque direction >=75%.
NEUTRE compte incorrect. Aucun réglage après lecture.

## B Réel ERA5 (pas de vérité signe)
Source grille_mensuelle.npz SHA e91ee64d... provenance reel_tlog/donnees/PROVENANCE.md
Open-Meteo ERA5 CC BY 4.0, réanalyse mensuelle 2000-2019, pas mesure station.
Construction déclarée: anomalies mois calendaire sur 2000-2019; pour chaque
variable (température, précipitations, vent) et chaque longitude (24),
colonnes = 12 latitudes, lignes = 240 mois, fenêtres=6 (40 mois/fenêtre).
72 lectures/variable? non: 24 lectures par variable, 72 total.
Critères descriptifs gelés: accord étiquettes familles >=80%; part NEUTRE
rapportée; stabilité signe delta par bootstrap blocs circulaires longueur 12
mois, B=199, graine 20270299, par lecture: signe majoritaire >=80% compté stable.
Porte B: accord >=80% ET lectures stables >=70% par famille. Échec = réel non démontré,
route étiquetée fort seulement. Aucune vérité régime inférée.

## C Transfert domaines réels scalaires
Séries déjà provenancées solaire/climat/finance/hydrologie (SHA PROVENANCE.md).
Flux dérivés étiquetés: retards 0,1,2,3,6,12 de la série standardisée, lignes
alignées, fenêtres=6. Lecture unique/domaine, accord familles et bootstrap
blocs 12, B=199. Descriptif seulement, dérivés jamais indépendants, aucune porte
de vérité; transfert jugé seulement accord+stabilité, nommés comme tels.

Verdict global tenu seulement si A et B tiennent. Sinon limite nommée, aucune
modification monolithe dans ce lot. Référence 4/T_log/régime/prédiction non testés.
