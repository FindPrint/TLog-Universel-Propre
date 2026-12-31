# Amendement transport/sélection — avant tout comptage lu
Date: 2026-12-30 (America/Toronto), après gel abdeceb9…, avant
lecture de tout comptage 2019/2020, signe, sélection ou éligibilité.

Premier lancement: présence 2018 lue (645 ZIP distincts tronqués,
96 Manhattan, 196 extérieur par préfixe), puis la première requête
d'agrégation a retourné une erreur Socrata et le runner s'est
arrêté sans aucun comptage lu (EXIT:1).

Corrections, sans changement de règle ni de porte:
- ZIP valide = exactement 5 chiffres. La liste de présence
  contenait des valeurs tronquées/invalides (« 100 ») qui ne sont
  pas des ZIP; le protocole visait des codes postaux. Sélection
  refaite sur présence 2018, ZIP 5 chiffres seulement, mêmes
  préfixes, même tri, même partage.
- Diagnostic transport: relire le message d'erreur Socrata seul
  (aucun comptage affiché ni utilisé) pour corriger la syntaxe
  SoQL d'agrégation si nécessaire; amendement de syntaxe consigné
  ici avant relance si la requête change.
- Syntaxe corrigée: fonction Socrata `date_extract_hh` au lieu de
  `date_extract_h` (erreur query.soql.no-such-function relue, aucun
  comptage lu). Même agrégation zip/jour/heure.
