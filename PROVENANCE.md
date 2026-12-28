# Provenance — toujours nommée

## Instrument
- Monolithe propre `code/TLog_Universel_Propre.py`, version
  `2.10.0-universel-propre-multi-references`, 15 743 lignes, SHA-256
  `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`,
  construit dans l'atelier privé des 27–28 décembre 2026 à partir de la
  lignée V3.2.4 (SHA `f89401dc…`, dépôt FindPrint/TLog-Research-Archive,
  commit observé `efae97b02e8db79891c33d49a8e00188cff0c6e1` le 27 déc. 2026)
  et du pipeline v6.2 de Zackary. Archive privée section 37 intacte
  (`a17b6068…`, 27 445 lignes), non incluse ici.
- Théorie C1–C8 : texte de Zackary, `code/TLog_theorie_C1_C8.txt`,
  embarquée verbatim dans le monolithe (`--theory`).
- `code/modules_propre/` régénère le monolithe octet par octet
  (`build_propre.py --check`, vérifié rc 0 le 28 déc. 2026).

## Nature des lignes
- **Simulé** : systèmes générés par équations connues (Ising, TFIM,
  Kuramoto, branchement, logistique, modèles RG quartique/sextique/leurre).
  La vérité est inscrite dans le générateur ; un succès y prouve la
  procédure, pas une loi du monde.
- **Réel public** : NOAA Mauna Loa CO2 (citation), WDC-SILSO taches
  solaires (**CC BY-NC**, attribution, non relicenciable MIT), FRED DGS10
  (attribution), ERA5 via Open-Meteo (CC BY 4.0, réanalyse, pas mesure
  directe), USGS hydrologie, GFZ ap (CC BY 4.0). Données brutes non
  republiées ici ; sources nommées dans les rapports de campagne.
- **PDAC** : analyses descriptives seulement, aucune conclusion clinique.
  Données par échantillon et sorties par cohorte **exclues** de ce dépôt
  préparé sans relecture licence/consentement.
- **Survie / hybride** : bancs simulés étiquetés, non certifiés, jamais
  diagnostic.

## Production des valeurs
Chaque campagne : protocole gelé avant résultats (haché quand indiqué),
graines neuves pour les confirmatoires, aucun seuil déplacé après lecture,
écarts et incidents nommés dans les rapports. Un SHA-256 prouve
l'intégrité des octets, pas l'exactitude scientifique.

## Ce qui manque
- Gros checkpoints bruts (runs, .npz, journaux) : hors arbre, Release zip
  seulement si Zackary le décide, exclusions nommées.
- Données réelles brutes : à retélécharger aux sources nommées.
- Aucune validation clinique, aucune certification, aucun régime ni
  prédiction démontrés. Référence 4 universelle : falsifiée en l'état.
