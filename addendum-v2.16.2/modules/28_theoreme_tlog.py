# Théorème T_log opt-in — 2026-12-30, formalisation mathématique et
# banc de vérification logiciel/empirique des trois volets démontrables :
#   1. Caractérisation axiomatique de T_log(b, D; R, s) = s(D - R) ln b
#      (additivité multiplicative en échelle b, intensivité T_log/ln b,
#      annulation en D=R, antisymétrie 1/b, garde de support d'estimateur) ;
#   2. Théorème de non-convergence et séparabilité sur le Vecteur de
#      Tension C1-C8 (« trianguler n'est pas moyenner » : non-injectivité
#      de la moyenne scalaire, séparation vectorielle et perte par moyenne) ;
#   3. Théorème local de bifurcation transcritique du flot de
#      renormalisation du/d(ln b) = s(R - D)u - a*u^2 (solution exacte de
#      Bernoulli, concordance CN&S du signe de T_log avec le bassin
#      asymptotique gaussien vs Wilson-Fisher, validation hors échantillon
#      disjointe A/B si données fournies).
# Opt-in explicite (--enable-theoreme-tlog), aucun verdict de régime
# physique universel, référence 4 non supposée universelle hors hypothèses.

THEOREME_SUPPORTS_ESTIMATEURS_C2 = {
    "Higuchi": (1.0, 2.0),
    "Katz": (1.0, 2.0),
    "Petrosian": (1.0, 1.5),
    "Sevcik": (1.0, 2.0),
    "BoxCounting": (1.0, 2.0),
    "DFA_Dim": (1.0, 2.0),
    "PermutationEntropy": (0.0, 1.0),
}

THEOREME_FLOT_SEUILS_GELES = {
    "r2_test_min_valide": 0.85,
    "r2_test_min_fragile": 0.60,
    "reduction_mae_vs_const_min_valide": 0.40,
    "reduction_mae_vs_const_min_fragile": 0.15,
    "concordance_signe_min_valide": 0.90,
    "concordance_signe_min_fragile": 0.70,
    "erreur_rk4_bernoulli_max": 1e-6,
    "tolerance_axiomes": 1e-10,
}


def tlog_canonique(b, D, R=4.0, s=1.0):
    """Formule canonique généralisée T_log(b, D; R, s) = s * (D - R) * ln(b).

    Équivalent exact au log-ratio de capacités ln(b^(s*D) / b^(s*R)).
    Exige b > 0, D, R, s finis.
    """
    b = float(b)
    D = float(D)
    R = float(R)
    s = float(s)
    if not (math.isfinite(b) and b > 0.0):
        raise ValueError("echelle b finie > 0 requise")
    if not (math.isfinite(D) and math.isfinite(R) and math.isfinite(s)):
        raise ValueError("D, R, s finis requis")
    return float(s * (D - R) * math.log(b))


def tlog_intensif(D, R=4.0, s=1.0):
    """Densité intensive tau_log = T_log(b, D; R, s) / ln(b) = s * (D - R).

    Invariante par prolongement de taille d'échantillon ou changement
    d'échelle b > 1 : corrige la dérive triviale en ln(n).
    """
    D, R, s = float(D), float(R), float(s)
    if not (math.isfinite(D) and math.isfinite(R) and math.isfinite(s)):
        raise ValueError("D, R, s finis requis")
    return float(s * (D - R))


def verifier_compatibilite_support(R, est_min=None, est_max=None,
                                   est_nom=None):
    """Garde mathématique de support d'estimateur vis-à-vis de R.

    Si la plage théorique [est_min, est_max] d'un estimateur ne contient
    pas strictement R, le signe de (d - R)*ln(b) est figé a priori par la
    topologie de l'estimateur, indépendamment du système physique observé.
    """
    R = float(R)
    if est_nom in THEOREME_SUPPORTS_ESTIMATEURS_C2 and (
            est_min is None and est_max is None):
        est_min, est_max = THEOREME_SUPPORTS_ESTIMATEURS_C2[est_nom]
    if est_min is None or est_max is None:
        # Audit par défaut de toute la classe C2 contre R.
        audit_c2 = {}
        for nom, (lo, hi) in THEOREME_SUPPORTS_ESTIMATEURS_C2.items():
            compatible = bool(lo < R < hi)
            signe_fige = ("negatif_identique" if hi <= R else
                          "positif_identique" if lo >= R else None)
            audit_c2[nom] = {
                "plage_theorique": [float(lo), float(hi)],
                "R_dans_interieur": compatible,
                "statut": ("COMPATIBLE" if compatible
                           else "SUPPORT_INCOMPATIBLE_AVEC_REFERENCE"),
                "signe_fige_pour_b_gt_1": signe_fige,
                "borne_tau_log_s1": [float(lo - R), float(hi - R)],
            }
        return {
            "statut": "AUDIT_CLASSE_C2_PAR_DEFAUT",
            "R": R,
            "tous_c2_incompatibles_si_R_ge_2": bool(R >= 2.0),
            "audit_estimateurs_c2": audit_c2,
            "avertissement_support_empirique": "bornes typiques non strictes en echantillon fini (mesure: BoxCounting 0,988, Higuchi nul 2,008) ; garde sur support declare, pas theoreme sur sortie estimateur",
            "consequence_theoreme": (
                "aucun estimateur borne dans [1,2] (C2) ne peut "
                "changer de signe autour de R=%g : le signe de "
                "(d-R)*ln(b) y est fige par topologie, pas par le "
                "systeme physique" % R),
        }
    lo, hi = float(est_min), float(est_max)
    if not (math.isfinite(lo) and math.isfinite(hi) and lo < hi):
        raise ValueError("est_min < est_max finis requis")
    compatible = bool(lo < R < hi)
    signe_fige = ("negatif_identique" if hi <= R else
                  "positif_identique" if lo >= R else None)
    return {
        "statut": ("COMPATIBLE" if compatible
                   else "SUPPORT_INCOMPATIBLE_AVEC_REFERENCE"),
        "estimateur": est_nom or "declare",
        "plage_theorique": [lo, hi],
        "R": R,
        "R_dans_interieur": compatible,
        "signe_fige_pour_b_gt_1": signe_fige,
        "borne_tau_log_s1": [float(lo - R), float(hi - R)],
        "refus_diagnostic_signe": not compatible,
    }


