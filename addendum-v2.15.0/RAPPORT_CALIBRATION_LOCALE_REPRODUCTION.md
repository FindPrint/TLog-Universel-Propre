# Rapport — bras 2 reproduction locale sans porte de gain
Date : 2026-12-30 (America/Toronto), après le bras 1 électricité
tenu. Claim différent et nommé : reproduction locale calibrée sur
unités neuves du même domaine nommé ; gain descriptif, non exigé,
aucune prétention d'apport si gain faible.

## En simple
Premier terrain essayé, l'air de Beijing, n'était pas évaluable
avec les fenêtres gelées : verdict conservé, conditions non
déplacées. Sur un second terrain neuf, la parole, les paires
apprises sur 40 locuteurs se reproduisent sur 40 locuteurs neufs
dans 87,3 % des cellules évaluables, au-dessus de la porte 0,70
gelée avant résultats. Le gain descriptif est +0,071, rapporté
côté à côte, mais le claim jugé reste la reproduction.

## Bras 2 Beijing air — non évaluable
- Beijing Multi-Site Air Quality (Chen, 2017), UCI dataset 501,
  DOI 10.24432/C5RK5G, CC BY 4.0, PM2.5 horaire, 12 stations,
  archive 8 192 212 octets, SHA-256
  b04da438b2f331ac0ffd45aebdfec0d20d2367feb5f6948c4b1f7ce1191e33c4.
- Protocole gelé avant téléchargement, SHA-256
  fcbf22fe884f8051c84128020c8e5251bcbe1bf49df06caea66d43c9cc990bd6.
  Éligibilité 0/6 calibration et 0/6 réservés : NA dispersés,
  aucune fenêtre finie de 512–2048 aux départs gelés. Aucun mix
  calculé, aucune intégration pour ce terrain, verdict non
  évaluable, jamais effacé.

## Bras 2b parole — reproduction tenue
- Speech Commands v0.02 (Warden, Google, 2018), CC BY 4.0,
  arXiv:1804.03209, archive officielle 2 428 923 189 octets,
  SHA-256
  af14739ee7dc311471de98f5f9d2c9191b18aedfe957f4a6ff791c709868ff58.
  Brut non redistribué, archive locale supprimée après hash et
  extraction des dérivés, attribution Warden/Google.
- Protocole gelé avant téléchargement, SHA-256
  9ea796ce8f934f7fb815621b5e602d262c4e09fd8f0385175b93bc117afc2d6e.
  Axe no → yes, 579 locuteurs éligibles au partage, 40 premiers
  calibration, 40 suivants réservés neufs, conditions
  identiques aux bras précédents.
- Incidents avant résultats : préfixe ./ des membres tar
  (amendement daté, portes inchangées) ; redémarrage machine
  pendant les batteries, relance déterministe même protocole.
- Éligibilité 40/40 et 40/40. Batteries 3 840. Sélection
  calibration seulement : 30 paires × strates.
- Réservés neufs : 2 407/2 757 = 0,873050 opposées, porte 0,70
  tenue ; hors strate 0,801686 ; gain descriptif +0,071364, non
  exigé ; 40 locuteurs évaluables, proportions par locuteur de
  0,717 à 0,978. Par strate : bruit0_perhaut 0,822 (932),
  bruitpos_perbas 0,888 (1 198), bruitpos_perhaut 0,920 (627).
- Verdict : reproduction locale calibrée tenue sur ce domaine
  nommé. Intégration descriptive opt-in justifiée pour le claim
  reproduction, séparé du claim conditionnement du bras 1.

## Limites
Mots no/yes d'un même corpus, locuteurs du même jeu ; direction
d'axe déclarée arbitraire ; aucun transfert sans recalibration ;
gain non garanti par le claim ; référence 4, T_log loi, régime,
prédiction, causalité, clinique non démontrés. Détail :
checkpoints/calibration_locale_reproduction_air/ et
checkpoints/calibration_locale_reproduction_parole/.
