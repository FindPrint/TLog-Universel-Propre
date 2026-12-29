# Figures opt-in --figures (défaut OFF) : micro/méso par route
# mesurée, macro multi-JSON par la route --figures. Spécification
# testée checkpoints/figures_auto/figures/RAPPORT_FIGURES_TEST.md,
# 7 règles dures : (1) JSON source, figure dérivée régénérable,
# sidecar avec SHA du JSON ; (2) zone ombrée, point en pointillés
# si abstention_rapport_point, jamais point seul ; (3) candidat
# seulement si verdict_regime issu des portes, sinon ABSTENTION /
# LECTURE explicites ; (4) score affiché sur chaque barre méso ;
# (5) ancres source nommée (colonne exacte), C7/C8 absents
# affichés absents ; (6) titre route/n/graine/version, « pas un
# verdict de régime » sauf portes ; (7) matplotlib absent = échec
# nommé, JSON quand même produit. Aucune valeur recalculée :
# seuils, zones, scores, ancres et étiquettes viennent du JSON
# mesuré seulement ; les courbes micro sont les lignes du CSV
# d'entrée déjà lu par la route (SHA au sidecar), sans annotation
# nouvelle. Anti-bord : une valeur masquée (seuil null /
# seuil_masque) n'est jamais tracée ni chiffrée, seulement nommée
# masquée. verdict_regime et prediction inchangés, jamais créés.
FIGURES_ROUTES = ("--rotation", "--cascade", "--ancres",
                  "--axe", "--mono")
FIGURES_SCHEMA = "tlog-figures-v2"
_FIGURES_COULEURS = {
    "ABSTENTION_POINT": "#7f7f7f", "LISSE_LECTURE": "#1f77b4",
    "LECTURE": "#2ca02c", "CANDIDAT_PORTES": "#006400",
    "LECTURE_SANS_SEUIL": "#9467bd",
    "LECTURE_ANCRES_SANS_SEUIL": "#9467bd",
}


class FiguresRefus(Exception):
    """Échec figures nommé, jamais de traceback pour l'appelant."""


def _figures_pyplot(importer=None):
    """(pyplot, version matplotlib) ou FiguresRefus nommé."""
    try:
        if importer is not None:
            return importer()
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        return plt, matplotlib.__version__
    except Exception as exc:
        raise FiguresRefus(
            "matplotlib absent ou illisible (%s: %s) : figures "
            "non produites, JSON mesuré inchangé"
            % (type(exc).__name__, exc))


def _figures_nombre(v):
    return float(v) if isinstance(v, (int, float)) \
        and not isinstance(v, bool) and math.isfinite(float(v)) \
        else None


def _figures_etiquette(out, abstention, point):
    """Étiquette de lecture ; candidat seulement via les portes."""
    if out.get("verdict_regime"):
        return "CANDIDAT_PORTES"
    aiguillage = out.get("aiguillage") or {}
    if abstention or aiguillage.get("abstention"):
        return "ABSTENTION_POINT"
    if "lisse" in str(aiguillage.get("route") or ""):
        return "LISSE_LECTURE"
    if point is None:
        return "LECTURE_SANS_SEUIL"
    return "LECTURE"


def _figures_barres_cascade(zones):
    """Barres/marqueurs depuis les zones cascade du JSON.

    Seuil masqué anti-bord (null) : entrée masquée sans valeur
    ni score, jamais tracée à une position.
    """
    barres = []
    for z in zones or []:
        if not isinstance(z, dict):
            continue
        seuil = z.get("seuil") if isinstance(z.get("seuil"), dict) \
            else None
        valeur = _figures_nombre(
            seuil.get("threshold_control")) if seuil else None
        anti = z.get("anti_bord") or {}
        barres.append({
            "nom": str(z.get("zone") or "zone"),
            "seuil_controle": valeur,
            "score": _figures_nombre(
                seuil.get("score_maxsep_cohen")) if seuil else None,
            "score_nom": "score_maxsep_cohen",
            "role": ("DESCRIPTIF_BORD"
                     if anti.get("etiquette") == "DESCRIPTIF_BORD"
                     else "cascade"),
            "masque": valeur is None,
            "masquage": z.get("seuil_masque") or (
                "BORD_NON_EVALUABLE" if valeur is None else None),
        })
    return barres


