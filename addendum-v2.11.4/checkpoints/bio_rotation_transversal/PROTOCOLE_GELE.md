# Protocole gelé — biologique rotation transversale axe/contrôle/cible/flux
Date gel : 2026-12-29, écrit et haché AVANT tout run --rotation et avant tout résultat nouveau de cette tâche. Les seuls chiffres connus au gel sont ceux du rapport antérieur nommé ci-dessous.

## Question
Au lieu de tester un axe transversal unique (entropie spectrale, falsifiée : AUC réservée 0,376), la rotation complète axe/contrôle/cible/flux du monolithe, appliquée aux snapshots calibration sans label ni temps, désigne-t-elle un axe primaire qui, évalué sur sujets réservés disjoints, surpasse la lecture longitudinale antérieure (AUC 0,886) et la baseline RMS seule (0,864) ?

## Provenance
- Source primaire : CHB-MIT Scalp EEG Database v1.0.0, Guttag 2010, Children's Hospital Boston / MIT, PhysioNet DOI 10.13026/C2K01R, licence ODC-By-1.0. EEG instrumental 256 Hz, événements onset/offset annotés, dates surrogate, relations temporelles conservées.
- Données réutilisées telles quelles, aucune nouvelle extraction : `checkpoints/bio_longitudinal_transversal/fenetres_longitudinal.csv` (rapport `RAPPORT_BIO_LONGITUDINAL_TRANSVERSAL.md`, protocole antérieur gelé SHA 2edb088b…). Fenêtres 10 s, traits = médiane des canaux EEG par fenêtre, mesure instrumentale dérivée, pas un mot humain.
- Calibration : chb01, chb02, chb03, chb05 — 222 fenêtres primaires (30 event + 192 far_pre [-600,-120) s).
- Réservés sujet-disjoints : chb08, chb09, chb11, chb13, chb14, chb18, chb19, chb22 — 440 fenêtres primaires (56 event + 384 far_pre). Même centre : pas une cohorte institution externe, limite majeure nommée.
- Phases peri_pre et post exclues de cette tâche, comme du primaire antérieur.
- Monolithe : `monolith/TLog_Universel_Propre.py`, SHA-256 au gel 364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138, 16 006 lignes, route `--rotation` (rotations brutes toutes colonnes contrôle à tour de rôle + familles un vote + cascades mono). Non modifié par cette tâche ; intégration seulement proposée si porte tenue, décision au parent/Zackary.

## Entrée rotation (snapshots calibration seulement)
- Fichier d'entrée : `snapshots_calibration.csv`, construit par `analyse.py` depuis la source ci-dessus : lignes calibration, phases event/far_pre seulement, ordre d'origine conservé, exactement 6 colonnes traits dans cet ordre : log_rms, log_line_length, spectral_entropy, band_ratio, hjorth_mobility, zero_cross_rate.
- AUCUN label, AUCUN temps, AUCUN sujet, AUCUN score (longitudinal/transversal) en entrée rotation. Le label calibration ne sert qu'après la rotation, pour direction/seuil de l'axe primaire (règle ci-dessous).
- Familles déclarées gelées, passées par `--families-json` : amplitude [log_rms, log_line_length], spectral [spectral_entropy, band_ratio], forme [hjorth_mobility, zero_cross_rate]. Familles un vote, jamais moyennées entre elles. Le contrôle n'est jamais analysé dans sa propre rotation (garanti par le code : flux = toutes les autres colonnes ; dans la loupe familles, la famille du contrôle est réduite à son partenaire seul, le contrôle reste hors flux analysés).
- Aucun consensus exigé entre loupes ni entre axes ; plusieurs seuils en chaîne causale possibles, tous rapportés (JSON brut intégral + CSV).

