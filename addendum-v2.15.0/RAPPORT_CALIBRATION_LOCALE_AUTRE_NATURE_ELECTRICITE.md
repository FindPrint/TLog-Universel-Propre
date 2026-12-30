# Rapport — bras 1 autre nature : charge électrique, porte complète tenue
Date : 2026-12-30 (America/Toronto). Instrument monolithe 2.14.0
pour les batteries, théorie C1–C8 inchangée.

## En simple
On a appris les paires d'estimateurs qui réagissent en sens
opposés sur 40 clients électriques, puis on les a testées sur 40
autres clients jamais utilisés pour apprendre. Sur les clients
neufs, les paires choisies réagissent en sens opposé dans 86,8 %
des cellules évaluables, et le tri par conditions mesurées ajoute
+0,065 par rapport au même choix sans tri. Les deux portes gelées
sont tenues sur ce domaine nommé. Cela ne prouve ni un motif
universel, ni un régime, ni une prédiction.

## Chiffres
- Terrain : ElectricityLoadDiagrams20112014 (Trindade, 2015),
  UCI dataset 321, DOI 10.24432/C58C86, CC BY 4.0, 370 clients
  portugais, kW aux 15 minutes. Archive officielle
  261 335 609 octets, SHA-256
  f6c4d0e0df12ecdb9ea008dd6eef3518adb52c559d04a9bac2e1b81dcfc8d4e1.
  Brut non redistribué, dérivés agrégés seulement.
- Protocole gelé avant téléchargement, SHA-256
  ac41977286b514c5073fe3438ee1b7896f8dcb4d3bf9c075580b0713e579ff76.
  Axe été 2014 (bas) → hiver 2013-2014 (haut), calibration
  MT_001..MT_040, réservés neufs MT_041..MT_080, conditions
  identiques à MotionSense/WISDM (pas {1,2}, n {512,1024},
  bruit ajouté {0; 0,5; 1,5}, 12 cellules, 2 fenêtres).
- Incidents d'acquisition avant éligibilité et avant batterie,
  amendements datés, portes inchangées : membre __MACOSX en
  double, puis champ date entre guillemets donnant longueurs 0
  (éligibilité sur vide déclarée invalide et annulée, aucun mix).
- Éligibilité réelle : 40/40 calibration, 40/40 réservés.
  Batteries : 3 840.
- Sélection calibration seulement : 69 paires × strates
  (≥60 cellules, ≥75 % opposées en calibration).
- Réservés neufs : 6 483/7 473 = 0,867523 opposées, porte 0,60
  tenue ; hors strate 0,802868 ; gain +0,064655, porte +0,03
  tenue ; 40 clients évaluables, proportions par client de
  0,515 à 0,985. Par strate : bruit0_perhaut 0,865 (5 044),
  bruitpos_perbas 0,879 (752), bruitpos_perhaut 0,870 (1 677) ;
  aucune sélection bruit0_perbas.
- Verdict : porte complète tenue sur ce domaine nommé, nature
  différente du téléphone en poche. Intégration descriptive
  opt-in justifiée pour le claim conditionnement, domaine nommé,
  calibration disjointe, refus sans calibration.

## Limites
Clients d'un même jeu, même pays et même période ; axe saisonnier
déclaré, pas une transition physique démontrée ; signes et
réactivité selon définitions gelées ; aucun transfert sans
recalibration ; référence 4, T_log loi, régime, prédiction,
causalité, clinique non démontrés. Détail complet :
checkpoints/calibration_locale_autre_nature_electricite/
(resultats.json, cellules.csv, records.csv, runner, protocoles,
amendements, meta).