def _figures_ancres(section, source):
    if not isinstance(section, dict):
        return None
    vecteur = section.get("vecteur_tension_c1_c8")
    if not isinstance(vecteur, dict):
        return None
    return {"source": source,
            "vecteur": {"C%d" % i: _figures_nombre(vecteur.get("C%d" % i))
                        for i in range(1, 9)}}


def figures_extraire(route, out):
    """Valeurs affichables, du JSON mesuré seulement.

    Aucun recalcul : copie des champs présents, null = absent ou
    masqué, jamais complété.
    """
    contrat = (out.get("contrat_route_effectif") or {})
    args_eff = contrat.get("arguments_effectifs") or {}
    zone = out.get("zone_instabilite") \
        if isinstance(out.get("zone_instabilite"), dict) else {}
    globale = zone.get("globale") \
        if isinstance(zone.get("globale"), dict) else {}
    zone_ctrl = globale.get("zone_rapportee_controle")
    if not (isinstance(zone_ctrl, list) and len(zone_ctrl) == 2
            and all(_figures_nombre(v) is not None
                    for v in zone_ctrl)):
        zone_ctrl = None
    abstention = bool(zone.get("abstention_rapport_point"))
    point = None if zone.get("reference_masquee") else \
        _figures_nombre(zone.get("reference_complete"))
    controle = (zone.get("controle") or out.get("controle")
                or out.get("control")
                or out.get("axe_cible_controle")
                or args_eff.get("--control"))
    barres, ancres = [], None
    if route == "--rotation":
        qm = (out.get("qui_mene_qui_suit") or {}).get(
            "loupe_mono_cascades") or []
        for d in qm:
            if isinstance(d, dict):
                barres.append({
                    "nom": str(d.get("nom")), "seuil_controle":
                    _figures_nombre(d.get("seuil_controle")),
                    "score": _figures_nombre(d.get("score")),
                    "score_nom": "score",
                    "role": str(d.get("role") or ""),
                    "masque": _figures_nombre(
                        d.get("seuil_controle")) is None,
                    "masquage": None})
        if point is None:
            point = _figures_nombre(
                (out.get("aiguillage") or {}).get("estimation"))
    elif route == "--cascade":
        barres = _figures_barres_cascade(
            (out.get("cascade_5_seuils") or {}).get("zones"))
        colonne = out.get("colonne")
        source = ("section cascade, colonne %r" % (colonne,)
                  + (" (colonne contrôle, pas un flux)"
                     if colonne is not None
                     and colonne == out.get("controle") else ""))
        ancres = _figures_ancres(out.get("ancres_c1_c8"), source)
    elif route == "--mono":
        principal = out.get("resultat_principal") or {}
        comparaison = (out.get("comparaison_toutes_colonnes")
                       or {}).get("resultats_par_colonne") or {}
        if comparaison:
            for nom, res in comparaison.items():
                central = ((res or {}).get("lecture_reduite")
                           or {}).get("seuil_central") or {}
                valeur = _figures_nombre(central.get("seuil_controle"))
                barres.append({
                    "nom": str(nom), "seuil_controle": valeur,
                    "score": _figures_nombre(
                        central.get("score_maxsep_cohen")),
                    "score_nom": "score_maxsep_cohen",
                    "role": "mono central",
                    "masque": valeur is None,
                    "masquage": ("BORD_NON_EVALUABLE"
                                 if valeur is None else None)})
        else:
            barres = _figures_barres_cascade(
                (principal.get("cascade_individuelle_5_seuils")
                 or {}).get("zones"))
        ancres = _figures_ancres(
            principal.get("ancres_c1_c8"),
            "colonne %r" % (out.get("colonne_principale"),))
    elif route == "--ancres":
        ancres = _figures_ancres(
            out, "colonne %r" % (out.get("column"),))
    elif route == "--axe":
        for nom, score_nom in (("LIEN", "maxsep"),
                               ("CASSURE", "delta_bic")):
            section = out.get(nom) or {}
            valeur = _figures_nombre(section.get("threshold_control"))
            barres.append({
                "nom": nom, "seuil_controle": valeur,
                "score": _figures_nombre(section.get(score_nom)),
                "score_nom": score_nom,
                "role": str(section.get("decision") or ""),
                "masque": valeur is None, "masquage": None})
        if point is None:
            point = _figures_nombre(
                (out.get("LIEN") or {}).get("threshold_control"))
    etiquette = _figures_etiquette(out, abstention, point)
    if route == "--ancres" and etiquette == "LECTURE_SANS_SEUIL":
        etiquette = "LECTURE_ANCRES_SANS_SEUIL"
    return {
        "route": route,
        "n": out.get("n") or zone.get("n"),
        "graine": args_eff.get("--seed"),
        "controle": controle,
        "controle_min": _figures_nombre(zone.get("controle_min")),
        "controle_max": _figures_nombre(zone.get("controle_max")),
        "zone_controle": zone_ctrl,
        "zone_pct": globale.get("zone_rapportee_pct")
        if isinstance(globale.get("zone_rapportee_pct"), list)
        else None,
        "seuil_point_controle": point,
        "point_rapportable": bool(
            point is not None and not abstention
            and zone.get("point_rapportable_seul", True)),
        "abstention_rapport_point": abstention,
        "etiquette": etiquette,
        "verdict_regime": out.get("verdict_regime"),
        "prediction": out.get("prediction"),
        "statut_calibration_hors_echantillon": (
            out.get("statut_calibration_hors_echantillon")
            if out.get("statut_calibration_hors_echantillon")
            in STATUTS_CALIBRATION_HORS_ECHANTILLON else None),
        "barres_meso": barres,
        "ancres": ancres,
        "schema_id": out.get("schema_id"),
        "version_json": out.get("version"),
    }