## Schéma JSON rotation et règle de sélection primaire (gelée avant run)
Lecture du code avant gel (schéma, pas valeurs) : dans un run `--rotation --control X`, `rotations_brutes.par_controle` couvre les 6 colonnes à tour de rôle, mais `rotations_familles.par_controle` couvre X plus les agrégats de familles construits hors X — un seul run ne donne donc pas un maxsep familles symétrique pour les 6 traits. Équivalent documenté retenu : 6 runs vrais `--rotation`, un par trait en contrôle d'entrée X, chacun rotant internement toutes les colonnes (brutes + familles + mono). Pour chaque trait X, son maxsep familles est `rotations_familles.par_controle[X].maxsep` de son propre run : X contrôle, flux analysés = les 5 autres traits regroupés en familles déclarées un vote.
- Axe primaire = trait X au plus grand maxsep familles en calibration, selon la règle ci-dessus. Égalité exacte : premier trait dans l'ordre gelé des 6 colonnes.
- Aucun choix sur les réservés, à aucune étape. Tous les axes sont rapportés en secondaire.
- log_rms (RMS) est un des 6 axes possibles ; si la sélection calibration le choisit, ce n'est pas une fuite des réservés : la baseline RMS réservée 0,864 vient du rapport antérieur et ne sert qu'à la porte.
- Commande par run (défauts du monolithe, gelés) : `python3 monolith/TLog_Universel_Propre.py --rotation --input snapshots_calibration.csv --control <trait> --seed 20261227 --n-null 39 --n-boot 100 --families-json '[["log_rms","log_line_length"],["spectral_entropy","band_ratio"],["hjorth_mobility","zero_cross_rate"]]' --output rotation_<trait>.json`. Pas de `--descriptive-bord` : anti-bord strict, seuil masqué si bord non évaluable, rapporté tel quel.
- JSON brut de chaque run conservé intégralement (`rotation_<trait>.json`).

## Direction et seuil primaire (calibration seulement)
- Direction : AUC calibration (event vs far_pre, label calibration) du trait primaire brut ; direction +1 si AUC ≥ 0,5, sinon −1. Score = direction × trait.
- Seuil : Youden calibration sur le score (max sensibilité + spécificité − 1), candidats = milieux des scores calibration triés uniques ; égalité : plus petit seuil. Prédiction : score ≥ seuil.
- Même construction appliquée à chaque axe secondaire pour le rapport, sans aucun rôle dans la sélection ni la porte.

## Évaluation réservés et porte
- Réservés sujets disjoints, event vs far_pre : AUC de l'axe primaire (direction gelée), sensibilité/spécificité au seuil gelé, global et par sujet (AUC par sujet si les deux classes présentes, sinon nommée non calculable). Axes secondaires : mêmes métriques, rapport seulement.
- Porte « surpasser le temps » : tenue seulement si AUC primaire réservée > 0,886 ET > 0,864 (donc > 0,886, comparaison stricte, valeurs du rapport antérieur). Sinon non tenue, quel que soit le reste (p, maxsep, seuils).
- Aucune conclusion clinique, diagnostic ou prédiction de crise. Discrimination descriptive event vs far_pre seulement. Référence 4, T_log loi, régime, prédiction : non démontrés, inchangés par cette tâche sauf mention explicite contraire fondée sur la porte.

## Livrables gelés
Dans `checkpoints/bio_rotation_transversal/` : PROTOCOLE_GELE.md (ce fichier), snapshots_calibration.csv, rotation_<trait>.json ×6 (brut), rotation_par_controle.csv (loupe, run, contrôle, cibles/familles, maxsep, p permutation, q BH, seuil, seuil_pct/zone, anti-bord, verdict), cascades_mono.csv (tous seuils de chaîne mono par run/flux/zone), evaluation_reserves.csv (axe primaire + secondaires, global et par sujet), analyse.py rejouable, resultats.json, MANIFEST_SHA256.txt vérifié par `sha256sum -c`.
Rapport séparé : `RAPPORT_BIO_ROTATION_TRANSVERSAL.md` à la racine du projet, langage simple d'abord puis détail complet, provenance nommée.
Monolithe intact vérifié par SHA-256 avant/après. Rien publié, privé.
