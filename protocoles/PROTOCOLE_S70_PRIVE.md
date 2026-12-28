# S70 privé — dynamique rotationnelle et trois régimes (2026-12-27)
Proposition de Zackary, poussée plus loin. Privé, expériences séparées,
monolithe principal et théorie originale intacts, copie privée seulement.
Question centrale : saturation et divergence peuvent-elles coexister à
différentes échelles dans un même système, plutôt qu'être opposées ?

## 1. Atlas de dynamiques à vérité connue
- Rotation régulière quasi périodique : rotation irrationnelle sur tore,
  oscillateurs couplés sous le seuil de synchronisation, application du
  cercle quasi périodique.
- Confiné chaotique : Lorenz, Rössler, Hénon, logistique r=4, mer
  chaotique de l'application standard — bornés, exposant de Lyapunov > 0.
- Transitions de rotation connues d'abord : langues d'Arnold de
  l'application du cercle (balayage K), synchronisation de Kuramoto
  (balayage couplage, Kc connu), rupture KAM de l'application standard,
  accumulation de doublements de période logistique.
- Synchronisation / désynchronisation / divergence temporaire ou
  durable : Kuramoto N oscillateurs, erreur de synchronisation de deux
  Lorenz couplés, intermittence, chaos transitoire.
- Divergence vraie non confinée, témoins : instable linéaire, marche
  aléatoire, fuite exponentielle.
- Multi-échelle saturation+divergence : chaos rapide borné + dérive
  lente, rotation rapide confinée + diffusion lente de phase.
Réserves réellement nouvelles, non utilisées pour choisir : Chua,
Duffing, Mackey-Glass, graines et paramètres réservés. Règle d'arrêt
préfixée : phase A atlas+mesures, phase B champs, phase C réserves ;
aucun ajout de système après lecture des réserves.

## 2. Quatre mesures indépendantes (hors des 29 champs)
- Géométrie : dimension de corrélation de l'attracteur, récurrence.
- Rotation : nombre de rotation / enroulement, cohérence de phase R de
  Kuramoto, diffusion de phase.
- Stabilité : plus grand exposant de Lyapunov (Benettin), distribution
  des exposants à temps fini — la divergence temporaire se lit là.
- Confinement : rayon maximal selon l'horizon, taux de fuite, retour
  dans une boule — borné ou non, et à quelle échelle de temps.
Chaque système de l'atlas reçoit ces quatre mesures avant tout champ.

## 3. Les 29 champs : individuels ET par famille
Familles de la théorie : C1 (7 champs), C2 (5), C3 (6), C4 (11), registre
exact du monolithe. Sous-familles de nature en second niveau : courbes
fractales, entropies, spectral, échelle/Hurst, dimension intrinsèque,
information, dynamique. Trois niveaux de lecture, jamais moyennés :
champ individuel -> sous-famille -> classe C1-C4.
- Chaque champ face aux quatre propriétés sur tout l'atlas : corrélation
  de rang, séparation des régimes connus, ses propres nuls (permutation,
  IAAFT / phases randomisées).
- Verdict de famille seulement si règle pré-enregistrée remplie
  (majorité concordante et aucune contradiction forte) ; sinon le
  résultat est « famille partagée », rapporté comme tel — les
  contradictions chaos confiné vs divergence vraie sont le signal cherché.
- Matrice de concordance/discordance entre champs, sous-familles, classes.

## 4. Référence 4 et logarithme, éprouvés séparément
Varier un facteur à la fois, dans les deux sens : dimension vraie du
système, taille n, fenêtre, cadence d'échantillonnage, horizon court /
intermédiaire / long. Mesurer si les d estimés suivent la dimension
vraie, si le signe de (d-4) bascule selon le plongement, et si la
dépendance en ln(n) à système fixe existe ou si T_log ne fait que
re-étiqueter d. Transitions connues d'abord, structure nouvelle ensuite.

## 5. Validation
Résultats négatifs tous gardés. Aucune adoption physique sans passage
sur les réserves. Rapport simple d'abord, chiffres, détail complet,
provenance de chaque série (système, paramètres, graine, intégrateur).

## 6. Criticité (ajout de Zackary, 2026-12-27 09 h 21)
Cinquième propriété mesurée indépendamment, à côté de géométrie,
rotation, stabilité, confinement : la proximité d'un point critique.
- Systèmes critiques à vérité connue : Ising à Tc contre hors Tc
  (Binder, susceptibilité, longueur de corrélation), accumulation des
  doublements logistique, Kuramoto à Kc, processus de branchement
  critique contre sous/sur-critique, tas de sable auto-organisé si
  faisable proprement.
- Mesures indépendantes : susceptibilité et son pic, variance et
  autocorrélation lag-1 (ralentissement critique), temps/longueur de
  corrélation, exposants d'échelle et effondrement taille-finie quand
  définis, lois de puissance des avalanches.
- Question pour les 29 champs, individuels et par famille : suivent-ils
  la distance au point critique |paramètre - paramètre critique|,
  distinguent-ils critique, chaos confiné et divergence, et leurs
  contradictions se concentrent-elles près du point critique ?
- Lien chantier 2 : le biais de seuil Ising se juge aussi en langage de
  criticité — définition du seuil par pic de susceptibilité et
  croisement de Binder contre maximum de séparation du scan.

## 7. Question centrale corrigée par Zackary (2026-12-27 09 h 23)
Saturation, divergence ET criticité peuvent-elles coexister, pas
seulement saturation et divergence ? Trois propriétés définies
opérationnellement et séparément :
- Saturation : observable bornée, réponse qui plafonne, attracteur borné.
- Divergence, trois sens à distinguer : trajectoires qui se séparent
  (Lyapunov > 0), corrélations/susceptibilité qui croissent sans borne
  avec la taille ou l'horizon, fuite hors de toute boule.
- Criticité : invariance d'échelle, lois de puissance, exposants,
  effondrement taille-finie.
Atlas lu comme une matrice 2x2x2 saturation x divergence x criticité :
chaque système classé dans sa cellule par les mesures indépendantes,
cellule des trois ensemble cherchée explicitement. Exemples candidats :
Ising à Tc (spins bornés saturés, longueur de corrélation et
susceptibilité divergentes, critique), Kuramoto à Kc, tas de sable
auto-organisé (pente saturée, avalanches en loi de puissance), chaos
confiné près d'une crise, branchement critique. Coexistence à la même
échelle et coexistence à des échelles différentes distinguées.
Les 29 champs, individuels et par famille, jugés sur leur capacité à
lire les trois propriétés séparément, pas un régime unique.