def _figures_titre(niveau, ext):
    verdict = ("verdict issu des portes : %s"
               % (ext["verdict_regime"],)
               if ext["verdict_regime"]
               else "pas un verdict de régime")
    return ("%s %s — %s\nn=%s graine=%s version=%s ; %s ; "
            "prediction=%s"
            % (niveau, ext["route"], ext["etiquette"],
               ext["n"] if ext["n"] is not None else "absent",
               ext["graine"] if ext["graine"] is not None
               else "absente",
               ext["version_json"] or VERSION, verdict,
               ext["prediction"] if ext["prediction"] is not None
               else "absente du JSON"))


def _figures_rendre_micro(plt, ext, header, mat, chemin):
    fig, ax = plt.subplots(figsize=(10, 4.2), dpi=150)
    controle = ext["controle"]
    if controle in header:
        x = mat[:, header.index(controle)]
        flux = [h for h in header if h != controle]
        xlabel = "contrôle %s" % controle
    else:
        x = np.arange(len(mat), dtype=float)
        flux = list(header)
        xlabel = "index de ligne (aucun contrôle nommé)"
    traces = flux[:12]
    for nom in traces:
        ax.plot(x, mat[:, header.index(nom)], lw=0.9, label=nom)
    if len(flux) > len(traces):
        ax.text(0.01, 0.01,
                "+%d flux non tracés (voir CSV/JSON)"
                % (len(flux) - len(traces)),
                transform=ax.transAxes, fontsize=8)
    if ext["zone_controle"]:
        ax.axvspan(ext["zone_controle"][0], ext["zone_controle"][1],
                   color="#00ffff", alpha=0.25,
                   label="zone d'instabilité (JSON)")
    if ext["seuil_point_controle"] is not None:
        pointilles = not ext["point_rapportable"]
        ax.axvline(ext["seuil_point_controle"], color="#ff00ff",
                   lw=2.2, ls="--" if pointilles else "-",
                   label=("seuil estimation, pointillés = point "
                          "non rapportable" if pointilles
                          else "seuil estimation (avec zone)"))
    marques = [b for b in ext["barres_meso"]
               if b["seuil_controle"] is not None]
    for i, b in enumerate(marques):
        ax.plot([b["seuil_controle"]], [ax.get_ylim()[0]],
                marker="^", color="#ff7f00", ms=9, clip_on=False,
                label="seuil méso (JSON)" if i == 0 else None)
    masques = [b["nom"] for b in ext["barres_meso"] if b["masque"]]
    if masques:
        ax.text(0.99, 0.01,
                "masqué anti-bord, valeur non rapportée : %s"
                % ", ".join(masques),
                transform=ax.transAxes, fontsize=8, ha="right")
    if ext["controle_min"] is not None \
            and ext["controle_max"] is not None \
            and controle in header:
        ax.set_xlim(ext["controle_min"], ext["controle_max"])
    ax.set_xlabel(xlabel)
    ax.set_ylabel("flux (lignes du CSV d'entrée)")
    ax.set_title(_figures_titre("MICRO", ext), fontsize=10)
    ax.legend(fontsize=8, loc="upper left")
    fig.tight_layout()
    fig.savefig(chemin)
    plt.close(fig)


