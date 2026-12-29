# Protocole gelé — observabilité et abstention prédictive TLog
Date : 2026-12-29, avant tout calcul de la campagne. Privé, rien publié.
Monolithe de départ : 2.11.0, 16 006 lignes, SHA-256 364fff8d07bf1c70125e1ace6c35340e7291a574acfe9beaa647b6fcc08cb138. Intact sauf intégration opt-in descriptive si toutes les portes tenues.
Contexte : carte linéaire/non linéaire non tenue (faux 84,6 %), séparation réponse/dynamique non tenue (faux 40 % contre 25 %, vote 0,417 contre 0,60), nul paramétrique persistant non tenu. Aucun seuil ni résultat antérieur recyclé comme PASS. Référence 4, T_log loi, régime, prédiction : non démontrés, hors question ici.

## Question gelée
L'outil peut-il prédire son propre échec AVANT verdict, à partir de la qualification seulement — longueur n, bruit estimé, dépendance/autocorrélation, réponse déclarée ou non et monotone ou non, champs/valeurs manquants, stabilité d'échelle micro/méso/macro, nombre effectif de flux — sans voir l'étiquette ni le résultat du lecteur ?
L'abstention est une absence de réponse, jamais un régime. Aucun verdict régime n'est émis. Familles d'estimateurs jamais moyennées : le lecteur ci-dessous est un lecteur forcé unique de référence pour cette question d'observabilité ; il ne remplace ni ne moyenne les familles C1–C8.

## Architecture en trois ensembles disjoints (anti-fuite)
1. Ensemble A « lecteur » : 12 systèmes connus, 12 records chacun (144). Sert uniquement à entraîner le lecteur forcé (centroïdes).
2. Ensemble B « calibration abstention » : 12 systèmes distincts de A, 12 records chacun (144). Sert uniquement à apprendre la règle d'abstention prédictive et son seuil, sur les erreurs du lecteur gelé de A. Le lecteur n'a jamais vu B : ses erreurs sur B sont honnêtes (hors échantillon), donc la règle n'est pas calibrée sur des erreurs optimistes.
3. Ensemble C « réservés » : 12 systèmes entièrement réservés, familles distinctes de A et de B, 16 records chacun (192). Évaluation unique, après gel complet de lecteur, règle et seuil. Aucun réglage après lecture de C.
Graines neuves : base 20271601, dérivation déterministe par ensemble/système/record dans runner.py. Vérité par construction simulée : dynamique LINEAIRE ou NON_LINEAIRE, 6 systèmes par classe dans chaque ensemble.

Systèmes A — linéaires : ar1_05, ar2_osc, ma2, ar1_neg, ar2_b, bruit_blanc ; non linéaires : logistique_39, henon, lorenz_x, garch, setar, tente.
Systèmes B — linéaires : ar1_09, arma11, ma3, ar1_02, bruit_rose, ma1_neg ; non linéaires : rossler_x, ikeda, mackey_glass, arch, bilineaire, nar_cubique.
Systèmes C réservés — linéaires : ar1_07, arma21, ma2_b, ar3, fgn_h07, ar1_neg2 ; non linéaires : thomas, chua, narma, expar, tma, sine_map.
Définitions exactes des générateurs figées dans runner.py avec ce protocole.

## Conditions d'observation (tirées par record, graine dérivée, mêmes lois A/B/C)
- n ∈ {300, 800, 2000} équiprobable, après burn-in.
- Bruit d'observation gaussien ajouté, rapport écart-type bruit / écart-type signal ∈ {0 ; 0,3 ; 0,8 ; 1,5} équiprobable.
- Réponse statique : identité déclarée (25 %), monotone déclarée cube ou tanh (35 %), non monotone déclarée carré (20 %), non déclarée (20 %, réponse réelle cube ou carré cachée au lecteur et à la qualification, seul « non déclarée » est connu).
- Valeurs manquantes MCAR : fraction ∈ {0 ; 0,05 ; 0,20} équiprobable, masquées NaN.
- Mono-flux : nombre effectif de flux = 1 pour tous les records ; déclaré constant, exclu de la règle (aucune variance à apprendre), nommé comme limite.

