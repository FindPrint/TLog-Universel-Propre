# Rapport — addendum v2.10.1 publié, puis classe régime persistant

## En simple
L'addendum est publié dans le dépôt public. Ensuite, la classe régime persistant règle les fausses alertes mais rend l'outil presque muet : les blocs très longs absorbent la transition elle-même. Aucune intégration.

## Publication addendum v2.10.1
- Dépôt: https://github.com/FindPrint/TLog-Universel-Propre , dossier `addendum-v2.10.1/`, 30 fichiers, manifeste local 29/29 OK avant push.
- Push 2 lots: commits `27a4363d` puis `784e4b91` (final), lecture distante README addendum et historique confirmées.
- Release v2.10.1 zip: connecteur sans upload binaire, demande navigateur parent. Zip prêt `workspace/proactivity/2026-12-28-soir/TLog_addendum_v2.10.1_2026-12-28.zip`, SHA-256 `977c63416cfd764605d124865b73983e8ca33b21100fadc98219ed5f333fcce4`.

## Classe régime persistant — protocole gelé
`checkpoints/regime_persistant/PROTOCOLE_GELE.md` SHA `20dbefa7…` avant calcul, graines neuves 2026122901, n=80/320/1280/5120, 3420 records, 230 s. Nul blocs joints L=max(25,n//4), B=49, alerte p<=0,05 séparée du rang z=(obs-médiane)/IQR. Abstention non déclaré.

## Chiffres
- Fausses longues Np: A 0,5%, F 1,9%, C 2,4% contre Nold courte 54,3/66,7/69,0%. Porte fausses tenue, aucun témoin long >5,7%.
- Fausses courtes Np: 2,8/4,2/3,1% tenues.
- Puissance longue Np: 2,4/1,9/2,4%, porte >=50% échouée massivement. Level shift persistant 0% partout.
- AUC rang z: court 0,41/0,39/0,41, long 0,38/0,39/0,38, sous 0,5: le rang classe les transitions sous les témoins.
- Localisation médiane long 0,185 A/C, 0,220 F, pas d'amélioration utile.
- Abstention 100%.

## Lecture
Blocs n/4 préservent les régimes si bien que les nuls contiennent des segments post-transition et reproduisent la cassure: fausses alertes réglées en achetant le silence. Même mécanisme que vol_break absorbé au lot précédent, amplifié. Suite candidate seulement nouveau protocole: nul paramétrique régime estimé sur pré-période déclarée, ou longueur de bloc calibrée sur séjour déclaré avec porte puissance d'abord. Référence 4, T_log loi, régime, prédiction toujours non démontrés. Monolithe 2.10.0 intact `9e542869…`, aucune intégration.