def _figures_rendre_meso(plt, ext, chemin):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), dpi=150)
    visibles = [b for b in ext["barres_meso"]
                if b["seuil_controle"] is not None]
    masques = [b for b in ext["barres_meso"] if b["masque"]]
    if visibles:
        noms = [b["nom"] for b in visibles]
        axes[0].barh(noms, [b["seuil_controle"] for b in visibles],
                     color="#9467bd")
        for b in visibles:
            score = ("score absent du JSON" if b["score"] is None
                     else "%s=%.4g" % (b["score_nom"], b["score"]))
            axes[0].text(b["seuil_controle"], b["nom"],
                         " %s %s" % (b["role"], score),
                         va="center", fontsize=9)
    else:
        axes[0].text(0.5, 0.5,
                     "aucune barre mesurée dans le JSON\n"
                     "(abstention ou masquage)",
                     ha="center", va="center",
                     transform=axes[0].transAxes)
    if masques:
        axes[0].text(0.01, 0.01,
                     "masqué anti-bord, valeur non rapportée : %s"
                     % ", ".join(b["nom"] for b in masques),
                     transform=axes[0].transAxes, fontsize=8)
    if ext["controle_min"] is not None \
            and ext["controle_max"] is not None:
        axes[0].set_xlim(ext["controle_min"], ext["controle_max"])
    axes[0].set_xlabel("seuil contrôle (JSON, score sur chaque barre)")
    axes[0].set_title("méso : seuils et scores")
    ancres = ext["ancres"]
    if ancres:
        noms = ["C%d" % i for i in range(1, 9)]
        valeurs = [ancres["vecteur"][c] for c in noms]
        axes[1].bar(noms,
                    [v if v is not None else 0.0 for v in valeurs],
                    color="#8c564b")
        for nom, v in zip(noms, valeurs):
            axes[1].text(nom, v if v is not None else 0.0,
                         "absent" if v is None else "%.3g" % v,
                         ha="center", va="bottom", fontsize=8,
                         rotation=90 if v is None else 0)
        axes[1].set_title("ancres %s\n(non commensurable entre "
                          "classes ; absent = absent du JSON)"
                          % ancres["source"], fontsize=9)
    else:
        axes[1].text(0.5, 0.5,
                     "ancres absentes du JSON de cette route\n"
                     "(--ancres sur un flux nommé pour les lire)",
                     ha="center", va="center",
                     transform=axes[1].transAxes)
        axes[1].set_title("ancres : absentes")
    fig.suptitle(_figures_titre("MÉSO", ext), fontsize=10)
    fig.tight_layout()
    fig.savefig(chemin)
    plt.close(fig)


def _figures_rendre_macro(plt, lignes, chemin):
    fig, ax = plt.subplots(figsize=(10, 4.6), dpi=150)
    for i, ligne in enumerate(lignes):
        ext = ligne["extraction"]
        couleur = _FIGURES_COULEURS.get(ext["etiquette"], "#333333")
        ax.barh(i, 100, color=couleur, alpha=0.30)
        if ext["zone_pct"]:
            ax.barh(i, ext["zone_pct"][1] - ext["zone_pct"][0],
                    left=ext["zone_pct"][0], color="#00ffff",
                    alpha=0.55)
        point_pct = ligne.get("seuil_point_pct")
        if point_pct is not None:
            ax.plot([point_pct], [i], marker="|", color="#ff00ff",
                    ms=26, mew=3,
                    linestyle="--" if not ext["point_rapportable"]
                    else "-")
        etiquette = "%s %s" % (ext["route"], ext["etiquette"])
        if ext.get("statut_calibration_hors_echantillon"):
            etiquette += " | " + ext[
                "statut_calibration_hors_echantillon"]
        ax.text(101, i, etiquette, va="center", fontsize=9)
    ax.set_yticks(range(len(lignes)))
    ax.set_yticklabels([ligne["nom"] for ligne in lignes])
    ax.set_xlim(0, 100)
    ax.set_xlabel("position contrôle % (zone cyan, seuil magenta ; "
                  "sans zone = absente du JSON)")
    ax.set_title("MACRO multi-JSON — aucun candidat sans portes, "
                 "abstentions explicites\nversion=%s ; pas un "
                 "verdict agrégé" % VERSION, fontsize=10)
    fig.tight_layout()
    fig.savefig(chemin)
    plt.close(fig)


def _figures_sha256_octets(data):
    return hashlib.sha256(data).hexdigest()


