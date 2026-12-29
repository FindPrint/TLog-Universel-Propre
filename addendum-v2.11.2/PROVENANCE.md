# Provenance — addendum v2.11.2 (29 décembre 2026)

- **Observabilité** : séries synthétiques simulées, vérité par construction,
  générateurs et graines dans `checkpoints/observabilite_abstention/`
  (protocole gelé SHA-256 `834ca0a9...`, 480 records). Aucune donnée réelle.
- **Bonn** : Andrzejak et al. (2001), *Phys. Rev. E* 64, 061907, Université
  de Bonn, miroir UPF téléchargé le 12 déc. 2026 ; EEG monocanal
  instrumental 173,61 Hz. Protocole gelé `d7cd5acf...`, estimateurs terminés
  le 22 déc. 2026 (42 000 lignes, audit 500/500), analyse du 29 déc. selon
  le gel. Données brutes et checkpoints estimateurs non republiés dans cet
  addendum ; hachages dans le rapport et `resultats.json`. Identité patient
  absente : fuite par patient non mesurable, nommée. Usage
  recherche/éducation seulement.
- **Bell burst** : séries synthétiques, protocole gelé SHA-256
  `c4792563...`, seuils recalibrés sur témoins de calibration, graines
  neuves, 576 records.
- **Confrontation généralisation** : 4 paires synthétiques nouvelles,
  protocole gelé SHA-256 `497ec7c6...` + 2 errata gelés avant résultats,
  80 640 lignes estimateurs, split par trajectoire, graines neuves.
- **Ce qui manque, nommé** : données brutes Bonn et checkpoints estimateurs
  Bonn (hachages fournis) ; CWRU préparé mais non téléchargé, non utilisé ;
  double exécution GPT en pause depuis le 14 déc. 2026.
- Monolithe 2.11.0 intact : SHA-256
  `364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138`.
