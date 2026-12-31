#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Assemble le monolithe livrable depuis modules_propre/.

Concaténation des parties dans l'ordre du manifeste ci-dessous,
sceau recalculé (hash du fichier, digits du sceau mis à zéro).
L'archive TLog_Private_Next_Monolith.py n'est jamais écrite ;
son SHA est vérifié avant toute écriture du livrable.
Usage : python3 modules_propre/build_propre.py [--output CHEMIN]
        python3 modules_propre/build_propre.py --check
"""
import hashlib
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LIVRABLE = ROOT / "monolith" / "TLog_Universel_Propre.py"
ARCHIVE = ROOT / "monolith" / "TLog_Private_Next_Monolith.py"
ARCHIVE_SHA = ("a17b6068c162633587f92816f8f61c42cdc0a1a8ca2f563d466"
               "aa4e6e5b02b2f")
PARTIES = [
    "00_entete.py", "01_theorie.py", "02_numerique.py",
    "03_estimateurs.py", "04_nulls.py", "05_axe.py",
    "06_familles_cassure.py", "07_qualification.py",
    "08_classes_ancres.py", "09_cascade_mono.py", "10_rang.py",
    "11_anti_bord_grille.py", "12_aiguillage.py", "13_hybride.py",
    "14_rotation.py", "15_zone_pas.py", "16_gouvernance.py",
    "18_portes.py", "19_figures.py", "20_conditions_tlog.py",
    "21_survie.py", "22_calibration_d.py",
    "23_multi_references.py", "24_direction_rang.py",
    "25_gardes_transversal.py",
    "26_apport_structure.py",
    "27_mixes_locaux.py",
    "28_theoreme_tlog.py",
    "17_routes.py",
]


def assembler():
    morceaux = []
    for nom in PARTIES:
        texte = (HERE / nom).read_bytes()
        if not texte.endswith(b"\n"):
            texte += b"\n"
        morceaux.append(texte)
    data = b"".join(morceaux)
    m = re.search(rb"(?m)^SCEAU_SHA256 = '([0-9a-f]{64})'$", data)
    assert m, "sceau absent"
    a, b = m.span(1)
    sceau = hashlib.sha256(data[:a] + b"0" * 64 + data[b:]).hexdigest()
    return data[:a] + sceau.encode() + data[b:], sceau


def main():
    archive_sha = hashlib.sha256(ARCHIVE.read_bytes()).hexdigest()
    assert archive_sha == ARCHIVE_SHA, archive_sha
    data, sceau = assembler()
    if "--check" in sys.argv:
        actuel = LIVRABLE.read_bytes()
        print("regeneration_identique", actuel == data)
        print("sha256", hashlib.sha256(data).hexdigest())
        print("sceau", sceau)
        return 0 if actuel == data else 1
    sortie = LIVRABLE
    if "--output" in sys.argv:
        sortie = Path(sys.argv[sys.argv.index("--output") + 1])
    sortie.write_bytes(data)
    print("written", sortie)
    print("bytes", len(data), "lines", data.count(b"\n"))
    print("sha256", hashlib.sha256(data).hexdigest())
    print("sceau", sceau)
    print("archive_sha256_unchanged",
          hashlib.sha256(ARCHIVE.read_bytes()).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
