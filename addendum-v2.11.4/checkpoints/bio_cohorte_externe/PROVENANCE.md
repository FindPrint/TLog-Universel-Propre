# Provenance — cohorte externe Siena

## Source externe
- Jeu : Siena Scalp EEG Database v1.0.0, Paolo Detti (2020), PhysioNet.
  DOI 10.13026/5d4a-j060. Page : https://physionet.org/content/siena-scalp-eeg/1.0.0/
  Fichiers : https://physionet.org/files/siena-scalp-eeg/1.0.0/
- Institution : Unit of Neurology and Neurophysiology, University of Siena,
  Italie (projet régional PANACEE) — autre centre que Children's Hospital
  Boston / MIT (CHB-MIT). Article : Detti, Vatti & Zabalo Manrique de Lara
  (2020), Processes 8(7):846, doi:10.3390/pr8070846.
- Licence : Creative Commons Attribution 4.0 International (CC BY 4.0),
  LICENSE.txt téléchargé et conservé dans data_raw/, hash conforme au
  SHA256SUMS.txt officiel. Accès libre, aucun compte, aucun credential.
- Nature des lignes : EEG vidéo instrumental réel, 512 Hz, système 10-20,
  amplificateurs EB Neuro et Natus Quantum LTM, 14 patients adultes
  (9 hommes 25-71 ans, 5 femmes 20-58 ans selon la page PhysioNet),
  47 crises annotées par clinicien expert, ~128 h. Dates EDF dé-identifiées,
  heures conservées (vérifiées : heure de début EDF = registration start de
  la liste pour les 14 fichiers sélectionnés). Aucune valeur simulée.
- Métadonnées téléchargées le 2026-12-29 et conservées dans data_raw/ :
  RECORDS, SHA256SUMS.txt, subject_info.csv, LICENSE.txt et les 14
  Seizures-list-PNxx.txt. Tous les hash correspondent au SHA256SUMS.txt
  officiel (vérifié par script, 17/17 fichiers ayant une entrée officielle ;
  SHA256SUMS.txt lui-même n'a pas d'entrée).
- Signaux : seuls les segments nécessaires ont été téléchargés, par plages
  d'octets HTTP Range : en-tête EDF (0-32767) puis segment
  [onset-600, fin dernière fenêtre event) du premier événement éligible de
  chaque sujet, en sous-plages de 4 Mio (PhysioNet tronque les grosses
  réponses vers 18,6 Mo, constaté deux fois avant découpage). URL, plages,
  tailles, codes HTTP, tentatives et SHA-256 de chaque plage et de chaque
  segment assemblé : telechargements.csv (134 lignes). Les segments bruts
  .partial ont été supprimés après extraction des traits, comme déclaré au
  protocole ; ils sont retéléchargeables à l'identique depuis
  telechargements.csv et vérifiables par hash. Aucun fichier EDF complet
  n'a été téléchargé ni conservé.

## Calibration (figée avant l'externe)
- CHB-MIT Scalp EEG Database v1.0.0, Guttag 2010, Children's Hospital
  Boston/MIT, PhysioNet DOI 10.13026/C2K01R, licence ODC-By-1.0.
- Fenêtres calibration existantes (chb01, chb02, chb03, chb05 ; 222 fenêtres
  primaires) du CSV ../bio_longitudinal_transversal/fenetres_longitudinal.csv,
  SHA-256 ddba8eb8f1dfd2b08473a9ddcd711371b63675354ad88f3b05edb1893aa9c0d4.
- Coefficients, standardisation et seuil Youden réappris sur cette seule
  calibration et écrits dans PROTOCOLE_GELE.md, gelé et hashé
  (SHA-256 2fda5bf7b1522a340cca78e730d69a02a8c220e2bf1f0219fde9fc0b1b15ca09)
  avant tout téléchargement externe. Reproduction du score CHB-MIT publié :
  écart max 4,4e-16. Aucun réglage sur les données externes.

## Précisions techniques post-gel, avant scores (aucun changement de porte)
- Canaux : la page PhysioNet impose de ne garder que les canaux listés dans
  Seizures-list-PNxx.txt et d'ignorer les autres. Les numéros officiels ne
  correspondent pas toujours aux positions EDF (vérifié sur en-têtes avant
  scores) ; sélection donc par étiquette : canal EDF « EEG X » gardé si X est
  dans la liste officielle EEG du sujet. Étiquette officielle « 1 » lue O1
  (position 5, entre P3 et F7, EDF « EEG O1 »). Résultat : 29 canaux par
  sujet, 19 pour PN10 (liste officielle réduite). P9/P10 présents dans
  certains EDF mais absents des listes officielles : exclus.
- Noms de fichiers : typos de la source corrigées techniquement vers RECORDS
  (PNO6-1.edf -> PN06-1.edf ; PN01.edf et PN11-.edf absents de RECORDS,
  seul fichier du sujet utilisé : PN01-1.edf, PN11-1.edf). Détail par
  événement dans evenements_externes.csv (note_fichier).
- Anomalies source nommées : PN00 crise 3, fin annotée après la fin
  d'enregistrement (durée déduite 3660 s), non éligible, non sélectionnée.
  PN05 : la liste commence à « Seizure n 2 » ; rang_liste est le rang dans
  la liste, pas le numéro imprimé.
- Décimation 512 -> 256 Hz par échantillons pairs, sans filtre, comme gelé.

## Ce qui manque
- Pas de vérification des segments contre le hash du fichier EDF complet
  (téléchargement partiel seulement ; plages et hash de segments conservés).
- Un seul événement par sujet, fenêtres corrélées intra-sujet : pas de
  preuve au niveau patient. Population adulte Siena vs enfants CHB-MIT,
  montage et matériel différents : le transport testé inclut ces écarts.
- Aucune conclusion clinique, diagnostic ou prédiction de crise.
