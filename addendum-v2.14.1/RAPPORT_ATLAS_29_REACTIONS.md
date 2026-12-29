# Rapport — atlas réactions 29 champs

**Verdict: motifs opposés transfèrent, signes presque, ordre de sensibilité ne transfère pas. Aucune intégration, privé, rien publié, monolithe 2.14.0 inchangé.**

En simple: oui, un estimateur peut tomber pendant qu’un autre monte et les deux disent la même transition. Ces paires opposées ont transféré. Mais qui réagit en premier change selon système: pas de cascade universelle d’ordre démontrée.

- Signes réservés: 35/51 = 0.686, porte 0.70 **non tenue de justesse**. Familles: C2_rugosite 8/11=0.727, C3_transition 2/3=0.667, C5_complexite 7/11=0.636, C6_chaos 18/26=0.692.
- Ordre onset: Spearman 0.096 sur 27 estimateurs, porte 0.50 **non tenue**.
- Paires opposées concordantes: 32/48 = 0.667, porte 0.50 **tenue**.
- Intégration: **non**, protocole exigeait les trois.

## Atlas signes par estimateur (aucune moyenne)

`+` monte, `-` tombe, `0` non réactif/absent. Calibration AR1/logistique/sinus/Lorenz; réservé Hénon/Mackey/fBm/double-puits.

| Famille | Estimateur | Consensus | Calibration | Réservé | Onset méd. cal→rés |
|---|---|---:|---|---|---:|
| C2_rugosite | Higuchi | +0 | --++ | ---0 | 3.5→4.0 |
| C2_rugosite | Katz | +0 | --++ | ---+ | 4.5→2.5 |
| C2_rugosite | Petrosian | +0 | --++ | -+-0 | 4.0→5.0 |
| C2_rugosite | Sevcik | +0 | --++ | ---+ | 4.5→3.5 |
| C2_rugosite | BoxCounting | -1 | 0-+- | --+- | 2.0→2.5 |
| C2_rugosite | DFA_Dim | -1 | ---+ | ---+ | 4.0→2.0 |
| C2_rugosite | PermutationEntropy | +1 | -+++ | ++-0 | 4.5→5.0 |
| C3_transition | CorrelationD2 | +0 | 0000 | 0+00 | — |
| C3_transition | InformationD1 | +1 | ++-+ | ++0- | 2.5→2.0 |
| C3_transition | TwoNN | +0 | --00 | -+-0 | 5.0→4.0 |
| C3_transition | VisibilityGraph | +0 | +000 | +--+ | 0.0→4.5 |
| C3_transition | FisherInfo | +0 | --0+ | --+- | 3.0→4.0 |
| C5_complexite | LevinaBickel | -1 | --+0 | -+-0 | 3.0→3.0 |
| C5_complexite | PCAIntrinsic95 | +0 | 0++- | ++-+ | 3.0→3.0 |
| C5_complexite | LocalPCA | +0 | 0-00 | -+-0 | 3.0→4.0 |
| C5_complexite | GraphDimension | -1 | 00-- | -+-+ | 2.0→2.5 |
| C5_complexite | MFA_Dim | +0 | 0+0- | -+-+ | 0.0→2.0 |
| C5_complexite | LZ76_Witness | +1 | -+++ | ++-+ | 4.0→2.5 |
| C6_chaos | SpectralBeta | -1 | +--- | -++- | 4.0→3.5 |
| C6_chaos | SpectralR2 | -1 | +--- | -++- | 4.0→3.0 |
| C6_chaos | SpectralDimension | +0 | 000+ | 00-+ | 5.0→2.5 |
| C6_chaos | SpectralDimensionBruteInfo | +1 | -+++ | +--+ | 4.0→3.5 |
| C6_chaos | SpectralRegime | catégoriel | transitions dans effets.json | transitions dans effets.json | — |
| C6_chaos | Hurst | +1 | +++- | +++- | 4.0→2.0 |
| C6_chaos | HurstRS_Raw | +0 | ++0- | +++0 | 4.0→3.0 |
| C6_chaos | SampleEn | +1 | -+++ | ++-+ | 4.0→2.5 |
| C6_chaos | MaxLyapunov | +1 | -++0 | ++00 | 3.0→3.5 |
| C6_chaos | MultifractalDeltaAlpha | +1 | ++-0 | ++++ | 4.0→2.0 |
| C6_chaos | SingularityFmax | +0 | -++- | --0- | 4.5→3.0 |

## Paires opposées qui transfèrent (exemples, liste complète resultats.json)

- BoxCounting ↔ PermutationEntropy: opposées réactives 3/4 systèmes réservés.
- BoxCounting ↔ InformationD1: opposées réactives 2/4 systèmes réservés.
- BoxCounting ↔ LZ76_Witness: opposées réactives 4/4 systèmes réservés.
- BoxCounting ↔ SpectralDimensionBruteInfo: opposées réactives 3/4 systèmes réservés.
- BoxCounting ↔ Hurst: opposées réactives 2/4 systèmes réservés.
- BoxCounting ↔ SampleEn: opposées réactives 4/4 systèmes réservés.
- BoxCounting ↔ MaxLyapunov: opposées réactives 2/4 systèmes réservés.
- BoxCounting ↔ MultifractalDeltaAlpha: opposées réactives 3/4 systèmes réservés.
- DFA_Dim ↔ PermutationEntropy: opposées réactives 2/4 systèmes réservés.
- DFA_Dim ↔ InformationD1: opposées réactives 3/4 systèmes réservés.
- DFA_Dim ↔ LZ76_Witness: opposées réactives 2/4 systèmes réservés.
- DFA_Dim ↔ Hurst: opposées réactives 4/4 systèmes réservés.
- DFA_Dim ↔ SampleEn: opposées réactives 2/4 systèmes réservés.
- DFA_Dim ↔ MaxLyapunov: opposées réactives 2/4 systèmes réservés.
- DFA_Dim ↔ MultifractalDeltaAlpha: opposées réactives 3/4 systèmes réservés.
- PermutationEntropy ↔ SpectralBeta: opposées réactives 2/4 systèmes réservés.
- PermutationEntropy ↔ SpectralR2: opposées réactives 2/4 systèmes réservés.
- InformationD1 ↔ GraphDimension: opposées réactives 2/4 systèmes réservés.
- LevinaBickel ↔ SpectralDimensionBruteInfo: opposées réactives 2/4 systèmes réservés.
- LevinaBickel ↔ Hurst: opposées réactives 2/4 systèmes réservés.

## Lecture

- Réactions conditionnelles confirmées: plusieurs C2 (Higuchi/Katz/Petrosian/Sevcik) changent de signe selon système, consensus indéterminé; les forcer dans une moyenne effacerait l’information.
- Motif utile candidat: paires opposées, surtout BoxCounting/DFA_Dim contre LZ76/SampleEn/Hurst/InformationD1. Descriptif seulement, pas verdict.
- Sensibilité/lead-lag: onset précoce dans un système ne prédit pas ordre réservé (rho 0.096). Cascade universelle non démontrée; ordre à calibrer par domaine/conditions déclarées.
- CorrelationD2 et SpectralDimension souvent absents selon conditions: absence est information de qualification, pas zéro.
- Effets standardisés parfois énormes pour champs discrets quand MAD intra-niveau=0: ne pas comparer magnitudes entre estimateurs; signes/onsets seulement pour portes.
- Synthétique seulement; référence4/T_log/régime/prédiction/causalité non démontrés.

Provenance: PROVENANCE.md; protocole gelé ddf260e2...; records.csv 288 batteries; effets.csv/json; resultats.json.