def _figures_ecrire_sidecar(chemin, sidecar):
    pathlib.Path(chemin).write_text(
        json.dumps(sidecar, ensure_ascii=False, indent=2,
                   allow_nan=False) + "\n", encoding="utf-8")


def _figures_valider_dossier(dossier, proteges, creer=True):
    """Dossier figures sûr ou FiguresRefus ; créé si absent."""
    d = pathlib.Path(dossier)
    if d.is_symlink() or (d.exists() and not d.is_dir()):
        raise FiguresRefus(
            "dossier --figures symbolique ou non-dossier refusé : %s"
            % dossier)
    cibles = [d / nom for nom in
              ("micro.png", "meso.png", "macro.png")]
    for cible in cibles:
        if cible.is_symlink():
            raise FiguresRefus(
                "cible figures symbolique refusée : %s" % cible)
        for protege in proteges:
            if protege and cible.resolve() == \
                    pathlib.Path(protege).resolve():
                raise FiguresRefus(
                    "cible figures = entrée/sortie refusée : %s"
                    % cible)
    if d.resolve() == pathlib.Path(__file__).resolve().parent \
            and any(c.resolve() == pathlib.Path(__file__).resolve()
                    for c in cibles):
        raise FiguresRefus("cible figures = source refusée")
    if creer:
        d.mkdir(parents=True, exist_ok=True)
    return d


def _figures_generer_route(route, out, json_octets, json_chemin,
                           input_chemin, dossier, importer=None):
    """Micro+méso+sidecar depuis le JSON mesuré ; dict sidecar."""
    plt, version_mpl = _figures_pyplot(importer)
    dossier.mkdir(parents=True, exist_ok=True)
    header, mat = charger_tableau(input_chemin)
    ext = figures_extraire(route, out)
    suffixe = "%s_%s" % (route.lstrip("-"),
                         _figures_stem(input_chemin))
    micro = dossier / ("micro_%s.png" % suffixe)
    meso = dossier / ("meso_%s.png" % suffixe)
    for cible in (micro, meso):
        if cible.is_symlink():
            raise FiguresRefus(
                "cible figures symbolique refusée : %s" % cible)
    _figures_rendre_micro(plt, ext, list(header),
                          np.asarray(mat, dtype=float), micro)
    _figures_rendre_meso(plt, ext, meso)
    sidecar = {
        "schema_id": FIGURES_SCHEMA, "type": "micro_meso",
        "route": route, "version": VERSION,
        "monolithe_sha256": sha256_fichier(),
        "matplotlib_version": version_mpl,
        "json_source": {
            "chemin": json_chemin,
            "sha256": _figures_sha256_octets(json_octets),
            "schema_id": out.get("schema_id")},
        "csv_entree": {
            "chemin": input_chemin,
            "sha256": _figures_sha256_octets(
                pathlib.Path(input_chemin).read_bytes()),
            "role": "courbes micro seulement ; seuils, zones, "
                    "scores, ancres et étiquette du JSON mesuré"},
        "figures": [
            {"fichier": micro.name, "type": "micro",
             "sha256": _figures_sha256_octets(micro.read_bytes())},
            {"fichier": meso.name, "type": "meso",
             "sha256": _figures_sha256_octets(meso.read_bytes())}],
        "valeurs_affichees": ext,
        "verdict_regime": out.get("verdict_regime"),
        "prediction": out.get("prediction"),
        "statut_calibration_hors_echantillon": ext[
            "statut_calibration_hors_echantillon"],
        "regles": [
            "figure dérivée du JSON, régénérable, ne remplace "
            "jamais le JSON",
            "point en pointillés si point non rapportable, "
            "jamais point seul",
            "candidat seulement si verdict_regime issu des portes",
            "score affiché sur chaque barre méso",
            "ancres source nommée, C7/C8 absents affichés absents",
            "valeur masquée anti-bord jamais tracée ni chiffrée",
            "statut calibration hors échantillon copié du JSON "
            "source, jamais recalculé ; absent = null"],
    }
    chemin_sidecar = dossier / ("figures_%s.json" % suffixe)
    if chemin_sidecar.is_symlink():
        raise FiguresRefus(
            "sidecar figures symbolique refusé : %s" % chemin_sidecar)
    _figures_ecrire_sidecar(chemin_sidecar, sidecar)
    sidecar["sidecar_fichier"] = chemin_sidecar.name
    return sidecar


