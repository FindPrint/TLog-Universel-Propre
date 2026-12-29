# Protocole gelé candidates V4.8.0 — 29 déc 2026, avant tout calcul

Provenance: upload Zackary `workspace/user/files/Tlog_V4_8_0_Universel_Candidate__1.py`
SHA-256 18a532162b77c2615aa4015c85d5338f215f1565358db28cbedb2b2c8b60267f, comparé monolithe
propre 2.10.0 SHA 9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2.
Graines neuves (familles 202701xx), systèmes réservés distincts du retest audit
(8 graines, durable/transient/bell/AR1/GARCH simples). Aucune adoption telle quelle.
Intégration propre opt-in seulement si porte tenue; sinon aucune intégration.
Lecture descriptive seulement: jamais verdict régime, jamais prédiction.

## 1. Bell-peak (trajectoire z_gap V4.7.1, lecteur V4.8.0 tel quel pour le test)
n=400, X=[s, roll1, |s|], fenêtres=5, std_null_floor=0.15, n_null=7, seed lecteur 42.
Calibration témoins seulement (jamais test): blanc, AR1 rho=0.6, AR2, GARCH doux;
10 graines/type. Règle gelée: grille bump_score {1.5,2.0,2.5,3.0} x amplitude
{3.0,3.5,4.0,4.5}; choisir la paire de somme normalisée (bump/1.5+amp/3) minimale
avec fausses calibration <=5%; si aucune, paire la plus stricte.
Test réservé, 12 graines/type:
- transitoires: burst moyenne retour, cloche variance retour, burst fréquence retour.
- durables séparés: shift moyenne+var moitié, rampe variance durable.
- témoins réservés: AR1 rho=0.9, GARCH fort, mémoire longue (fractionnaire approchée
  par somme AR), Markov 2 états persistant.
Portes: fausses témoins réservés poolées <=7.5%; puissance transitoire poolée >=80%
et chaque type >=66.7%; durable classé bell <=25% (séparation); zone du pic
(intervalle fenêtre, jamais point seul) contient le centre vrai (0.5) dans >=80%
des transitoires détectés.

## 2. Direction d_erank / d_pr
Nuages multivariés p=6, n=600, delta = moyenne dernier tiers fenêtres - premier tiers
(6 fenêtres), définitions V4.8.0 (entropie spectrale exp, ratio participation),
réimplémentées proprement pour le test (formules publiques, aucun code copié).
Systèmes réservés, 12 graines/type:
- confinement/compression (signe attendu négatif): chargement facteur croissant,
  couplage AR synchronisant croissant, concentration sous-espace croissante.
- divergence/expansion (signe attendu positif): chargement facteur décroissant,
  couplage décroissant, activation dimensions bruit.
Portes: exactitude de signe poolée >=80% pour d_erank ET >=80% pour d_pr séparément
(familles un vote, jamais moyennées), et >=75% dans chaque sens pour chaque famille.
Étiquette neutre |delta|<0.15 rapportée en secondaire seulement.

## 3. Nuls VAR1 (témoin dormant candidat)
Statistique: scan séparation moyenne multivariée p=4, n=800, splits 15-85%,
norme différence moyennes standardisée par écart poolé, max sur splits.
Nuls B=49 par série, p=(1+#{null>=obs})/(B+1), alerte p<0.05:
VAR1 régularisé ajusté série entière (candidate), blocs circulaires joints len=n/4,
phases communes FFT (type IAAFT sans ajustement marginal).
Témoins réservés 16 graines/type: Markov persistant, volatilité stochastique,
mémoire longue. Transitions 16 graines/type: shift moyenne durable, shift volatilité.
Portes VAR1: fausses poolées <=7.5% ET puissance poolée >=50%. Comparateurs
blocs/phases rapportés sans porte. Même tenue, VAR1 entre seulement comme témoin
dormant opt-in, jamais verdict.

## Intégration
Candidate tenue -> réécriture propre module opt-in explicite, refus gouvernés,
autotests, équivalence sans flag, régénération modules, monolithe+théorie livrés
ensemble. Candidate non tenue -> rien, raisons nommées. Référence 4, T_log loi,
régime, prédiction non démontrés quel que soit le résultat.
