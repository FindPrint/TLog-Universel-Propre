# Rapport — éligibilité, calibration locale des mixes, abstention

**Verdict: porte d'éligibilité tenue 12/12 et 12/12; calibration
locale des mixes tenue fort sur sujets neufs (0,829); mixes figés
du synthétique non tenus sur ce terrain (0,539); couverture/
exactitude élevées mais gain insuffisant (+0,024 contre +0,10).
Intégration exigeait toutes les portes: aucune intégration,
monolithe 2.14.0 et théorie C1-C8 inchangés, privé, rien publié.**

En simple: cette fois le terrain réel avait assez de sujets, donc
le test est propre. Les paires choisies dans le synthétique ne se
reproduisent pas ici. Mais les paires choisies sur 12 sujets du
même domaine se reproduisent très bien sur 12 autres sujets jamais
vus: la calibration locale, domaine nommé, fonctionne; le motif
universel figé, non. Prédire le signe par les conditions est exact
(0,813) mais à peine mieux que deviner le signe majoritaire
(0,789): les conditions n'apportent presque rien au-delà du signe
habituel de chaque estimateur dans ce domaine.

Protocole gelé avant téléchargement/calcul `5bcb1467...`;
amendement acquisition `4853911e...` avant toute batterie
(données dans l'archive du dépôt, incident nommé, portes
inchangées). Terrain neuf MotionSense (Malekzadeh et al., iPhone
poche avant, 50 Hz, 24 sujets, dépôt GitHub mmalekzadeh/
motion-sense, MIT), assis -> jogging, calibration sujets 1-12,
réservés neufs 13-24, 1 152 batteries, aucune moyenne.

## 1 — Porte d'éligibilité, avant tout mix: tenue
Éligibilité jugée sur longueurs/finitude seulement, avant toute
batterie: 12/12 sujets calibration et 12/12 sujets réservés
éligibles (porte >= 10/12 des deux côtés). Contrairement à PAMAP2
(1 sujet éligible sur 9), ce terrain peut confirmer ou réfuter.
Mixes figés du synthétique (120 paires x strates) sur réservés:
1 130/2 095 = 0,539, porte 0,60 non tenue; hors strate 0,548,
gain -0,009. Par sujet 0,453 à 0,644, 12 sujets évaluables.
Le motif conditionné synthétique ne voyage pas vers ce domaine.

## 2 — Calibration locale des mixes, domaine nommé: tenue
Sélection sur sujets calibration seulement (>= 20 cellules,
>= 75 % opposées): 111 paires x strates sélectionnées, toutes en
périodicité basse (bruit nul: 0,854 sur réservés; bruit positif:
0,801). Test unique sujets réservés neufs: 3 831/4 620 = 0,829,
porte 0,60 tenue; hors strate 0,773, gain +0,056, porte +0,03
tenue; 12 sujets évaluables, par sujet 0,616 à 0,926.
Lecture bornée: dans un domaine nommé, calibrer les mixes sur des
sujets du domaine puis tester sur sujets neufs du même domaine
fonctionne ici. Cela ne démontre ni motif universel, ni transfert
à un autre domaine, appareil ou position.

## 3 — Couverture, exactitude, abstention: gain non tenu
Modèle conditions multivarié local, LOSO sujet en calibration,
seuil primaire 0,65: couverture 2 487/2 755 = 0,903 (porte 0,50),
exactitude 0,813 (porte 0,65), baseline majoritaire 0,789,
gain +0,024 (porte +0,10 non tenue). Abstentions 5/28 estimateurs
(Katz, CorrelationD2, LocalPCA, SpectralDimension, MaxLyapunov).
Balayage gelé descriptif: seuil 0,50 couverture 0,981 exactitude
0,801 gain +0,021; 0,70 couverture 0,865 exactitude 0,814 gain
+0,023; 0,80 couverture 0,551 exactitude 0,866 gain -0,010.
S'abstenir plus rend plus exact mais pas plus informatif que le
signe majoritaire: la baseline locale est déjà forte.

## Intégration et limites
Aucune intégration (portes 1 et 3 non tenues), aucune route
ajoutée. Suite honnête si Zackary veut continuer: route
descriptive de calibration locale des mixes seulement, sous
nouveau protocole gelé, domaine nommé obligatoire, sujets de
calibration disjoints des sujets jugés, refus sans calibration
locale — à confirmer sur un second domaine neuf avant intégration.
Limites: activités scriptées, un appareil/position, bruit ajouté
expérimental, cellules corrélées par sujet, 2 réplicats.
Référence 4, T_log loi, régime, prédiction, causalité, clinique:
non démontrés, inchangés.

Provenance: checkpoints/eligibilite_calibration_locale_abstention/
PROVENANCE.md; records.csv 1 152, cellules.csv, resultats.json,
manifeste vérifié.