def _figures_stem(chemin):
    """Stem d'entrée assaini pour noms de figures distincts."""
    stem = pathlib.Path(chemin or "sans_entree").stem
    propre = "".join(c if c.isalnum() or c in "-_" else "_"
                     for c in stem)
    return propre or "sans_entree"


def _figures_extraire_arg(argv, nom):
    """(valeur, occurrences) pour un argument exact --nom."""
    valeurs, i = [], 0
    while i < len(argv):
        a = argv[i]
        if a == nom and i + 1 < len(argv):
            valeurs.append(argv[i + 1])
            i += 1
        elif a.startswith(nom + "="):
            valeurs.append(a.split("=", 1)[1])
        i += 1
    return (valeurs[0] if valeurs else None), len(valeurs)


def figures_envelopper_route(route, fn):
    """Opt-in --figures DIR autour d'une route mesurée.

    Sans --figures : délégation intacte, sorties inchangées.
    Avec : JSON produit d'abord, figures ensuite ; échec figures
    nommé sur stderr, code 2, JSON intact, aucun traceback.
    """
    def wrapped(argv=None):
        argv = list(argv or [])
        dossier, n_fig = _figures_extraire_arg(argv, "--figures")
        if n_fig == 0:
            return fn(argv)
        if n_fig > 1 or dossier is None:
            return fn(argv)  # le contrat refuse doublon/forme
        input_chemin, _ = _figures_extraire_arg(argv, "--input")
        output, _ = _figures_extraire_arg(argv, "--output")
        telemetry, _ = _figures_extraire_arg(argv, "--telemetry")
        try:
            dossier_path = _figures_valider_dossier(
                dossier, [input_chemin, output, telemetry,
                          str(pathlib.Path(__file__))],
                creer=False)
            suffixe = "%s_%s" % (route.lstrip("-"),
                                 _figures_stem(input_chemin))
            for nom in ("micro_%s.png" % suffixe,
                        "meso_%s.png" % suffixe,
                        "figures_%s.json" % suffixe):
                cible = dossier_path / nom
                for protege in (input_chemin, output, telemetry):
                    if protege and cible.resolve() == \
                            pathlib.Path(protege).resolve():
                        raise FiguresRefus(
                            "cible figures = entrée/sortie "
                            "refusée : %s" % cible)
        except FiguresRefus as exc:
            emettre(injecter_gouvernance(
                {"statut": "REFUS", "raison": str(exc),
                 "route": route, "verdict_regime": None,
                 "prediction": "NON_DEMONTREE"}, route), None)
            return 2
        if output:
            rc = int(fn(argv) or 0)
            if rc != 0:
                sys.stderr.write(json.dumps(
                    {"statut": "FIGURES_NON_PRODUITES",
                     "raison": "route rc=%d, pas de JSON mesuré "
                               "qualifié" % rc,
                     "route": route}, ensure_ascii=False) + "\n")
                return rc
            json_octets = pathlib.Path(output).read_bytes()
        else:
            import contextlib, io
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = int(fn(argv) or 0)
            texte = buf.getvalue()
            sys.stdout.write(texte)
            if rc != 0:
                sys.stderr.write(json.dumps(
                    {"statut": "FIGURES_NON_PRODUITES",
                     "raison": "route rc=%d, pas de JSON mesuré "
                               "qualifié" % rc,
                     "route": route}, ensure_ascii=False) + "\n")
                return rc
            json_octets = texte.encode("utf-8")
        try:
            out = json.loads(json_octets.decode("utf-8"))
            if not isinstance(out, dict):
                raise FiguresRefus("JSON mesuré illisible")
            _figures_generer_route(
                route, out, json_octets, output, input_chemin,
                dossier_path)
        except Exception as exc:
            raison = str(exc) if isinstance(exc, FiguresRefus) \
                else "figures non produites (%s: %s), JSON mesuré "\
                     "inchangé" % (type(exc).__name__, exc)
            sys.stderr.write(json.dumps(
                {"statut": "REFUS_FIGURES", "raison": raison,
                 "route": route,
                 "json_produit": output or "stdout"},
                ensure_ascii=False) + "\n")
            return 2
        return rc
    return wrapped


