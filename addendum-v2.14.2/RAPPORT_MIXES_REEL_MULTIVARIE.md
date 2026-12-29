# Rapport — mixes conditionnés réel neuf, conditions multivarié

**Verdict: aucune des deux portes tenue, aucune intégration.
Mixes conditionnés sur réel neuf PAMAP2: 115/198 = 0,581, porte
0,60 non tenue — et un seul sujet éligible sur 9 selon la règle
gelée, limite majeure. Modèle conditions multivarié: couverture
0,293 et exactitude réservée 0,577, portes 0,50/0,65 non tenues
(gain +0,107 sur baseline, tenu seul, ne suffit pas). Monolithe
2.14.0 et théorie C1-C8 inchangés.**

En simple: dans des conditions déclarées, les paires opposées se
reproduisent un peu mieux que hors strate (0,581 contre 0,554),
mais pas assez, et presque tous les sujets réels ont été exclus
par la règle d'éligibilité gelée avant résultats — ce terrain ne
peut donc ni confirmer ni réfuter proprement. Le modèle qui lit
toutes les conditions ensemble s'abstient sur 21 estimateurs sur
28 après validation système laissé-de-côté: les conditions
identifient encore le système plus qu'une loi de signe.

Protocole gelé avant téléchargement/calcul `3f21a156...`;
amendement fenêtres `a90a4564...` et incident zip imbriqué avant
toute batterie, portes inchangées.

## 1 — Mixes conditionnés, réel neuf PAMAP2: non tenu
120 paires×strates figées du synthétique (sélection calibration
synthétique seulement), strates bruit ajouté nul/positif ×
périodicité état bas <0,10/>=0,10. PAMAP2 (Reiss & Stricker, UCI
231, DOI 10.24432/C5NW2H, CC BY 4.0), jamais calculé avant dans
cette lignée, magnitude accéléromètre cheville, axe déclaré
lying -> running, 12 cellules pas/longueur/bruit, 72 batteries.
Sujets réservés éligibles: 1 seul (sujet 6); sujets 1-5 et 7-9
exclus par la règle gelée (segment lying/running insuffisant ou
NaN dans les fenêtres requises), nommés, non remplacés.
Cellules-paires évaluables 198, opposées 115, proportion 0,581
(porte >= 0,60 non tenue); hors strate 0,554. Toutes les cellules
évaluables tombent en strate bruit+/périodicité basse: les autres
strates figées n'ont aucune cellule réelle évaluable ici.
Lecture bornée: signal descriptif faible sur 1 sujet, pas une
confirmation, pas une réfutation générale des mixes conditionnés.

## 2 — Conditions multivarié, LOSO puis réservés: non tenu
Cellules synthétiques réutilisées nommément (576 batteries;
réservés déjà vus par la souche univariée). Logistique multivariée
par estimateur sur 6 conditions, validation système
laissé-de-côté en calibration (4 plis), abstention si LOSO < 0,65:
21/28 abstentions (toute la famille C5). Réservés: couverture
300/1024 = 0,293 (porte 0,50), exactitude 173/300 = 0,577
(porte 0,65), baseline majoritaire 0,470, gain +0,107 (porte
+0,10 tenue seule). Par famille: C2 0,578 (gain +0,022),
C3 0,432 (+0,162), C5 aucune couverture, C6 0,639 (+0,265).
Le multivarié fait mieux que la souche univariée (0,487, gain
-0,092) mais surtout en s'abstenant: pas une loi conditions->signe
utilisable en l'état.

## Intégration et limites
Intégration exigeait les deux portes: aucune intégration, aucune
route ajoutée. Monolithe 2.14.0 SHA d74a705b... et théorie C1-C8
SHA 60717262... inchangés, livrés ensemble dans l'addendum.
Limites: 1 sujet réel éligible, activités scriptées, fenêtres
chevauchantes (amendement), bruit ajouté expérimental sur réel,
cellules corrélées par sujet/système, réservés synthétiques déjà
vus par le modèle univarié. Référence 4, T_log loi, régime,
prédiction, causalité, clinique: non démontrés, inchangés.

Provenance: checkpoints/mixes_reel_multivarie/PROVENANCE.md;
records_mixes_reel.csv 72, cellules_mixes_reel.csv, resultats.json,
manifeste vérifié.
