# Rapport survie — route `--survie` réécriture propre

Date : 2026-12-28. Privé, rien publié. Protocole gelé avant code :
`checkpoints/survie/PROTOCOLE_GELE_SURVIE.md`,
SHA-256 `fede61c630fdfd42e7f544ff8a0bab94125a73e4b55090e2cb7a5892b66ba6d4`.

## Verdict d'abord

**Intégrée : route canonique opt-in `--survie` tenue aux 12/12
portes gelées, monolithe propre 2.7.0, équivalence des routes
existantes 0 feuille mesurée différente hors gouvernance,
selftest 21/21, régénération byte-identique, archive intacte.**

- Livrable : `monolith/TLog_Universel_Propre.py`,
  version `2.7.0-universel-propre-survie`, schéma
  `tlog-universel-propre-v7`, 13 753 lignes, 621 855 octets,
  SHA-256 `dd024074d2dc2ddabac80ea5670b2e92d2d8e06533d69380998721a895ce2d35`,
  sceau interne `00af0eb60de5bf1fb3a356ea27ff84a3c4d6bfee7a180777410b2aace596c0ac`.
- Source modulaire : `modules_propre/21_survie.py` (964 lignes),
  assemblée avant `17_routes.py` par `build_propre.py` ;
  `--check` : régénération identique.
- Archive intacte : `a17b6068…` avant et après.
- Ce que ça veut dire : un instrument descriptif durée/événement
  agnostique domaine, correct sur vérité synthétique connue.
- Ce que ça ne veut pas dire : aucune validation sur domaine
  réel, aucun diagnostic, aucune prédiction démontrée,
  `verdict_regime: null` et `prediction: NON_DEMONTREE` sur
  chaque sortie, refus compris. Référence 4 / T_log inchangés :
  non démontrés, hors de cette route.

## Provenance

Candidate issue de l'audit du monolithe externe V3
(`RAPPORT_FIGURES_AUTO.md` §V3/survie ;
`checkpoints/figures_auto/audit_v3/RAPPORT_AUDIT_V3.md` §5.1 :
« ne pas adopter, seule famille candidate `--survie` après
réécriture propre »). Aucun code externe copié : réécriture depuis
la spécification durée/événement du protocole gelé. Défauts V3
corrigés nommément : verdicts codés et faux signal de divergence
sur nul supprimés (aucun verdict d'effet, statistique et p
seulement), gouvernance de sortie ajoutée, rupture H(t) non
reprise, covariable constante refusée au lieu d'ignorée, groupe
dans Cox seulement sur `--groupe-dans-cox` explicite, jalons KM
aux quantiles des durées d'événement au lieu des fractions de
t_max, Schoenfeld mis à l'échelle, ligne vide refusée au lieu de
compactée. Données de test : synthétiques à vérité connue,
générées par `checkpoints/survie/test_survie.py`, graines gelées
20261228–20261234, aucune donnée réelle, aucun domaine.

## La route, en langage simple

Une ligne = un individu. On déclare la colonne durée, la colonne
événement (1 = événement observé, 0 = censure à droite : on sait
seulement que l'événement n'était pas arrivé à cette durée), et
optionnellement un groupe (modalités texte, jamais encodées en
nombre), un id, des covariables numériques. L'hypothèse de
censure indépendante est déclarée et nommée non vérifiable ;
censure à gauche/intervalle, risques concurrents, entrée tardive
sont hors périmètre nommés.

Qualification avant mesure, refus nommé code 2 sans aucun calcul :
doublons d'id, durée négative/non numérique/non finie, événement
hors {0,1}, cellule vide, ligne vide jamais compactée,
covariable constante ou texte, groupe à une modalité, n < 30,
événements < 5, horizon/tau hors support observé, permutation
sans échangeabilité IID déclarée. Sans `--id`, doublons
d'individus non vérifiables, nommé ; lignes exactement
dupliquées comptées, pas refusées.

Mesures descriptives : Kaplan-Meier global et par groupe (table
à risque/événements/censurés/S/IC Greenwood log-log, médiane,
jalons aux quantiles d'événement, RMST), log-rank (chi2, p
asymptotique nommé, p par permutation seulement si IID déclaré),
Cox propre numpy (Newton, égalités Efron, hazard de base
Breslow, Schoenfeld mis à l'échelle avec approximation chi2
nommée, étiquette « risques proportionnels non tenus » si p
global < alpha déclaré), baselines KM global et exponentielle
constante toujours rapportées, hors échantillon en plis
stratifiés sur l'événement (concordance de Harrell, Brier IPCW
modèle vs baselines au même horizon, horizon déclaré ou médiane
d'événement du pli d'apprentissage sans fuite). Anti-bord :
groupe trop petit (n < max(10, 5 % de n) ou événements < 5) et
événements < 10 par paramètre Cox en abstention nommée, aucune
extrapolation au-delà du suivi observé, queue KM fragile
étiquetée sous 10 à risque.