def route_figures(argv=None):
    """Route canonique --figures : macro multi-JSON seulement.

    Lit des JSON mesurés déjà produits, aucune mesure nouvelle,
    aucun verdict agrégé. Micro/méso : --figures DIR opt-in sur
    --rotation/--cascade/--ancres/--axe/--mono.
    """
    ap = argparse.ArgumentParser(
        description="Macro figures depuis JSON mesurés, opt-in",
        allow_abbrev=False)
    ap.add_argument("--inputs", required=True,
                    help="JSON mesurés séparés par virgules")
    ap.add_argument("--output-dir", required=True)
    ap.add_argument("--output")
    q = ap.parse_args(argv)
    chemins = [c.strip() for c in q.inputs.split(",") if c.strip()]
    if not chemins:
        raise ValueError("--inputs : au moins un JSON mesuré requis")
    resolus = [str(pathlib.Path(c).resolve()) for c in chemins]
    if len(set(resolus)) != len(resolus):
        raise ValueError("--inputs : JSON dupliqué refusé")
    plt, version_mpl = _figures_pyplot()
    dossier = _figures_valider_dossier(
        q.output_dir, chemins + [q.output,
                                 str(pathlib.Path(__file__))])
    for nom in ("macro.png", "figures_macro.json"):
        cible = dossier / nom
        for protege in chemins + [q.output]:
            if protege and cible.resolve() == \
                    pathlib.Path(protege).resolve():
                raise ValueError(
                    "cible figures = entrée/sortie refusée : %s"
                    % cible)
    lignes, sources = [], []
    for chemin in chemins:
        octets = pathlib.Path(chemin).read_bytes()
        out = json.loads(octets.decode("utf-8"))
        if not isinstance(out, dict):
            raise ValueError("JSON mesuré illisible : %s" % chemin)
        route = (out.get("contrat_route_effectif") or {}).get(
            "route") or "route_absente_du_json"
        ext = figures_extraire(route, out)
        point_pct = None
        if ext["seuil_point_controle"] is not None \
                and ext["controle_min"] is not None \
                and ext["controle_max"] is not None \
                and ext["controle_max"] > ext["controle_min"]:
            point_pct = 100.0 * (
                ext["seuil_point_controle"] - ext["controle_min"]
            ) / (ext["controle_max"] - ext["controle_min"])
        lignes.append({"nom": pathlib.Path(chemin).stem,
                       "extraction": ext,
                       "seuil_point_pct": point_pct})
        sources.append({
            "chemin": chemin,
            "sha256": _figures_sha256_octets(octets),
            "route": route, "schema_id": out.get("schema_id"),
            "etiquette": ext["etiquette"],
            "verdict_regime": out.get("verdict_regime"),
            "prediction": out.get("prediction"),
            "statut_calibration_hors_echantillon": ext[
                "statut_calibration_hors_echantillon"]})
    macro = dossier / "macro.png"
    if macro.is_symlink():
        raise ValueError("cible figures symbolique refusée : %s"
                         % macro)
    _figures_rendre_macro(plt, lignes, macro)
    sidecar = {
        "schema_id": FIGURES_SCHEMA, "type": "macro",
        "route": "--figures", "version": VERSION,
        "monolithe_sha256": sha256_fichier(),
        "matplotlib_version": version_mpl,
        "json_sources": sources,
        "figures": [{"fichier": macro.name, "type": "macro",
                     "sha256": _figures_sha256_octets(
                         macro.read_bytes())}],
        "lignes": lignes,
        "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
        "note": "aucun verdict agrégé ; verdict_regime et "
                "prediction par source inchangés ci-dessus ; "
                "figure dérivée, ne remplace jamais les JSON",
    }
    chemin_sidecar = dossier / "figures_macro.json"
    if chemin_sidecar.is_symlink():
        raise ValueError("sidecar figures symbolique refusé : %s"
                         % chemin_sidecar)
    _figures_ecrire_sidecar(chemin_sidecar, sidecar)
    emettre({"statut": "OK", "type": "macro",
             "figures": sidecar["figures"],
             "sidecar": chemin_sidecar.name,
             "json_sources": sources,
             "verdict_regime": None,
             "prediction": "NON_DEMONTREE",
             "note": sidecar["note"]}, q.output)
    return 0


