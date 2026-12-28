# Dev4 — C3 complexité ? Classe null manquante ? (2026-12-27)
Hypothèses de Zackary, avant runs. Privé, lecture seule atlas/réserves,
aucune modification du monolithe pendant dev3 bras B.

## H1 : C3 lit la complexité, pas le chaos
Prédictions écrites d'avance :
- C3 corrèle plus avec dimension/complexité vraie (dimension
  d'attracteur, nombre de fréquences, délai Mackey-Glass, bruit) qu'avec
  l'exposant de Lyapunov, corrélation partielle à l'appui.
- Systèmes discriminants : complexité haute sans chaos (Mackey-Glass
  périodique, quasi périodique multi-fréquences, fBm, bruit coloré)
  donnent C3 haut ; chaos basse dimension (logistique r4, Hénon)
  donne C3 modéré malgré Lyapunov élevé.
- C4, surtout HurstRS/MaxLyapunov, corrèle plus avec Lyapunov que C3.
Test sur atlas+réserves existants + séries discriminantes nouvelles
générées pour ce test, batterie 29 champs depuis l'original.

## H2 : il manque une vraie classe null, C5
C4 actuel contient des estimateurs dynamiques, pas des nuls.
Prototype C5 : distributions de référence sous modèles nuls explicites
— bruit blanc, fBm H connu, sinus + bruit, IAAFT, permutation,
phases randomisées — chaque champ jugé en écart z à son nul propre,
à n, fenêtre et cadence égaux. Questions : les écarts au nul séparent-
ils les régimes mieux que les champs bruts, C4 devient-il alors une
ancre dynamique/chaos nommée comme telle, et que reste-t-il de C1-C3
une fois le nul soustrait ?
Aucune adoption dans la copie avant verdict et mot de Zackary.

## Ajout 10 h 16 — recouvrement et ordre
Tester si complexité structurelle, chaos et confinement se recouvrent
et si l'ordre saturation -> criticité -> complexité -> chaos est
violé : positions atlas+réserves+discriminantes dans l'espace des
ancres calibrées dev3, recouvrements de régions, chemins le long des
balayages de paramètres existants, violations d'ordre comptées par
balayage avec exemples nommés.