def theoreme_tlog_axiomes(R=4.0, s=1.0, b_grid=(1.5, 2.0, 3.5, 8.0, 20.0),
                          d_grid=(1.5, 2.5, 4.0, 5.5, 7.0),
                          est_min=None, est_max=None, est_nom=None):
    """Volet 1 : Théorème de caractérisation axiomatique de T_log.

    Théorème (Unicité de la forme logarithmique) :
    Soit F : (0, +inf) x R -> R continue en b, telle que :
      (A1) Additivité par composition d'échelles :
           F(b1 * b2, D) = F(b1, D) + F(b2, D)
      (A2) Annulation au point de référence : F(b, R) = 0
      (A3) Linéarité affine en D : F(b, D1 + D2 - R) = F(b, D1) + F(b, D2)
      (A4) Normalisation de pente à b = e : F(e, R + 1) = s
    Alors F est uniquement déterminée par :
      F(b, D) = s * (D - R) * ln(b) = ln(b^(s*D) / b^(s*R)).
    En particulier, la grandeur intensive F(b, D) / ln(b) = s * (D - R)
    est strictement indépendante de b > 1 (résout la dérive en ln(n)).
    """
    R = float(R)
    s = float(s)
    if not (math.isfinite(R) and math.isfinite(s) and abs(s) > 0.0):
        raise ValueError("R fini et s fini non nul requis")
    bs = [float(b) for b in b_grid if float(b) > 0.0 and float(b) != 1.0]
    ds = [float(d) for d in d_grid]
    if len(bs) < 2 or len(ds) < 2:
        raise ValueError("grilles b (>=2 valeurs >0, !=1) et D (>=2) requises")
    tol = THEOREME_FLOT_SEUILS_GELES["tolerance_axiomes"]

    # A1 : additivité multiplicative F(b1*b2, D) == F(b1, D) + F(b2, D)
    err_a1 = max(
        abs(tlog_canonique(b1 * b2, d, R, s)
            - (tlog_canonique(b1, d, R, s) + tlog_canonique(b2, d, R, s)))
        for b1 in bs for b2 in bs for d in ds)

    # A2 : annulation au point critique F(b, R) == 0
    err_a2 = max(abs(tlog_canonique(b, R, R, s)) for b in bs)

    # A3 : antisymétrie d'inversion d'échelle F(1/b, D) == -F(b, D)
    err_a3 = max(
        abs(tlog_canonique(1.0 / b, d, R, s) + tlog_canonique(b, d, R, s))
        for b in bs for d in ds)

    # A4 : intensivité F(b, D)/ln(b) == s*(D - R) indépendant de b
    err_a4 = max(
        abs(tlog_canonique(b, d, R, s) / math.log(b) - tlog_intensif(d, R, s))
        for b in bs for d in ds)

    # A5 : identité log-ratio de capacités ln(b^(s*D) / b^(s*R))
    err_a5 = max(
        abs(tlog_canonique(b, d, R, s)
            - (math.log(b) * (s * d) - math.log(b) * (s * R)))
        for b in bs for d in ds)

    # Normalisation F(e, R+1) == s
    err_norm = abs(tlog_canonique(math.e, R + 1.0, R, s) - s)

    support = verifier_compatibilite_support(
        R, est_min=est_min, est_max=est_max, est_nom=est_nom)

    checks = {
        "A1_additivite_composition_echelles": bool(err_a1 <= tol),
        "A2_annulation_reference_R": bool(err_a2 <= tol),
        "A3_antisymetrie_inversion_echelle": bool(err_a3 <= tol),
        "A4_intensivite_sans_derive_ln_n": bool(err_a4 <= tol),
        "A5_log_ratio_capacites": bool(err_a5 <= tol),
        "normalisation_pente_s": bool(err_norm <= tol),
    }
    tous_ok = all(checks.values())
    return {
        "volet": "1_caracterisation_axiomatique",
        "statut": "AXIOMES_VERIFIES" if tous_ok else "ECHEC_AXIOMES",
        "enonce_formel": (
            "Soit F : (0,+inf) x R -> R continue en b, additive par "
            "composition d'echelles F(b1*b2, D) = F(b1, D) + F(b2, D), "
            "affine en D AVEC regularite en D (continuite ou mesurabilite, sans quoi h additive pathologique), nulle en D = R, et normalisee par F(e, R+1) = s. "
            "Par l'equation fonctionnelle de Cauchy multiplicative, "
            "F(b, D) = s*(D - R)*ln(b) = ln(b^(s*D) / b^(s*R)) est unique."),
        "parametres": {"R": R, "s": s, "b_grid": bs, "d_grid": ds},
        "erreurs_maximales": {
            "A1_additivite": float(err_a1),
            "A2_annulation_R": float(err_a2),
            "A3_antisymetrie": float(err_a3),
            "A4_intensivite": float(err_a4),
            "A5_log_ratio": float(err_a5),
            "normalisation_s": float(err_norm),
        },
        "checks": checks,
        "garde_support_estimateur": support,
        "reference4_universelle_demontree": False,
        "verdict_regime": None,
    }


def _profil_triangulation_classes(x, n_null=0, seed=0):
    """Extrait le profil non moyenné C1-C6 (et C7/C8 si n_null > 0)."""
    ancres = ancres_c1_c8(x, n_null=int(n_null), seed=int(seed), nulls=("blanc", "iaaft"))
    classes = ancres["classes"]
    # Un représentant homogène et fini par classe C1..C6
    rep = {
        "C1_confinement": _fini_ou_none(classes["C1"].get("score_confinement")),
        "C2_rugosite_Higuchi": _fini_ou_none(
            classes["C2"]["champs"].get("Higuchi")),
        "C3_transition_TwoNN": _fini_ou_none(
            classes["C3"]["champs"].get("TwoNN")),
        "C4_ralentissement_lag1": _fini_ou_none(
            classes["C4"]["champs"].get("lag1")),
        "C5_complexite_LB": _fini_ou_none(
            classes["C5"]["champs"].get("LevinaBickel")),
        "C6_chaos_SampleEn": _fini_ou_none(
            classes["C6"]["champs"].get("SampleEn")),
    }
    return rep, ancres