def figures_autotest():
    """Autotest figures : extraction, masquage, refus, rendu."""
    import tempfile
    out = {
        "version": VERSION, "n": 400, "verdict_regime": None,
        "prediction": "NON_DEMONTREE",
        "aiguillage": {"route": "bruite_scan", "estimation": 12.03,
                       "abstention": True},
        "zone_instabilite": {
            "controle": "x", "controle_min": 0.0,
            "controle_max": 100.0, "n": 400,
            "abstention_rapport_point": True,
            "point_rapportable_seul": False,
            "reference_complete": 12.03,
            "reference_masquee": False,
            "globale": {"zone_rapportee_controle": [12.03, 79.70],
                        "zone_rapportee_pct": [12.03, 79.70]}},
        "qui_mene_qui_suit": {"loupe_mono_cascades": [
            {"nom": "flux_A", "seuil_controle": 40.10,
             "score": 4.28, "role": "mene"},
            {"nom": "flux_C", "seuil_controle": 10.53,
             "score": 0.40, "role": "mene"}]},
        "contrat_route_effectif": {
            "route": "--rotation",
            "arguments_effectifs": {"--seed": 20261228}},
    }
    ext = figures_extraire("--rotation", out)
    cascade_out = {
        "version": VERSION, "colonne": "x", "controle": "x",
        "verdict_regime": None,
        "cascade_5_seuils": {"zones": [
            {"zone": "avant", "seuil": None,
             "seuil_masque": "BORD_NON_EVALUABLE"},
            {"zone": "central",
             "seuil": {"threshold_control": 40.10,
                       "score_maxsep_cohen": 2.0}}]},
        "ancres_c1_c8": {"vecteur_tension_c1_c8": {
            "C1": 0.4, "C2": 1.1, "C3": 1.6, "C4": 3.9,
            "C5": 6.0, "C6": 0.9, "C7": None, "C8": None}},
    }
    ext_c = figures_extraire("--cascade", cascade_out)
    candidat = figures_extraire(
        "--rotation", dict(out, verdict_regime="transition"))
    ext_gradue = figures_extraire(
        "--calibration-d",
        dict(out, statut_calibration_hors_echantillon=
             "CALIBREE_FRAGILE"))
    refus_mpl = False
    try:
        _figures_pyplot(importer=lambda: (_ for _ in ()).throw(
            ImportError("simulé")))
    except FiguresRefus as exc:
        refus_mpl = "matplotlib absent" in str(exc)
    rendu = False
    try:
        plt, _v = _figures_pyplot()
        with tempfile.TemporaryDirectory() as tmp:
            chemin = pathlib.Path(tmp) / "meso.png"
            _figures_rendre_meso(plt, ext_c, chemin)
            rendu = chemin.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    except FiguresRefus:
        rendu = refus_mpl  # absent : refus nommé = comportement
    tests = {
        "abstention_pointilles": (
            ext["etiquette"] == "ABSTENTION_POINT"
            and ext["point_rapportable"] is False
            and ext["zone_controle"] == [12.03, 79.70]),
        "score_sur_chaque_barre": all(
            b["score"] is not None for b in ext["barres_meso"]),
        "masque_sans_valeur": (
            ext_c["barres_meso"][0]["masque"] is True
            and ext_c["barres_meso"][0]["seuil_controle"] is None
            and ext_c["barres_meso"][0]["score"] is None),
        "ancres_source_nommee_c7_c8_absents": (
            "colonne contrôle" in ext_c["ancres"]["source"]
            and ext_c["ancres"]["vecteur"]["C7"] is None
            and ext_c["ancres"]["vecteur"]["C8"] is None),
        "candidat_seulement_portes": (
            ext["etiquette"] != "CANDIDAT_PORTES"
            and candidat["etiquette"] == "CANDIDAT_PORTES"),
        "verdict_prediction_inchanges": (
            ext["verdict_regime"] is None
            and ext["prediction"] == "NON_DEMONTREE"),
        "statut_gradue_copie_absent_null": (
            ext_gradue["statut_calibration_hors_echantillon"]
            == "CALIBREE_FRAGILE"
            and ext["statut_calibration_hors_echantillon"]
            is None),
        "matplotlib_absent_refus_nomme": refus_mpl,
        "rendu_png_ou_refus_nomme": rendu,
        "refus_abreviation_doublon_hors_route": (
            parser_contrat("--rotation",
                           ["--input", "x.csv", "--control", "x",
                            "--fig", "d"])[3] is not None
            and parser_contrat("--rotation",
                               ["--input", "x.csv", "--control", "x",
                                "--figures", "d",
                                "--figures", "e"])[3] is not None
            and parser_contrat("--rang",
                               ["--input", "x.csv",
                                "--figures", "d"])[3] is not None
            and parser_contrat("--figures",
                               ["--inputs", "a.json",
                                "--output-dir", "d"])[3] is None),
    }
    return {"all_passed": all(tests.values()),
            "passed": sum(tests.values()), "total": len(tests),
            "checks": tests,
            "scope": "figures_logiciel_seulement"}
