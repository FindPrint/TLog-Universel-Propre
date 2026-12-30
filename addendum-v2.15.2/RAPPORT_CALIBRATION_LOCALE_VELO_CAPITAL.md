# Calibration locale, terrain plafond bas — vélo Capital Bikeshare 2019→2020

**Verdict d'abord.** Porte complète **non tenue**: 19 sélections
contre ≥ 20 exigées. Reproduction tenue (0,848120 ≥ 0,60), gain de
conditionnement tenu (+0,034497 ≥ +0,03), 40 stations réservées
évaluables, 2 660 cellules-paires. Aucune intégration, monolithe
2.15.0 et théorie C1–C8 inchangés, rien publié dans ce choix.
Référence 4, T_log loi, régime et prédiction non démontrés.

En simple: sur des stations de vélo neuves, les paires calibrées en
2019→2020 se reproduisent bien et le conditionnement ajoute un gain
au-dessus de la porte, mais il manque une sélection pour la porte
complète gelée. La porte ne se déplace pas après lecture: verdict
non tenu, à une sélection près.

## Terrain et raison plafond bas

Capital Bikeshare (Washington DC), départs horaires par station,
ln(1+compte), niveau 0 année 2019 → niveau 1 année 2020. Raison a
priori déclarée au protocole gelé `f7ecdc18…` avant valeurs:
effondrement navetteur et maintien loisir en 2020, signes attendus
hétérogènes selon le type de station, plafond hors strate bas
attendu. **Lecture du plafond: hors strate observé 0,813624, pas
bas** — du même ordre que WISDM (0,818), loin de crypto (0,898)
mais pas le plafond bas espéré. La raison a priori est donc
partiellement réfutée sur ce terrain: les paires sélectionnées
s'opposent déjà largement partout, et malgré cela le gain passe la
porte (+0,034497), contrairement à WISDM (+0,019) et crypto
(+0,004107). Toutes les sélections sont en périodicité basse
(perbas): la strate périodicité haute n'a produit aucune sélection,
la périodicité niveau 0 des départs horaires ne sépare pas les
types de stations comme espéré; le gain vient des strates de bruit
ajouté (bruit0_perbas 0,855576, bruitpos_perbas 0,846190).

## Chiffres

- Sélection aveugle sur présence: 525 stations présentes en
  janvier 2019, 610 en décembre 2020, intersection 513, 80
  premières par identifiant croissant (31000 à 31080, un absent),
  calibration 40 / réservés neufs 40.
- Éligibilité tenue: **40/40 et 40/40**, porte ≥ 34/40.
- Batteries: **3 840**. Sélections en calibration seulement: **19**
  paires×strates (porte ≥ 20 non tenue).
- Réservés neufs: **2 256/2 660 = 0,848120** opposées, hors strate
  **0,813624** (5 006 cellules-paires), gain **+0,034497**.
- Par strate: bruit0_perbas 468/547 = 0,855576;
  bruitpos_perbas 1 788/2 113 = 0,846190; aucune sélection perhaut.
- Exemples de paires reproduites: DFA_Dim ↔ Hurst 222/222,
  SpectralBeta ↔ SpectralDimensionBruteInfo 200/200,
  Sevcik ↔ FisherInfo 164/176, en bruitpos_perbas.
- Incidents consignés: redémarrage machine pendant les batteries
  (aucun signe lu, relance identique), échec de téléchargement
  IncompleteRead puis transport curl avec tailles conformes aux
  HEAD du gel (amendement acquisition avant tout signe). Lignes
  rejetées dans les fichiers au nouveau format dès juin 2020
  (trajets sans station de départ attribuable, jusqu'à ~8 % en
  août–décembre 2020): comptées dans run.log, non attribuées,
  limite nommée.
- Formats: ancien jusqu'en mars 2020, nouveau dès avril 2020,
  comme déclaré au protocole.

## Limites

Domaine nommé seulement (vélo Washington, départs horaires,
2019→2020), unités corrélées (même ville, même pandémie, réseau
commun), tri par identifiant avec regroupement géographique
possible, trajets sans station non attribués en 2020, heure murale
locale avec heure répétée fusionnée. Aucun transfert sans
recalibration, aucun motif universel, aucune conclusion régime,
prédiction, causalité ou mobilité. Le gain tenu à une sélection
près de la porte complète ne justifie aucune intégration; il
s'ajoute au bilan comme gain tenu sur ce terrain, porte complète
non tenue.

## Provenance

Capital Bikeshare, données publiques de trajets,
https://s3.amazonaws.com/capitalbikeshare-data/ , 24 fichiers
mensuels 201901–202012, 147 022 378 octets au total, SHA-256 et
tailles par fichier dans `velo_meta.json`, attribution Capital
Bikeshare, brut non redistribué et supprimé localement après
agrégation. Protocole gelé, amendement, incident, runner, records,
cellules, résultats et séries dérivées dans
`checkpoints/calibration_locale_velo_capital/`. Bilan associé:
RAPPORT_BILAN_CALIBRATION_LOCALE.md. Addendum préparé, publication
sur mot de Zackary seulement.