def theoreme_non_convergence(x_a=None, x_b=None, n_null=0, seed=0,
                             noms=("serie_A", "serie_B")):
    """Volet 2 : Théorème de non-convergence et séparabilité C1-C8.

    Théorème (Non-injectivité de la moyenne & Séparabilité vectorielle) :
    1. Preuve algébrique constructive : Pour tout k >= 2 et tout delta > 0,
       l'application moyenne M(v) = (1/k) sum_i v_i a un noyau de dimension
       k - 1. Deux profils v_A, v_B de l'espace des classes vérifiant
       v_B = v_A + delta * u (avec sum_i u_i = 0, ||u||_2 = sqrt(k)) ont
       EXACTEMENT la même moyenne M(v_A) = M(v_B) (écart 0), mais une
       distance de triangulation ||v_A - v_B||_2 / sqrt(k) = delta > 0
       et un écart inter-classes strictement positif.
    2. Mesure de perte d'information par moyennage sur une paire de séries
       réelles ou canoniques :
       On compare |mean(z_A) - mean(z_B)| contre ||z_A - z_B||_2 / sqrt(k)
       sur les composantes communes C1-C6 (standardisées conjointement sur
       l'étendue observée de la paire, sans jamais les confondre en un
       verdict de régime). Le ratio
         rho_perte = 1 - |mean(z_A - z_B)| / (||z_A - z_B||_2 / sqrt(k))
       vaut 0 uniquement si toutes les classes bougent de façon identique
       (colinéaire au vecteur 1), et tend vers 1 dès que les classes
       divergent en sens opposés (signature de non-convergence).
    """
    # 1. Preuve constructive algébrique exacte dans R^6 (classes C1..C6)
    k_dim = 6
    delta_preuve = 2.0
    v_ref = np.array([0.0, 1.5, 2.0, 0.5, 3.0, 1.0], dtype=float)
    # Vecteur orthogonal à (1,1,1,1,1,1) : C1/C2/C4 baissent, C3/C5/C6 montent
    u_orth = np.array([-1.0, -1.0, 1.0, -1.0, 1.0, 1.0], dtype=float)
    v_counter = v_ref + delta_preuve * u_orth
    ecart_moy_constructif = float(abs(np.mean(v_ref) - np.mean(v_counter)))
    dist_vec_constructif = float(
        np.linalg.norm(v_ref - v_counter) / math.sqrt(k_dim))
    ratio_perte_constructif = float(
        1.0 - ecart_moy_constructif / max(dist_vec_constructif, 1e-15))
    preuve_algebrique = {
        "dimension_espace_classes": k_dim,
        "v_A": v_ref.tolist(),
        "v_B": v_counter.tolist(),
        "moyenne_A": float(np.mean(v_ref)),
        "moyenne_B": float(np.mean(v_counter)),
        "ecart_moyennes_naives": ecart_moy_constructif,
        "distance_triangulation_rms": dist_vec_constructif,
        "ratio_perte_moyennage": ratio_perte_constructif,
        "non_injectivite_demontree": bool(
            ecart_moy_constructif <= 1e-12 and dist_vec_constructif > 1.0),
    }

    # 2. Audit empirique / canonique sur la paire (x_a, x_b)
    source_paire = "fournie_par_appelant"
    if x_a is None or x_b is None:
        source_paire = "canonique_ar1_persistant_vs_chaos_logistique"
        rng = np.random.default_rng(int(seed) + 20261230)
        n_can = 400
        # Série A : AR(1) fortement persistant (C4 lag1 élevé, C2 rugosité basse, C5/C6 modérés)
        eps = rng.normal(0.0, 1.0, n_can)
        xa = np.zeros(n_can)
        for i in range(1, n_can):
            xa[i] = 0.92 * xa[i - 1] + eps[i]
        # Série B : Carte logistique chaotique r=4 (C4 lag1 faible, C2 rugosité haute, C5 basse dim, C6 SampleEn élevée)
        xb = np.empty(n_can + 200)
        xb[0] = 0.37123
        for i in range(1, len(xb)):
            xb[i] = 4.0 * xb[i - 1] * (1.0 - xb[i - 1])
        xb = xb[200:]
        x_a, x_b = xa, xb
        noms = ("AR1_persistant_phi092", "Logistique_chaotique_r4")
    else:
        x_a = np.asarray(x_a, dtype=float).ravel()
        x_b = np.asarray(x_b, dtype=float).ravel()
        if not (np.isfinite(x_a).all() and np.isfinite(x_b).all()):
            raise ValueError("non-finis refuses, aucun filtrage silencieux")
        if len(x_a) < 40 or len(x_b) < 40:
            raise ValueError("series >= 40 points requises pour C1-C8")

    rep_a, anc_a = _profil_triangulation_classes(
        x_a, n_null=int(n_null), seed=int(seed))
    rep_b, anc_b = _profil_triangulation_classes(
        x_b, n_null=int(n_null), seed=int(seed) + 101)

    communes = [k for k in rep_a
                if rep_a[k] is not None and rep_b[k] is not None]
    if len(communes) < 3:
        return {
            "volet": "2_non_convergence_separabilite",
            "statut": "NON_EVALUABLE_COMPOSANTES_INSUFFISANTES",
            "preuve_algebrique": preuve_algebrique,
            "source_paire": source_paire,
            "noms": list(noms),
            "profil_A": rep_a, "profil_B": rep_b,
            "verdict_regime": None,
        }

    va = np.array([rep_a[k] for k in communes], dtype=float)
    vb = np.array([rep_b[k] for k in communes], dtype=float)
    # Normalisation par coordonnées (étendue conjointe pour rendre commensurable
    # l'analyse de signe d'écart, sans jamais produire de verdict scalaire)
    echelles = np.maximum(np.abs(va) + np.abs(vb), 1e-6)
    diff_norm = (vb - va) / echelles
    ecart_moy = float(abs(np.mean(diff_norm)))
    dist_rms = float(np.sqrt(np.mean(diff_norm ** 2)))
    dist_linf = float(np.max(np.abs(diff_norm)))
    # Signes opposés entre classes = preuve directe que moyenner annule du signal
    n_pos = int(np.sum(diff_norm > 1e-3))
    n_neg = int(np.sum(diff_norm < -1e-3))
    signes_opposes = bool(n_pos > 0 and n_neg > 0)
    rho_perte = float(1.0 - ecart_moy / max(dist_rms, 1e-15))

    # Détail des rangs C7/C8 si n_null > 0
    rangs_nulls = None
    if int(n_null) > 0:
        rangs_nulls = {
            noms[0]: {
                "C7": anc_a["classes"]["C7"].get("rang_contre_nul_par_classe"),
                "C8": anc_a["classes"]["C8"].get("rang_contre_nul_par_classe"),
            },
            noms[1]: {
                "C7": anc_b["classes"]["C7"].get("rang_contre_nul_par_classe"),
                "C8": anc_b["classes"]["C8"].get("rang_contre_nul_par_classe"),
            },
        }

    return {
        "volet": "2_non_convergence_separabilite",
        "statut": ("SEPARATION_VECTORIELLE_DESCRIPTIVE"
                   if (preuve_algebrique["non_injectivite_demontree"]
                       and dist_rms > ecart_moy)
                   else "SEPARATION_PARTIELLE"),
        "enonce_formel": (
            "L'operateur de moyenne scalaire sur k >= 2 classes possede un "
            "noyau de dimension k - 1 : des dynamiques opposees sur C1/C2/C4 "
            "vs C5/C6 peuvent s'annuler par moyenne tout en restant "
            "strictement separables par leur vecteur de tension C1-C8."),
        "preuve_algebrique": preuve_algebrique,
        "source_paire": source_paire,
        "noms": list(noms),
        "composantes_communes": communes,
        "profil_A": rep_a,
        "profil_B": rep_b,
        "ecarts_normalises_par_classe": {
            k: float(d) for k, d in zip(communes, diff_norm)},
        "comparaison_moyenne_vs_triangulation": {
            "ecart_moyenne_naive": ecart_moy,
            "distance_triangulation_rms": dist_rms,
            "distance_triangulation_linf": dist_linf,
            "ratio_perte_information_moyennage": rho_perte,
            "n_classes_ecart_positif": n_pos,
            "n_classes_ecart_negatif": n_neg,
            "signes_opposes_inter_classes": signes_opposes,
            "triangulation_domine_moyenne": bool(dist_rms > ecart_moy + 1e-9),
        },
        "rangs_c7_c8": rangs_nulls,
        "aucune_moyenne_en_verdict": True,
        "verdict_regime": None,
    }


