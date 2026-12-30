# Bilan calibration locale des mixes — 30 décembre 2026

**Verdict d'abord.** La reproduction locale est forte et répétée dans
des domaines nommés; le gain du conditionnement par strates n'est
tenu que dans deux terrains. Aucun motif universel, aucun transfert
sans recalibration, aucune moyenne de verdicts. Référence 4, T_log
loi, régime et prédiction non démontrés. Monolithe 2.15.0 et théorie
C1–C8 inchangés par ce bilan.

En simple: calibrer les paires d'estimateurs qui réagissent en sens
opposé dans un domaine, puis les tester sur des unités neuves du même
domaine, se reproduit bien presque partout où le test a pu tourner.
Mais savoir *dans quelles conditions* elles s'opposent n'ajoute un
gain mesuré que parfois: quand les paires s'opposent déjà presque
toujours, le conditionnement n'a plus rien à gagner (plafond hors
strate haut).

## Définitions

- **Reproduction**: proportion de cellules-paires réservées neuves où
  les deux estimateurs sélectionnés en calibration réagissent en
  signes opposés, dans la strate déclarée. Porte: ≥ 0,60.
- **Hors strate**: même proportion pour les mêmes paires, toutes
  strates confondues sur réservés. C'est le plafond de comparaison.
- **Gain de conditionnement**: reproduction moins hors strate.
  Porte complète: gain ≥ +0,03, avec ≥ 20 sélections, ≥ 28 unités
  réservées évaluables, ≥ 200 cellules-paires.
- **Strates**: bruit ajouté nul/positif × périodicité mesurée au
  niveau 0 < 0,10 / ≥ 0,10. Sélection en calibration seulement
  (≥ 60 cellules, ≥ 75 % opposées), test unique sur réservés neufs.
- **Non évaluable**: porte d'éligibilité non tenue, arrêt avant tout
  mix. Ni confirmation ni réfutation.

## Résultats par terrain, sans moyenne

| Terrain (domaine nommé) | Reproduction | Hors strate | Gain | Verdict |
|---|---:|---:|---:|---|
| MotionSense, geste téléphone assis→course | 0,829 (3 831/4 620) | 0,773 | +0,056 | porte complète tenue |
| Électricité, clients portugais été→hiver | 0,867523 (6 483/7 473) | 0,802868 | +0,064655 | porte complète tenue |
| Parole, Speech Commands no→yes | 0,873050 (2 407/2 757) | 0,801686 | +0,071364 descriptif, non exigé | reproduction tenue |
| WISDM, geste assis→jogging | 0,837 (10 226/12 212) | 0,818 | +0,019 | gain non tenu |
| Crypto Binance, rendement log horaire 2021→2023 | 0,902351 (3 262/3 615) | 0,898244 | +0,004107 | gain non tenu |
| PAMAP2, mixes conditionnés réel neuf | 0,581 (115/198) | 0,554 | +0,027 | non tenu, 1 sujet éligible/9 |
| Mixes figés du synthétique sur MotionSense | 0,539 (1 130/2 095) | 0,548 | −0,009 | non tenus |
| USC-HAD | — | — | — | non évaluable, éligibilité calibration 0/7 |
| Hydrologie USGS Washington | — | — | — | non évaluable, 33/40 et 30/40, porte ≥ 34/40 |
| Air Beijing PM2.5 | — | — | — | non évaluable, 0/6 et 0/6 |
| Météo Minnesota ASOS | — | — | — | non évaluable, 0/40 et 0/40 |

## Lecture

1. **Reproduction**: tenue partout où elle a été testée avec porte
   (0,829 à 0,902), sauf PAMAP2 quasi non évaluable (0,581, un seul
   sujet) et les mixes figés importés du synthétique (0,539): ce qui
   voyage mal, ce sont les paires figées d'ailleurs; ce qui se
   reproduit, c'est la calibration locale elle-même.
2. **Gain**: tenu MotionSense et électricité, descriptif parole,
   non tenu WISDM et crypto. Le gain échoue quand le hors strate est
   déjà haut (0,818 WISDM, 0,898 crypto): les paires sélectionnées
   s'opposent presque partout, les strates n'ajoutent presque rien.
   Ce n'est pas une réfutation du conditionnement; c'est un plafond.
   Le test décisif du gain exige un terrain à plafond hors strate
   bas, où les signes varient selon les conditions.
3. **Unités corrélées**: sujets, clients, symboles, stations d'un
   même domaine partagent un environnement commun; les proportions
   ne sont pas des tirages indépendants. Aucun intervalle naïf
   n'est revendiqué.
4. **Domaines nommés seulement**: chaque verdict vaut pour son
   domaine, son axe et ses conditions déclarées. Aucun transfert
   sans recalibration, aucun motif universel figé, aucune
   conclusion régime/prédiction/clinique/financière.
5. **Non évaluables**: quatre terrains arrêtés à l'éligibilité,
   aucun mix calculé, aucune porte déplacée après lecture. Ils
   comptent comme limites de la méthode d'acquisition, pas comme
   preuves dans un sens ou l'autre.

## Suite déclarée

Terrain neuf à plafond hors strate bas attendu a priori, protocole
gelé neuf, mêmes portes: voir
`checkpoints/calibration_locale_velo_capital/PROTOCOLE_GELE.md`.
Rien publié dans ce choix; addendum préparé après verdict,
publication sur mot de Zackary seulement.

Provenance: rapports par terrain dans ce dossier
(RAPPORT_CALIBRATION_LOCALE_*.md, RAPPORT_ELIGIBILITE_CALIBRATION_
LOCALE_ABSTENTION.md, RAPPORT_MIXES_REEL_MULTIVARIE.md), protocoles
gelés et résultats dans `checkpoints/calibration_locale_*/` et
`checkpoints/conditions_signe_axe_fin_mixes/`. Addenda publiés
v2.14.3, v2.14.4, v2.15.0, v2.15.1 dans
FindPrint/TLog-Universel-Propre. Ce bilan ne contient aucun nouveau
calcul sur données réservées.
