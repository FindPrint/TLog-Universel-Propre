# Protocole gelé trois suites — 2026-12-30 avant valeurs
Choix Zackary 21:22 EST: les trois suites. Monolithe 2.16.2 inchangé
(18499 lignes, SHA c0602ed7...), théorie C1-C8 inchangée (60717262...),
aucun 4 figé, aucun recyclage de PASS, graines neuves partout.
Science avant publication finale cohérente: publier addendum v2.16.3 préparé,
puis addendum suivant avec cette science. Releases navigateur parent.

## Suite 1 — v primaire, L constant, confondance taille contrôlée
Raison: v secondaire descriptif passait les 5 portes; L variait avec D.
Ising hypercubique D=2,3,4,5 à Tc déclaré approché
(2,269185 ; 4,5115 ; 6,680 ; 8,778), L=12 constant pour tous D
(confondance taille linéaire éliminée; N=L^D varie par construction, nommé),
balayages Metropolis checkerboard 300 pour tous D, graines neuves
A 701..706, B 801..806 par D (6 trajectoires par D et bloc).
Échelles de bloc b=1,2,3,4. Observable PRIMAIRE v=<|m_b|>;
u=<m_b^2> secondaire descriptif, aucun verdict sur u.
Calibration Bernoulli sur A seulement (R,s,a appris, jamais 4 imposé),
évaluation B en log v, ancre v(b=1) de chaque trajectoire B.
Permutation D au niveau trajectoire: étiquettes D des 24 trajectoires A
permutées (499 permutations Monte Carlo, graine 20270111), recalibration
complète, MAE_B recalculée; p=(1+#{MAE_perm<=MAE_obs})/500.
Bootstrap grappes trajectoires A stratifié par D, 200 tirages, graine 20270112.
Portes primaires (toutes requises): R2_B>0,5 ; réduction MAE vs constante
>=0,30 ; p<0,05 ; largeur IC95 R <2 ; borne basse IC95 a >0,01.
Sinon: forme compatible seulement, flot complet non démontré, porte non déplacée.
Limites nommées d'avance: simulations seulement, Tc approché, L=12 petit en D=2,
N varie avec D, R appris peut différer de 4 sans invalider la forme.

## Suite 2 — prédiction, baseline voit le couplage
Raison: gain précédent porté par corrélation croisée, baseline aveugle.
Même générateur bivarié déclaré: longueur 512, AR(1) phi=0,6 par canal,
rho marche réfléchie [0;0,95] pas N(0,0,01), rho initial U[0,1;0,7],
label max rho sur 500 pas futurs >0,85.
Graines neuves train 43001..43400, test neuf 44001..44400.
Baseline FORTE logistique: RMS et lag1 des deux canaux + corrélations
croisées lag0,1,5 (7 traits, voit le couplage directement).
Tension: baseline forte + traits tension SANS corrélations croisées
(lag2,lag5 canal1, ratio diff, entropie permutation m3, rho perte moyenne,
opposition de signes du profil; mêmes définitions que pistes précédentes).
Porte: gain AUC test >=+0,03 ET AUC baseline <0,97 (sans plafond).
Sinon non tenue, aucune prédiction tension revendiquée, aucune intégration.

## Suite 3 — publication
Publier addendum v2.16.3 préparé (zip e7fb2810..., manifeste 8 vérifié)
en texte écart 0 + Release navigateur parent; puis addendum suivant
v2.16.4 avec suites 1-2 (protocole gelé, runner, résultats, rapport,
provenance, manifeste, zip), texte écart 0 + Release navigateur parent.
Intégration monolithe seulement si porte tenue la justifie explicitement;
sinon monolithe 2.16.2 et théorie inchangés.
Provenance: simulations propres, graines ci-dessus, aucun brut tiers.
