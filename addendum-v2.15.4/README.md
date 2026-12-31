# Addendum v2.15.4 — question sélections

**Verdict d'abord.** Le nombre de sélections mesure la queue de la
distribution des proportions opposées en calibration, pas la qualité
de la reproduction réservée, qui ne porte que sur les paires déjà
sélectionnées (proportion opposée pondérée en calibration 0,85 à
0,89, réservée 0,83 à 0,90). Vélo 19 et aéroports 15 ont une queue
au-dessus de 0,75 réellement plus mince (q95 proportion_cal 0,69 et
0,68 contre 0,94 WISDM, 0,90 MotionSense) ; le N_min gelé différent
(20 MotionSense, 40 WISDM, 60 ensuite) gonfle les comptes anciens
(MotionSense 111 → 20 à N_min commun 60). Aucune porte déplacée,
aucun terrain recyclé en PASS, aucune intégration. Monolithe 2.15.0
et théorie C1–C8 inchangés. Référence 4, T_log loi, régime et
prédiction non démontrés.

Contenu : RAPPORT_QUESTION_SELECTIONS.md, protocole gelé
`102e6216…`, script d'analyse, résultats, synthèse CSV. Données
tierces non redistribuées ; seuls les dérivés déjà publiés sont
relus. MIT code/textes originaux seulement.

# Addendum v2.15.4 — selections question (EN)

**Verdict first.** The selection count measures the tail of the
calibration opposed-proportion distribution, not held-out
reproduction quality, which only covers already-selected pairs
(weighted calibration opposed proportion 0.85–0.89, held-out
0.83–0.90). Bikeshare 19 and airports 15 have a genuinely thinner
tail above 0.75 (q95 calibration proportion 0.69 and 0.68 against
0.94 WISDM, 0.90 MotionSense); the differing frozen N_min (20
MotionSense, 40 WISDM, 60 afterwards) inflates older counts
(MotionSense 111 → 20 at common N_min 60). No gate moved, no terrain
recycled as PASS, no integration. Monolith 2.15.0 and C1–C8 theory
unchanged. Reference 4, T_log law, regime and prediction not
demonstrated.
