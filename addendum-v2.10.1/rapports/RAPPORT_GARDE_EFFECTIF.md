# Garde nombre effectif — rapport
Date: 2026-12-28. Privé, rien publié, aucune intégration, monolithe 2.10.0 intact SHA-256 `9e542869e12cffccb1738cdef47ebfa7d44e98b766b3e7408474042709e465c2`.

## Verdict simple
**La garde d'admission fonctionne, la garde complète ne tient pas.** Elle admet les exemples et dérivés honnêtes presque toujours et rejette duplication, duplication bruitée et famille unique à 100%. Mais le score calibré par longueur seule produit de fausses alertes massives en long sur témoins réservés GARCH et mémoire longue, et en court les dérivés perdent contre la base. Donc aucun seuil fixe intégré.

## Protocole gelé et provenance
Protocole gelé avant calcul, SHA-256 `e8b6c59568e8e3e941c314872c0f48537d3d7dc702ff0040b361000808a5b560`. Graines neuves calibration 2026124101, évaluation 2026124201. Systèmes réservés jamais calculés dans le lot précédent: transitions signe de couplage, amortissement, rafales, queues lourdes; témoins chirp lisse, GARCH stationnaire, mémoire longue, carte logistique bruitée. Données simulées par le script du lot, aucun réel, aucun PDAC.
Garde par série: nombre effectif >=3, moyenne |r| <=0,75, familles >=3, familles un vote, seuil q95 calibré par n sur témoins calibration, zone profil rapportée en court. Utilisateur fournit les flux; exemples F étiquetés recettes, jamais créés ni comptés indépendants.

## Résultats
Court n<=320 poolé:
| Ensemble | Admission | AUC | Puissance | Fausses | Localisation médiane | d_eff médian |
|---|---:|---:|---:|---:|---:|---:|
| A base 2 flux | — | 0,630 | 0,116 | 0,023 | 0,269 | 1,98 |
| F exemples 9/5 familles | 99,9% | 0,606 | 0,162 | 0,036 | 0,250 | 4,75 |
| C dérivés 20/5 familles | 100% | 0,570 | 0,122 | 0,036 | 0,250 | 7,43 |
Gain court F -0,023 AUC, C -0,060, porte +0,03 échouée. Localisation ratio 0,930, amélioration 7% sous 10% exigés. Fausses court tenues 3,6% <=7,5%.

Long n>=1280 poolé:
| Ensemble | Admission | AUC | Puissance | Fausses | Localisation médiane | d_eff médian |
|---|---:|---:|---:|---:|---:|---:|
| A base | — | 0,520 | 0,008 | 0,255 | 0,270 | 2,00 |
| F exemples | 100% | 0,636 | 0,495 | 0,331 | 0,130 | 5,08 |
| C dérivés | 100% | 0,600 | 0,547 | 0,444 | 0,120 | 8,57 |
Gain long F +0,116, C +0,080 et localisation ratio 0,48/0,45, mais fausses 33%/44% très au-dessus de 7,5%. Porte fausses échouée.

Rejets: duplication D d_eff 1,99, duplication bruitée G d_eff 2,00, volatilité seule H 1 famille: rejet poolé 100%, porte >=95% tenue. La garde empêche le gonflement par copies, même avec familles déclarées adversarialement pour G, parce que d_eff reste ~2.

## Pourquoi les fausses longues explosent
Par témoin long, alertes F/C: chirp 4,2%/9,2%, carte logistique 3,8%/6,3%, mais GARCH 62,5%/81,7% et mémoire longue 62,1%/80,4%. Calibrer par n sur témoins AR/tendance/sigmoïde/périodique ne couvre pas la dépendance et l'hétéroscédasticité réservées: en long, le scan devient très sensible à ces structures stationnaires. C'est le même risque ln(n) sous autre forme: plus de points, plus de pouvoir de détecter aussi ce qui n'est pas une cassure. La calibration doit être par régime de dépendance déclaré ou par nuls préservant dépendance, pas par n seul.

Transitions longues F/C: amortissement alerte 99,6%/100% localisation 0, signe couplage 71%/80% localisation 0, rafales 18%/23%, queues 9%/15%. Le gain long est réel mais inutilisable sans contrôle des fausses.

Zone court: largeur profil >=90% médiane 0,025 de l'axe. Ce n'est pas une incertitude de localisation honnête à elle seule: localisation médiane reste 0,25. Zone obligatoire oui, mais elle doit venir d'instabilité/bootstrap/nuls, pas seulement du profil.

## Portes
Admission F/C tenue. Rejet D/G/H tenu 100%. Fausses non tenues en long. Gain court non tenu, gain long tenu. Localisation court non tenue, long tenue. **Intégration refusée selon protocole.**

## Suite candidate seulement, nouveau protocole
Garde d'admission comme avertissement qualité des flux, pas verdict. Score seulement avec calibration par dépendance: nuls blocs/IAAFT ou témoins du même régime déclaré, seuil par n et par classe de dépendance, abstention si régime non déclaré. Exemples étiquetés restent recettes utilisateur.
Veut dire: compter effectif/familles protège contre duplication. Ne veut pas dire: seuil universel, information créée, régime ou prédiction démontrés.

## Fichiers
- `checkpoints/garde_effectif/PROTOCOLE_GELE.md`
- `checkpoints/garde_effectif/run_garde.py`
- `checkpoints/garde_effectif/resultats.json`
- `checkpoints/garde_effectif/MANIFEST_SHA256.txt`
