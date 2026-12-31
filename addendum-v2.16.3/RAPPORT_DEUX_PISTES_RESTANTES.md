# Rapport deux pistes restantes — après 2.16.2 (2026-12-30)
Verdict: permutation D enfin atteignable et tenue (p=0,002), mais saturation
non identifiable sur l'observable primaire u; porte prédiction formellement
tenue, mais ablation descriptive montre que le gain vient entièrement de la
corrélation croisée, pas de la tension. Aucune intégration, monolithe 2.16.2
et théorie C1-C8 inchangés, aucun 4 figé, aucune prédiction tension démontrée.
Protocole gelé avant valeurs: c0d05406a5ad6eafb8b7fc5c11ea58c61ddc1f96cf5e68853a86b10b82574d71.

En simple: l'étiquette dimension compte vraiment dans ces simulations Ising,
et un trait de couplage entre canaux prédit le couplage futur. Ni l'un ni
l'autre ne prouve le flot complet, R=4, ni un pouvoir prédictif de la tension.

## Piste A permutation D, D=2,3,4,5, observables u et v
Ising Tc déclaré approché, L=36,18,12,6, graines neuves A501-505 B601-605 par D,
b=1,2,3, permutation des étiquettes D au niveau trajectoire (499, recalibration
complète), bootstrap stratifié 200.
Primaire u=<m_b^2>: R appris 1,811300, s 1,004909, a 0,319157;
R2_B 0,853385, réduction MAE 0,849045, p=0,002 (minimum atteignable 1/500,
0 permutation aussi bonne), IC95 R [1,333992;2,356173] largeur 1,022,
IC95 a [0,000045;1,070925]: borne basse <=0,01, saturation NON identifiable.
Portes 4/5, toutes portes NON tenues.
Secondaire descriptif v=<|m_b|> (aucun verdict): R 2,681468, s 0,638386,
a 0,920150, R2_B 0,802391, réduction 0,834510, p=0,002,
IC95 R [1,407789;3,210159], IC95 a [0,104645;1,493306]; les 5 portes
descriptives passeraient, mais v était secondaire au protocole gelé:
candidate pour un protocole neuf où v serait primaire, pas un PASS recyclé.
Limites: L et Tc approché varient avec D (confondance taille/dimension),
simulations seulement, R appris != 4 dans les deux observables.

## Piste B prédiction couplage bivarié sans plafond
Train 400 / test neuf 400, positifs 71/83. AUC baseline RMS+lag1 0,507848
(<0,97 sans plafond), +tension 0,907681, gain +0,399833 >= +0,03:
porte formellement TENUE au protocole gelé.
Ablation descriptive post-hoc (hors porte, mêmes graines): baseline+corrélations
croisées seules AUC 0,917449; corrélation croisée lag0 seule 0,925734;
baseline+tension sans corrélations croisées 0,438638. Le gain est donc porté
par le trait de couplage direct, la baseline était aveugle au couplage par
construction, et les traits d'opposition/rho n'ajoutent rien ici.
Lecture bornée: prédiction du couplage par le couplage mesuré, pas une
démonstration de prédiction par la tension. Aucune intégration justifiée.

Provenance: simulations propres, graines du protocole gelé, aucun brut tiers.
Détail: checkpoints/deux_pistes_restantes/ (protocole, runner, traj_observables.csv,
resultats.json, ablation_descriptive.json, PROVENANCE.md).
