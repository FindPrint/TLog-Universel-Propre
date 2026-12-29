# Apport avec confondants — autre terrain neuf (multi-capteurs, 67 sujets)

**Verdict d'abord : porte non tenue.** Sur un terrain neuf jamais
utilisé, 22 sujets réservés jamais vus en calibration, confondants
âge/sexe/taille/poids déclarés avant résultats, le gain avec
confondants vaut **+0,000503**, très loin sous la porte gelée
**> 0,03** : `PAS_DE_GAIN_HORS_ECHANTILLON`. Le gain sans confondants
vaut **−0,004984**. Aucune retouche après résultats. Privé, rien
publié, monolithe 2.14.0 et théorie C1–C8 inchangés.

## En simple

On a pris 67 personnes portant cinq capteurs de mouvement, et on a
demandé : pour distinguer la marche du vélo stationnaire chez des
personnes jamais vues pendant l'apprentissage, est-ce qu'un résumé
de la *structure* du mouvement (cadence, régularité, coordination
membre/tronc, rotation) ajoute quelque chose au-delà de la simple
amplitude du mouvement à la poitrine, une fois l'âge, le sexe, la
taille et le poids pris en compte ? Réponse mesurée : pratiquement
rien, +0,0005 d'AUC. L'amplitude seule, avec les confondants,
distingue déjà très bien les deux activités (AUC 0,920). Le résumé
de structure en un seul score n'ajoute pas assez pour passer le
seuil décidé d'avance. Point important, nommé honnêtement : les
traits pris un par un portent de l'information (modèle secondaire C,
gain +0,046786), mais ce modèle n'est jamais la porte, et le score
unique de structure de la route la dilue ici. On ne retouche pas ce
terrain après coup pour faire passer le chiffre.

## Terrain et protocole gelé

- Protocole gelé avant tout téléchargement des données (métadonnées
  publiques seulement pour choisir) :
  `checkpoints/apport_confonduants_autre_terrain/PROTOCOLE_GELE.md`,
  SHA-256
  `4a4bdbde3d7edcfe9c3756104d6e2a1a322d7904ed6aeb38b2c7dc9e0b7d537e`.
- Jeu : Rivas-Caicedo, Saldaña-Aristizabal, Niño-Tejada &
  Patarroyo-Montenegro, « A Multi-Sensor Dataset for Human Activity
  Recognition Using Inertial and Orientation Data », *Data* 2025,
  10(8), 129, DOI article 10.3390/data10080129 ; jeu Zenodo version 2,
  DOI 10.5281/zenodo.15830858, licence **CC BY 4.0**. 67 participants
  de 20 à 70 ans, cinq capteurs MetaMotionRL (poitrine, mains,
  genoux) à 50 Hz, une session supervisée par sujet, démographie par
  sujet (`participants_info.csv` : âge, sexe, taille, poids).
- Choisi parce que : groupes indépendants nombreux (67 sujets),
  confondants réels par sujet, licence claire, label descriptif non
  clinique. Alternatives écartées avant résultats, sur métadonnées
  seulement, détail au protocole : Pen-Based UCI (identifiant
  scripteur absent de la table, confondants dérivés de la même
  géométrie que les traits), Gas Sensor Drift (10 batches
  seulement, texte historique « research only » à côté du CC BY),
  PAMAP2 (9 sujets), MHEALTH (10), RealWorld HAR (15, licence non
  énoncée), ISOLET (ordre des 617 traits inconnu, aucun confondant
  par locuteur), KU-HAR (90 participants mais démographie seulement
  agrégée, sous-échantillons sans identifiant), MobiAct et UniMiB
  SHAR (licence du jeu non claire), HARTH (22 sujets, pas de
  démographie par sujet dans les fichiers). MotionSense (24 sujets,
  MIT) était le repli déclaré au protocole ; il n'a pas servi au
  verdict.
- Label : `y = 1` marche (Walking, code 3), `y = 0` vélo
  stationnaire (Riding a Bike, code 5). Deux locomations rythmiques,
  descriptif, aucune clinique.