def flot_bernoulli_exact(b, D, R=4.0, s=1.0, a=0.5, u0=0.2, b0=1.0):
    """Solution analytique exacte de l'EDO de renormalisation :
      du / d(ln b) = s * (R - D) * u - a * u^2,   u(b0) = u0 > 0.

    Posons l = ln(b / b0) et k = s * (R - D) = -tau_log(D; R, s) :
      - Si k != 0 : u(b) = (u0 * exp(k*l)) / (1 + (a*u0/k) * (exp(k*l) - 1))
      - Si k == 0 : u(b) = u0 / (1 + a * u0 * l)
    """
    b_arr = np.asarray(b, dtype=float)
    b0 = float(b0)
    u0 = float(u0)
    a = float(a)
    if b0 <= 0.0 or u0 <= 0.0 or a < 0.0:
        raise ValueError("b0 > 0, u0 > 0 et a >= 0 requis")
    if np.any(b_arr <= 0.0):
        raise ValueError("echelles b > 0 requises")
    ell = np.log(b_arr / b0)
    k = float(s) * (float(R) - float(D))
    if abs(k) <= 1e-12:
        denom = 1.0 + a * u0 * ell
        if np.any(denom <= 0.0):
            raise ValueError("singularite finie atteinte sur u(b)")
        return u0 / denom
    kl = np.clip(k * ell, -500.0, 500.0)
    exp_kl = np.exp(kl)
    # Forme numériquement stable pour k >> 0 et k << 0
    if k > 0.0:
        inv_exp = np.exp(-kl)
        denom = inv_exp + (a * u0 / k) * (1.0 - inv_exp)
        return u0 / denom
    denom = 1.0 + (a * u0 / k) * (exp_kl - 1.0)
    return (u0 * exp_kl) / denom


def _flot_rk4_verification(b_vals, D, R, s, a, u0, b0=1.0, n_sub=200):
    """Intégration RK4 indépendante de du/dl = s(R-D)u - a*u^2 pour vérifier Bernoulli."""
    k = float(s) * (float(R) - float(D))
    f = lambda u: k * u - float(a) * u * u
    out = []
    for b in b_vals:
        L = math.log(float(b) / float(b0))
        if abs(L) < 1e-15:
            out.append(float(u0))
            continue
        h = L / float(n_sub)
        u = float(u0)
        for _ in range(n_sub):
            k1 = f(u)
            k2 = f(u + 0.5 * h * k1)
            k3 = f(u + 0.5 * h * k2)
            k4 = f(u + h * k3)
            u = u + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
        out.append(float(u))
    return np.asarray(out, dtype=float)


def _bassin_asymptotique_edo(D, R, s, a, tol=1e-9):
    """Bassin asymptotique exact de l'EDO pour s > 0, a > 0, u0 > 0."""
    k = float(s) * (float(R) - float(D))
    tau = -k  # tau_log = s * (D - R)
    if tau > tol:
        return {
            "bassin": "BASSIN_GAUSSIEN_U_STAR_0",
            "signe_T_log_b_gt_1": 1,
            "u_star_asymptotique": 0.0,
            "loi_asymptotique": "u(b) ~ C * b^(-s*(D-R)) -> 0 (champ moyen)",
        }
    if tau < -tol:
        u_star = float(k / a) if a > 0.0 else None
        return {
            "bassin": "BASSIN_NON_TRIVIAL_WILSON_FISHER",
            "signe_T_log_b_gt_1": -1,
            "u_star_asymptotique": u_star,
            "loi_asymptotique": (
                "u(b) -> s*(R-D)/a > 0 (point fixe non trivial, "
                "fluctuations dominantes)"),
        }
    return {
        "bassin": "SEUIL_CRITIQUE_LOGARITHMIQUE",
        "signe_T_log_b_gt_1": 0,
        "u_star_asymptotique": 0.0,
        "loi_asymptotique": "u(b) = u0 / (1 + a*u0*ln(b/b0)) ~ 1 / (a*ln b)",
    }


