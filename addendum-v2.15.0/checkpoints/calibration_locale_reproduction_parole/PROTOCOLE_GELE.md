# Protocole gelé — bras 2b, reproduction locale sans porte de gain (parole)
Date: 2026-12-30 (America/Toronto), après bras 1 électricité tenu et
bras 2 Beijing air non évaluable sous ses conditions gelées
(éligibilité 0/6 et 0/6, NA dispersés; aucune condition déplacée sur
ce terrain, verdict conservé). Même claim que le bras 2, terrain neuf
distinct choisi sur métadonnées avant téléchargement: reproduction
locale calibrée sur unités neuves du même domaine nommé, gain du
conditionnement descriptif non exigé, aucune prétention d'apport si
gain faible. Instrument monolithe 2.14.0, théorie C1-C8, batterie
29 champs, SpectralRegime exclu des signes, aucune moyenne.

## Terrain et partage
Speech Commands v0.02 (Warden, Google, 2018), licence CC BY 4.0,
105829 clips WAV 1 seconde 16 kHz mono, mots de commande, locuteurs
multiples identifiés par préfixe de fichier avant _nohash_.
Source officielle: https://storage.googleapis.com/download.tensorflow.org/data/speech_commands_v0.02.tar.gz
Citation arXiv:1804.03209. Téléchargement après ce gel seulement;
SHA-256 et taille consignés; brut non redistribué, archive locale
supprimée après extraction des dérivés et hash, attribution
Warden/Google/CC BY 4.0. Nature distincte: parole audio, ni geste
téléphone, ni charge électrique, ni PM2.5. Terrain jamais calculé
pour les mixes dans cette lignée.
Observable: forme d'onde audio échantillons int16 convertis float.
Axe déclaré: mot no (bas) -> mot yes (haut), étiquettes déclarées,
direction arbitraire nommée. Essai = un clip. Locuteurs éligibles
au partage: au moins 2 clips no et 2 clips yes dans l'archive,
triés par identifiant locuteur; 40 premiers calibration, 40
suivants réservés neufs. Aucun réservé ne sélectionne paires,
strates ou seuils. Clips par locuteur/mot triés par nom, 4 premiers.
Conditions identiques: pas {1,2}, n {512,1024}, bruit ajouté
relatif {0; 0,5; 1,5} = 12 cellules, 2 niveaux, 2 fenêtres par
niveau/cellule; 250 premiers échantillons de chaque clip rejetés,
départs 0,256,512,... dans le clip, essais en ordre, fenêtre finie
et non constante exigée, aucune fenêtre traversant un clip.
Graines bruit: 2026129301 + rang_locuteur*100000 + cellule*1000 +
niveau*100 + replicat, rang = 1..80 dans l'ordre du partage.
Conditions mesurées, signes, réactivité |effet| >= 0,75, strates
bruit nul/positif x périodicité <0,10 / >=0,10: définitions
identiques aux lots précédents.

## Porte d'éligibilité, avant tout mix
Longueurs/finitude/non-constance seulement: locuteur éligible si
les 12 cellules x 2 niveaux x 2 fenêtres existent. Porte tenue si
>= 34/40 calibration ET >= 34/40 réservés. Si elle échoue: arrêt,
aucun mix, verdict non évaluable, aucune intégration pour ce bras.

## Porte de reproduction locale
Sélection calibration seulement, domaine nommé parole Speech
Commands no->yes 16 kHz: paires non ordonnées des 28 estimateurs
numériques x 4 strates, sélection si >= 60 cellules évaluables en
calibration (échelle 40 locuteurs) et >= 75 % de signes opposés en
calibration. Test unique réservés neufs. Porte tenue si >= 20
sélections, >= 28 locuteurs réservés évaluables, >= 200
cellules-paires évaluables et proportion >= 0,70, même seuil
justifié qu'au bras 2 avant ses résultats et avant ce terrain.
Gain contre hors strate descriptif côte à côte, non exigé.
Lecture bornée: tenue = reproduction locale calibrée sur locuteurs
neufs de ce domaine nommé; gain non garanti; ni motif universel,
ni transfert sans recalibration, ni régime, prédiction, causalité,
clinique, référence 4/T_log.

## Intégration et publication
Comme au protocole bras 2: route descriptive opt-in mixes-locaux
couvrant claims séparés si tenus, domaine nommé, calibration
disjointe, refus sans calibration/domaine/opt-in, verdict régime
None, prédiction NON_DEMONTREE. Beijing non évaluable nommé dans le
rapport et l'addendum, jamais effacé. Publication de l'ensemble:
addendum complet FR/EN, rapports, protocoles, provenance, runners,
résultats agrégés/checkpoints, manifeste SHA256, monolithe+théorie,
push texte écart 0, zip pour Release parent navigateur.
