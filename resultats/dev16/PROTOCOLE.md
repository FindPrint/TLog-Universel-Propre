# Dev16 — cascades mono-colonne comme traits de rang (2026-12-27)
Gelé AVANT résultats. Privé, tests hors monolithe, rien publié.
Question : les traits de cascade mono-colonne transfèrent-ils en rang
et en alarme entre domaines, point de fonctionnement choisi sur A seul ?
Domaines/fenêtres/événement identiques dev15 chantier3 pour
comparabilité : climat NOAA CO2, solaire SILSO, finance FRED DGS10,
provenance dev12, W/pas/H/période 240/6/24/12, 240/6/24/12, 260/4/26/52,
résidus causaux détendance+désaisonnalisation fenêtre passée,
événement volatilité future sd résidus futurs > sd fenêtre.
Colonnes dérivées nommées non indépendantes, par fenêtre z :
z, diff(z) complété 0, |z|, sd roulante 12 centrée causale complétée.
Cascade mono par colonne : scan split 10%-90% axe fenêtre,
Cohen-d avant/après signé, central = max |d|, avant/après scans
récursifs sous-segments >=30, bords idem, comme pn_v62_cascade.
Traits gelés : par colonne position centrale, largeur bord haut-bas,
|Cohen central| ; agrégats ordre arrivée = écart positions colonnes,
étalement inter-colonnes IQR positions, médiane largeur, max |Cohen|,
position colonne z, largeur z, Cohen z signé. Total 10 traits listés
dans script, aucune sélection après lecture.
Calibration A -> B 6 paires ordonnées, logistique L2 lambda=1
standardisation A seul. Point de fonctionnement : seuil score
maximisant Youden sur A SEUL, appliqué tel quel à B jamais vu.
Comparateurs gelés : traits C1-C8 dev15 (traits_positions.csv)
même logistique + Youden A ; cascade+C1-C8 combinés secondaire.
Critères avant : paire tenue AUC_B>=0,70 ET sens>=0,50 ET spec>=0,80 ;
ensemble tenu >=4/6 paires ET médiane AUC_B>=0,70.
Limites : colonnes dérivées non indépendantes, fenêtres chevauchantes,
événement par construction, climat 6 événements, aucune prédiction
clinique/financière/climatique, référence 4/T_log non démontrés.