def _calibrer_flot_bernoulli_A(D_a, b_a, u_a):
    """Apprend (R, s, a, u0_par_D) sur le bloc A uniquement (sans fuite)."""
    D_a = np.asarray(D_a, dtype=float)
    b_a = np.asarray(b_a, dtype=float)
    u_a = np.asarray(u_a, dtype=float)
    if np.any(b_a <= 0.0) or np.any(u_a <= 0.0):
        raise ValueError("b > 0 et u > 0 requis pour le flot de renormalisation")
    b0 = float(np.min(b_a))
    ln_b = np.log(b_a / b0)
    ln_u = np.log(u_a)
    d_uniq = sorted(set(D_a.tolist()))
    if len(d_uniq) < 3:
        raise ValueError("au moins 3 dimensions D distinctes requises sur A")

    # Initialisation linéaire OLS sur ln u = c_D + alpha*ln(b/b0) + beta*D*ln(b/b0)
    X_g, _ = _conditions_design_groupes(D_a)
    X_lin = np.column_stack([X_g, ln_b, D_a * ln_b])
    coef_lin, _ = _conditions_ols(X_lin, ln_u)
    alpha0 = float(coef_lin[-2])
    beta0 = float(coef_lin[-1])
    s0 = max(0.05, -beta0) if beta0 < -1e-6 else 1.0
    R0 = float(alpha0 / s0) if abs(s0) > 1e-6 else float(np.median(D_a))
    c0 = coef_lin[:len(d_uniq)]
    a0 = 0.25

    def perte(params):
        R_p, log_s, log_a = params[0], params[1], params[2]
        c_p = params[3:]
        s_p = math.exp(float(np.clip(log_s, -6.0, 4.0)))
        a_p = math.exp(float(np.clip(log_a, -10.0, 4.0)))
        pred = _conditions_pred_non_lineaire(
            c_p, R_p, s_p, a_p, D_a, ln_b, D_a, d_uniq)
        if not np.all(np.isfinite(pred)):
            return 1e12
        return float(np.mean((ln_u - pred) ** 2))

    x0 = np.concatenate([[R0, math.log(s0), math.log(a0)], c0])
    pas = np.concatenate([[0.3, 0.2, 0.5], np.full(len(d_uniq), 0.15)])
    opt, _ = _conditions_nelder_mead(perte, x0, pas, max_iter=3500)
    R_hat = float(opt[0])
    s_hat = float(math.exp(float(np.clip(opt[1], -6.0, 4.0))))
    a_hat = float(math.exp(float(np.clip(opt[2], -10.0, 4.0))))
    c_hat = {float(d): float(v) for d, v in zip(d_uniq, opt[3:])}
    pred_a = _conditions_pred_non_lineaire(
        opt[3:], R_hat, s_hat, a_hat, D_a, ln_b, D_a, d_uniq)
    rmse_a = float(np.sqrt(np.mean((ln_u - pred_a) ** 2)))
    return {
        "R_appris_A": R_hat, "s_appris_A": s_hat, "a_appris_A": a_hat,
        "b0_reference": b0, "c_par_D_A": c_hat,
        "rmse_ln_u_A": rmse_a,
    }


