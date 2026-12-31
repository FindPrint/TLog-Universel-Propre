# Protocole gelé deux pistes restantes — 2026-12-30 avant valeurs
Choix Zackary 21:16 EST. Monolithe 2.16.2 inchangé, théorie C1-C8 inchangée, aucun 4 figé.
Science puis addendum préparé non publié sauf intégration justifiée par porte tenue.

## Piste A permutation D atteignable, plus dimensions et observables
Ising hypercubique D=2,3,4,5 à Tc déclaré approché (2,269185 ; 4,5115 ; 6,680 ; 8,778),
L=36,18,12,6, balayages Metropolis checkerboard 600 (D<4) / 300 (D>=4),
graines neuves A 501..505, B 601..605 par D (5 trajectoires par D et bloc).
Échelles de bloc b=1,2,3. Observables bornées: primaire u=<m_b^2>, secondaire
descriptive v=<|m_b|> (mêmes calculs rapportés, aucun verdict sur v).
Calibration Bernoulli sur A seulement (R,s,a appris, jamais 4 imposé),
évaluation B en log u, ancre u(b=1) de chaque trajectoire B.
Permutation D au niveau trajectoire: étiquettes D des 20 trajectoires A permutées
(499 permutations Monte Carlo, graine 20270101), recalibration complète à chaque
permutation, MAE_B recalculée; p=(1+#{MAE_perm<=MAE_obs})/500, donc p<0,05 atteignable.
Bootstrap grappes trajectoires A stratifié par D, 200 tirages, graine 20270102.
Portes primaires (toutes requises): R2_B>0,5 ; réduction MAE vs constante >=0,30 ;
p<0,05 ; largeur IC95 R <2 ; borne basse IC95 a >0,01.
Sinon: forme compatible seulement, flot complet non démontré. Limite nommée d'avance:
L et Tc approché varient avec D, confondance taille/dimension non éliminée.

## Piste B prédiction autre tâche, sans plafond
Raison a priori déclarée: la tension (oppositions de profil) devrait aider quand le
signal est dans le couplage entre canaux, pas dans l'amplitude seule.
Séries bivariées longueur 512: innovations gaussiennes corrélées rho_t, AR(1)
phi=0,6 fixe par canal, rho marche aléatoire réfléchie [0 ; 0,95], pas N(0,0,01),
rho initial U[0,1;0,7]. Label: max rho sur 500 pas futurs >0,85.
Train graines neuves 41001..41400, test neuf 42001..42400.
Baseline logistique: RMS et lag1 des deux canaux (4 traits).
Tension: baseline + corrélations croisées lag0,1,5, lag2/lag5 canal1,
ratio diff, entropie de permutation m3 canal1, rho perte moyenne et opposition
de signes du profil (mêmes définitions que piste 2 précédente).
Porte: gain AUC test >=+0,03 ET AUC baseline <0,97 (sans plafond). Sinon non tenue,
aucune prédiction revendiquée.
Provenance: simulations propres, graines ci-dessus, aucun brut tiers.