## Chiffres des portes gelées (12/12)

| Porte | Vérité connue | Mesuré |
|---|---|---|
| KM calculé à la main (8 sujets) | S = 0,875 ; 0,75 ; 0,6 ; 0,2, médiane 5 | exact (autotest) |
| Exponentiel censuré n=600, taux 0,03 vs 0,01 | HR vrai 0,333 | HR 0,328, log-rank p = 1,9e-24, permutation p = 0,005 (plancher 1/200), concordance hors échantillon 0,624, Brier modèle 0,194 < baseline KM 0,214, médianes KM 24,5 / 74,1, Schoenfeld p = 0,86 |
| Weibull PH forme 1,5, échelles 30/60 | HR vrai 0,354, médiane a théorique 23,5 | HR 0,371, médiane a 24,3 |
| Témoin négatif groupe (même taux) | HR vrai 1 | HR 1,093, IC [0,890 ; 1,342] contenant 1, log-rank p = 0,396, aucun verdict de divergence ni d'effet dans la sortie |
| Témoin négatif covariable bruit | aucun signal | concordance hors échantillon 0,495, Brier modèle 0,222 ≥ baseline 0,220 (pas de faux gain) |
| Courbes croisées construites | risques non proportionnels | étiquette levée, Schoenfeld p global = 5,2e-42 |
| Refus | 13 cas gelés | 13/13 code 2 nommés, gouvernance présente |
| Groupe trop petit (5 contre 295) | abstention | log-rank et Cox-groupe en abstention anti-bord nommée, KM global présent |
| Anciennes routes | refusées | `--private-ancres`, `--f3`, `--blackbox`, `--surv` : code 2 |
| Équivalence routes existantes | inchangées hors gouvernance | qualification/ancres/mono/rang : 0 feuille mesurée différente (1 967 feuilles comparées ; seuls sceau et temps d'exécution diffèrent, nommés) |
| Selftest / verify | — | 21/21, `PROPRE_VERIFIE`, 20 routes canoniques, contrats exhaustifs |

Un défaut trouvé et corrigé pendant les portes, nommé : le
critère de convergence Cox (gradient < 1e-6) n'était jamais
atteint sur un pli, le gradient somme sur les événements
plafonnant au bruit flottant ~1,3e-6 — 100 itérations, abstention
fausse, 34 s. Critère corrigé (pas bêta standardisé < 1e-8 et
gradient < 1e-4) : même HR au chiffre près, route en ~1,5 s sur
n=600, 600/600 risques hors échantillon.

## Limites, ce qui manque

- Pas de bibliothèque de référence survie installée
  (lifelines/sksurv absents) : validation contre vérité
  synthétique connue et calcul à la main, pas contre oracle
  externe. Le test Schoenfeld est une approximation nommée
  (corrélation au rang du temps), pas le test exact de
  Grambsch-Therneau.
- Censure informative, risques concurrents, covariables
  catégorielles autres que le groupe, n > 20 000 (refus nommé,
  limite calcul/JSON) : hors périmètre.
- Aucune porte de prédiction à domaine nommé dans cette route :
  même un bon Brier hors échantillon synthétique laisse
  `prediction: NON_DEMONTREE`. Une telle porte relèverait d'un
  protocole externe préenregistré à domaine nommé, décision
  Zackary.
- L'unité de durée et la nature des lignes sont à déclarer par
  l'appelant ; la route hache l'entrée et nomme cette provenance
  manquante dans chaque sortie.

## Reproduire

```bash
cd ~/workspace/tlog-prive-niveau-superieur
sha256sum -c checkpoints/survie/PROTOCOLE_GELE_SURVIE.sha256
python3 checkpoints/survie/test_survie.py monolith/TLog_Universel_Propre.py
python3 checkpoints/survie/capture_equivalence.py apres monolith/TLog_Universel_Propre.py
python3 modules_propre/build_propre.py --check
python3 monolith/TLog_Universel_Propre.py --verify
python3 monolith/TLog_Universel_Propre.py --selftest
python3 monolith/TLog_Universel_Propre.py --survie \
  --input checkpoints/survie/data/exp_effet.csv \
  --duree duree --evenement evenement --id id \
  --groupe groupe --groupe-dans-cox
```

Fichiers : `checkpoints/survie/` (protocole gelé + SHA, script de
portes, résultats JSON, données synthétiques, captures
d'équivalence avant/après, copies avant des parties modifiées,
manifeste SHA-256).