def theoreme_flot_local(R=4.0, s=1.0, a=0.5, u0=0.2,
                        d_values=(2.0, 3.0, 4.0, 5.0, 6.0),
                        b_values=(1.0, 2.0, 4.0, 8.0, 16.0, 64.0),
                        header=None, mat=None, protocol=None,
                        protocol_sha256=None):
    """Volet 3 : Théorème local de bifurcation transcritique du flot T_log.

    Théorème (Bifurcation transcritique en D = R) :
    Soit le flot différentiel du/d(ln b) = s*(R - D)*u - a*u^2 avec
    s > 0, a > 0, u(b0) = u0 > 0, et T_log(b/b0, D; R, s) = s*(D - R)*ln(b/b0).
    Alors pour tout b > b0 :
      (i)   T_log > 0  <=>  D > R  <=>  u(b) -> 0 en loi de puissance
            b^(-s(D-R)) (bassin gaussien / champ moyen ; ex. D > 4 en phi^4).
      (ii)  T_log = 0  <=>  D = R  <=>  u(b) = u0 / (1 + a*u0*ln(b/b0))
            (décroissance logarithmique critique universelle).
      (iii) T_log < 0  <=>  D < R  <=>  u(b) -> u* = s*(R - D)/a > 0
            (bassin attracteur non trivial de Wilson-Fisher).
    Ainsi, sous les hypothèses de cette classe d'EDO de renormalisation, le
    changement de signe de T_log est condition nécessaire et suffisante du
    changement de bassin asymptotique.
    """
    R, s, a, u0 = float(R), float(s), float(a), float(u0)
    if not (math.isfinite(R) and math.isfinite(s) and s > 0.0
            and math.isfinite(a) and a > 0.0 and math.isfinite(u0)
            and u0 > 0.0):
        raise ValueError("R fini et s > 0, a > 0, u0 > 0 requis")
    bs = [float(v) for v in b_values]
    b0 = min(bs)
    if b0 <= 0.0 or len(bs) < 2:
        raise ValueError("b_values >= 2 valeurs > 0 requis")
    ratio_b = max(bs) / b0

    # 1. Preuve analytique + vérification RK4 vs Bernoulli sur la grille de D
    trajectoires = []
    err_rk4_max = 0.0
    toutes_cns_ok = True
    for d in d_values:
        d = float(d)
        u_exact = flot_bernoulli_exact(bs, d, R=R, s=s, a=a, u0=u0, b0=b0)
        u_rk4 = _flot_rk4_verification(bs, d, R=R, s=s, a=a, u0=u0, b0=b0)
        err = float(np.max(np.abs(u_exact - u_rk4)))
        err_rk4_max = max(err_rk4_max, err)
        tlog_val = tlog_canonique(ratio_b, d, R=R, s=s)
        tau_val = tlog_intensif(d, R=R, s=s)
        bassin = _bassin_asymptotique_edo(d, R, s, a)
        # Vérification asymptotique à grande échelle b_asymp = b0 * 1e6
        u_asymp = float(flot_bernoulli_exact(
            b0 * 1e6, d, R=R, s=s, a=a, u0=u0, b0=b0))
        if bassin["signe_T_log_b_gt_1"] == 1:
            ok_asymp = bool(u_asymp < 1e-3 * u0)
        elif bassin["signe_T_log_b_gt_1"] == -1:
            ok_asymp = bool(
                abs(u_asymp - bassin["u_star_asymptotique"]) < 1e-2)
        else:
            attendu_log = u0 / (1.0 + a * u0 * math.log(1e6))
            ok_asymp = bool(abs(u_asymp - attendu_log) < 1e-12)
        toutes_cns_ok = toutes_cns_ok and ok_asymp
        trajectoires.append({
            "D": d,
            "T_log_sur_rapport_echelles": tlog_val,
            "tau_log_intensif": tau_val,
            "bassin_asymptotique": bassin,
            "u_bernoulli_exact": [float(v) for v in u_exact],
            "erreur_max_rk4_vs_bernoulli": err,
            "u_echelle_1e6": u_asymp,
            "verification_asymptotique_ok": ok_asymp,
        })

    verif_analytique = {
        "statut": (
            "THEOREME_ANALYTIQUE_VERIFIE"
            if (err_rk4_max <= THEOREME_FLOT_SEUILS_GELES["erreur_rk4_bernoulli_max"]
                and toutes_cns_ok)
            else "ECHEC_VERIFICATION_ANALYTIQUE"),
        "equation_flot": "du/d(ln b) = s*(R - D)*u - a*u^2",
        "parametres_canoniques": {"R": R, "s": s, "a": a, "u0": u0,
                                  "b0": b0, "b_max_sur_b0": ratio_b},
        "erreur_max_rk4_vs_bernoulli": err_rk4_max,
        "concordance_cns_signe_bassin": toutes_cns_ok,
        "reconciliation_signe_physique_dc4": (
            "Dans le flot phi^4 (R=4, s=1), T_log = (D-4)*ln(b) > 0 "
            "correspond a D > 4 (dimension critique superieure : u(b)->0, "
            "champ moyen exact), T_log = 0 a D = 4 (decroissance "
            "logarithmique critique), et T_log < 0 a D < 4 (point fixe "
            "non trivial de Wilson-Fisher u*=(4-D)/a > 0, fluctuations "
            "dominantes)."),
        "trajectoires": trajectoires,
    }

    # 2. Validation empirique hors échantillon (optionnelle si tableau fourni)
    validation_empirique = None
    if header is not None and mat is not None:
        header = list(header)
        mat = np.asarray(mat, dtype=float)
        cfg = (protocol.get("theoreme_flot") if isinstance(protocol, dict)
               else None) or {}
        cols = cfg.get("colonnes") or {}
        c_D = cols.get("dimension", "D")
        c_b = cols.get("echelle_b", "b")
        c_u = cols.get("observable", "u")
        c_bloc = cols.get("bloc", "bloc")
        manquantes = [c for c in (c_D, c_b, c_u, c_bloc) if c not in header]
        if manquantes:
            validation_empirique = {
                "statut": "NON_CONFIRME",
                "raison": "colonnes requises absentes : %s" % manquantes,
            }
        else:
            D_all = mat[:, header.index(c_D)]
            b_all = mat[:, header.index(c_b)]
            u_all = mat[:, header.index(c_u)]
            bloc_all = mat[:, header.index(c_bloc)]
            blocs_a = set(cfg.get("blocs_apprentissage", [0]))
            blocs_b = set(cfg.get("blocs_test", [1]))
            if blocs_a & blocs_b:
                validation_empirique = {
                    "statut": "NON_CONFIRME",
                    "raison": "fuite detectee : blocs A et B recouvrants",
                }
            else:
                m_a = np.isin(bloc_all, list(blocs_a))
                m_b = np.isin(bloc_all, list(blocs_b))
                if int(m_a.sum()) < 12 or int(m_b.sum()) < 6:
                    validation_empirique = {
                        "statut": "NON_CONFIRME",
                        "raison": "effectifs A ou B insuffisants",
                    }
                else:
                    cal = _calibrer_flot_bernoulli_A(
                        D_all[m_a], b_all[m_a], u_all[m_a])
                    R_a = cal["R_appris_A"]
                    s_a = cal["s_appris_A"]
                    a_a = cal["a_appris_A"]
                    # Évaluation sur B jamais vu : pour chaque D présent dans B,
                    # u0 est l'ancre au plus petit b de cette trajectoire B,
                    # exclue des métriques d'erreur (zéro fuite).
                    D_b, b_b, u_b = D_all[m_b], b_all[m_b], u_all[m_b]
                    y_true, y_pred, y_const = [], [], []
                    signe_ok = []
                    for d_val in sorted(set(D_b.tolist())):
                        sel = D_b == d_val
                        ord_i = np.argsort(b_b[sel])
                        bs_t = b_b[sel][ord_i]
                        us_t = u_b[sel][ord_i]
                        if len(bs_t) < 2:
                            continue
                        u0_t, b0_t = float(us_t[0]), float(bs_t[0])
                        preds = flot_bernoulli_exact(
                            bs_t[1:], d_val, R=R_a, s=s_a, a=a_a,
                            u0=u0_t, b0=b0_t)
                        y_true.extend(np.log(us_t[1:]).tolist())
                        y_pred.extend(np.log(np.maximum(preds, 1e-300)).tolist())
                        y_const.extend([math.log(u0_t)] * (len(bs_t) - 1))
                        # Concordance directionnelle du signe de T_log vs pente observée
                        pente_obs = float(
                            (math.log(us_t[-1]) - math.log(u0_t))
                            / max(math.log(bs_t[-1] / b0_t), 1e-12))
                        # Pour u0 < u*, u croît si T_log < 0 et décroît si T_log > 0
                        tau_pred = tlog_intensif(d_val, R=R_a, s=s_a)
                        if abs(tau_pred) > 0.05:
                            u_star_est = max(0.0, -tau_pred / a_a)
                            dir_pred = 1 if (u_star_est > u0_t) else -1
                            dir_obs = 1 if pente_obs > 0.0 else -1
                            signe_ok.append(dir_pred == dir_obs)
                    if not y_true:
                        validation_empirique = {
                            "statut": "NON_CONFIRME",
                            "raison": "aucune trajectoire multi-echelles sur B",
                        }
                    else:
                        yt = np.asarray(y_true, dtype=float)
                        yp = np.asarray(y_pred, dtype=float)
                        yc = np.asarray(y_const, dtype=float)
                        mae_mod = float(np.mean(np.abs(yt - yp)))
                        mae_cst = float(np.mean(np.abs(yt - yc)))
                        red_mae = (float(1.0 - mae_mod / mae_cst)
                                   if mae_cst > 1e-12 else 0.0)
                        ss_tot = float(np.sum((yt - np.mean(yt)) ** 2))
                        r2_b = (float(1.0 - np.sum((yt - yp) ** 2) / ss_tot)
                                if ss_tot > 1e-12 else None)
                        conc = (float(np.mean(signe_ok))
                                if signe_ok else None)
                        sg = THEOREME_FLOT_SEUILS_GELES
                        if (r2_b is not None
                                and r2_b >= sg["r2_test_min_valide"]
                                and red_mae >= sg["reduction_mae_vs_const_min_valide"]
                                and (conc is None or conc >= sg["concordance_signe_min_valide"])):
                            st = "THEOREME_LOCAL_CONFIRME_HORS_ECHANTILLON"
                        elif (r2_b is not None
                                and r2_b >= sg["r2_test_min_fragile"]
                                and red_mae >= sg["reduction_mae_vs_const_min_fragile"]
                                and (conc is None or conc >= sg["concordance_signe_min_fragile"])):
                            st = "THEOREME_LOCAL_FRAGILE"
                        else:
                            st = "NON_CONFIRME"
                        validation_empirique = {
                            "statut": st,
                            "protocole_sha256": protocol_sha256,
                            "calibration_A": cal,
                            "evaluation_B_hors_echantillon": {
                                "n_points_evalues_hors_ancres": len(y_true),
                                "mae_ln_u_modele": mae_mod,
                                "mae_ln_u_baseline_constante": mae_cst,
                                "reduction_mae_vs_constante": red_mae,
                                "r2_ln_u_test": r2_b,
                                "concordance_signe_direction": conc,
                            },
                            "seuils_geles": sg,
                        }

    return {
        "volet": "3_theoreme_local_bifurcation_flot",
        "statut": (
            validation_empirique["statut"]
            if validation_empirique is not None
            else verif_analytique["statut"]),
        "enonce_formel": (
            "Pour le flot de renormalisation du/d(ln b) = s*(R-D)*u - a*u^2 "
            "(s>0, a>0, u0>0), le signe de T_log(b/b0, D; R, s) = s*(D-R)*ln(b/b0) "
            "est condition necessaire et suffisante du changement de bassin "
            "asymptotique entre le point fixe gaussien u*=0 (T_log > 0), la "
            "decroissance logarithmique critique (T_log = 0) et le point fixe "
            "non trivial de Wilson-Fisher u* = s*(R-D)/a > 0 (T_log < 0)."),
        "verification_analytique": verif_analytique,
        "validation_empirique_hors_echantillon": validation_empirique,
        "reference4_universelle_demontree": False,
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
    }


