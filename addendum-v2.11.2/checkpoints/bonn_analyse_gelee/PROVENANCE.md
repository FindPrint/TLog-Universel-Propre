# PROVENANCE — Préparation V8.40 données réelles (Bonn), 12–13 déc. 2026

Fichier de référence de provenance du dossier de préparation, selon la règle permanente du 27 oct. 2026 (provenance toujours nommée). Au gel et à la publication, ce fichier est repris dans le dépôt public.

## Panneau principal — EEG de Bonn

- **Source complète** : Andrzejak, R. G., Lehnertz, K., Rieke, C., Mormann, F., David, P., Elger, C. E. (2001), « Indications of nonlinear deterministic and finite dimensional structures in time series of brain electrical activity: Dependence on recording region and brain state », *Physical Review E* 64, 061907. Données : Université de Bonn, Département d'épileptologie. Page de téléchargement lue le 12 déc. 2026 : UPF Nonlinear Time Series Analysis (miroir), https://www.upf.edu/web/ntsa/downloads/-/asset_publisher/xvT6E4pczrBw/content/2001-indications-of-nonlinear-deterministic-and-finite-dimensional-structures-in-time-series-of-brain-electrical-activity-dependence-on-recording-regi . Usage libre recherche/éducation seulement (mention de la page).
- **Nature des lignes** : mesures instrumentales EEG monocanal, échantillonnées à 173,61 Hz, segments de 23,6 s. Ce ne sont ni des mots humains, ni des échantillons hypothétiques, ni des spécimens décrits : chaque valeur est une mesure d'amplificateur EEG (unités du fichier source). 5 ensembles de 100 segments : A (Z.zip, scalp, volontaires sains, yeux ouverts), B (O.zip, scalp, yeux fermés), C (N.zip, intracrânien, hémisphère opposé au foyer épileptogène, entre les crises), D (F.zip, intracrânien, zone épileptogène, entre les crises), E (S.zip, intracrânien, pendant les crises).
- **Téléchargement** : 12 déc. 2026, 13 h 50–13 h 52 UTC, par navigateur sans connexion, depuis la page ci-dessus. Fichiers conservés tels quels dans `data-bonn/` : `Z.zip`, `O.zip`, `N.zip`, `F.zip`, `S.zip`.
- **Hachages SHA-256 des zip** (mesurés le 12 déc., revérifiés le 13 déc. 2026, identiques) :
  - `Z.zip` : `584c7d81a783ef337619574da29fd13f1eecf4ccfdbf18899c8fcde58cd7a0b2`
  - `O.zip` : `ac9b3ea66b0d1343c28c6979aed23c17e42e52eb55a967d93b6208a43cfb4428`
  - `N.zip` : `46ed8a2ccb089f5c6a58d2fa8976b3407c877bc95241f4a4909067e50d91b08b`
  - `F.zip` : `081b499ffeeefc660443a4615572543f635f7f8e96a6a754e31cc448f3a3a8ed`
  - `S.zip` : `6d3880381b687529e2c0651e07368bb32fc1efc84cf69f52c0d6ffd85f86f92b`
- **Comment chaque valeur d'audit a été produite** : `audit_bonn.py` (lecture des zip, aucun estimateur) → `audit_bonn.json`. Résultats : 500 fichiers TXT (100 par ensemble), **4 097 échantillons par fichier** (la page annonce 4 096 ; écart résolu par mesure, 500/500), 500 trajectoires distinctes sur 500 en contenu de fichier, en valeurs parsées et en fenêtre 1–2 048 ; 0 doublon, 0 valeur non finie, 0 segment constant. Écart-type moyen des segments : A 40,73 ; B 61,10 ; C 50,83 ; D 65,62 ; E 306,57 (mesures instrumentales, calculées par le script). Ré-exécution le 13 déc. 2026 : sortie bit à bit identique (SHA-256 de `audit_bonn.json` : `024cc4b5a73a5f2939b49bf84086eee1170acd6f95c6e35c5486d85c457207bc`).
- **Ce qui manque, nommé** : l'identité du patient et du contact par segment n'est pas disponible (segments randomisés selon la page de téléchargement) — une fuite par patient entre entraînement et test ne peut pas être mesurée ; tout verdict intra-famille portera cette réserve. Les séries téléchargeables ne sont pas filtrées ; le passe-bas 40 Hz de l'article est une étape d'analyse des auteurs, traitée dans l'addendum de gel du 13 déc. 2026.

## Panneau secondaire préparé (non téléchargé) — CWRU

- **Source** : CWRU Bearing Data Center, Case Western Reserve University, https://engineering.case.edu/bearingdatacenter/download-data-file (page lue le 12 déc. 2026 pour le brouillon ; aucun fichier téléchargé à ce jour).
- **Nature des lignes** : mesures instrumentales vibratoires (accéléromètres) sur moteur 2 hp ; défauts **semés** par électroérosion (0,007–0,028 pouce), pas de l'usure naturelle — à nommer dans tout verdict.
- **Confondant nommé d'avance** : référence normale échantillonnée à 48 kHz contre 12 kHz pour certains défauts ; règle du brouillon : rééchantillonner à 12 kHz avec filtre anti-repliement avant fenêtrage.
- **Ce qui manque** : téléchargement, hachages et audit d'unicité par enregistrement — à faire au gel si le panneau est inclus.

## Loupe écartée en primaire — UCR

Archive UCR (Dau et al., 2019), 128 jeux ; écartée en primaire pour indépendance faible et longueur incompatible avec N=2 048 (voir brouillon). Aucun téléchargement.

## Cadre hérité

Protocole gelé V8.40-B du 9 déc. 2026 (`PROTOCOLE_GELE_V840B.md`, monolithe V8.39.2, SHA-256 `c8fc8be7…f4b` complet dans le dépôt tlog) : 7 estimateurs, 11 perturbations, 4 représentations, 4 architectures, seuil d'apport 0,02 nat, bootstrap apparié 2 000 tirages, Holm sur 16 comparaisons primaires, refus `d_null`/`d_ref`/résultante/`T_log`. Brouillon données réelles : `PROTOCOLE_BROUILLON_DONNEES_REELLES.md` (12 déc. 2026, SHA-256 `661e9aca80f4e3742d89f6f6e1d6905730c558ab5dabedfb7d898766119a9427`). Addendum de gel : `ADDENDUM_GEL_BONN_2026-12-13.md` (13 déc. 2026).

## État au 13 déc. 2026

Préparation terminée, audit Bonn passé et reproduit bit à bit, **aucun estimateur lancé, aucun protocole gelé**. En attente : le mot de Zackary sur le panneau (Bonn seul recommandé) et l'option filtre A/B de l'addendum. Publication prévue selon le décret du 8 déc. 2026 (dépôt FindPrint/universal-log-tlog, Release dédiée, manifeste SHA-256, zip complet, FR/EN).