## Lecteur forcé gelé (celui dont on prédit l'échec)
Prétraitement : interpolation linéaire des NaN ; si réponse déclarée identité ou monotone, gaussianisation par rangs (inversion exacte d'une monotone statique, aux égalités près) ; si non monotone déclarée ou non déclarée, série brute standardisée — le lecteur est forcé de répondre quand même, c'est le mode d'échec que l'abstention doit attraper avant verdict.
Traits du lecteur (8, aucun n'est un trait de qualification) : entropie de permutation m=3, m=4 ; entropie d'échantillon m=2 r=0,2σ (800 premiers points) ; dimension de Higuchi k=8 ; dimension de Katz ; complexité LZ76 sur binarisation médiane ; entropie spectrale ; exposant DFA. Standardisation médiane/IQR apprise sur A seulement ; centroïde le plus proche par classe ; réponse forcée LINEAIRE ou NON_LINEAIRE, jamais d'abstention propre. Erreur = réponse ≠ vérité de construction.

## Qualification seulement (entrées de la règle d'abstention)
Calculées avant verdict, sans étiquette, sans sortie du lecteur, sans traits du lecteur :
log10(n) ; bruit estimé = MAD(différences)/(√2·σ) ; |autocorrélation lag1|, |lag5| (sur paires observées) ; réponse déclarée (0/1) ; réponse monotone déclarée (1 si déclarée identité/monotone, 0 sinon) ; fraction manquante ; stabilité d'échelle = écart-type des autocorrélations lag1 aux échelles micro (blocs 1), méso (blocs 4), macro (blocs 16), plus écart relatif des σ de blocs méso/macro à σ micro. Total 9 traits. Nombre effectif de flux constant = 1, exclu.
Règle : régression logistique L2 (λ=1,0 sur traits standardisés médiane/IQR de B, descente de gradient déterministe, graine nulle car initialisation zéro) apprise sur B pour prédire l'erreur du lecteur ; score de risque = probabilité prédite. Seuil gelé : quantile 70 % des scores de B, soit couverture cible 70 % (abstention cible 30 %). Sur C : s'abstenir si score > seuil de B. Aucun réajustement sur C.

## Comparaisons gelées (sur C)
- Sans abstention : erreur globale du lecteur forcé.
- Abstention prédictive : règle ci-dessus.
- Baseline aléatoire même taux : espérance analytique (erreur des gardés = erreur globale) et simulation 2 000 tirages à graine 20271699 au taux d'abstention réalisé sur C.
- Baseline n seul : score = −log10(n), seuil au quantile 70 % de B, même procédure.

## Portes gelées (toutes requises, sur C réservés)
1. Abstention ciblée : (a) AUC du score de risque pour l'erreur ≥ 0,70 ; (b) taux d'erreur parmi les abstenus ≥ taux d'erreur parmi les gardés + 0,15.
2. Ciblage au-delà du drapeau de réponse : AUC du score pour l'erreur ≥ 0,65 dans le sous-ensemble réponse déclarée identité/monotone de C (où le drapeau est constant ; seuls n, bruit, dépendance, manquants, stabilité d'échelle peuvent cibler). Si ce sous-ensemble compte moins de 10 erreurs ou 10 corrects, porte déclarée non évaluable = non tenue.
3. Fausses alertes restantes : erreur parmi les gardés ≤ erreur globale − 0,10 ET ≤ 0,25.
4. Puissance restante : exactitude équilibrée parmi les gardés ≥ 0,75, et sensibilité par classe parmi les gardés ≥ 0,65 chacune.
5. Couverture : fraction gardée entre 0,60 et 0,85 incluses.
6. Supériorité aux baselines : erreur des gardés ≤ erreur gardée baseline n seul − 0,02, et ≤ erreur globale (baseline aléatoire en espérance) − 0,05.
Si une porte échoue ou est non évaluable : aucune intégration, monolithe 2.11.0 intact vérifié par SHA, échecs nommés. Si toutes tiennent : intégration opt-in descriptive seulement (score de risque d'abstention depuis qualification, verdict régime null, abstention = pas de réponse), réécriture propre, selftest, régénération modules, théorie C1–C8 inchangée livrée ensemble.

## Limites déclarées d'avance
Séries synthétiques simulées, vérité par construction ; lecteur forcé de référence à 8 traits, pas la batterie complète C1–C8 — un PASS vaudrait pour ce lecteur et ces conditions, pas pour tout verdict TLog ; réponse statique seulement ; manquants MCAR seulement ; mono-flux (nombre effectif de flux non testé) ; bruit gaussien additif seulement ; pas de données réelles ; la réponse déclarée est une information d'observabilité légitime mais la porte 2 exige un ciblage au-delà d'elle.