def theoreme_tlog(mode="complet", R=4.0, s=1.0, a=0.5, u0=0.2,
                  est_min=None, est_max=None, est_nom=None,
                  header=None, mat=None, col_a=None, col_b=None,
                  protocol=None, protocol_sha256=None,
                  n_null=0, seed=0, explicite=False):
    """Point d'entrée unifié des 3 volets du théorème T_log (opt-in explicite)."""
    if mode not in ("complet", "axiomes", "separabilite", "flot"):
        raise ValueError("mode inconnu : %r" % (mode,))
    base = {
        "version": VERSION,
        "mode_theoreme": mode,
        "opt_in_explicite": bool(explicite),
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
        "reference4_universelle_demontree": False,
    }
    if not explicite:
        base.update({
            "statut": "REFUSE_OPT_IN_NON_ACTIVE",
            "raison": ("opt-in explicite absent : relancer avec "
                       "--enable-theoreme-tlog"),
        })
        return base

    volets = {}
    if mode in ("complet", "axiomes"):
        volets["volet_1_axiomatique"] = theoreme_tlog_axiomes(
            R=R, s=s, est_min=est_min, est_max=est_max, est_nom=est_nom)

    if mode in ("complet", "separabilite"):
        xa = xb = None
        noms = ("serie_A", "serie_B")
        if header is not None and mat is not None and col_a and col_b:
            hdr = list(header)
            if col_a not in hdr or col_b not in hdr:
                raise ValueError("col-a et col-b doivent exister dans l'en-tete")
            xa = mat[:, hdr.index(col_a)]
            xb = mat[:, hdr.index(col_b)]
            noms = (col_a, col_b)
        volets["volet_2_non_convergence"] = theoreme_non_convergence(
            x_a=xa, x_b=xb, n_null=int(n_null), seed=int(seed), noms=noms)

    if mode in ("complet", "flot"):
        use_table = (header is not None and mat is not None
                     and not (col_a and col_b))
        volets["volet_3_flot_local"] = theoreme_flot_local(
            R=R, s=s, a=a, u0=u0,
            header=header if use_table else None,
            mat=mat if use_table else None,
            protocol=protocol, protocol_sha256=protocol_sha256)

    statuts = [v.get("statut") for v in volets.values()]
    ok = all(st in ("AXIOMES_VERIFIES",
                    "SEPARATION_VECTORIELLE_DESCRIPTIVE",
                    "THEOREME_ANALYTIQUE_VERIFIE",
                    "THEOREME_LOCAL_CONFIRME_HORS_ECHANTILLON")
             for st in statuts)
    base.update({
        "statut": "THEOREME_VERIFIE" if ok else "THEOREME_PARTIEL_OU_FRAGILE",
        "volets": volets,
        "note": (
            "chaque volet demontre un resultat exact sous ses hypotheses "
            "explicites (unicite axiomatique, non-injectivite de la moyenne "
            "sur C1-C8, bifurcation transcritique de l'EDO de flot) ; "
            "aucune universalite physique non testee n'est revendiquee"),
    })
    return base


