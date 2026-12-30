# Addendum v2.15.0 — mixes locaux calibrés, autre nature et reproduction

[English](README_EN.md)

**Verdict d'abord.** Deux claims séparés tenus sous protocoles
gelés, route descriptive opt-in `--mixes-locaux
--enable-mixes-locaux` intégrée au monolithe **2.15.0**
(17 526 lignes, SHA-256
`4057bcb4c8b706555cfaccbb9c88ea1dd841b1af29c7d9c54714a4c26265c9be`,
selftest 27/27, `--verify` PROPRE_VERIFIE), théorie C1–C8
inchangée livrée ensemble. Aucune option w intégrée.
Référence 4, T_log loi, régime, prédiction, causalité, clinique
non démontrés.

## En simple
Apprendre les paires d'estimateurs à réactions opposées sur des
unités d'un domaine nommé, puis les tester sur des unités neuves
du même domaine, fonctionne sur la charge électrique de clients
(0,868, gain de conditionnement +0,065, porte complète tenue) et
se reproduit sur la parole no→yes (0,873, porte reproduction
0,70 tenue, gain descriptif +0,071 non exigé). L'air de Beijing
n'était pas évaluable sous les fenêtres gelées (0/6, 0/6),
verdict conservé. Pondérer par w n'ajoute pas les +0,02 exigés ;
T_log(w) n'est pas tenue ; l'invariance par subdivision de
w_i = ln(b_{i+1}/b_i) est exacte et sa décomposition signée
distingue l'ordre, mais l'ambiguïté réel du net seul est 0 dans
les deux bras, donc candidate nommée, aucune intégration w.

## Route intégrée
`--mixes-locaux --enable-mixes-locaux --input cellules.json
--calibration calibration.json --domaine "domaine nommé"
--claim reproduction|conditionnement` : domaine nommé et
calibration disjointe obligatoires, provenance déclarée, refus
sans opt-in/domaine/calibration, fuite de groupe refusée,
estimateur/strate inconnus refusés, claims séparés jamais
confondus, gain non garanti en reproduction, sortie descriptive
par paire × strate, `verdict_regime=None`,
`prediction=NON_DEMONTREE`, aucune conclusion clinique.

## Contenu
- Rapports : électricité, reproduction (Beijing + parole),
  options w.
- `checkpoints/` : protocoles gelés et amendements datés,
  runners, meta, records/cellules dérivés, résultats, logs,
  cache w, selftest/capabilities 2.15.0. Brut tiers non
  redistribué, hashé et nommé dans PROVENANCE.md.
- `monolith/` : monolithe 2.15.0 et modules source ;
  régénération `python3 monolith/modules_propre/build_propre.py`
  depuis la racine du projet d'origine, sceau vérifié par
  `--verify`.
- `theorie/TLog_theorie_C1_C8.txt` inchangée.
- `MANIFEST_SHA256.txt` : hachages de tous les fichiers de
  l'addendum sauf lui-même.

## Limites
Domaines nommés seulement, aucun transfert sans recalibration,
aucun motif universel démontré. Données tierces CC BY 4.0 avec
attribution, dérivés agrégés seulement ; MIT pour le code et les
textes originaux.
