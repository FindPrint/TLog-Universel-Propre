# Rapport hybride — monolithe unique, couche dormante
27 décembre 2026, privé, rien publié, aucune conclusion clinique.

## Verdict
Couche hybride intégrée en section 31, dormante par défaut, cœur
C1-C8 agnostique inchangé. NON CERTIFIÉ, supervision humaine
obligatoire, sortie jamais diagnostic.

## Intégrité
- Original V3.2.4 intact : f89401dc3e894aa3c42a909b67e0fb75baa36d65d9d2024ffe09a8ec3fa70464
- Copie avant : 23 840 lignes, 3fa71ab8...
- Copie après : 24 373 lignes, b9ac2546cf3e8fe010f58ce548a7addb4353394f6742cb3e7b94ccdf461174c8
- Équivalence : autotests qualification et v6.2 identiques avant/après ;
  capabilities ne diffère que par --private-hybride et son autotest.

## Ce qui est intégré
- Couche 1 audit : pn_qualification, dual zscore, constantes/dupliquées,
  bootstrap métriques + axe v6.2, walk-forward v6.2 descriptif.
- Couche 2 supervisée : logistique L2 numpy propre (Newton),
  validation croisée stratifiée, calibration Platt ou isotonique PAVA
  sur hors-pli, seuil coût asymétrique rappel cible 0,98 défaut,
  coût FN 20 / FP 1, Brier/ECE/AUC/rappel/spécificité.
- Biais sous-groupes si colonne groupe : métriques par groupe,
  écarts rappel/FPR, avertissement petit n, descriptif non concluant.
- Multicentrique : leave-one-center-out, cohorte testée jamais dans
  l'entraînement ni le seuil, métriques externes par centre.
- Certification : checklist SaMD (risque, qualité, cycle de vie,
  aptitude, évaluation clinique, données, cybersécurité, post-marché,
  juridiction), tous NON_FAIT/NON_DETERMINEES. Le code ne certifie rien.
- Médecin : pn_hybride_decision_humaine, attente par défaut,
  vocabulaire contrôlé de revue, clinician_id requis, diagnostic None.
- Route : --private-hybride, refuse sans --enable-hybride (code 2).

## Exemple synthétique étiqueté
540 lignes synthétiques, 3 centres simulés, aucune donnée patient.
Hors pli : AUC 0,896, rappel 0,983 au seuil 0,100, spécificité 0,316,
exactitude 0,681, Brier 0,130, ECE 0,022. AUC externes par centre :
0,865 / 0,947 / 0,904. Écart de rappel sous-groupes 0,007.
Ces chiffres décrivent le générateur synthétique, pas un usage réel.
Le rappel cible coûte beaucoup de faux positifs : compromis nommé.

## Tests
Autotest hybride 10/10 synthétique, qualification 5/5, v6.2 11/11.
CLI dormant code 2, CLI actif code 0 sur exemple synthétique.

## Limites
- Pas de validation clinique, pas de cohorte réelle, pas de certification.
- Calibration et seuil choisis sur hors-pli du même jeu : validation
  externe indépendante requise avant tout usage.
- Groupes/centres CLI en codes numériques seulement (chargeur CSV).
- Walk-forward v6.2 sur axe score, descriptif, pas prospectif clinique.
- Médecin, certification et multicentrique réel = processus externes
  humains et réglementaires, impossibles à accomplir dans le code.