- Fenêtres de 128 échantillons (2,56 s), non chevauchantes, garde de
  transition de 128 échantillons aux deux bouts de chaque segment
  contigu, plafond 30 fenêtres par sujet et par classe également
  espacées. 67 sujets éligibles sur 67, 0 exclusion de fenêtre pour
  valeur non finie ou RMS nul. Découpage sujets par hash gelé :
  calibration **45 sujets / 2 700 fenêtres**, réservé **22 sujets /
  1 320 fenêtres**, classes équilibrées (660/660 en réservé), aucun
  sujet dans les deux blocs.
- Baseline simple déclarée : `log10_rms_acc_chest` (amplitude RMS de
  l'accélération poitrine, log10). Traits de structure déclarés (6) :
  fréquence dominante 0,3–5 Hz, entropie spectrale, autocorrélation
  maximale retards 10–50, log10 ratio gyroscope/accélération
  poitrine, log10 ratio accélération membres/tronc, pas angulaire
  moyen du quaternion poitrine. Directions apprises en calibration :
  −, −, +, +, +, +. Confondants déclarés : `age_years`, `sex_male`,
  `height_m`, `weight_kg`.
- Mécanique de téléchargement, nommée : l'endpoint d'archive
  documenté répond 403 ; les fichiers directs du même enregistrement
  Zenodo ont été utilisés (`DatasetHAR.rar`, 375 935 534 octets,
  SHA-256
  `b2bfdf3d00108f6be07c6d592a2e0e075b21c8f70d9cfac66d4d337264844ff2` ;
  `Participants_info.csv`, SHA-256
  `a55086af082f3d1e9857456615b373c77461b94c7a0ed81eefa35c46e61a76de`),
  même DOI, aucun changement de construction. Deux mécaniques de
  lecture corrigées avant tout résultat du terrain principal : ligne
  de titre avant l'en-tête du fichier démographie, et extraction de
  l'archive RAR par libarchive. Brut non conservé dans le checkpoint
  (supprimé après dérivation) ; dérivés, hachages des 68 fichiers
  sources utilisés et retéléchargement à la source consignés.

## Chiffres

AUC réservée (22 sujets jamais vus) :

| AUC réservée | Sans confondants | Avec confondants |
|---|---|---|
| A baseline (+ confondants) | 0,915080 | 0,920023 |
| B A + résidu de structure (ajusté) | 0,910096 | 0,920526 |
| C secondaire A + traits | 0,963349 | 0,966809 |
| **Gain B − A** | **−0,004984** | **+0,000503** |

- Porte gelée gain avec > 0,03 : **non tenue** (+0,000503, soit
  environ 1/60 du seuil). En calibration, gain sans −0,000565 et
  gain avec +0,000215 : le score de structure unique n'ajoutait déjà
  presque rien chez les sujets d'apprentissage, une fois
  l'amplitude prise en compte. AUC de la structure seule en réservé :
  0,842139 ; AUC du résidu ajusté seul : 0,586497.
- Modèle C secondaire (traits un par un, jamais une porte) : gain
  avec confondants **+0,046786**, AUC 0,966809. Les traits portent
  donc de l'information au-delà de l'amplitude et des confondants,
  mais la construction de la route — moyenne des traits dirigés en
  un score, résidualisée — la dilue ici jusqu'à ~0. C'est un verdict
  sur cette construction sous ce protocole, pas une absence
  d'information dans les traits. Aucune retouche pour « réparer »
  sur ce terrain : un prochain test devrait geler une autre
  construction avant résultats, sur un autre terrain neuf.
- Bootstrap par sujet réservé, descriptif, jamais une porte
  (2 000 tirages, graine 20261229, scores fixés) : médiane
  +0,000475, IC95 **[−0,000009 ; +0,001095]**, gain positif dans
  97,1 % des tirages, supérieur à 0,03 dans **0 %**. L'intervalle
  est étroit parce que le gain est minuscule et régulier ; il ne
  dit rien sur de nouveaux sujets au-delà des 22 réservés.
- Hétérogénéité par sujet réservé (gain B_conf − A_conf par sujet,
  60 fenêtres chacun) : médiane **0,000000**, quartiles
  [0,000000 ; +0,001111], min −0,003333, max +0,005556, gain positif
  chez 7 sujets sur 22 (31,8 %), nul chez 11, négatif chez 4.
  L'AUC A_conf par sujet va de 0,210 (un sujet où l'amplitude
  distingue à l'envers) à 0,991 ; la lecture poolée masque cette
  dispersion, nommée ici.
- Écart gain runner/route : **0,0 exactement** (réplication des
  scores A_conf/B_conf à partir des coefficients de la route).
- Gardes sur le fichier d'évaluation réel : sans déclaration de
  confondants → `REFUSE_CONFDONANTS_NON_DECLARES` (code 2) ;
  déclaration aucun confondu connu (contrôle logiciel seulement,
  faux sur ce terrain) → acceptée, gains sans/avec égaux à
  −0,004984 par construction.

## Ce que ça veut dire, et ne veut pas dire

- Veut dire : sur ce terrain nommé, avec 22 sujets réservés — le
  plus grand réservé des terrains d'apport jusqu'ici — le score de
  structure unique de la route n'ajoute pas, au-delà de l'amplitude
  poitrine + âge/sexe/taille/poids, de quoi passer la porte gelée
  pour distinguer marche et vélo stationnaire. Le résultat est
  net : gain ~0, intervalle bootstrap loin de 0,03, hétérogénéité
  par sujet centrée sur 0. Il s'ajoute aux terrains précédents
  (WISDM +0,083015 sans confondants déclarés, IC incluant 0 ;
  PTB-XL âge ajusté +0,008921 ; latéralisation BNCI poolé +0,039310
  par sujet faible ; Parkinsons Telemonitoring avec âge/sexe/temps
  +0,010450) : la porte avec confondants n'est tenue nulle part
  jusqu'ici sous construction gelée.
- Ne veut pas dire : que les traits de structure ne portent rien
  (le modèle C secondaire dit le contraire ici, +0,046786, sans être
  une porte), ni que l'apport ne tiendrait sur aucun terrain, ni
  causalité, ni régime, ni prédiction, ni quoi que ce soit de
  clinique. **Référence 4, T_log loi, régime et prédiction restent
  non démontrés.**
- Bornes nommées : activités scriptées en session unique, ordre fixe
  des activités (fatigue/échauffement possibles), vitesse de tapis
  et résistance du vélo non déclarées, placement exact des capteurs
  variable, fenêtres corrélées dans un sujet (indépendance réelle =
  22 sujets réservés, pas 1 320 fenêtres), baseline déjà très forte
  (AUC 0,920 avec confondants : peu de marge au-dessus), confondance
  résiduelle toujours possible malgré les quatre confondants
  déclarés.

## Provenance et reproduction

- Checkpoint :
  `checkpoints/apport_confonduants_autre_terrain/` (protocole gelé +
  SHA, `runner.py` rejouable hors monolithe — retélécharge,
  recalcule, relance route et gardes —, `evaluation_apport.csv`
  4 020 lignes, `scores_reserve.csv`,
  `heterogeneite_groupes_reserve.csv`, sorties route et gardes,
  `resultats.json`, `dictionnaire_colonnes.csv`, `PROVENANCE.md`
  avec hachages des fichiers sources, `MANIFEST_SHA256.txt` vérifié
  `sha256sum -c` écart 0).
- Nature des lignes : fenêtres de mesures inertielles
  instrumentales, étiquette d'activité scriptée des auteurs du jeu,
  confondants démographiques déclarés. Aucune donnée embarquée dans
  le monolithe ; tests et calibrations hors fichier. Monolithe
  2.14.0 inchangé, SHA-256
  `d74a705bf20c3abb0ff2d310751edd06f815e067f55ff0db83eb4aefabee83d5`.
