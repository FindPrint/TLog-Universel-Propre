# Rapport — règle future de sélection, terrains neufs NDBC et 311 NYC

**Verdict d'abord.** La règle future gelée (N_min commun 60,
sélections >= 3 % des candidates éligibles et >= 10, reproduction
>= 0,60, gain >= +0,03) est **tenue sur le terrain neuf plaintes
311 NYC** : 21 sélections sur 344 candidates éligibles (6,10 %,
seuil 10,32), reproduction réservée 0,854167, hors strate
0,808045, gain +0,046122. L'ancienne règle (>= 20) aurait aussi
été tenue en descriptif (21), donc ce terrain ne départage pas les
deux portes; il montre que la porte en proportion est compatible
avec reproduction et gain sur un terrain neuf nommé, sans
rétroactivité. **Candidate seulement, aucune intégration**,
monolithe 2.15.0 et théorie C1–C8 inchangés. Référence 4, T_log
loi, régime et prédiction non démontrés.
Le premier terrain neuf de ce choix, vent NDBC, est **non
évaluable** : éligibilité 23/40 calibration et 16/40 réservés
contre >= 34/40, aucun mix calculé, règle non testée là.

En simple : compter les sélections en proportion des paires
réellement évaluables, avec le même minimum de cellules partout,
fonctionne sur ce terrain neuf sans casser la reproduction ni le
gain. Cela ne prouve pas que 3 % est le bon seuil partout, et
l'ancien compte brut passait aussi ici de justesse.

## Règle gelée, avant terrains
Protocoles gelés avant valeurs : NDBC `b7a672fe…`, 311 NYC
`abdeceb9…` (second terrain gelé après le seul verdict
d'éligibilité NDBC, aucun signe lu). Motif v2.15.4 : le compte
brut mélange queue, N_min différent (20/40/60) et candidates
éligibles (443 à 757). Règle : N_min commun 60 (passage par bruit
au seuil 0,75 à vraie proportion 0,65 : 0,245 à n=20 contre 0,066
à n=60), sélection >= 75 % opposées en calibration, porte
sélections >= 3 % des candidates éligibles et >= 10 absolues
(l'ancienne porte 20 valait 2,6 % à 4,5 % des candidates
observées), reproduction/gain inchangés. Ancienne règle
descriptive seulement, jamais substitution.

## Terrain 1 — vent NDBC 2019→2020 : non évaluable
Sélection aveugle métadonnées + présence HEAD des archives stdmet
(amendement avant valeurs : type « buoy » insensible à la casse,
DART/tsunami exclus) : 40 bouées + 40 C-MAN, calibration/réservés
20+20 par type. Éligibilité **23/40 et 16/40**, porte >= 34/40
non tenue, **0 batterie, aucun mix**. Causes : trous capteur
(fenêtres finies pas 2 / n 1024 introuvables malgré 8 600+ heures
finies sur certaines stations), stations sans WSPD (41108–41159
finite 0), séries courtes. 161 fichiers, 46 613 693 octets,
SHA-256 par fichier en métadonnées, brut supprimé après
agrégation. Lecture : les terrains capteur à trous sont
structurellement incompatibles avec la fenêtre finie stricte
actuelle; cela ne dit rien sur la règle de sélection.

## Terrain 2 — plaintes 311 NYC par ZIP 2019→2020 : règle tenue
Sélection aveugle présence 2018 (604 ZIP 5 chiffres, 94 Manhattan,
196 extérieur) : 40 Manhattan + 40 extérieur, calibration/réservés
20+20 par type. Éligibilité **39/40 et 39/40** (inéligibles :
10396 calibration, 11003 réservés), **3 744 batteries**.
- Candidates éligibles : **344** (bruit0_périodicité basse 70,
  bruit positif_périodicité basse 274, périodicité haute 0 et 0).
- Sélections calibration seulement : **21** (8 + 13), soit
  **6,10 %** des candidates, seuil 3 % = 10,32, plancher 10 tenu.
- Réservés neufs : **2 173/2 544 = 0,854167** (porte 0,60),
  hors strate 0,808045, gain **+0,046122** (porte +0,03),
  39 ZIP évaluables, 2 544 cellules-paires.
- Ancienne règle descriptive : 21 >= 20, aussi tenue; ce terrain
  ne départage pas proportion contre compte brut.
- Raison périodicité **inversée** par rapport à l'attendu :
  Manhattan médiane 0,046/0,047, fraction périodicité haute
  0,046/0,096; extérieur médiane 0,086/0,054, fraction haute
  0,412/0,211. Toutes les sélections sont en périodicité basse;
  les strates hautes n'ont aucune candidate éligible. Le gain ne
  vient donc pas de la séparation de types déclarée.
- Incidents consignés : amendement transport avant comptages
  (ZIP 5 chiffres, `date_extract_hh`), redémarrage machine
  pendant les batteries, aucun résultat lu, relance identique,
  éligibilité reproduite 39/39.
- Provenance : NYC Open Data 311 Service Requests 76ig-c548
  (2019) et erm2-nwe9 (2020), agrégation Socrata ZIP/jour/heure,
  25 réponses, 58 004 102 octets, SHA-256 par réponse en
  métadonnées, données publiques NYC, attribution requise, brut
  non redistribué.

## Ce que ça veut dire, et ne veut pas dire
La porte en proportion + N_min commun est une candidate propre :
déclarée avant, tenue sur terrain neuf, sans rétroactivité sur
vélo (19) ni aéroports (15), qui restent non tenus à leur
protocole. Elle ne démontre ni que 3 % est optimal, ni un motif
universel, ni un transfert sans recalibration. Prochaine étape
honnête si Zackary le choisit : adopter la règle comme convention
de protocole future (pas dans le monolithe sans justification de
version) et la retester sur un autre terrain neuf, ou la laisser
candidate. Aucune intégration ici.