def route_theoreme_tlog(argv=None):
    """Route canonique opt-in --theoreme-tlog (3 volets du théorème T_log)."""
    ap = argparse.ArgumentParser(
        description="Théorème T_log opt-in : axiomatique, non-convergence "
                    "C1-C8 et bifurcation locale du flot de renormalisation",
        allow_abbrev=False)
    ap.add_argument("--mode", default="complet",
                    choices=("complet", "axiomes", "separabilite", "flot"))
    ap.add_argument("--input", help="CSV optionnel (séries ou flot D,b,u,bloc)")
    ap.add_argument("--protocol", help="JSON protocole optionnel (mode flot)")
    ap.add_argument("--col-a", help="Première colonne série (mode separabilite)")
    ap.add_argument("--col-b", help="Deuxième colonne série (mode separabilite)")
    ap.add_argument("--R", type=float, default=None, help="reference declaree requise, aucun 4 par defaut")
    ap.add_argument("--s", type=float, default=1.0)
    ap.add_argument("--a", type=float, default=0.5)
    ap.add_argument("--u0", type=float, default=0.2)
    ap.add_argument("--est-min", type=float)
    ap.add_argument("--est-max", type=float)
    ap.add_argument("--est-nom")
    ap.add_argument("--n-null", type=int, default=0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--output")
    ap.add_argument("--enable-theoreme-tlog", action="store_true")
    q = ap.parse_args(argv)
    header = mat = None
    if q.input:
        header, mat = charger_tableau(q.input)
    protocol = protocol_sha = None
    if q.protocol:
        brut = pathlib.Path(q.protocol).read_bytes()
        protocol_sha = hashlib.sha256(brut).hexdigest()
        protocol = json.loads(brut.decode("utf-8"))
    if q.R is None and q.mode in ("complet", "axiomes", "flot"):
        ap.error("--R declare requis : aucun 4 par defaut (agnostique)")
    try:
        out = theoreme_tlog(
            mode=q.mode, R=(q.R if q.R is not None else 4.0), s=q.s, a=q.a, u0=q.u0,
            est_min=q.est_min, est_max=q.est_max, est_nom=q.est_nom,
            header=header, mat=mat, col_a=q.col_a, col_b=q.col_b,
            protocol=protocol, protocol_sha256=protocol_sha,
            n_null=q.n_null, seed=q.seed,
            explicite=bool(q.enable_theoreme_tlog))
    except ValueError as exc:
        ap.error(str(exc))
    if q.input:
        out["source"] = q.input
    emettre(out, q.output)
    return 2 if str(out.get("statut", "")).startswith("REFUSE") else 0


def theoreme_tlog_autotest():
    """Autotest logiciel des 3 volets du théorème T_log, aucune science."""
    refus = theoreme_tlog(mode="complet", explicite=False)
    v1 = theoreme_tlog_axiomes(R=4.0, s=1.0)
    v1_c2_refus = verifier_compatibilite_support(4.0, est_nom="Higuchi")
    v1_ok = verifier_compatibilite_support(4.0, est_min=1.0, est_max=8.0,
                                           est_nom="LevinaBickel")
    v2 = theoreme_non_convergence(seed=7, n_null=0)
    v3_an = theoreme_flot_local(R=4.0, s=1.0, a=0.5, u0=0.2)

    # Test empirique hors échantillon A/B sur données de flot Bernoulli bruitées
    rng = np.random.default_rng(20261230)
    rows = []
    for bloc, d_list in ((0, (2.0, 3.0, 4.0, 5.0, 6.0)),
                         (1, (2.5, 3.5, 4.5, 5.5))):
        for d in d_list:
            u0_d = 0.25 if bloc == 0 else 0.18
            bs = np.array([1.0, 2.0, 4.0, 8.0, 16.0])
            us = flot_bernoulli_exact(bs, d, R=4.0, s=1.0, a=0.5, u0=u0_d, b0=1.0)
            us = us * np.exp(rng.normal(0.0, 0.01, len(bs)))
            for b_v, u_v in zip(bs, us):
                rows.append([d, b_v, u_v, float(bloc)])
    mat = np.asarray(rows, dtype=float)
    v3_emp = theoreme_flot_local(header=["D", "b", "u", "bloc"], mat=mat)
    val_emp = v3_emp["validation_empirique_hors_echantillon"]

    tests = {
        "opt_in_refus_sans_flag": refus["statut"] == "REFUSE_OPT_IN_NON_ACTIVE",
        "v1_axiomes_verifies": v1["statut"] == "AXIOMES_VERIFIES",
        "v1_c2_higuchi_incompatible_ref4": (
            v1_c2_refus["statut"] == "SUPPORT_INCOMPATIBLE_AVEC_REFERENCE"
            and v1_c2_refus["signe_fige_pour_b_gt_1"] == "negatif_identique"),
        "v1_support_compatible_ok": v1_ok["statut"] == "COMPATIBLE",
        "v2_non_injectivite_moyenne": (
            v2["preuve_algebrique"]["non_injectivite_demontree"] is True),
        "v2_triangulation_domine_moyenne": (
            v2["comparaison_moyenne_vs_triangulation"]["triangulation_domine_moyenne"] is True),
        "v3_rk4_egale_bernoulli": (
            v3_an["verification_analytique"]["statut"] == "THEOREME_ANALYTIQUE_VERIFIE"),
        "v3_hors_echantillon_confirme": (
            val_emp is not None
            and val_emp["statut"] == "THEOREME_LOCAL_CONFIRME_HORS_ECHANTILLON"
            and abs(val_emp["calibration_A"]["R_appris_A"] - 4.0) < 0.15),
        "jamais_verdict_regime": (
            v1["verdict_regime"] is None
            and v2["verdict_regime"] is None
            and v3_an["verdict_regime"] is None
            and v3_an["reference4_universelle_demontree"] is False),
    }
    return {
        "all_passed": all(tests.values()),
        "passed": sum(tests.values()),
        "total": len(tests),
        "checks": tests,
        "scope": "theoreme_tlog_logiciel_seulement",
    }


